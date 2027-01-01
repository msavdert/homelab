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
| 24 Incidents on a running database | planned 2027-01-01, opens with the owner's go |

## What comes next

No phase is open. Phase 24, below, is next. These wait for something outside
the lab:

| Work | Waits for |
|---|---|
| Talos 1.15 (upgrade drill) | release 1.15.1 (agreed with the owner on 2026-12-25). 1.15.0 moves the kernel from 6.18 to 7.3, and no statement was found that Cilium 1.20.6 runs on it: look again before the drill |
| Kubernetes 1.37 (upgrade drill) | a stable Cilium release that lists it (D29) |
| PostgreSQL 19 for `keycloak-db` | support in Keycloak; a Renovate rule holds it on 18 (D59) |
| Phase 14, below | the owner, who deferred it |

## Phase 24: incidents on a running database

Phases 21 and 23 broke the machines under a database. This phase breaks the
database from the inside, as applications and people do: too many
connections, a slow query, a lock queue, a table that bloats, a schema change
under load, a full disk. At the end the restore that so far was tested by hand
runs every month by itself. It is the third of the reliability phases from the
review of 2026-12-25 (drills 7 to 12).

`postgres` and `keycloak-db` are not broken. The drills run on the temporary
cluster `drill` (D67), the full disk in a temporary `kind` cluster on the box.
What the drills decide reaches the live databases in pull requests of their own.

**Needs from the owner**
- The go for this plan.
- Nothing during the drills. They may send alerts for namespace `drill` to
  Telegram; the architect says when they start and end.
- Before gate 6: approval of a second check on healthchecks.io,
  `homelab-restore`, and of what the monthly job may do in the cluster, shown
  as a diff.
- Before gate 7: approval to delete the archive folder of `drill`.

**Read first** (done 2027-01-01, from documentation and source; nothing was run)
- CloudNativePG 1.31, [connection pooling](https://cloudnative-pg.io/docs/1.31/connection_pooling/):
  a `Pooler` is PgBouncer, one instance in session mode by default. It can be
  paused and resumed by hand around a switchover. Nothing is said about a
  failover.
- CloudNativePG [issue 12322](https://github.com/cloudnative-pg/cloudnative-pg/issues/12322),
  open: with synchronous replication `required`, clients that hold every
  connection can keep a former primary from rejoining. `postgres` has this
  setting (D74). Reported on 1.30, not on 1.31.
- The default metrics of CloudNativePG have connections by state, the longest
  transaction, waiting backends, deadlocks, the age of transaction IDs, slots
  and the size of WAL. They have no dead tuples and no query statistics: those
  need a query of our own.
- PostgreSQL 19: `log_lock_waits` is on by default. `REPACK (CONCURRENTLY)` is
  in the release; it needs a primary key, a free replication slot and room for
  a second copy of the table ([REPACK](https://www.postgresql.org/docs/19/sql-repack.html)).
- CloudNativePG checks for free WAL space before it starts PostgreSQL, reports
  `Not enough disk space` and does not fail over meanwhile. The documented way
  out is a larger volume
  ([troubleshooting](https://cloudnative-pg.io/docs/1.31/troubleshooting/)).
- local-path-provisioner does not enforce the size of a claim
  ([README](https://github.com/rancher/local-path-provisioner/blob/master/README.md)):
  a volume that is filled on a node fills the disk of the live databases.
- Restoring without `.spec.plugins` archives nothing, so a restore test cannot
  write into a live archive
  ([plugin](https://cloudnative-pg.io/plugin-barman-cloud/docs/usage/)).

**Build**
- `drills/run.py` gets the commands for the connection storm, the incidents,
  the open transaction, the schema change and the failing archive. Each one ends
  by itself and cleans up.
- A `Pooler` for `drill`.
- A query for dead rows, and alert rules for a long transaction, connections
  nearly used up and the size of WAL. They watch the live databases too, so they
  come in a pull request of their own, with unit tests, merged before gates 1, 3
  and 5. The limit for WAL comes from its measured normal size. If that is not
  clearly below the 1 GiB of gate 5, the rule is dropped.
- A `kind` cluster on the box with CloudNativePG in the version of the lab, an
  object store inside it, and a volume of fixed size (a file mounted as a
  filesystem). It gets no credential of the lab. Its `KUBECONFIG` is under
  `/tmp`, it opens no fixed port on the box, every script refuses another context,
  and only what it created is removed, by name: obenhub runs on the same Docker.
- The monthly restore check: a job that restores the newest backup of each live
  database into a temporary cluster, reads it, reports to healthchecks.io and
  deletes the temporary cluster. It reads the archive name from the live
  cluster, because a rebuild changes it (D45). It fails if the newest base
  backup is older than 26 hours or the restore does not reach the WAL that was
  archived last before it started.
- A record that amends D67, which has no `kind` cluster and lets nothing run
  between drills.

**Decide here**, from the measurements
- Whether the lab runs PgBouncer, or a connection limit on the role of each
  application is enough. Criteria: errors seen by clients, and the 0.4 CPU that
  are free ([Capacity](operate/capacity.md)).
- Which of the new alerts stay, and their limits. Only those that a drill has
  fired. The age of transaction IDs cannot be provoked in a drill: a unit test
  only, or no alert.
- Limits for `postgres`: `idle_in_transaction_session_timeout`, logging of slow
  statements, and `max_slot_wal_keep_size`, which is tried in `kind` first.
- Where the monthly job runs and with which rights: `delete` on clusters only in
  a namespace of its own, never where a live cluster is. In the live namespaces
  it only reads objects and metrics: no `exec`, no Secrets. It needs the bucket key,
  which reaches the live archives and the state of OpenTofu (D54). If that cannot
  be limited, the owner decides whether the job is worth it.
- How a restored copy of the Keycloak database is protected while it exists, how
  a run that stopped halfway is cleaned up, and how the temporary cluster stays
  out of the alerts for missing backups.

**Prove here**
- That the fixed-size volume really stops at its size: inside the database pod
  `df` on the data directory shows that size, and a test file ends in "no space"
  while the file, allocated in full beforehand, does not grow. If not, the drill is
  not run.
- That the script stops in time on `drill`, whose volume has no limit: tried
  first with a bound of 100 MiB above the size at the start.
- That the operator still manages `drill` when clients hold every connection,
  and whether issue 12322 happens on 1.31.
- That `REPACK (CONCURRENTLY)` works under CloudNativePG while `pgbench` writes.

**Gate**
1. Connection storm on `drill`, three runs each without and with the pooler:
   more clients than `max_connections`. The runs without it have to show refused
   clients, those with it go through the address of the pooler. Refused clients,
   longest pause of a client that was already connected, and whether probes,
   replication and a switchover still work. The alert on connections arrives.
2. Two incidents, a bad plan and a lock queue. A script picks one of at least
   three variants of each at random and does not say which; nothing in its SQL
   gives it away. The cause is named from metrics, logs and statistics views
   only, and written down before the script reveals it. Time to the diagnosis,
   and the queries that led to it.
3. A transaction left open while `pgbench` updates: dead rows and table size
   grow and the alert arrives. After it ends, `VACUUM` removes the rows and
   `REPACK (CONCURRENTLY)` returns the space. Longest blocked write during both.
4. The same schema change under load and beside a long transaction, three runs
   each, done carelessly and with `lock_timeout` and retries. Longest blocked
   write of each.
5. A full disk, in two parts:
   - In `kind`: the archive fails, WAL grows, the volume is full. The state of
     the cluster, the steps that bring it back, the time they take, and no
     acknowledged commit lost.
   - On `drill`: archiving is broken only through an object in namespace
     `drill`; the key, the bucket and 1Password are not touched. The script stops
     the load and repairs the archive when `pg_wal` of any instance reaches 1 GiB,
     after 20 minutes, or when it is interrupted. `CNPGWALArchivingFailing` and
     the alert on the size of WAL, if it was kept, arrive and resolve.
6. The monthly job, started by hand: both databases are restored, the time of
   the last restored WAL is shown, the check is green and nothing is left behind.
   Then twice with a fault, a wrong archive name and a backup that is too old:
   the check turns red and the owner gets the message. "Too old" is made by lowering
   the age limit for that run; no live backup, schedule or archive is touched. The schedule and the grace
   time of the check are shown.
7. `drill`, its volumes and archive folder, and the `kind` cluster are gone.
   Every Flux Kustomization is Ready, both live databases are healthy and
   archive a WAL file, and only `Watchdog` fires.

Every run is shown, not only the mean.

**Guide**: `docs/guide/24-database-incidents.md`, and a task page "A database is
slow or stuck" in `docs/operate/`.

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
