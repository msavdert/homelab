# Upgrade PostgreSQL (major version)

## What this covers

Moving a PostgreSQL cluster of the lab to a new major version. The commands
and output are from the upgrade of cluster `postgres` from 18.7 to 19.0 on
2026-12-25 (phase 18, D59). For 18.6 to 18.7 and the like, use
[Upgrade PostgreSQL (minor version)](postgresql.md).

`keycloak-db` was not upgraded: Keycloak supports PostgreSQL up to 18. A
Renovate rule keeps it there.

## How it works

A major version changes the format of the data files, so the new program
cannot simply start on the old directory. CloudNativePG does the conversion
when `imageName` names a higher major version:

1. All instances are stopped. **The whole cluster is down, reads included.**
2. A job runs `pg_upgrade` on the volume of the primary. It writes a new
   catalog and reuses the data files through hard links, so the time hardly
   depends on the size of the data.
3. The primary starts on the new version.
4. The volumes of the replicas are deleted and the replicas are cloned from
   the primary, one after the other. Since D74 writes to `postgres` should wait
   until the first of them streams, the `analyze` afterwards included (inferred
   from the setting; the upgrade of 2026-12-25 ran before it).

Three things are different from a minor upgrade:

- **The archive needs a new name.** WAL written by 18 cannot be replayed by
  19. The Barman plugin does not separate them by itself, so `serverName`
  changes in the same pull request (`postgres-g2` to `postgres-g3`).
- **Recovery to a point in time does not cross the upgrade.** The new
  archive is of use only from its first base backup.
- **There is no way back without loss.** Once 19 has taken writes, 18 means
  restoring the old archive and losing them.

## Before you start

- The application supports the new version. Read the release notes,
  "Migration to Version 19".
- About 30 minutes, about five of them without the database.
- The checks of the [minor upgrade](postgresql.md), step 2: healthy, all
  replicas streaming, enough disk space on every node.

## Steps

### 1. Try it on a copy of the real data

Restore the last backup into a temporary cluster as in the
[minor upgrade](postgresql.md), step 4, on the **old** image, with
`instances: 1` and without a `plugins` section, so that it cannot write to
an archive. Record a hash of every user table:

```sql
select count(*), md5(coalesce(string_agg(x::text, E'\n' order by x::text), ''))
from public.drill_marker x;
```

This reads the whole table into memory, which is fine for the small tables
here and not for large ones.

Then upgrade the copy and compare:

```sh
kubectl patch cluster postgres-trial19 -n database --type merge \
  -p '{"spec":{"imageName":"ghcr.io/cloudnative-pg/postgresql:19.0-minimal-trixie"}}'
```

The restore took 77 s and the upgrade 73 s; the hashes were the same.
Delete the copy afterwards.

### 2. Take a backup on the old version

As in the minor upgrade, step 3; here `postgres-pre-190`. Record the hashes
of the live cluster too.

### 3. Prepare the pull request

```diff
 # kubernetes/apps/database/postgres/app/cluster.yaml
-  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
+  imageName: ghcr.io/cloudnative-pg/postgresql:19.0-minimal-trixie
...
-        serverName: postgres-g2
+        serverName: postgres-g3
```

The new prefix has to be empty ([Rebuild](../guide/11-rebuild.md), "Look at
the bucket"). Keep the operating system part of the tag (`trixie`) the same.

### 4. Close the WAL file, then merge

The last WAL of the old version can go to the new name. Close the current
file first, so that the old archive is complete:

```
$ kubectl exec -n database postgres-1 -c postgres -- psql -XAt \
    -c 'select pg_switch_wal()' \
    -c 'select pg_current_wal_lsn()' \
    -c 'select last_archived_wal from pg_stat_archiver'
```

If nothing was written since the last switch, the switch does nothing and no
new file is archived. That was the case here: the position was `0/AA000000`,
the very start of file `AA`, and `A9` was the last one archived. That is
complete as well.

Merge, and watch with `kubectl get cluster,pods -n database -w`. In UTC:

| Time | Event |
|---|---|
| 04:11:40 | pull request merged |
| 04:13:49 | all three instances are asked to stop |
| 04:16:58 | the upgrade job is created |
| 04:18:08 | the job is done |
| 04:18:36 | the primary runs on 19.0 |
| 04:19:21 | first replica cloned and ready |
| 04:20:32 | cluster healthy, three of three |

The database was away for about 4 min 50 s. Three of those minutes were the
smart shutdown waiting for obenhub's idle connections, as in the minor
upgrade; the conversion itself took about 70 s, most of it for the job to
start.

### 5. ANALYZE, and a new backup at once

The statistics that the query planner uses are not carried over. Until a new
base backup exists, nothing can be restored on the new version:

```
$ for d in postgres app; do
    kubectl exec -n database postgres-1 -c postgres -- psql -X -d $d -c 'analyze'
  done
$ kubectl cnpg backup postgres -n database --backup-name postgres-post-190 \
    --method plugin --plugin-name barman-cloud.cloudnative-pg.io
```

### 6. Restore the new backup

Again a temporary cluster, now with the new image and
`serverName: postgres-g3`. Compare the hashes and delete it.

### 7. Point the rebuild at the new archive

In `cluster.yaml`, move `externalClusters[].plugin.parameters.serverName` to
the new generation too. It is only read when the cluster is created; left
behind, a rebuild would read an archive of the old version
([Rebuild](../guide/11-rebuild.md), "Day-two tasks").

## Check

2026-12-25, on the merged commit of #125:

```
postgres-1 19.0 (Debian 19.0-2.pgdg13+1) f
postgres-2 19.0 (Debian 19.0-2.pgdg13+1) t
postgres-3 19.0 (Debian 19.0-2.pgdg13+1) t
postgres-2|streaming|t
postgres-3|streaming|t
```

| Check | Result |
|---|---|
| Hashes of all user tables, before and after | identical |
| `pg_dump` of `postgres` and `app` | no error |
| WAL and base backup under `cnpg/postgres-g3/` | present, `postgres-post-190` completed |
| That backup restored on 19.0 | 78 s, hashes identical |
| `obenhub_monitor` | reconciled, five connections as before |
| `cnpg_collector_last_collection_error` | 0 on all three |
| Flux, `keycloak-db` | Ready; healthy on 18.7 |

The user tables of this cluster are tiny. The times say nothing about a large
database, where cloning the replicas is the long part.

## Going back

- **The job fails.** Set `imageName` and `serverName` back in Git; the old
  data directory is still there. Take a base backup right after, because the
  old archive has a gap. A retry uses the next name (`-g4`). Seen on kind on
  2026-12-24, not in the lab.
- **The upgrade succeeded but 19 is not wanted.** Restore `postgres-g2` into
  a cluster on 18.7. It ends at step 4. The files stay in the bucket; the
  retention acts only on the name in use. For this upgrade that way is closed:
  the owner had `postgres-g2` deleted on 2027-01-01, after a week on 19.

## When it goes wrong

- **Old `Backup` objects disappear.** The plugin deletes the objects of the
  old name from Kubernetes. The backups in the bucket are not touched.
- **`failed_count` of `pg_stat_archiver` is not zero.** 18 failed attempts
  were counted while the upgrade job ran, the last at 04:18:06. The same
  file was archived at 04:18:35.
- **Telegram reports `CNPGInstancesNotReady`.** It fired during the upgrade
  and cleared when the cluster was healthy again.
- **`CNPGBackupMissing` goes pending.** There is no backup under the new
  name until step 5.
- **The next rebuild** starts from the new name; see
  [Rebuild the cluster](../operate/rebuild.md).

## Sources

- [CloudNativePG 1.31, PostgreSQL Upgrades](https://cloudnative-pg.io/docs/1.31/postgres_upgrades/):
  the order of steps, statistics, backups and the archive name.
- [PostgreSQL 19 release notes](https://www.postgresql.org/docs/release/19.0/),
  "Migration to Version 19": nothing in it applied to this cluster.
- The rehearsal on kind of 2026-12-24 and the times of the upgrade itself.
