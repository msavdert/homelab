# Restore a database

Use this when data in `postgres` or `keycloak-db` was deleted or damaged and
the cluster itself still runs. The archive is restored into a temporary
cluster next to the live one, and the missing data is copied back. The live
cluster keeps running until you copy.

If the database cluster itself is gone, this is not the page: see
[Rebuild](../guide/11-rebuild.md).

| Last verified | How |
|---|---|
| restore of `postgres` to a point in time | live, 2026-11-16, on PostgreSQL 18 |
| restore of `postgres`, latest state | live, 2026-12-25, on PostgreSQL 19: 78 s |
| copying rows or a whole database back | 2026-12-25, only between two throwaway containers of the 19.0 image |
| anything on this page for `keycloak-db` | not run; the API server accepts the manifest (dry run, 2026-12-25) |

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
second one printed.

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

If the damage is already in the copy, the time was too late: delete the copy
(step 5) and repeat step 2 with an earlier one.

## 4. Copy the data back

This is the first step that changes the live database. Take a backup first:

```sh
kubectl cnpg backup -n <namespace> <cluster> --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io --backup-name <cluster>-before-copy
kubectl wait -n <namespace> backup/<cluster>-before-copy \
  --for=jsonpath='{.status.phase}'=completed --timeout=600s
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
-- compare the row count with the select above, then:
commit;

drop table orders_restored;
```

- This also brings back rows that were deleted on purpose after the target
  time. Narrow the `where` if there are any.
- Rows that were changed, not deleted, need an `update ... from
  orders_restored` instead.
- `overriding system value` is needed when the key is an identity column, and
  does no harm otherwise.

### The whole database

This throws away everything written since the target time. Stop the
application first, so that nothing writes or holds a lock.

```sh
kubectl exec -n <namespace> <cluster>-restore-1 -c postgres -- \
  pg_dump -Fc -d app > app.dump
kubectl exec -i -n <namespace> <primary> -c postgres -- \
  pg_restore -d app --clean --if-exists --single-transaction < app.dump
```

- It runs in one transaction: an error leaves the live database as it was.
- A table created after the target time is not in the dump and stays.
- `app.dump` holds the data in clear text. Delete it afterwards.

Stopping Keycloak has not been tried. Its operator owns the pods, so the way
to try is `flux suspend kustomization keycloak`, then `spec.instances: 0` on
the `Keycloak` object, and `flux resume` at the end.

## 5. Clean up

Check the application, then delete the copy:

```sh
kubectl delete -n <namespace> cluster/<cluster>-restore
```

Read the name twice: deleting a `Cluster` deletes its volumes. Do not leave
the copy running either; with one instance it blocks draining its node.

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
