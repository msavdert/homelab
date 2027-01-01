# Handoff

For the agent that starts a session: where things stand, what is open, and
what is easy to get wrong. Rewritten, not extended, at the end of every phase
or maintenance. What it no longer needs goes to [History](history.md) if it is
recorded nowhere else. Neither page is on the documentation site.

Last updated: 2026-12-31.

## How to start a session

1. Read `AGENTS.md`, then this page. The state of the phases is in the table of
   the [Roadmap](../docs/roadmap.md); between phases, AGENTS.md ("Between
   phases") says what may be done.
2. Read the records in [Decisions](../docs/decisions.md) that the work refers to.
3. If a phase is open, check that it has what it needs from the owner, and do
   its "Read first" list before writing anything.

## Where things stand

- Archive generations: `postgres` writes to `postgres-g3`, `keycloak-db` to
  `keycloak-db-g2`. The next rebuild moves them to `-g4` and `-g3`
  ([Rebuild the cluster](../docs/operate/rebuild.md)). `postgres-g2` is the restore point
  of PostgreSQL 18; delete it only with the owner's approval (D59).
- The review of 2026-12-25 sets the order of work. Its report is on the box only
  (`research/_work/review-2026-12-25/REVIEW.md`, in Turkish, not in Git). Of the
  January items, guard rails (D62), what `check` proves (D63) and the rules
  (D64) are done. The documentation is in its new form: this page, the
  start page and [Restore a database](../docs/operate/restore-database.md),
  [Rebuild the cluster](../docs/operate/rebuild.md),
  [When an alert arrives](../docs/operate/alerts.md),
  [Add an application](../docs/operate/add-application.md) and
  [Quick reference](../docs/operate/reference.md) are done, and with them item
  15. Item 16, phase 20 (agent limits), closed on 2026-12-26
  ([Agent limits](../docs/guide/20-agent-limits.md)). Item 18, phase 21
  (losing a primary and losing data), closed the same day
  ([Database drills](../docs/guide/21-database-drills.md), D68). Item 17 (Talos
  1.15.1) waits for the release. Item 22, phase 22 (limits inside the
  cluster), closed on 2026-12-27
  ([Cluster limits](../docs/guide/22-cluster-limits.md), D69 to D72). Task pages go in `docs/operate/` (Standards, "Task
  pages").
- Phase 23 (losing a node, a network split, synchronous replication) closed on
  2026-12-28 ([Losing a node](../docs/guide/23-node-loss.md), D73, D74). The nine
  hard stops and the replacement of `k8s-1` that the owner allowed are used up;
  another one needs a new permission. The raw results are on the box only, in
  `research/_work/phase-23/`. The folder `cnpg/drill-1/` was deleted, so the
  next cluster `drill` may use that name again.

## Left open

- What was probably a false alarm that fenced a replica (guide 21, "When it goes wrong") is not
  reported upstream. The logs are on the box only, in
  `research/_work/phase-21/`.
- The baseline of `pgbench` was measured while the host was busy. Repeat it in a
  quiet hour before using it as a capacity figure.
- A database for a new application needs a phase first: `initdb` cannot be
  switched to `recovery` on a running cluster (D45), so it has no way back in a
  rebuild yet, and D39 asks for a shared component. The page "Add an
  application" stops there. An application without a login needs a record (D41).
- mise-action 5.9.0 (released 2026-12-31 12:59:59 UTC) fixes a bypass of secret
  masking that needs write access to the cache. It may be merged from
  2027-01-03 13:00 UTC (D57). 5.8.0 is in since 2026-12-31.
- Talos 1.15 is an upgrade drill. 1.15.0 moves the kernel from 6.18 to 7.3, and
  no statement was found that Cilium 1.20.6 runs on it. The owner agreed on
  2026-12-25 to wait for 1.15.1.
- PostgreSQL 19 for `keycloak-db` waits until Keycloak supports it; a Renovate
  rule holds it on 18 (D59).
- Kubernetes 1.37 waits for a stable Cilium release that lists it (D29).

## Not verified

- Phase 23: a failure of `postgres` itself with synchronous replication; a node
  stop with `required` and two operators; an upgrade of the backup plugin while a
  node is down (D73, D74).
- Phase 22: a rebuild with the network policy and with charts installed by
  digest; the range of the tailnet from a pod; the label `moved-tag` on a real
  pull request; a Keycloak lockout in `master`.
- The memory `pg_stat_statements` costs on `postgres`, and a rebuild
  (`bootstrap.recovery`) with that parameter in the manifest (D68).
- The page "Add an application" from start to finish; its manifests were only
  validated. The first application of the owner's own proves it.
- The page "Replace a lost database cluster", and what the table at the top of
  "Rebuild the cluster" lists as not run.
- On the page "Restore a database": stopping and starting Keycloak around a
  restore of its whole database.
- The 1Password request budget (D49) on External Secrets 3.0.0; it was measured
  on 2.15.0.
- The labels of D64 on a pull request of the hosted Renovate app: Talos and
  kubelet patches as `upgrade-drill`, `vmalert-tool` outside the dev tools.
- That the hosted Renovate app updates `mise.lock` together with `mise.toml`
  (D63). It did not in #173, because of `zensical`, which now comes alone
  (#182); the next pull request of the dev tools shows whether the rest works.
- Failover of the load-balancer address on a hard stop of its holder (lease
  expiry, 15 s by default); only a clean reboot was tested.
- A rebuild with a newer installer image than the disk image (V18). The
  installer is v1.14.9 (since 2026-12-24) and the disk image v1.14.6; a new
  node is expected to stay on 1.14.6 until `talos:upgrade` ([Cluster](../docs/guide/02-cluster.md),
  "Day-two tasks").
- `talosctl rollback`.
- A Renovate pull request for Flux, flux-operator or the `GitRepository`
  tag of the Keycloak Operator has not arrived yet; the dashboard lists
  all three.
- Behaviour of the bootstrap admin when item `keycloak` changes (believed
  not to apply, see the Keycloak guide).
- Rotating the client secret of `homepage` or `grafana` (Homepage and
  Monitoring guides, "Day-two tasks").
- The memory of the monitoring tool after days of data; only the first
  seven hours were measured (Monitoring guide, "Day-two tasks").
- A full seven-day cycle of the logs: retention and the disk ceiling
  were decided from one day (D52); no day has been dropped yet.
- A reload of the datasources by the sidecar's new script (chart 0.102.0). At the
  upgrade its only try came before Grafana listened and failed; Grafana read
  the file at its start, so all three datasources are there. The same script
  returned 200 for the dashboards. After a change of a datasource, look for
  `sidecar-reload: POST ... 200` in the log of `grafana-sc-datasources`, or
  restart Grafana. That sidecar also logs `Address in use` for port 8080 at its
  start; it keeps working.
- Grafana starting while grafana.com is unreachable (it downloads the
  VictoriaLogs plugin at every start, D51).

## For the architect

- Start of every session: Dependency Dashboard (issue #6) and the open
  Renovate pull requests; the table in D64 says who merges what.
- The box cannot read vault `homelab` with its own service account. Tasks
  that need it take the `homelab` token from vault `dotfiles` for that one
  command:
  `OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)" op ...`
  That account can also create items.
- `gh` on the box is `opgh`.
- The tailnet reaches 10.0.6.0/24 through the existing subnet router (D21).
  `op://dotfiles/tailscale-oauth-readonly` can read that configuration.
- The administrator token for Proxmox works from the box. Do not use it for
  anything except `infra/host/prepare.py` on the owner's request.
- VM IDs 201 to 203 and addresses 10.0.6.11 to 10.0.6.13 are in use by the
  nodes; 10.0.6.10 is the API virtual IP (D07).
- Cluster access: `mise run talos:config` and `mise run talos:kubeconfig`
  write `talosconfig` and `kubeconfig` into the clone (gitignored, D30);
  `mise.toml` points `TALOSCONFIG` and `KUBECONFIG` at them. An agent's
  session gets `talosconfig.reader` and `kubeconfig.reader` instead
  (`mise run talos:reader`, D66); a command that needs more is
  `LAB_ADMIN=1 mise exec -- <command>`, see AGENTS.md. A shell
  of the owner without mise's environment has to export them.
- The machine-wide mise task `kube:homelab` (from the workbench, "pull
  kubeconfig + talosconfig from 1Password into ~/.kube and ~/.talos") is
  not part of this repository and is not used; D30 regenerates instead.
- OpenTofu: `mise run infra:plan`, `infra:apply`, `infra:pool`. The token
  cannot set Proxmox tags at VM creation (D28).
- The Bash tool may lack mise's environment: use `mise exec -- <command>`, or
  put the tools on `PATH` (`export PATH="$(dirname "$(mise which flux)"):$PATH"`).
  `mise exec` sets `KUBECONFIG` itself, whatever is exported.
- From phase 3 on, the cluster changes through merged pull requests. Do
  not `helm upgrade` a Flux-owned release by hand; it fails on field
  conflicts (Flux guide, "When it goes wrong").
- Every application with PostgreSQL gets its own CloudNativePG cluster
  `<app>-db` in its namespace (D39); extract a shared Flux component when
  the second one arrives, not before.
- Keycloak admin tasks: pipe the login lines from the Keycloak guide
  (check step 3) and `kcadm.sh` commands into
  `kubectl -n keycloak exec -i keycloak-0 -- sh`; the credentials come from
  the pod's environment, not from the box.
- A pod reaches neither the Proxmox host, its guests nor the tailnet, and no
  address outside the cluster on TCP 22, 111, 3128 or 8006 (D69). A namespace
  gets secrets only when it is listed in the `ClusterSecretStore` (D71).
- Ten wrong passwords lock a Keycloak user for a minute, the admin that
  `kcadm.sh` uses too (D72). Realm `master` has this setting only in its database.
- A new application goes on the start page through `gethomepage.dev/*`
  annotations on its `HTTPRoute` (Homepage guide, step 3); a realm or
  client for it goes into a `KeycloakRealmImport` (D41).
- A Renovate bump of Homepage: list `/app/src/skeleton` in the new image
  first; every file there needs a ConfigMap entry and a mount, or the pod
  crashes after login (Homepage guide, "Day-two tasks").
- Grafana: `https://grafana.lab.savdert.com`; queries from the box go to
  VMSingle through the API server's service proxy ([Monthly
  maintenance](../docs/maintenance.md), step 1). Never `port-forward` to a fixed
  local port on the box: 8428 there belongs to obenhub, and a rehearsal
  once wrote into its database. A new application is scraped with a `VMServiceScrape` or
  `VMPodScrape`, not a `ServiceMonitor` (D42). OpenTelemetry metrics can go
  to `/opentelemetry/v1/metrics` on VMSingle once a collector is decided.
- A subagent that runs `kind` from inside the clone writes into the
  clone's `kubeconfig`; give it its own `KUBECONFIG` (Monitoring guide,
  "When it goes wrong").
- Alerts reach the owner on Telegram; to test one,
  apply a `VMRule` with `expr: vector(1)` and `severity: warning`, and
  delete it (Alerting guide, check step 2). The healthchecks.io API key
  (`dotfiles`) can change every check of the owner's account, including
  `perp-live`'s dead man: read only, or touch `homelab-watchdog` only.
  The state of Flux, External Secrets and cert-manager objects comes from
  kube-state-metrics since phase 19 (D61). Known gap: a failing Telegram
  delivery is reported only to Telegram.
- A new CloudNativePG cluster fires
  `CNPGBackupMissing` until its first backup: take one on demand after
  creating it. Gaps: which volume fills a node's data disk (the disk itself
  is alerted on, D64), and a backup whose last WAL segment is not archived
  (D50; D48 removed the cause).
- Logs are queried with LogsQL through the API
  server's service proxy (Logs guide, "Check") or in Grafana. Not
  investigated: one scrape read 469 MiB for VictoriaLogs during a pod
  replacement on 2026-12-03 and did not repeat; CloudNativePG readiness
  probes log "API server connectivity issue" one to five times an hour
  (Logs guide, "When it goes wrong").
- The obenhub Collector is obenhub's release; the lab
  owns the role, the three ExternalSecrets and the item (guide, "What
  obenhub owns"). Phase 14 needs the owner on the Proxmox host (AGENTS.md
  "Proxmox safety"). Open notes: `NodeSystemSaturation` goes pending or
  fires most days from CPU steal on the host (Control plane guide, "When
  it goes wrong"); the OpenTofu state key and bucket versioning changed
  on 2026-12-04 (D54), and the owner's administrator key `obsidian` that
  tofu used before is still active, the owner's to revoke or keep.
- When a phase closes: update the state table in the roadmap, move the plan of
  the phase to [Closed phases](phases.md), write the
  guide page, bring `docs/architecture.md` and the task table in
  `docs/index.md` up to date, rewrite this page.
