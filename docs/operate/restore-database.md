# Restore a database

Use this when data in `postgres` or `keycloak-db` was deleted or damaged and
the cluster itself still runs. The archive is restored into a temporary
cluster next to the live one, and the missing data is copied back. The live
cluster keeps running until you copy.

If the whole lab is gone, see [Rebuild the cluster](rebuild.md). If only one
database cluster is gone, see "The cluster itself is gone" below.

| Last verified | How |
|---|---|
| restore of `postgres` to a point in time | live, 2026-11-16, on PostgreSQL 18 |
| restore of `postgres`, latest state | live, 2026-12-25, on PostgreSQL 19: 78 s |
| copying rows or a whole database back | 2026-12-25, only between two throwaway containers of the 19.0 image |
| restore of `keycloak-db` to a point in time | live, 2026-12-25, on PostgreSQL 18: 184 s, with five and a half hours of WAL; the same IDs of realms, clients, users and credentials as on the live cluster |

## Before you start

- `KUBECONFIG` points at the lab ([Cluster](../guide/02-cluster.md#day-two-tasks)).
- **Stop what is damaging the data**, if it is still running.
- **Know the time, in UTC**, just before the damage.
- **Do not wait for days.** The archive goes back seven days.

## 1. Collect the values

| | `postgres` | `keycloak-db` |
|---|---|---|
| Namespace | `database` | `keycloak` |
| File in `kubernetes/apps/` | `database/postgres/app/cluster.yaml` | `keycloak/keycloak/app/cluster.yaml` |

From that file take `imageName`, `storage.size` and the `serverName` under
`spec.plugins`. The last one is the folder in the bucket that the live cluster
writes to.

Then check that the time is inside the archive:

```sh
kubectl get objectstore object-storage -n <namespace> \
  -o jsonpath='{.status.serverRecoveryWindow}'
```

The time has to be after `firstRecoverabilityPoint` of that `serverName`.

If it is earlier, look for an older folder in the same output. A folder
written by an older major version needs an image of that version. On
2026-12-25 there is one: `postgres-g2`, for `postgres` before 2026-12-25
04:21 UTC, with image `18.7-minimal-trixie` (D59).

If the time is only minutes ago, close the current WAL segment, so that it is
archived now and not at the next five-minute timeout:

```sh
kubectl cnpg status <cluster> -n <namespace> | grep -E 'Primary instance|Last Archived WAL'
kubectl exec -n <namespace> <primary> -c postgres -- \
  psql -XAt -c 'select pg_walfile_name(pg_current_wal_lsn()), pg_switch_wal()'
```

Repeat the first command until `Last Archived WAL` shows the segment that the
second one printed, or a later one.

## 2. Restore into a temporary cluster

Save this outside the repository as `restore.yaml` and fill in the values:

```yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: <cluster>-restore
  namespace: <namespace>
spec:
  instances: 1
  imageName: <imageName>
  storage:
    size: <storage.size>
  bootstrap:
    recovery:
      source: origin
      recoveryTarget:
        targetTime: "<YYYY-MM-DDTHH:MM:SSZ>"
  externalClusters:
    - name: origin
      plugin:
        name: barman-cloud.cloudnative-pg.io
        parameters:
          barmanObjectName: object-storage
          serverName: <serverName>
```

- Do not add a `plugins` section. Without it the copy cannot write into the
  archive of the live cluster.
- For the latest state instead of a point in time, leave out `recoveryTarget`.
- The operator chooses the base backup: the last one completed before the
  target time.

```sh
kubectl apply -f restore.yaml
kubectl wait -n <namespace> cluster/<cluster>-restore --for=condition=Ready --timeout=600s
```

The alert `CNPGBackupMissing` fires for the copy after about ten minutes. It
is expected, because the copy has no backups, and ends when the copy is
deleted.

## 3. Look before you copy

Is the lost data there, and is the damage not?

```sh
kubectl exec -it -n <namespace> <cluster>-restore-1 -c postgres -- psql -d app
```

Where the replay stopped is in the newest timeline history file:

```sh
kubectl exec -n <namespace> <cluster>-restore-1 -c postgres -- \
  sh -c 'tail -n 1 "$(ls "$PGDATA"/pg_wal/*.history | tail -n 1)"'
```

With target 12:00:00 it printed this on 2026-12-25: the first transaction that
was not replayed is the one of 12:00:23.

```
11	2B/6E00DC78	before 2026-12-25 12:00:23.982567+00
```

If the damage is already in the copy, the time was too late: delete the copy
(step 5) and repeat step 2 with an earlier one.

## 4. Copy the data back

This is the first step that changes the live database. The SQL and the dump
commands were run between two containers, not yet through `kubectl` on the
live cluster.

Take a backup first, and write down the time that the last command prints. It
is the target time for undoing the copy.

```sh
name=<cluster>-before-copy-$(date -u +%Y%m%d%H%M%S)
kubectl cnpg backup -n <namespace> <cluster> --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io --backup-name "$name" &&
kubectl wait -n <namespace> "backup/$name" \
  --for=jsonpath='{.status.phase}'=completed --timeout=600s &&
date -u +%Y-%m-%dT%H:%M:%SZ
```

`<primary>` below is the live primary, shown by `kubectl cnpg status`.

### Some rows of one table

This keeps everything written since the damage. The rows go into a side table
first; the example uses table `orders` with primary key `id`.

```sh
kubectl exec -n <namespace> <primary> -c postgres -- \
  psql -X -d app -c 'create table orders_restored (like orders)'

set -o pipefail
kubectl exec -n <namespace> <cluster>-restore-1 -c postgres -- \
  psql -X -d app -c 'copy orders to stdout' |
kubectl exec -i -n <namespace> <primary> -c postgres -- \
  psql -X -d app -c 'copy orders_restored from stdin'
```

Then in `psql` on the live primary, look at what is missing and insert it:

```sql
select r.* from orders_restored r
where not exists (select from orders o where o.id = r.id);

begin;
insert into orders overriding system value
select r.* from orders_restored r
where not exists (select from orders o where o.id = r.id);
```

The transaction is still open. If the number after `INSERT 0` is the number of
rows the `select` showed, finish it; otherwise type `rollback;`.

```sql
commit;
drop table orders_restored;
```

- This also brings back rows that were deleted on purpose after the target
  time. Narrow the `where` if there are any.
- Rows that were changed, not deleted, need an `update ... from
  orders_restored` instead.
- `overriding system value` is needed when the key is an identity column, and
  does no harm otherwise.
- A table with a generated column needs its other columns named in the
  `copy`, in both commands, and in the `insert`.

### A table that was dropped

The live database must not have a table of that name. Everything else stays as
it is.

```sh
set -o pipefail
kubectl exec -n <namespace> <cluster>-restore-1 -c postgres -- \
  pg_dump -Fc -d app -t public.orders |
kubectl exec -i -n <namespace> <primary> -c postgres -- \
  pg_restore -d app --single-transaction
```

Foreign keys of other tables that pointed at it are not in this dump; add them
again by hand.

### The whole database

This throws away everything written since the target time. Stop the
application first, so that nothing writes or holds a lock.

```sh
umask 077
dump="$(mktemp -d)/app.dump"
kubectl exec -n <namespace> <cluster>-restore-1 -c postgres -- \
  pg_dump -Fc -d app > "$dump" &&
kubectl exec -i -n <namespace> <primary> -c postgres -- \
  pg_restore -d app --clean --if-exists --single-transaction < "$dump"
echo "$dump"
```

- It runs in one transaction: an error leaves the live database as it was.
- A table created after the target time is not in the dump and stays.
- The dump holds the data in clear text, for Keycloak also password hashes and
  keys. Keep it out of the repository, and delete it afterwards.

For Keycloak, stop and start look like this. **Not tried**: check that the pod
`keycloak-0` is gone before you go on.

```sh
flux suspend kustomization keycloak
kubectl patch keycloak keycloak -n keycloak --type merge -p '{"spec":{"instances":0}}'
```

```sh
kubectl patch keycloak keycloak -n keycloak --type merge -p '{"spec":{"instances":1}}'
flux resume kustomization keycloak
```

## 5. Clean up

Check the application, then delete the copy:

```sh
kubectl delete -n <namespace> cluster/<cluster>-restore
```

Read the name twice: deleting a `Cluster` deletes its volumes. Do not leave
the copy running either; with one instance it blocks draining its node.

## The cluster itself is gone

**Not tried**; put together from the rebuild. The nodes stay as they are.

Flux creates a deleted `Cluster` again from Git, and it recovers from the
archive by itself. It must not archive into the folder it recovers from, so it
is expected to stop with `Expected empty archive` until the folder changes:

1. Merge a pull request that moves the `serverName` under `spec.plugins` to the
   next number ([Rebuild the cluster](rebuild.md#2-prepare-the-next-archive-names)).
   Leave `externalClusters` as it is.
2. If the cluster still does not start after Flux applied it, look at it with
   `kubectl cnpg status` and at the log of its recovery job before you delete
   anything.
3. Once a backup in the new folder is completed, do point 1 of
   [Afterwards](rebuild.md#8-afterwards).

## When it goes wrong

- **The copy never becomes Ready.** Read the log of the recovery job:
  `kubectl logs -n <namespace> -l cnpg.io/cluster=<cluster>-restore --all-containers --tail=50`.
- **`recovery ended before configured recovery target was reached`.** Not seen
  here; PostgreSQL stops this way when the archive holds no transaction after
  the target time. If nothing was written since, leave out `recoveryTarget`.
- **The pod stays `Pending` with `untolerated taint`.** The disk of the node
  was full; see [PostgreSQL, minor version](../upgrades/postgresql.md#when-it-goes-wrong).

## Sources

- The runs behind this page: [Database](../guide/07-database.md#check), steps
  2 to 4, and [PostgreSQL, major version](../upgrades/postgresql-major.md).
- CloudNativePG 1.30 documentation, "Recovery": the choice of the base backup.
- PostgreSQL documentation, `recovery_target_time` and `COPY`.
