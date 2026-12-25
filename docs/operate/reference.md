# Quick reference

Addresses and the commands of an ordinary day. For a whole task see the table
on the [start page](../index.md); for the monthly round,
[Monthly maintenance](../maintenance.md).

The commands under "Look" and "Logs" were run on the lab on 2026-12-25. Those
under "Act" change something; where they come from is in the last column.

## Addresses

They answer in the tailnet only.

| What | Where | Login |
|---|---|---|
| Start page | <https://home.lab.savdert.com> | Keycloak, realm `lab` |
| Grafana | <https://grafana.lab.savdert.com> | Keycloak; item `grafana` when Keycloak is down |
| Keycloak administration | <https://keycloak.lab.savdert.com/admin/> | item `keycloak` |
| Kubernetes API | `https://10.0.6.10:6443` | `kubeconfig` |
| Nodes `k8s-1`, `k8s-2`, `k8s-3` | 10.0.6.11, 10.0.6.12, 10.0.6.13 | `talosconfig` |
| Everything under `lab.savdert.com` | 10.0.6.20 | |

The items are in 1Password, vault `homelab-cluster`.

## Get access

In the clone, in a shell with mise. The two files are written into the clone
and are not in Git:

```sh
mise run talos:config
mise run talos:kubeconfig
```

A shell without mise's environment needs this first, in the clone:

```sh
eval "$(mise env -s bash)"
```

## Look

| Question | Command |
|---|---|
| Are the nodes well? | `kubectl get nodes` |
| Which pods are not well? | `kubectl get pods -A`, columns `READY` and `STATUS` |
| Did Flux apply everything? | `flux get all -A --status-selector ready=false` prints nothing |
| Which commit runs? | `flux get kustomizations -A` |
| Are the databases well? | `kubectl get clusters.postgresql.cnpg.io -A` |
| One database in detail | `kubectl cnpg status postgres -n database` |
| Are the backups there? | `kubectl get backup -A` |
| Which alerts fire? | [When an alert arrives](alerts.md#first-look) |
| What happened lately? | `kubectl events -A --types=Warning` |
| Why is this pod not well? | `kubectl describe pod <pod> -n <namespace>` |
| Is etcd well? | `talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 etcd status` |

## Logs

```sh
kubectl logs -n keycloak keycloak-0 --tail=50
kubectl logs -n database postgres-1 -c postgres --since=1h
talosctl -n 10.0.6.11 dmesg | tail -n 20
```

Of a container that crashed, add `--previous`. Older logs, and those of pods
that are gone, are in Grafana: Explore, datasource `VictoriaLogs`
([Logs](../guide/15-logs.md#day-two-tasks)).

## Act

The cluster follows `main`. Change it with a pull request; a change by hand is
undone by Flux, or gets in its way.

| Task | Command | Seen to work |
|---|---|---|
| Fetch `main` now, not in a minute or two | `flux reconcile kustomization flux-system --with-source` | [Flux](../guide/03-flux.md#day-two-tasks) |
| Restart an application | `kubectl rollout restart deploy/<name> -n <namespace>` | [Homepage](../guide/09-homepage.md#day-two-tasks) |
| Restart Keycloak | `kubectl delete pod keycloak-0 -n keycloak` | [Keycloak](../guide/08-keycloak.md#day-two-tasks) |
| Fetch a changed secret now | `kubectl annotate externalsecret <name> -n <namespace> external-secrets.io/force-sync=$(date +%s) --overwrite` | [Secrets](../guide/04-secrets.md#day-two-tasks) |
| Take a database backup now | `kubectl cnpg backup <cluster> -n <namespace> --method plugin --plugin-name barman-cloud.cloudnative-pg.io` | [When an alert arrives](alerts.md#take-a-backup-now) |
| Make another instance the primary | `kubectl cnpg promote <cluster> <instance> -n <namespace>` | [Database](../guide/07-database.md#day-two-tasks) |

## Never

- Delete a `Cluster`, a claim or a namespace to "start fresh": the data goes
  with it.
- Delete files in `pg_wal`.
- `helm upgrade` something that Flux manages.
- Run `kubectl port-forward` to a fixed local port on the agent box: other
  projects use them, 8428 among them.
