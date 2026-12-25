# History until 2026-12-25

What the handoff collected from the first phase to the review of 2026-12-25,
moved here on that day with only its links adapted. "Not verified" and "For
the architect" stayed in the handoff. It is a record: versions, addresses and
"next" are those of the date in the text. What holds now is in
[Handoff](handoff.md) and in the documentation.

## Where things stand

- **Host preparation: done.** Pool, VNet (10.0.6.0/24), roles, user, the
  token `homelab@pve!tofu` and the Talos image exist ([Host](../docs/host.md)).
- **Phase 0 (repository foundation): done 2026-11-15.** Tool pins and
  `mise run check`, the four workflows, release-please, the docs site on
  Pages, the `main` ruleset and Renovate are in place; how they fit is in
  [Repository](../docs/guide/00-repository.md). Released as `v0.1.0`.
- **Phase 1 (nodes): done 2026-11-15.** VMs 201 to 203 (`k8s-1` to
  `k8s-3`) were created with Talos v1.14.6 in maintenance mode at 10.0.6.11 to
  10.0.6.13, created by OpenTofu from `infra/`; state is encrypted in
  bucket `homelab` under `tofu/`. How, and the gate output:
  [Nodes](../docs/guide/01-nodes.md). The VMs have no Proxmox tags (D28).
- **Phase 2 (cluster): done 2026-11-15.** Kubernetes 1.36.8 (D29) on
  Talos 1.14.9 on the three nodes, Cilium 1.20.6 replacing kube-proxy, API at the virtual IP
  10.0.6.10. Configuration from `talos/`, secrets in item `talos` (one
  field, D30), installer `nocloud-installer` (D31). Cilium was installed
  with `mise run bootstrap:cilium` from
  `kubernetes/apps/kube-system/cilium/app/`. How, and the gate output:
  [Cluster](../docs/guide/02-cluster.md).
- **Phase 3 (Flux): done 2026-11-15.** Flux 2.10.2 through the Flux
  Operator 0.65.0 reconciles `kubernetes/apps/` from `main` every minute.
  Cilium, flux-operator and the FluxInstance are managed by Flux; the
  bootstrap releases were adopted in place. On a new cluster
  `bootstrap:secrets` and `bootstrap:flux` follow `bootstrap:cilium`. helm-controller runs with
  `DisableChartDigestTracking` (D33), without which the first adoption
  restarted every Cilium pod. How, and the gate output:
  [Flux](../docs/guide/03-flux.md).
- **Phase 4 (secrets): done 2026-11-15.** External Secrets
  (3.0.0 since the maintenance of 2026-12-22) reads
  vault `homelab-cluster` with a read-only service account through
  ClusterSecretStore `onepassword` (D25). The token Secret is applied by
  `mise run bootstrap:secrets`, which runs between `bootstrap:cilium` and
  `bootstrap:flux` on a rebuild. `eso-gate` proved the path and
  was removed in phase 5. How, how to add a secret, and the gate output:
  [Secrets](../docs/guide/04-secrets.md).
  The read-write token of vault `homelab` was printed into a session log
  during the gate and rotated by the owner the same day.
- **Phase 5 (ingress): done 2026-11-15.** `https://<name>.lab.savdert.com`
  answers on the tailnet: Cilium announces 10.0.6.20 on layer 2 (pool
  10.0.6.20 to 10.0.6.29), Envoy Gateway 1.10.1 terminates TLS with a
  wildcard certificate that cert-manager v1.22.0 issues by DNS-01, and
  `mise run dns:apply` keeps the record `*.lab.savdert.com` in Cloudflare.
  Gateway API CRDs come from the Envoy Gateway chart (D34). The echo
  fixture was removed once Keycloak was served. How it works, how
  to expose a service, and the gate output: [Ingress](../docs/guide/05-ingress.md).
- **Phase 6 (storage): done 2026-11-16.** The data disk of each node is
  the Talos user volume `local-path-provisioner` (`/dev/sdb1`, XFS,
  `noexec`) at `/var/mnt/local-path-provisioner`; local-path-provisioner
  0.0.39 keeps volumes there and provides the default StorageClass
  `local-path` (D35). Volumes are bound to their node. How, and the gate
  output: [Storage](../docs/guide/06-storage.md).
- **Phase 7 (first database): done 2026-11-16; follow-up 6b closed 2026-11-19.** The
  operator, the plugin and cluster `postgres` are defined under
  `kubernetes/apps/cnpg-system/` and `kubernetes/apps/database/` (D36).
  The bucket refuses bulk deletes (`MissingContentMD5`); Barman 3.20.1
  falls back to single deletes, which work, including a retention delete
  with `REDUNDANCY 2` (gate step 6a, D37). How, and the gate output:
  [Database](../docs/guide/07-database.md). Follow-up 6b closed on
  2026-11-19 on archive generation 2; retention is `7d`. Every backup
  runs on the primary (D48). The bucket-limited
  key is in vault `homelab-cluster` as `object-storage` (checked
  2026-11-15, see [Architecture](../docs/architecture.md), "Secrets").
- **Phase 8 (first application, Keycloak): done 2026-11-17.** The
  Keycloak Operator 26.8.4 (since 2026-12-22) from `keycloak-k8s-resources` at the tag (a Flux
  `GitRepository`; CRDs never pruned), cluster `keycloak-db` (two
  instances, backups to `cnpg/keycloak-db/`) and Keycloak at
  `https://keycloak.lab.savdert.com`, all in namespace `keycloak` under
  the restricted pod security level (D38, D39, D40). The bootstrap admin
  is item `keycloak` in vault `homelab-cluster`; Keycloak shows it as a
  temporary admin, which is kept until realms are kept in Git. How, and
  the gate output: [Keycloak](../docs/guide/08-keycloak.md).
- **Phase 9 (start page): done 2026-11-17.** Homepage v2.11.0 at
  `https://home.lab.savdert.com` in namespace `homepage` (restricted, read-only
  root file system), signed in by its own OIDC against Keycloak realm
  `lab`, which a `KeycloakRealmImport` creates with client `homepage` and
  user `owner` (D41; items `homepage` and `keycloak-lab-user` in vault
  `homelab-cluster`). Applications appear on the page from annotations on
  their `HTTPRoute`. How, and the gate output:
  [Homepage](../docs/guide/09-homepage.md).
- **Phase 10 (monitoring): done 2026-11-17.** victoria-metrics-k8s-stack
  0.101.0 as release `vm` in namespace `observability` (privileged, for
  node-exporter): VMSingle (30 days, 20 GiB), VMAgent, vmalert (with
  Alertmanager since phase 12, D47), kube-state-metrics, node-exporter, and Grafana at
  `https://grafana.lab.savdert.com` with its own OIDC against realm `lab`,
  client `grafana` (D42, D43; item `grafana`). Every CloudNativePG cluster
  is scraped through one `VMPodScrape`. The tool used 933 MiB after start
  and 1310 MiB seven hours later. How, and the gate output:
  [Monitoring](../docs/guide/10-monitoring.md).
- Checked and working on 2026-11-15: the Proxmox token (four permission
  paths), the Cloudflare token (zone `savdert.com` only, DNS write), the
  bucket `homelab` (upload, conditional write, delete), write access to
  vault `homelab` and `homelab-cluster`.
- **Phase 11 (rebuild and restore drill): done 2026-11-17.** VMs 201 to
  203 destroyed and rebuilt from Git in 20 minutes; both clusters
  recovered from generation 1 and archive to `postgres-g2` and
  `keycloak-db-g2` (D45). Marker row, realm `lab` with its users and
  clients came back; Cilium was adopted without a restart (D33). The next
  rebuild moves each to its next generation in one pull request merged
  after the destroy ([Rebuild](../docs/guide/11-rebuild.md)).
- **ExternalSecrets refresh once a day (D49), 2026-11-25.** A fix asked
  by the owner while phase 12 was open, made from the perp-live session:
  the 1Password account (individual plan) has 1,000 service-account
  requests a day shared by every service account, and the 8
  ExternalSecrets at `refreshInterval: 1h` used about 1,056 of them
  (44 measured in one hourly refresh, x 24). This change sets all to `24h`; a new ExternalSecret stays at 24h
  and counts its fields x 2 against the budget. A changed value: annotate
  `external-secrets.io/force-sync` ([Secrets](../docs/guide/04-secrets.md)).
- **Phase 12 (alert delivery and dead man's switch): done 2026-12-02.**
  The chart's Alertmanager (v0.35.0, one replica) takes its whole
  configuration from item `alertmanager` through an ExternalSecret;
  every alert above severity `info` goes to the owner's Telegram chat
  through the lab's bot `@homelab_846_bot`; `Watchdog` pings check
  `homelab-watchdog` on the owner's healthchecks.io account, which alarms
  by email and Bark after ten minutes of silence; `NoFreshSamples` covers
  vmagent (D47). Found on the way: backups on an idle replica were not
  restorable, fixed with `spec.backup.target: primary` (D48). How, and
  the gate output: [Alerting](../docs/guide/12-alerting.md).
- **Phase 13 (backup and database alerts): done 2026-12-03.** VMRule
  `cnpg-rules` alerts on a missing or failed backup, failing or piling
  WAL archiving, and fewer ready instances or streaming replicas than a
  Cluster declares; kube-state-metrics reads `spec.instances` from the
  Cluster objects; `mise run lint:alerts` unit-tests the rules with
  vmalert-tool (D50). Each live alert was provoked on a throwaway cluster
  with a made-up key and reached Telegram. How, and the gate output:
  [Backup alerts](../docs/guide/13-backup-alerts.md).
- **Phase 15 (logs): done 2026-12-04.** vlagent on every node sends pod
  logs to VictoriaLogs (one replica, 10 GiB on local-path), searchable
  in Grafana through datasource `VictoriaLogs`. PostgreSQL lines carry
  their text as the message and the CloudNativePG pod labels as fields
  (#78). Budget D51 (logs pods under 512 MiB, `observability` under
  2560 MiB, logs CPU under 0.2); retention 7 days, at most 8 GiB, from
  one measured day of about 36,000 lines and 3.9 MB (D52). How, and the
  gate output: [Logs](../docs/guide/15-logs.md).
- **Phase 16 (control plane metrics): done 2026-12-04.** etcd (plain
  HTTP 2381), scheduler (10259) and controller manager (10257) listen on
  every node through `talos/patches/controlplane.yaml`, rolled out one
  node and one reboot at a time; vmagent scrapes them through Endpoints
  with the node addresses; their rule groups and dashboards are on,
  except the scheduler's latency recordings (D53). How, and the gate
  output: [Control plane](../docs/guide/16-control-plane.md).
- **Phase 17 (obenhub reader): done 2026-12-06.** Namespace `obenhub`
  (restricted), managed role `obenhub_monitor` (`pg_monitor`, limit 10) on
  `database/postgres` and `keycloak/keycloak-db`, one item
  `obenhub-monitor` delivered by three ExternalSecrets (D55). A pod in
  `obenhub` read `pg_stat_database` on both clusters with `ssl` on and saw
  no tables; no database pod restarted; TCP to `10.0.0.11:64318` was open
  and obenhub's Collector delivers metrics for both clusters. How, and the
  gate output: [obenhub reader](../docs/guide/17-obenhub-reader.md).

- **Maintenance of 2026-12-22**, between phases. Renovate had opened no
  update pull request since 2026-11-15; fixed (D57, #90). Updated: Cilium
  1.20.6, Envoy Gateway 1.10.1, cert-manager 1.22.0, Keycloak 26.8.4
  (security), Homepage 2.10.0, local-path-provisioner 0.0.39,
  VictoriaLogs and its collector, the CloudNativePG dashboard and the
  GitHub Actions (#92 to #100). Then Talos 1.14.8 and Kubernetes 1.36.8,
  the first real run of `upgrade-k8s` ([Upgrade Talos and
  Kubernetes](../docs/upgrades/kubernetes.md)). The Proxmox host had rebooted on 2026-12-21
  and left most pods on k8s-3 (D56); pods without a volume were spread by
  deleting them.

  The Flux upgrade drill followed the same day: flux-operator 0.65.0
  (#103), then Flux 2.10.2 (#104). Checked: `flux check` passes, every
  Kustomization and HelmRelease is Ready, and of 62 pods only the
  operator's and the four controllers' were replaced.
  The operator installs Flux from manifests in its own image, so to go
  back, return Flux to 2.10.0 first, wait until the FluxInstance is Ready,
  then return the operator to 0.62.1, which ends at 2.10.0. If the Flux
  controllers cannot apply that revert themselves, apply the reverted
  `fluxinstance.yaml` by hand with `kubectl apply --server-side
  --force-conflicts`; the operator does the rest (not tested).

  Then PostgreSQL 18.7, cluster `postgres` first and `keycloak-db` after
  it, in place, each after a fresh backup; the backup of `postgres` was
  restored on 18.7 beforehand into a temporary cluster. Neither cluster
  has a GIN or GiST index or an index on `bpchar`, and `pg_dump` read
  every table (TOAST), so nothing needed `REINDEX`.
  Procedure and times: [Upgrade PostgreSQL](../docs/upgrades/postgresql.md).

  Last, the kubelets delete unused images from 70 percent disk use (D58),
  because k8s-1 had reached DiskPressure during the day.

  Then CloudNativePG 1.31.0 (chart 0.30.0, #111), which replaced the pods
  of both clusters once. Reverting it needs a ServiceAccount patched by
  hand. Procedure, times and the way back: [Upgrade
  CloudNativePG](../docs/upgrades/cloudnative-pg.md).

  Then External Secrets 3.0.0, rehearsed on kind in both directions with the
  `fake` provider: no Secret was rewritten and nothing was read again before
  its refresh time. The same in the lab (#114); a forced sync of `homepage`
  then proved the 1Password path. To go back, revert the pull request. The
  request budget of D49 was measured on 2.15.0.

  Then victoria-metrics-k8s-stack 0.101.0 (VictoriaMetrics 1.159.0) and the
  VictoriaLogs datasource 0.36.1. The chart no longer brings 22 default
  dashboards (`k8s-resources-*`, `nodes` and others); one comes back with
  `defaultDashboards.dashboards.<name>.enabled: true`. Data written since
  then may not be searchable by 0.98.1: going back means restoring the
  backup taken before it ([Monitoring](../docs/guide/10-monitoring.md), "Back up
  and restore the metrics").

- **Maintenance of 2026-12-24**, between phases. Talos 1.14.9 (#117), a
  patch with a kernel security fix, on k8s-2, k8s-3 and k8s-1 in that order,
  each after the checks of the guide; the dev tools (#118) and the Proxmox
  provider 0.127.0 (#121, plan: no changes). Renovate keeps kubectl below
  1.38 while the cluster is on 1.36 (#122). The metrics backup taken before
  VictoriaMetrics 0.101 (claim `vm-backup`) was deleted on the owner's word
  after they had signed in to Grafana; going back to 0.98.1 now loses the metrics.

  Left open:
  - mise-action 5.7.0 (#120) from 2026-12-26 23:46 UTC: it waits for the
    three days of D57. Homepage 2.11.0 (#119) was merged on 2026-12-25.
  - Talos 1.15 is an upgrade drill. 1.15.0 came out on 2026-12-23 and moves
    the kernel from 6.18 to 7.3; no statement was found that Cilium 1.20.6
    runs on it. The owner agreed on 2026-12-25 to wait for 1.15.1.
  - PostgreSQL 19 for `keycloak-db` waits until Keycloak supports it (up to
    18 on 2026-12-24); a Renovate rule holds it on 18 (D59).
  - Kubernetes 1.37 waits for a stable Cilium release that lists it; on
    2026-12-24 only the pre-release 1.21.0-pre.5 did.

- **Phase 18 (PostgreSQL 19 for cluster `postgres`): done 2026-12-25.**
  18.7 to 19.0 in place (#125, D59), about 4 min 50 s without the database.
  The cluster archives to `postgres-g3`; `postgres-g2` stays as the restore
  point of 18 and may be deleted only with the owner's approval. The next
  rebuild of `postgres` goes from generation 3 to 4, of `keycloak-db` from
  2 to 3. How, and the gate output:
  [PostgreSQL, major version](../docs/upgrades/postgresql-major.md).

- **Review of the whole project, 2026-12-25.** The report is on the box
  only (`research/_work/review-2026-12-25/REVIEW.md`, not in Git). Picked up
  so far: secret scanning and push protection are on for this repository;
  the recovery sources name the archives in use (D45) and the lab's alert
  rule has its own Kustomization, both of which a rebuild from Git needs;
  the nodes have a higher CPU weight since 06:12 UTC that day, applied
  without a restart (D60; steal was 23 to 27 percent in the hour before); the owner approved a [monthly
  maintenance](../docs/maintenance.md) round. The three VMs were stopped and
  started one by one that day, for the QEMU of the owner's Proxmox update
  ([Nodes](../docs/guide/01-nodes.md), "Day-two tasks"). The January items follow:
  guard rails (D62), what `check` proves (D63) and the rules (D64) are done;
  next is the documentation. Its other items for the owner are in the report.
- **Phase 19 (platform alerts): done 2026-12-25.** A Flux, External Secrets
  or cert-manager object that is not Ready for 20 minutes, or a certificate
  a day late with its renewal, reaches Telegram (D61). Gate 5 was left out on
  the owner's word: nothing reports a failing Telegram delivery. How, and the
  gate output: [Platform alerts](../docs/guide/19-platform-alerts.md).

## What was tested during planning

These results are the basis of decisions D03 to D05. They were produced with
raw API calls, not with OpenTofu.

- A token with the rights in [Host](../docs/host.md) can create, resize, start, stop
  and destroy a VM in pool `homelab` and is refused outside it.
- A VM created from `talos-v1.14.6-nocloud-amd64.qcow2` with
  `ipconfig0=ip=<address>/24,gw=<gateway>` and `nameserver=1.1.1.1` came up
  in maintenance mode at that address within two minutes.
  `talosctl get disks --insecure` and `talosctl version --insecure` both
  answered. The test ran on the first subnet (10.0.1.0/24) before the VNet
  was moved to 10.0.6.0/24.
- The agent box (10.0.0.11) reaches the lab subnet through the host. Applying
  SDN changes did not interrupt `vnet0`.
- The parameters of that test VM, for reference when writing `infra/`:
  `machine=q35`, `bios=ovmf`, `efidisk0=local-zfs:1,efitype=4m,pre-enrolled-keys=0`,
  `scsihw=virtio-scsi-pci`,
  `scsi0=local-zfs:0,import-from=local:import/<image>,discard=on,ssd=1`,
  `net0=virtio,bridge=k8s`, `ide2=local-zfs:cloudinit`, `agent=enabled=1`,
  `cpu=host`, then a resize of `scsi0` to 20G.

## Verified in this repository

- The phase 0 gate, on 2026-11-15: output in
  [Repository](../docs/guide/00-repository.md), "Check".
- The deny rules in `.claude/settings.json` take effect: after the file was
  written, the session reported the agents `general-purpose`, `Explore`,
  `Plan` and `claude` as no longer available.
- The project agents `researcher` and `auditor` were used in phase 0 and
  returned usable results; `executor` and `grunt` have been used since.
- Phase 1 proofs, on 2026-11-15: the `s3` backend lock refuses a second
  run (HTTP 412) with `skip_s3_checksum` alone; the stored state is an
  encrypted envelope; a fresh clone plans no changes. Details in
  [Nodes](../docs/guide/01-nodes.md), "Check".
- The QEMU guest agent answers in maintenance mode (Proxmox
  `agent/network-get-interfaces` on all three VMs).
- Phase 2 proofs, on 2026-11-15: the `nocloud` image keeps its address
  and hostname after the configuration is applied and after an upgrade;
  the virtual IP moves on a clean reboot with no failed request and on a
  hard stop of its holder after about 61 seconds; workload isolation does
  not keep pods off control planes; `talosctl upgrade` to the same
  version with the factory installer works. Details in
  [Cluster](../docs/guide/02-cluster.md), "Check".
- Phase 3 proofs, on 2026-11-15: a Flux Helm upgrade of `cilium` with
  unchanged inputs replaces no pod once D33 is in force; a merged value
  change reaches the cluster in seconds with nothing run by hand. Details
  in [Flux](../docs/guide/03-flux.md), "Check". Renovate lists the flux-operator
  chart and `fluxcd/flux2` in `fluxinstance.yaml` in issue #6.
- Phase 5 proofs, on 2026-11-15: the address moved to another node on a
  clean reboot of its holder with no failed request; the owner's Mac
  reached the lab over the tailnet with a valid certificate, and resolved
  the public record with a private address without a DNS override (with
  Tailscale off: `curl` exit 28, not 6). Details in
  [Ingress](../docs/guide/05-ingress.md), "Check".
- Phase 6 proof, on 2026-11-16: a volume kept its data across a reboot of
  its node (k8s-3), and deleting the claim removed the PV and its
  directory. The same reboot left 45 failed cilium-operator pods
  (`NodeShutdown`), removed by hand; see [Storage](../docs/guide/06-storage.md),
  "When it goes wrong".
- Phase 7 proofs, on 2026-11-16: point-in-time recovery to a time between
  two inserts; a drain of the primary's node promoted a replica and
  `postgres-rw` answered again after about 12 seconds, and after the
  uncordon the drained instance came back on its own node (where its
  local-path volume is; its state during the drain was not recorded); the
  bucket accepts retention deletes through Barman's
  per-object fallback (D37). Details in [Database](../docs/guide/07-database.md),
  "Check".
- Phase 7 follow-up 6b, on 2026-11-19: the plugin's own retention removed
  the first backups of archive generation 2 and their WAL and left
  generation 1 alone ([Database](../docs/guide/07-database.md), "Check", step 6);
  retention is back to `7d`.
- `kubectl` 1.37.2 against the 1.36.6 cluster: one minor of skew, used
  for the whole gate without problems.

## Waiting on the owner

| Needed for | What | State |
|---|---|---|
| Phase 7 | An access key limited to bucket `homelab`, in vault `homelab-cluster` as `object-storage` | done 2026-11-15 |
| Phase 8 | The name of the first application | done 2026-11-16: Keycloak |
| Next phase | Which comes first: the start page or monitoring | done 2026-11-17: the start page (D41) |
| Phase 9 | Login method, realm user name, 1Password items | done 2026-11-17: Homepage OIDC, user `owner`, items approved |
| Phase 10 | Nothing; the owner left the tool and the login to the architect (D42, D43) | done 2026-11-17 |
| Phase 12 | A Telegram bot of the lab's own, and one message to it | done 2026-11-19: `@homelab_846_bot`, item `telegram-bot-homelab` in vault `homelab` |

Everything else the earlier phases need is in place.

### Tailscale

Done on 2026-11-15 and read back with the read-only client in
`op://dotfiles/tailscale-oauth-readonly`: the subnet router advertises and
has enabled 10.0.6.0/24, and the policy lets tailnet members reach it. The
owner's laptop reached 10.0.6.1 over the tailnet on 2026-11-15 (`ping`, no
loss, about 95 ms).

## Reviews of the design

Two external reads were made before the first commit, on 2026-11-15, and
every finding was checked against the files or by a test before it was
accepted:

- the audit of the first commit (internal auditor and Gemini 4 Hydrogen):
  it replaced the shell version of the host script with
  `infra/host/prepare.py` and tightened the gates;
- a design review by Gemini 4 Argon: it led to D25 (a separate vault for
  the cluster), D26 (Cilium rollout settings), D27 (database parameters),
  the pod security label in phase 6 and several gate changes. Its proposal
  to replace Envoy Gateway with Cilium's Gateway API was not taken; the
  reason is in D21.
