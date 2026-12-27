# 17 obenhub reader

## What this adds

A read-only PostgreSQL role, `obenhub_monitor`, on both clusters
(`database/postgres` and `keycloak/keycloak-db`), one password delivered to
three namespaces, and the namespace `obenhub`. The owner's `obenhub` project
uses them to read database metrics from the lab. The lab's own monitoring
and the behaviour of its clusters do not change (D46, D55).

```
1Password item obenhub-monitor (vault homelab-cluster, field password)
  -> ExternalSecret obenhub-monitor, type kubernetes.io/basic-auth, in
       database    -> spec.managed.roles of Cluster postgres
       keycloak    -> spec.managed.roles of Cluster keycloak-db
       obenhub     -> read by obenhub's Collector
  role obenhub_monitor: login, connectionLimit 10, member of pg_monitor
  obenhub's Collector (in namespace obenhub) -> TCP 10.0.0.11:64318
```

## Before you start

- Phases 4 (secrets), 7 (database) and 8 (Keycloak) are running.
- The item `obenhub-monitor` exists in vault `homelab-cluster` with a field
  `password`. The cluster's service account cannot write that vault, so it
  is created with the `homelab` token (handoff, "For the architect"). It was
  created on 2026-12-06.

## Steps

1. Create the item `obenhub-monitor` (above). Without it the Kustomizations
   `postgres` and `keycloak` wait for an ExternalSecret that cannot sync.
2. Merge the change. It adds `kubernetes/apps/obenhub/` (namespace
   `obenhub`, restricted pod security, and a Kustomization with the
   ExternalSecret), the same ExternalSecret next to each Cluster, and a
   `spec.managed.roles` entry in both Cluster manifests. CloudNativePG
   creates the role by SQL on the primary from that entry, so a rebuilt
   cluster gets it back from Git. Reasons and alternatives: D55.
3. obenhub installs its Collector in namespace `obenhub`; that is obenhub's
   release, not part of this repository (see "What obenhub owns").

## Check

The gate of phase 17, run by the architect on 2026-12-06.

1. ExternalSecrets:

   ```
   $ kubectl get externalsecret -A
   ```

   `obenhub-monitor` is `SecretSynced` and ready in `database`, `keycloak`
   and `obenhub`; the Secret in `obenhub` is of type
   `kubernetes.io/basic-auth`.

2. Managed roles: `status.managedRolesStatus.byStatus.reconciled` is
   `["obenhub_monitor"]` on `database/postgres` and on
   `keycloak/keycloak-db`; `passwordStatus` is present on both.

3. A connection from a pod in `obenhub`. The pod was throwaway and
   restricted, image `ghcr.io/cloudnative-pg/postgresql:18.6-minimal-trixie`,
   `PGSSLMODE=require`, and ran `psql` as `obenhub_monitor`:
   - `postgres-r.database`: `current_user` is `obenhub_monitor`, member of
     `pg_monitor` is `t`, `pg_stat_database` returns 5 rows, `ssl` is `t`.
   - `keycloak-db-r.keycloak`: the same results, `ssl` is `t`.
   - In database `app` the role saw 0 tables in `information_schema` for
     schema `public`: it has no table privilege.

   The pod was deleted afterwards.

4. Nothing restarted or switched over. The restart counts of `postgres-1`,
   `postgres-2`, `postgres-3`, `keycloak-db-1` and `keycloak-db-2` were 0
   before the merge (05:00 UTC) and 0 after; the primaries were unchanged
   (`postgres-2`, `keycloak-db-2`). All Flux Kustomizations were Ready, and
   the memory command of phase 10, gate 5, printed `2017.27` (limit 2560).

5. The path to the gateway. A throwaway pod in `obenhub` opened TCP to
   `10.0.0.11:64318` and printed `tcp 10.0.0.11:64318 open` (2026-12-06, about
   07:00 UTC). obenhub's Collector (obenhub pull request
   `msavdert/obenhub#274`: two Helm releases, `agent` as a DaemonSet and
   `cluster` as a Deployment, in namespace `obenhub`, installed on
   2026-12-06 at 12:02 UTC by `targets/homelab/scripts/collector.sh` in the
   obenhub repository) has delivered metrics for both clusters to obenhub's
   gateway since then.

## Day-two tasks

- **Rotate the password.** Change the field in the item, then annotate the
  three ExternalSecrets with `external-secrets.io/force-sync` (Secrets
  guide). The label `cnpg.io/reload` is set on the Secrets so CloudNativePG
  applies the change promptly (D55). Rotating was not tested.
- **See what the role is.** `pg_monitor` shows no table data but does show
  other roles' query text in `pg_stat_activity` (D55) and, on `postgres` since D68,
  in `pg_stat_statements`. Do not type a password into a SQL statement.

## What obenhub owns and what the lab owns

| The lab (this repository) | obenhub (its own repository) |
|---|---|
| namespace `obenhub`, the role on both clusters, the three ExternalSecrets, item `obenhub-monitor` | the Collector releases `agent` and `cluster` and the script that installs them |
| the clusters and their other behaviour | the gateway on `10.0.0.11:64318` and what is done with the metrics |

The policy `deny-host-egress` (D69) leaves these pods one TCP port on
the private network of the host, 64318 on `10.0.0.11`, and no UDP port. If obenhub's gateway
moves to another port or address, change the policy first. 5432 and 9187 on
the cluster pods are not limited.

## When it goes wrong

Nothing went wrong while building this phase that was recorded. The one
thing to expect: until the item exists, the Kustomizations `postgres` and
`keycloak` wait on the ExternalSecret (step 1).

## Sources

- CloudNativePG 1.30, "Database role management" and the API reference for
  `spec.managed.roles`; `roles/runnable.go` at v1.30.1 (read on
  2026-12-06, see D55).
- PostgreSQL 18, "Predefined Roles" (`pg_monitor`).
- Decisions D46 and D55; obenhub's ADR 0011 for the Collector.
