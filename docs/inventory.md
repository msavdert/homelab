# Inventory

What runs in the lab, where its data is, what happens by the clock, and which
outside services it depends on. Addresses and logins are in the
[Quick reference](operate/reference.md), secrets in
[Architecture](architecture.md#secrets), the host in [Host](host.md), and
dates that come due in [Monthly maintenance](maintenance.md#3-calendar).

Read from the cluster on 2027-01-01. Versions are not listed. Charts and images
are pinned in the directory of their component under `kubernetes/apps/`, Talos in
`talos/patches/cluster.yaml`, Kubernetes in `mise.toml`.

## In the cluster

| Namespace | What runs there | For | Guide |
|---|---|---|---|
| `kube-system` | Cilium, CoreDNS, the Kubernetes control plane | network, names, API | [Cluster](guide/02-cluster.md) |
| `flux-system` | flux-operator and the Flux controllers | applies `main` to the cluster | [Flux](guide/03-flux.md) |
| `external-secrets` | External Secrets Operator | copies secrets from 1Password | [Secrets](guide/04-secrets.md) |
| `cert-manager` | cert-manager | certificates | [Ingress](guide/05-ingress.md) |
| `network` | Envoy Gateway and two Envoy proxies | every `*.lab.savdert.com` address | [Ingress](guide/05-ingress.md) |
| `local-path-storage` | local-path-provisioner | volumes on the data disks | [Storage](guide/06-storage.md) |
| `cnpg-system` | CloudNativePG operator and its Barman Cloud plugin, two of each (D73) | runs and backs up the databases | [Database](guide/07-database.md) |
| `database` | cluster `postgres`, three instances | the practice database | [Database](guide/07-database.md) |
| `keycloak` | Keycloak, its operator, cluster `keycloak-db` with two instances | login | [Keycloak](guide/08-keycloak.md) |
| `homepage` | Homepage | start page | [Homepage](guide/09-homepage.md) |
| `observability` | the VictoriaMetrics operator, VMSingle, vmagent, vmalert, Alertmanager, Grafana, kube-state-metrics, node-exporter, VictoriaLogs and its collectors | metrics, alerts, logs | [Monitoring](guide/10-monitoring.md), [Logs](guide/15-logs.md) |
| `obenhub` | two OpenTelemetry Collectors, one of them on every node. They are installed from the owner's project `obenhub`, not from here | read both databases, the kubelets, the state of the cluster and events | [obenhub reader](guide/17-obenhub-reader.md) |

## Data that lives on a node

These pods stay with the node that holds their volume. The nodes are those of
the day of reading; `kubectl get pods -A -o wide` shows them today.

| Volume | Size | Node | If the node is lost |
|---|---|---|---|
| `postgres-1`, `-2`, `-3` | 10 GiB each | one on each node | another instance takes over |
| `keycloak-db-1`, `-2` | 5 GiB each | k8s-3, k8s-2 | the other instance takes over |
| `vmsingle-vm` | 20 GiB | k8s-3 | metrics and alerts stop until the node is back; the history has no backup |
| `victoria-logs-single-server-0` | 10 GiB | k8s-2 | logs stop until the node is back; no backup |

How a lost node was replaced is in [Replace a node](operate/replace-node.md).

## By the clock

| When (UTC) | What |
|---|---|
| 03:00 every day | base backup of `postgres` |
| 03:30 every day | base backup of `keycloak-db` |
| once a day | External Secrets reads every secret again (D49) |
| every one to two minutes | `Watchdog` pings healthchecks.io (D47) |
| Mondays | Renovate opens its pull requests (D57) |
| once a month | the round in [Monthly maintenance](maintenance.md), started by the owner |

## Outside services

| Service | What the lab uses it for | If it is gone |
|---|---|---|
| GitHub | the repository Flux follows, CI, this site | the cluster keeps running; nothing new is applied |
| 1Password | every secret | running pods keep the secrets they have; a new or changed one does not arrive |
| Cloudflare | DNS for `savdert.com`; proof of ownership for certificates | names do not resolve; a certificate is not renewed |
| Let's Encrypt | the wildcard certificate | the current one works until it ends |
| Oracle object storage, bucket `homelab` | database backups, OpenTofu state | no new backup and no restore, WAL collects on the nodes, and `infra:plan` and `infra:apply` do not work, so no node can be recreated |
| Tailscale | the way from the owner's devices to the lab | the lab runs, but cannot be reached from outside the host |
| Telegram | alerts | alerts are only in Grafana and Alertmanager |
| healthchecks.io | raises the alarm by email and Bark when the lab is silent | nobody notices when the whole lab is down |
| Renovate | proposes updates | updates have to be looked up by hand |
| Container registries (ghcr.io, quay.io, docker.io, registry.k8s.io) | images and charts | running pods stay; a pod on a node without the image does not start |
| factory.talos.dev | the Talos installer and the disk image of a new node | nodes keep running; no Talos upgrade |
| grafana.com | the VictoriaLogs plugin, downloaded at every start of Grafana (D51) | not tested |

The last column follows from how the parts work. Of these, only a bucket that
refuses its key was tried, on a throwaway cluster
([Backup alerts](guide/13-backup-alerts.md#check)).
