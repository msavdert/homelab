# homelab

[![Docs](https://img.shields.io/badge/docs-msavdert.github.io%2Fhomelab-blue)](https://msavdert.github.io/homelab/)
[![Release](https://img.shields.io/github/v/release/msavdert/homelab)](https://github.com/msavdert/homelab/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A Kubernetes lab on a single Proxmox host, built for two things:

- running my own applications;
- practising database reliability work on PostgreSQL: operations, backups
  and point-in-time recovery drills.

The lab is built one phase at a time. A phase is finished only when its
gate commands pass on the real cluster, and each finished phase gets a
step-by-step guide that can be repeated from scratch.

## Stack

| Layer | Component |
|---|---|
| Virtual machines | Proxmox VE, provisioned with OpenTofu |
| Node OS | Talos Linux, three nodes |
| Network | Cilium (no kube-proxy, layer-2 load balancer addresses) |
| GitOps | Flux, through the Flux Operator, following `main` |
| Secrets | External Secrets Operator reading 1Password |
| Certificates | cert-manager, Let's Encrypt DNS-01 through Cloudflare |
| Ingress | Envoy Gateway (Gateway API), reachable from the tailnet and from guests on the Proxmox host's `vnet0`, not from the internet |
| Storage | local-path-provisioner on a dedicated data disk per node |
| Databases | CloudNativePG, backups to S3-compatible object storage |
| Identity | Keycloak (Keycloak Operator 26.8.4), realm `lab` |
| Start page | Homepage 2.10.0, behind Keycloak login |
| Monitoring | victoria-metrics-k8s-stack 0.101.0, with Grafana behind Keycloak realm `lab` |
| Logs | VictoriaLogs and its collector vlagent, searched in Grafana |
| Updates | Renovate and release-please |

Exact versions are pinned where they are used and kept current by Renovate.

## Status

| Phase | | Guide |
|---|---|---|
| 0 Repository foundation | done | [Repository](https://msavdert.github.io/homelab/guide/00-repository/) |
| 1 Nodes | done | [Nodes](https://msavdert.github.io/homelab/guide/01-nodes/) |
| 2 Cluster | done | [Cluster](https://msavdert.github.io/homelab/guide/02-cluster/) |
| 3 Flux | done | [Flux](https://msavdert.github.io/homelab/guide/03-flux/) |
| 4 Secrets | done | [Secrets](https://msavdert.github.io/homelab/guide/04-secrets/) |
| 5 Ingress | done | [Ingress](https://msavdert.github.io/homelab/guide/05-ingress/) |
| 6 Storage | done | [Storage](https://msavdert.github.io/homelab/guide/06-storage/) |
| 7 First database | done | [Database](https://msavdert.github.io/homelab/guide/07-database/) |
| 8 First application: Keycloak | done | [Keycloak](https://msavdert.github.io/homelab/guide/08-keycloak/) |
| 9 Start page: Homepage | done | [Homepage](https://msavdert.github.io/homelab/guide/09-homepage/) |
| 10 Monitoring | done | [Monitoring](https://msavdert.github.io/homelab/guide/10-monitoring/) |
| 11 Rebuild and restore drill | done | [Rebuild](https://msavdert.github.io/homelab/guide/11-rebuild/) |
| 12 Alert delivery and dead man's switch | done | [Alerting](https://msavdert.github.io/homelab/guide/12-alerting/) |
| 13 Backup and database alerts | done | [Backup alerts](https://msavdert.github.io/homelab/guide/13-backup-alerts/) |
| 14 Proxmox host and ZFS | deferred by the owner, not built | - |
| 15 Logs | done | [Logs](https://msavdert.github.io/homelab/guide/15-logs/) |
| 16 Control plane metrics | done | [Control plane](https://msavdert.github.io/homelab/guide/16-control-plane/) |
| 17 obenhub reader | done | [obenhub reader](https://msavdert.github.io/homelab/guide/17-obenhub-reader/) |
| 18 PostgreSQL 19 for cluster `postgres` | done | [PostgreSQL, major version](https://msavdert.github.io/homelab/upgrades/postgresql-major/) |
| 19 Platform alerts | done | [Platform alerts](https://msavdert.github.io/homelab/guide/19-platform-alerts/) |

The [roadmap](docs/roadmap.md) has the gate of every phase.

## How it fits together

1. OpenTofu creates the node VMs inside a dedicated Proxmox pool, with a
   token that cannot touch anything outside it.
2. Talos is configured from patch files in `talos/`; Cilium is installed
   once at bootstrap.
3. Flux takes over from there and reconciles `kubernetes/apps/` from `main`.
   A merged pull request is a deployment.
4. No secret value lives in this repository. Files hold `op://` references,
   resolved per command on the workstation and by External Secrets in the
   cluster.

## Repository layout

```
infra/        OpenTofu for the node VMs; host preparation and DNS scripts
talos/        Talos machine configuration patches and node definitions
bootstrap/    one-time steps before Flux takes over
kubernetes/   everything Flux deploys, one directory per namespace
docs/         the documentation site, including the guides
```

## Documentation

The full documentation is at <https://msavdert.github.io/homelab/>:

- [Architecture](docs/architecture.md): what the lab consists of
- [Decisions](docs/decisions.md): why it is built this way, with evidence
- [Roadmap](docs/roadmap.md): what is built and what comes next
- [Host](docs/host.md): what the lab owns on the Proxmox host

Much of the work is done with AI coding agents; their rules are in
[AGENTS.md](AGENTS.md).

## Contributing

This is a personal lab, so pull requests are not accepted. Issues and
questions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
