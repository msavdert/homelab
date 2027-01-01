# Roadmap

The phases in order. At most one is open; between phases, maintenance
follows AGENTS.md, "Between phases". A phase is closed when every gate
command has passed on the real system with the work merged to `main`, the
output was shown to the owner, and its guide page is written. The
architect then tells the owner that the release pull request can be
merged.

At the start of every session, before phase work, the architect checks
Renovate (D64).

Each phase lists:

- **Needs from the owner**: things only the owner can do. Ask before
  starting, not halfway.
- **Read first**: research to do before writing anything. The design is
  decided; this is about current syntax, versions and file shapes.
- **Build**: the work.
- **Decide here**: choices deliberately left to this phase, with the
  criteria. Record the outcome in [Decisions](decisions.md).
- **Prove here**: assumptions in the design that only this phase can test.
  If one fails, stop and tell the owner; do not work around it.
- **Gate**: the commands whose output closes the phase.
- **Guide**: the page to write (see [Standards](standards.md)).

The plans of closed phases are in the repository, in
[`notes/phases.md`](https://github.com/msavdert/homelab/blob/main/notes/phases.md);
what was built is in the guide of each phase.

| Phase | State |
|---|---|
| Host preparation | done 2026-11-15, see [Host](host.md) |
| 0 Repository foundation | done 2026-11-15, see [Repository](guide/00-repository.md) |
| 1 Nodes | done 2026-11-15, see [Nodes](guide/01-nodes.md) |
| 2 Cluster | done 2026-11-15, see [Cluster](guide/02-cluster.md) |
| 3 Flux | done 2026-11-15, see [Flux](guide/03-flux.md) |
| 4 Secrets | done 2026-11-15, see [Secrets](guide/04-secrets.md) |
| 5 Ingress | done 2026-11-15, see [Ingress](guide/05-ingress.md) |
| 6 Storage | done 2026-11-16, see [Storage](guide/06-storage.md) |
| 7 First database | done 2026-11-16 (follow-up 6b closed 2026-11-19, D37), see [Database](guide/07-database.md) |
| 8 First application: Keycloak | done 2026-11-17, see [Keycloak](guide/08-keycloak.md) |
| 9 Start page: Homepage | done 2026-11-17, see [Homepage](guide/09-homepage.md) |
| 10 Monitoring | done 2026-11-17, see [Monitoring](guide/10-monitoring.md) |
| 11 Rebuild and restore drill | done 2026-11-17, see [Rebuild](guide/11-rebuild.md) |
| 12 Alert delivery and dead man's switch | done 2026-12-02, see [Alerting](guide/12-alerting.md) |
| 13 Backup and database alerts | done 2026-12-03, see [Backup alerts](guide/13-backup-alerts.md) |
| 14 Proxmox host and ZFS | deferred by the owner 2026-12-04, not open |
| 15 Logs | done 2026-12-04, see [Logs](guide/15-logs.md) |
| 16 Control plane metrics | done 2026-12-04, see [Control plane](guide/16-control-plane.md) |
| 17 obenhub reader | done 2026-12-06, see [obenhub reader](guide/17-obenhub-reader.md) |
| 18 PostgreSQL 19 for cluster `postgres` | done 2026-12-25, see [PostgreSQL, major version](upgrades/postgresql-major.md) |
| 19 Platform alerts | done 2026-12-25 without gate 5 (owner), see [Platform alerts](guide/19-platform-alerts.md) |
| 20 Agent limits | done 2026-12-26, see [Agent limits](guide/20-agent-limits.md) |
| 21 Losing a primary and losing data | done 2026-12-26, one run of gate 3 ended with a replica rebuilt by hand, see [Database drills](guide/21-database-drills.md) |
| 22 Limits inside the cluster | done 2026-12-27, see [Cluster limits](guide/22-cluster-limits.md) |
| 23 Losing a node, a network split, synchronous replication | done 2026-12-28, see [Losing a node](guide/23-node-loss.md) |

## What comes next

No phase is open. These wait for something outside the lab:

| Work | Waits for |
|---|---|
| Talos 1.15 (upgrade drill) | release 1.15.1 (agreed with the owner on 2026-12-25). 1.15.0 moves the kernel from 6.18 to 7.3, and no statement was found that Cilium 1.20.6 runs on it: look again before the drill |
| Kubernetes 1.37 (upgrade drill) | a stable Cilium release that lists it (D29) |
| PostgreSQL 19 for `keycloak-db` | support in Keycloak; a Renovate rule holds it on 18 (D59) |
| Phase 14, below | the owner, who deferred it |

## Phase 14: Proxmox host and ZFS

The host's CPU, memory, disks and the state of `rpool` are in the store
and alert. The pool is a striped pair without redundancy and the host has
no scheduled backups ([Host](host.md)), so the first sign of a failing
disk matters. A stripe does not degrade: when a disk goes, the pool
faults and the cluster, Alertmanager included, stops with it (assumption,
not tested and not testable here). That case is covered only by the dead
man's switch of phase 12. What this phase can add is warning before it:
the disks' own error and wear counters.

**Needs from the owner**
- The host change itself (AGENTS.md, "Proxmox safety"): the owner installs
  and starts the exporter on the host, or approves the exact commands.
- Whether guests outside pool `homelab` may appear in the lab's metrics.
  If yes, and a per-guest view is wanted, a read-only API token
  (`PVEAuditor`).

**Read first**
- `node_exporter` as packaged for the host's Debian release: version, and
  that its `zfs` collector exports `node_zfs_zpool_state{zpool,state}`
  ([source](https://github.com/prometheus/node_exporter/blob/master/collector/zfs_linux.go)).
- Where pool capacity and disk errors come from. The linked collector
  source shows pool state and I/O; pool size and allocation, and a
  per-disk error series, are unverified. If `node_exporter` lacks them,
  the rule list below shrinks or a textfile collector is decided here.
- NVMe wear, media errors and SMART, which are the early warning on this
  pool: not in `node_exporter`'s defaults as far as read. Find the source
  (a SMART exporter, or a textfile collector fed by `smartctl` or `nvme`)
  and its licence. Also ZFS read, write and checksum error counts per
  device, source unverified.
- How the pinned operator scrapes a static address outside the cluster
  (`VMStaticScrape` or `VMScrapeConfig`).
- Why not Proxmox's own OpenTelemetry metric server (pve-manager 9.0 and
  later; JSON body per its
  [patch](https://lists.proxmox.com/pipermail/pve-devel/2025-July/073437.html)):
  it sends OTLP as JSON, VictoriaMetrics accepts protobuf only
  ([VictoriaMetrics OpenTelemetry](https://docs.victoriametrics.com/victoriametrics/integrations/opentelemetry/)),
  so it would need a collector in between, and it reports pool capacity
  but, as far as read, not pool health.

**Build**
- The exporter on the host, listening on the lab gateway address
  10.0.6.1 only.
- A static scrape, a host dashboard, and a `VMRule`: target down, pool
  state anything but online, NVMe media errors or wear past a threshold,
  memory and load sustained, and pool nearly full and ZFS device errors
  if "Read first" found their series.

**Decide here**
- `node_exporter` alone, or with
  [`prometheus-pve-exporter`](https://github.com/prometheus-pve/prometheus-pve-exporter)
  (Apache-2.0 per its repository, API token) for per-guest figures.
  Criteria: the owner's answer above and the memory budget. A second
  token contradicts AGENTS.md, "Proxmox safety", which names
  `homelab@pve!tofu` as the only one: choosing it means a decision
  record, that rule updated, and the new item in the table of
  [Architecture](architecture.md).
- Who may reach the exporter. It has no login, and 10.0.6.0/24 is
  advertised to the tailnet and reachable from `vnet0` (D21). Default:
  the owner restricts the port to the three node addresses; leaving it
  open is a recorded decision.
- If no SMART source fits (footprint, licence, what the owner will run
  on the host): stop and tell the owner; without it the phase gives no
  warning ahead of a disk failure.

**Prove here**
- Pods reach 10.0.6.1 on the exporter's port (no host firewall rule is
  recorded in this repository).
- `node_zfs_zpool_state` is present for `rpool`.

**Gate**
1. The host target is up in vmagent's target list.
2. `node_zfs_zpool_state{zpool="rpool",state="online"}` returns 1.
3. The pool-state rule passes unit tests with the pool degraded, faulted
   and suspended; none can be provoked on a pool without redundancy.
   The disk-health series of both NVMe disks are in the store.
4. The owner stops the exporter; the target-down alert arrives, and
   resolves after the restart.
5. The host dashboard shows CPU, memory and disk I/O, and pool capacity
   if its series exists.
6. The memory command of phase 10, gate 5 ([Monitoring](guide/10-monitoring.md),
   "Check"), prints less than 2560 (D51).

**Guide**: `docs/guide/14-host.md`.
