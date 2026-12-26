# Quick reference

Addresses and the commands of an ordinary day. For a whole task see the table
on the [start page](../index.md); for the monthly round,
[Monthly maintenance](../maintenance.md).

The commands under "Look" and "Logs" were run on the lab on 2026-12-25. Those
under "Act" change something; the last column says which of them have been
run, and where.

## Addresses

They answer in the tailnet only.

| What | Where | Login |
|---|---|---|
| Start page | <https://home.lab.savdert.com> | Keycloak: user `owner`, item `keycloak-lab-user` |
| Grafana | <https://grafana.lab.savdert.com> | the same; item `grafana` when Keycloak is down |
| Keycloak administration | <https://keycloak.lab.savdert.com/admin/> | item `keycloak` |
| Kubernetes API | `https://10.0.6.10:6443` | `kubeconfig` |
| Nodes `k8s-1`, `k8s-2`, `k8s-3` | 10.0.6.11, 10.0.6.12, 10.0.6.13 | `talosconfig` |
| Everything under `lab.savdert.com` | 10.0.6.20 | |

The items are in 1Password, vault `homelab-cluster`.

## Get access

In the clone, in a shell with mise and a working 1Password login. The two files are written into the clone
and are not in Git:

```sh
mise run talos:config
mise run talos:kubeconfig
```

An agent works with two read-only files instead, which end after 90 days (D66).
This writes them again:

```sh
mise run talos:reader
```

With them `kubectl cnpg status` and everything that writes, runs `exec` or uses
a proxy is denied; the agent puts `LAB_ADMIN=1 mise exec --` before such a
command.

A shell without mise's environment needs this first, in the clone:

```sh
eval "$(mise env -s bash)"
```

## Look

| Question | Command |
|---|---|
| Are the nodes well? | `kubectl get nodes` |
| Which pods are not well? | `kubectl get pods -A`, columns `READY` and `STATUS` |
| Did something fail in Flux? | `flux get all -A --status-selector ready=false` prints nothing when all is well |
| Is everything applied, and which commit? | `flux get kustomizations -A`: all `True`, none suspended, all at the same commit |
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

| Task | Command | Run before? |
|---|---|---|
| Fetch `main` now, not in a minute or two | `flux reconcile kustomization flux-system --with-source` | yes: [Ingress](../guide/05-ingress.md#check) |
| Restart an application | `kubectl rollout restart deploy/<name> -n <namespace>` | no record |
| Restart Keycloak | `kubectl delete pod keycloak-0 -n keycloak` | yes: [Keycloak](../guide/08-keycloak.md#check) |
| Fetch a changed secret now | `kubectl annotate externalsecret <name> -n <namespace> external-secrets.io/force-sync=$(date +%s) --overwrite` | no record of a run; confirmed in the source (D49) |
| Take a database backup now | `kubectl cnpg backup <cluster> -n <namespace> --method plugin --plugin-name barman-cloud.cloudnative-pg.io` | yes: [PostgreSQL, minor version](../upgrades/postgresql.md#steps) |
| Make another instance the primary | `kubectl cnpg promote <cluster> <instance> -n <namespace>` | no record |

## Never

- Delete a `Cluster`, a claim or a namespace to "start fresh": the data goes
  with it.
- Delete files in `pg_wal`.
- `helm upgrade` something that Flux manages.
- Run `kubectl port-forward` to a fixed local port on the agent box: other
  projects use them, 8428 among them.
