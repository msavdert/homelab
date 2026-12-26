# Upgrade PostgreSQL (minor version)

## What this covers

Moving the lab's two PostgreSQL clusters to a new minor version, for
example 18.6 to 18.7. The commands and output below are from the upgrade of
2026-12-22, which was the first one done in this lab.

| Cluster | Namespace | Instances | Used by |
|---|---|---|---|
| `postgres` | `database` | 3 | practice, obenhub's read-only collector |
| `keycloak-db` | `keycloak` | 2 | Keycloak |

A *minor* version (the number after the dot) contains fixes only and keeps
the format of the data files. The new program starts on the old data
directory, so nothing is dumped, copied or converted. A *major* version (18
to 19) changes that format and needs a different procedure, described
in [Upgrade PostgreSQL (major version)](postgresql-major.md).

18.7 was worth doing soon: its release notes mention 53 different CVE
numbers.

## How it works

You change one line, the image tag. Everything else is done by programs
that watch for that change:

1. The pull request is merged. Flux applies the new `Cluster` object within
   a minute or two.
2. The CloudNativePG operator sees that the running image is not the
   requested one and starts a *rolling update*: one instance at a time,
   replicas first.
3. For each replica the operator stops PostgreSQL, deletes the pod and
   creates it again with the new image on the same volume. The replica
   catches up with the primary before the next one is touched.
4. The primary is last. It is not restarted in place: because of
   `primaryUpdateMethod: switchover`, an updated replica is promoted, and
   the old primary comes back as a replica of it.

The order matters. Until step 4 the primary keeps serving on the old
version, so applications notice nothing. A new version that cannot start
fails on a replica first. The only interruption is the switchover.

Four terms used below:

- **Primary and replica**: the primary accepts writes. Replicas receive its
  changes as a stream and can answer reads.
- **WAL** (write-ahead log): the record of every change. It feeds the
  replicas, and archived to object storage it allows a restore to any
  point in time.
- **Switchover**: a planned change of primary. The old one shuts down
  cleanly first, so no committed change is lost. A *failover* is the
  unplanned version.
- **Timeline**: a counter that goes up at each promotion, so that WAL
  written before and after it cannot be confused. It is the first eight
  digits of a WAL file name.

## Before you start

- The tools and `kubeconfig` from [Cluster](../guide/02-cluster.md), and the
  clusters from [Database](../guide/07-database.md). Run the commands in the
  clone, so that mise provides the tools.
- About 25 minutes for both clusters. Telegram may report missing
  instances while a pod is being replaced.

## Steps

### 1. Read the release notes

Read the section "Migration to Version 18.7" at
`https://www.postgresql.org/docs/release/18.7/`. It says whether a minor
update needs work by hand. For 18.7 it does: several fixed bugs could have
damaged indexes, and an update does not repair an index that is already
damaged. Affected indexes have to be rebuilt with `REINDEX`.

| The notes name | Why | Here |
|---|---|---|
| B-tree indexes on `bpchar` columns without a length | wrong results from index-only scans | none |
| GIN indexes | entries that point to the wrong rows | none |
| GiST indexes of `pg_trgm` | missing matches | none |
| indexes of TOAST tables, after `REINDEX CONCURRENTLY` | "missing chunk number" errors | step 6 reads all data |

TOAST is where PostgreSQL stores values too large for a normal row. Every
cluster has such tables, so this case is checked by reading the data and not
by looking for an index type.

This query finds the first three. Run it in every database of both
clusters; no rows means nothing to rebuild:

```sql
select n.nspname, c.relname, am.amname, string_agg(o.opcname, ',') as ops
from pg_index i
join pg_class c on c.oid = i.indexrelid
join pg_namespace n on n.oid = c.relnamespace
join pg_am am on am.oid = c.relam
join pg_opclass o on o.oid = any (i.indclass::oid[])
where n.nspname not in ('pg_catalog', 'information_schema', 'pg_toast')
  and (am.amname in ('gin', 'gist') or o.opcname like 'bpchar%')
group by 1, 2, 3;
```

### 2. Check that the cluster is fit for it

```sh
kubectl get clusters.postgresql.cnpg.io -A
kubectl cnpg status postgres -n database
kubectl cnpg status keycloak-db -n keycloak
```

Continue only if both say `Cluster in healthy state`, every instance is
ready, `Working WAL archiving` is `OK` and each replica is `streaming`. A
rolling update takes instances away on purpose; it must not start with one
already missing.

Check the free disk space of the nodes as well, because each one has to
download the new image:

```sh
kubectl describe nodes | grep DiskPressure
for n in 1 2 3; do
  kubectl get --raw /api/v1/nodes/k8s-$n/proxy/stats/summary |
    jq -r '"\(.node.nodeName) \(.node.fs.availableBytes / 1e9) GB free"'
done
```

Below 15 percent free (2.6 GB on these nodes) Kubernetes stops placing pods
on a node. The volumes are tied to their node, so an instance deleted at that
moment could not come back. On 2026-12-22 this happened to the restore test
of step 4 (see "When it goes wrong").

### 3. Take a fresh backup

```
$ kubectl cnpg backup postgres -n database --backup-name postgres-pre-187 \
    --method plugin --plugin-name barman-cloud.cloudnative-pg.io
$ kubectl cnpg backup keycloak-db -n keycloak --backup-name keycloak-db-pre-187 \
    --method plugin --plugin-name barman-cloud.cloudnative-pg.io
$ kubectl get backups.postgresql.cnpg.io -A | grep pre-187
database   postgres-pre-187       52s   postgres      plugin   completed
keycloak   keycloak-db-pre-187    51s   keycloak-db   plugin   completed
```

The daily backup would do for the data. A backup from this moment makes a
restore shorter, because less WAL has to be replayed.

### 4. Restore it on the new version

A backup is proven by restoring it. Doing that with the new image also shows
that the new version starts on this data, before the real cluster is
touched. Save this outside the repository as `restore.yaml`:

```yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: postgres-restore
  namespace: database
spec:
  instances: 1
  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
  storage:
    size: 2Gi
  bootstrap:
    recovery:
      source: origin
  externalClusters:
    - name: origin
      plugin:
        name: barman-cloud.cloudnative-pg.io
        parameters:
          barmanObjectName: object-storage
          serverName: postgres-g2
```

`serverName` is the folder the live cluster archives to; copy it from the
`plugins` section of its `cluster.yaml`. The temporary cluster must not have
a `plugins` section of its own, or it would write into that folder.

```
$ kubectl apply -f restore.yaml
$ kubectl wait -n database cluster/postgres-restore --for=condition=Ready --timeout=600s
$ kubectl exec -n database postgres-restore-1 -c postgres -- \
    psql -XAt -d app -c 'select version()' -c 'select * from drill_marker'
PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5) on x86_64-pc-linux-gnu, ...
phase 11 marker 2026-11-17|2026-11-17 13:35:53.377744+00
$ kubectl delete -n database cluster/postgres-restore
```

`drill_marker` is a row written during the rebuild drill of 2026-11-17. Only
the backup of `postgres` was restored this way; that of `keycloak-db` was
not.

### 5. Change the tag and merge

One pull request per cluster, `postgres` first. If something goes wrong, it
goes wrong on the cluster no application depends on.

```diff
 # kubernetes/apps/database/postgres/app/cluster.yaml
-  imageName: ghcr.io/cloudnative-pg/postgresql:18.6-minimal-trixie
+  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
```

Change nothing else in the same pull request. The operator refuses a new
image together with changed PostgreSQL parameters when the update method is
`switchover`.

After the merge, watch it with
`kubectl get cluster postgres -n database -w`. What happened on
`postgres`, in UTC:

| Time | Event |
|---|---|
| 21:10:16 | pull request merged |
| 21:11:52 | first replica, `postgres-2`, is asked to stop |
| 21:14:54 | its open connections are cut after three minutes |
| 21:14:59 | `postgres-2` is created again with 18.7 |
| 21:15:20 | second replica, `postgres-1`, is asked to stop |
| 21:18:27 | `postgres-1` is created again with 18.7 |
| 21:18:58 | the primary, `postgres-3`, is stopped |
| 21:19:09 | `postgres-1` is promoted and is the new primary |
| 21:19:32 | `postgres-3` is created again with 18.7 |
| 21:20:03 | cluster healthy, three of three |

The three-minute waits come from the setting of that day; since D68
`smartShutdownTimeout` is 0 and they should not appear. A replica was first
asked for a *smart shutdown*, in which PostgreSQL waits for clients to disconnect by
themselves. obenhub's collector keeps five connections open all the time and
does not leave, so the wait ran to its limit
(`smartShutdownTimeout`, then 180 seconds) and a *fast shutdown* cut them. The
primary was stopped fast at once, which keeps the interruption short.

### 6. Check the result

Find the new primary first; it is in the last column of
`kubectl get cluster -n database`.

```
$ kubectl exec -n database postgres-1 -c postgres -- psql -XAt \
    -c 'show server_version' \
    -c 'select application_name, state, replay_lsn = sent_lsn from pg_stat_replication' \
    -c 'select pg_walfile_name(pg_switch_wal())'
18.7 (Debian 18.7-1.pgdg13+5)
postgres-2|streaming|t
postgres-3|streaming|t
000000080000000000000090
```

Both replicas stream and have replayed everything. The last line closes the
current WAL file so that it is archived now. A few seconds later the same
name has to be the last archived one, which proves that the new primary can
write to object storage:

```
$ kubectl exec -n database postgres-1 -c postgres -- psql -XAt \
    -c 'select last_archived_wal, last_archived_time from pg_stat_archiver'
000000080000000000000090|2026-12-22 21:20:05.534604+00
```

Then read all data once. `pg_dump` reads every row, including TOAST, and
stops with an error if a value cannot be read. The output is thrown away:

```
$ kubectl exec -n database postgres-1 -c postgres -- \
    sh -c 'for d in postgres app; do pg_dump -d $d >/dev/null && echo "dump $d ok"; done'
dump postgres ok
dump app ok
```

Finish with a new backup, as in step 3, named `postgres-post-187`: from here
on a restore should start from a backup made by the new version.

### 7. Repeat for Keycloak's database

Steps 5 and 6 again, with
`kubernetes/apps/keycloak/keycloak/app/cluster.yaml`, namespace `keycloak`
and cluster `keycloak-db`. Check the disk space again first.

Keycloak was asked for a token about once a second during this update. It
answered normally until the primary stopped, and gave a different error from
21:26:36 to 21:26:50. In that window its log has
`NoRouteToHostException: No route to host` for the database. Logins should be
expected to fail for about 15 seconds. Keycloak reconnected by itself and
was not restarted.

Afterwards open `https://grafana.lab.savdert.com` and sign in through
Keycloak. On 2026-12-22 only the login form was checked, not a full login.

## Check

2026-12-22, after both pull requests (#105 and #106):

```
postgres-1     k8s-2  primary  ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
postgres-2     k8s-1  replica  ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
postgres-3     k8s-3  replica  ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
keycloak-db-1  k8s-3  replica  ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
keycloak-db-2  k8s-2  primary  ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
```

| | `postgres` | `keycloak-db` |
|---|---|---|
| Merge until healthy | 9 min 47 s | 6 min 42 s |
| Replicas streaming, WAL archived, `pg_dump` clean | yes | yes |
| Backup after the upgrade | completed | completed |

## Going back

Not tested. The expected way is to revert the pull request: minor versions
share the data format, and the operator does another rolling update to the
old image. That brings the fixed bugs and security holes back.

If the data itself is damaged, going back to the old image does not help.
Restore the backup of step 3 into a temporary cluster and copy the data back:
[Restore a database](../operate/restore-database.md).

## When it goes wrong

- **A pod stays `Pending` with `untolerated taint` and `didn't match
  PersistentVolume's node affinity`.** Seen with the restore test. The disk
  of k8s-1 had filled up with old images, and the node refused new pods from
  20:55:37 to 21:00:33. The volume was on that node, so no other node could
  take the pod. `kubectl describe node k8s-1` shows `DiskPressure`. The
  kubelet deletes unused images by itself and the taint goes away about five
  minutes later; the pod then starts without help. Since that evening the
  kubelet starts deleting earlier, at 70 percent use (D58).
- **`Last Failed WAL: 00000008.history` in `kubectl cnpg status`.** Seen in
  the second of the switchover. The new primary tries to archive the history
  of its new timeline while the operator still records the switchover as in
  progress. It is harmless if `Working WAL archiving` is `OK` and
  `Last Archived WAL` is newer.
- **Nothing seems to happen for three minutes.** The smart shutdown of
  step 5. Not expected since D68; check that `smartShutdownTimeout` is still 0.

## Sources

- [PostgreSQL 18.7 release notes](https://www.postgresql.org/docs/release/18.7/):
  the migration section and the `REINDEX` cases.
- [CloudNativePG, rolling updates](https://cloudnative-pg.io/documentation/current/rolling_update/):
  the order of instances and the update methods.
- The operator's and PostgreSQL's own logs in VictoriaLogs
  ([Logs](../guide/15-logs.md)), for the times in step 5.
