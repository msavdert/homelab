# Upgrade CloudNativePG (the operator)

## What this covers

Moving the CloudNativePG operator to a new minor version, for example 1.30
to 1.31. The commands, times and output below are from the upgrade of
2026-12-22 (1.30.1 to 1.31.0, chart 0.29.1 to 0.30.0), rehearsed on a
throwaway cluster the same day.

This is not an upgrade of PostgreSQL. Both clusters ran PostgreSQL 18.7
before and after. For PostgreSQL see [Upgrade PostgreSQL](postgresql.md),
which also explains the terms primary, replica, WAL, switchover and
timeline.

## How it works

The operator watches `Cluster` objects and creates the database pods. It has
two pods in namespace `cnpg-system`, of which one works and the other waits
(D73). Replacing them alone would not
interrupt a database: PostgreSQL runs on without it.

The databases are restarted for another reason. Every database pod contains
a small program of the operator, the *instance manager*, which starts and
supervises PostgreSQL. It is copied from the operator's image when the pod
starts, so a new operator wants new pods. In 1.31 the pod definition changes
too: the token for the Kubernetes API is now mounted explicitly. The
operator therefore replaces every database pod once, in the order known from
a PostgreSQL update: replicas first, then a switchover
(`primaryUpdateMethod: switchover`), then the old primary.

Two differences from a PostgreSQL update:

- **All clusters roll at the same time.** They share one operator, so there
  is no "less important cluster first". That is why the rehearsal matters
  more here.
- **Going back needs work by hand**, see "Going back".

## Before you start

- All three nodes are Ready. With a node down, an upgrade of the plugin can stay
  without a running plugin, and then nothing fails over (D73).
- The tools and `kubeconfig` from [Cluster](../guide/02-cluster.md). Run the
  commands in the clone, so that mise provides the tools.
- About ten minutes for the rollout. Telegram reports missing instances
  while pods are being replaced.

## Steps

### 1. Read the release notes

Read the release notes and the page "Installation and upgrades" of the new
version. Look for: does it restart the clusters, which Kubernetes versions
does it support, were metrics or fields renamed, which defaults changed. For
1.31:

| The notes say | Here |
|---|---|
| one rolling update of every cluster | expected, planned for |
| Kubernetes 1.35 to 1.37 | 1.36.8 |
| `cnpg_collector_sync_replicas` counts differently | no alert uses it |
| `smartShutdownTimeout` defaults to 0 instead of 180 | both clusters kept 180 (D62); 0 since D68 |
| `CONNECT` is revoked from `PUBLIC` | only for clusters created with `initdb` |

The last one matters for a cluster created later: in one created with
`initdb`, a role such as `obenhub_monitor` has to be granted `CONNECT` first.

The Barman Cloud plugin has its own version. Its documentation asks for
operator 1.30 or newer and does not name 1.31, so backups were tested.

### 2. Rehearse it

On a throwaway kind cluster: install the versions the lab runs, create a
cluster with the plugin and an S3 server, take a backup, upgrade the
operator, then check four things: every pod was replaced, WAL archiving
works, a new backup completes, and both the old and the new backup can be
restored. Then go back to the old version as well. That last step found the
problem described in "Going back".

### 3. Check the clusters and take backups

The checks are those of [Upgrade PostgreSQL](postgresql.md), steps 2 and 3:
healthy clusters, streaming replicas, working WAL archiving, enough disk
space, and a fresh backup of each cluster.

```
$ kubectl cnpg backup postgres -n database --backup-name postgres-pre-131 \
    --method plugin --plugin-name barman-cloud.cloudnative-pg.io
$ kubectl cnpg backup keycloak-db -n keycloak --backup-name keycloak-db-pre-131 \
    --method plugin --plugin-name barman-cloud.cloudnative-pg.io
```

### 4. Change the version and merge

The chart carries the operator and its CRDs. `kubectl-cnpg` is the client
and moves along:

```diff
 # kubernetes/apps/cnpg-system/cloudnative-pg/app/ocirepository.yaml
-    tag: 0.29.1
+    tag: 0.30.0
 # mise.toml
-"aqua:cloudnative-pg/cloudnative-pg/kubectl-cnpg" = "1.30.1"
+"aqua:cloudnative-pg/cloudnative-pg/kubectl-cnpg" = "1.31.0"
```

After the merge, watch both clusters with
`kubectl get clusters.postgresql.cnpg.io -A -w`. What happened, in UTC:

| Time | `postgres` | `keycloak-db` |
|---|---|---|
| 00:18:22 | pull request merged | |
| 00:19:23 | | replica `keycloak-db-1` is replaced |
| 00:19:26 | replica `postgres-3` is replaced | |
| 00:20:01 | replica `postgres-2` is asked to stop | switchover starts |
| 00:20:12 | | `keycloak-db-1` is the new primary |
| 00:23:05 | `postgres-2` is created again | |
| 00:23:25 | switchover starts | |
| 00:23:32 | | old primary `keycloak-db-2` is created again |
| 00:23:43 | `postgres-2` is the new primary | |
| 00:23:53 | | healthy, two of two |
| 00:27:03 | old primary `postgres-1` is created again | |
| 00:27:17 | healthy, three of three | |

Three pods took three minutes to stop. That is the smart shutdown explained
in [Upgrade PostgreSQL](postgresql.md): PostgreSQL waited up to 180 seconds
for clients to leave, and obenhub's collector does not leave. Another
instance was the primary during that wait. Since D68 the limit is 0. Without a primary were only the two
switchovers: about 11 seconds for `keycloak-db` and about 18 for `postgres`,
read from a check every few seconds.

### 5. Check the result

```
$ kubectl cnpg status postgres -n database
$ kubectl cnpg status keycloak-db -n keycloak
```

Every instance must show the new `Manager Version`, every replica
`streaming`, and `Working WAL archiving` must be `OK`. Then take a new backup
of each cluster, named `-post-131`. It proves that the plugin works with the
new operator.

Finally look at Keycloak: its pod is ready and connected to the database.
Then sign in to `https://grafana.lab.savdert.com` through Keycloak.

## Check

2026-12-22 (00:27 UTC on the 23rd), after pull request #111:

```
postgres-2     Primary           OK  1.31.0  k8s-1
postgres-1     Standby (async)   OK  1.31.0  k8s-2
postgres-3     Standby (async)   OK  1.31.0  k8s-3
keycloak-db-1  Primary           OK  1.31.0  k8s-3
keycloak-db-2  Standby (async)   OK  1.31.0  k8s-2
```

| | `postgres` | `keycloak-db` |
|---|---|---|
| Merge until healthy | 8 min 55 s | 5 min 31 s |
| Replicas streaming, WAL archived | yes | yes |
| Backup after the upgrade | completed | completed |

Keycloak was not restarted. Its log shows closed database connections at
00:20:03 and 00:20:05 and it reconnected by itself. A request to its public
realm page was answered every time, but that page can come from Keycloak's
cache, so it does not prove that logins worked during the switchover. A full
login was not tested.

The restores were done in the rehearsal, not in the lab.

## Going back

CloudNativePG documents no way back. The rehearsal found one that works, but
reverting the pull request is not enough:

1. Revert the pull request and wait until operator 1.30.1 runs. It starts
   to replace the first replica, and that pod does not start. Its container
   `plugin-barman-cloud` crashes with
   `open /var/run/secrets/kubernetes.io/serviceaccount/token: no such file
   or directory`. The primary keeps serving.
2. The reason: 1.31 sets `automountServiceAccountToken: false` on the
   cluster's ServiceAccount and mounts the token itself. 1.30.1 does neither
   and does not reset the field. Reset it by hand and delete the stuck pod,
   for each cluster:

   ```sh
   kubectl patch sa postgres -n database --type merge \
     -p '{"automountServiceAccountToken":true}'
   kubectl delete pod <stuck replica> -n database
   ```

   For Keycloak's database: `keycloak-db`, namespace `keycloak`.
3. The rest rolls by itself. In the rehearsal the cluster was healthy on
   1.30.1 after one more minute, with all rows, working WAL archiving and a
   new backup.

Patching before the revert does not help, because 1.31 is expected to set
the field again (not tested). The way back was rehearsed with one cluster of
two instances, not in the lab.

## When it goes wrong

- **The old primary stays `Terminating` for more than three minutes.** A
  known open problem with the Barman plugin
  ([issue 11982](https://github.com/cloudnative-pg/cloudnative-pg/issues/11982)):
  it can last until `stopDelay`, 30 minutes. The new primary serves
  meanwhile. It did not happen here.
- **`Last Failed WAL: 00000009.history`.** Harmless, see
  [Upgrade PostgreSQL](postgresql.md), "When it goes wrong".
- **`CNPGInstancesNotReady` on Telegram.** Expected during the rollout. It
  must resolve by itself afterwards.

## Sources

- [CloudNativePG 1.31 release notes](https://cloudnative-pg.io/docs/1.31/release_notes/v1.31/)
  and [installation and upgrades](https://cloudnative-pg.io/docs/1.31/installation_upgrade):
  the rolling update, the token change and the new defaults.
- [Supported releases](https://cloudnative-pg.io/docs/1.31/supported_releases):
  Kubernetes versions, end of support of 1.30 on 2027-03-10.
- [Barman Cloud plugin](https://cloudnative-pg.io/plugin-barman-cloud/docs/intro/):
  the operator version it needs.
- The rehearsal of 2026-12-22, for "Going back".
