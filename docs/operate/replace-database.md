# Replace a lost database cluster

Use this when one of the two database clusters, `postgres` or `keycloak-db`,
is gone, and the nodes and the other cluster are fine. For
damaged data in a running cluster see [Restore a database](restore-database.md);
when the nodes are gone see [Rebuild the cluster](rebuild.md).

**Nothing on this page was tried.** It is put together from the rebuild of
2026-11-17 and the manifests. If you only want the data, restore it into a
temporary cluster first: that is proven.

While the `Cluster` object still exists, however broken, this page does not
apply: merging step 1 would make the broken cluster write into the new folder.

## How it works

Flux creates a deleted `Cluster` again from Git, and the new one recovers from
the archive named under `externalClusters`. It must not archive into that same
folder: it is expected to stop with `Expected empty archive` until the name
under `plugins` changes.

## 1. Change the archive name of this cluster only

| | `postgres` | `keycloak-db` |
|---|---|---|
| Namespace | `database` | `keycloak` |
| File in `kubernetes/apps/` | `database/postgres/app/cluster.yaml` | `keycloak/keycloak/app/cluster.yaml` |
| Flux Kustomization | `postgres` | `keycloak` |

In the file of the lost cluster:

- `serverName` under `externalClusters` has to be the archive it wrote last;
- move `serverName` under `plugins` to the next number, and check that this
  folder is empty ([Rebuild the cluster](rebuild.md#2-prepare-the-next-archive-names)
  has the command).

**Do not touch the file of the other cluster.** It would start to archive into
a folder without a base backup, and a later rebuild would recover it from the
old one, without an error.

Merge this as a pull request.

## 2. Let Flux create it

```sh
flux reconcile kustomization <kustomization> --with-source
kubectl cnpg status <cluster> -n <namespace>
```

Without the first command Flux acts within an hour. Whether a cluster that is
already stuck picks up the new name is not known. If it does not, read the log
of the recovery job and ask the owner before deleting anything: deleting a
`Cluster` deletes its volumes.

## 3. Check the data, take a backup, move the source

Look for the newest data you know of. If it is not there, stop: the wrong
archive was read, and the next change would make that permanent.

The schedule already exists, so the next backup would come only at night. Take
one now:

```sh
name=<cluster>-replaced-$(date -u +%Y%m%d%H%M%S)
kubectl cnpg backup -n <namespace> <cluster> --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io --backup-name "$name" &&
kubectl wait -n <namespace> "backup/$name" \
  --for=jsonpath='{.status.phase}'=completed --timeout=600s
```

Once that backup is `completed`, and again only in the file of this
cluster, move `serverName` under `externalClusters` to the new folder with a
second pull request.
