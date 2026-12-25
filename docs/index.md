# homelab

A Kubernetes lab on a single Proxmox host. It has two uses: running the
owner's own applications, and practising database reliability work on
PostgreSQL (operations, backup, point-in-time recovery).

Three Talos Linux virtual machines form the cluster. Flux deploys what is in
this repository. Services are reachable from the tailnet and from guests on the Proxmox
host's `vnet0`, not from the internet. The data in
the lab is disposable; the procedures are what matter.

## Where to read

| If you want to | Read |
|---|---|
| understand what the lab consists of | [Architecture](architecture.md) |
| know why it is built this way | [Decisions](decisions.md) |
| see what is built and what comes next | [Roadmap](roadmap.md) |
| know what the lab owns on the Proxmox host | [Host](host.md) |
| rebuild a layer step by step | the guides, one per finished phase |
| upgrade a running part, and learn how that works | [PostgreSQL](upgrades/postgresql.md), [PostgreSQL, major version](upgrades/postgresql-major.md), [CloudNativePG](upgrades/cloudnative-pg.md), [Talos and Kubernetes](upgrades/kubernetes.md) |
| do the monthly round of checks and updates | [Monthly maintenance](maintenance.md) |
| work on the repository | [Standards](standards.md) and [Handoff](handoff.md) |

## State

Phases 0 to 13 and 15 to 19 are finished (17 is a read-only role for
obenhub, 18 the upgrade of cluster `postgres` to PostgreSQL 19, 19 alerts on
Flux, secrets and certificates) and phase 14 is deferred by the owner. The
nodes, the cluster, Flux, secrets, ingress, storage, the first PostgreSQL cluster, Keycloak, the
Homepage start page, monitoring and alert delivery to Telegram with a
dead man's switch outside the host, alerts on backups and WAL
archiving, pod logs kept for seven days, and metrics and alerts for
etcd, the scheduler and the controller manager run, and a rebuild from Git with both
databases restored has been done once. The
[Roadmap](roadmap.md) has the detail.

## Guides

A guide is added when its phase is finished and verified. They are listed
under "Guide" in the navigation:

- [00 Repository](guide/00-repository.md)
- [01 Nodes](guide/01-nodes.md)
- [02 Cluster](guide/02-cluster.md)
- [03 Flux](guide/03-flux.md)
- [04 Secrets](guide/04-secrets.md)
- [05 Ingress](guide/05-ingress.md)
- [06 Storage](guide/06-storage.md)
- [07 Database](guide/07-database.md)
- [08 Keycloak](guide/08-keycloak.md)
- [09 Homepage](guide/09-homepage.md)
- [10 Monitoring](guide/10-monitoring.md)
- [11 Rebuild and restore](guide/11-rebuild.md)
- [12 Alerting](guide/12-alerting.md)
- [13 Backup alerts](guide/13-backup-alerts.md)
- 14 Proxmox host and ZFS: no guide, the phase is deferred by the owner
  ([Roadmap](roadmap.md))
- [15 Logs](guide/15-logs.md)
- [16 Control plane metrics](guide/16-control-plane.md)
- [17 obenhub reader](guide/17-obenhub-reader.md)
- [19 Platform alerts](guide/19-platform-alerts.md)
