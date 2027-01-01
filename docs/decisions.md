# Decisions

Settled design decisions, newest last. Each record gives the choice, what it
was chosen over, the reason and the evidence. Evidence labels:

- **tested**: run against this host on the date given;
- **docs**: read in the project's current documentation;
- **reference**: seen in onedr0p/home-ops, buroa/home-ops (formerly
  k8s-gitops) or onedr0p/cluster-template;
- **judgment**: the architect's reasoning, no external proof.

New decisions are appended with the next number. A decision is changed only
by a new record that names the one it replaces; the heading of the older
record then says so.

## Index by topic

"Changed later" repeats the note in the heading of the record. A new record
gets a line here in the same pull request.

| Topic | Record | Choice | Changed later |
|---|---|---|---|
| Nodes and Talos | [D01](#d01-node-os-talos-linux-three-nodes-each-control-plane-and-worker) | Node OS: Talos Linux, three nodes, each control plane and worker |  |
|  | [D02](#d02-vm-provisioning-opentofu-with-bpgproxmox-not-terraform) | VM provisioning: OpenTofu with bpg/proxmox, not Terraform |  |
|  | [D03](#d03-proxmox-access-a-token-confined-to-pool-homelab) | Proxmox access: a token confined to pool `homelab` |  |
|  | [D05](#d05-node-image-image-factory-nocloud-qcow2-addresses-from-cloud-init) | Node image: Image Factory `nocloud` qcow2, addresses from cloud-init |  |
|  | [D06](#d06-machine-configuration-talosctl-patches-secrets-from-1password-shape-of-the-secrets-changed-by-d30) | Machine configuration: talosctl patches, secrets from 1Password | shape of the secrets changed by D30 |
|  | [D07](#d07-api-endpoint-talos-layer-2-virtual-ip-100610) | API endpoint: Talos layer-2 virtual IP 10.0.6.10 |  |
|  | [D20](#d20-node-size-2-vcpu-8-gib-20-gib-system-disk-100-gib-data-disk) | Node size: 2 vCPU, 8 GiB, 20 GiB system disk, 100 GiB data disk |  |
|  | [D28](#d28-node-vms-carry-no-proxmox-tags) | Node VMs carry no Proxmox tags |  |
|  | [D29](#d29-kubernetes-version-136-the-newest-minor-both-talos-and-cilium-list) | Kubernetes version: 1.36, the newest minor both Talos and Cilium list |  |
|  | [D30](#d30-talos-and-kubernetes-credentials-are-regenerated-not-stored) | Talos and Kubernetes credentials are regenerated, not stored |  |
|  | [D31](#d31-installer-image-the-nocloud-installer-of-the-node-schematic) | Installer image: the `nocloud` installer of the node schematic |  |
|  | [D58](#d58-kubelet-delete-unused-images-from-70-percent-disk-use) | Kubelet: delete unused images from 70 percent disk use |  |
|  | [D60](#d60-cpu-weight-300-for-the-lab-nodes-and-no-reboots-by-the-provider) | CPU weight 300 for the lab nodes, and no reboots by the provider |  |
| Network and ingress | [D04](#d04-network-a-dedicated-sdn-vnet-k8s-1006024) | Network: a dedicated SDN VNet `k8s`, 10.0.6.0/24 |  |
|  | [D08](#d08-cni-cilium-replacing-kube-proxy-installed-during-bootstrap) | CNI: Cilium replacing kube-proxy, installed during bootstrap |  |
|  | [D12](#d12-ingress-envoy-gateway-behind-the-tailscale-operator-replaced-by-d21) | Ingress: Envoy Gateway behind the Tailscale operator | replaced by D21 |
|  | [D13](#d13-tls-and-names-cert-manager-wildcard-for-labsavdertcom-record-target-changed-by-d21) | TLS and names: cert-manager wildcard for `*.lab.savdert.com` | record target changed by D21 |
|  | [D21](#d21-ingress-envoy-gateway-on-a-cilium-announced-address-reached-through-the-existing-tailscale-subnet-router) | Ingress: Envoy Gateway on a Cilium-announced address, reached through the existing Tailscale subnet router |  |
|  | [D26](#d26-cilium-settings-fixed-from-the-first-install) | Cilium settings fixed from the first install |  |
|  | [D34](#d34-gateway-api-crds-from-the-envoy-gateway-chart-upgraded-with-it-certificates-are-explicit) | Gateway API CRDs: from the Envoy Gateway chart, upgraded with it; certificates are explicit |  |
|  | [D69](#d69-pods-are-denied-the-private-network-of-the-host-the-tailnet-and-four-ports-everywhere-the-rest-stays-open) | Pods are denied the private network of the host, the tailnet and four ports everywhere; the rest stays open |  |
|  | [D75](#d75-if-one-service-ever-has-to-be-public-a-plan-nothing-is-built) | If one service ever has to be public: a plan, nothing is built |  |
| Flux and charts | [D09](#d09-bootstrap-cilium-then-flux-operator-then-a-fluxinstance) | Bootstrap: Cilium, then Flux Operator, then a FluxInstance |  |
|  | [D10](#d10-gitops-flux-from-the-public-repository-polling) | GitOps: Flux from the public repository, polling |  |
|  | [D32](#d32-flux-layout-a-plain-fluxinstance-at-an-exact-version-values-kept-in-a-values-file-where-values-live-changed-by-d44) | Flux layout: a plain FluxInstance at an exact version, values kept in a values file | where values live changed by D44 |
|  | [D33](#d33-chart-versions-helm-controller-does-not-append-the-artifact-digest) | Chart versions: helm-controller does not append the artifact digest |  |
|  | [D62](#d62-guard-rails-volumes-are-not-pruned-failed-releases-retry-fewer-readers-of-secrets) | Guard rails: volumes are not pruned, failed releases retry, fewer readers of Secrets |  |
|  | [D70](#d70-charts-are-pinned-by-digest-next-to-the-tag) | Charts are pinned by digest, next to the tag |  |
| Secrets and access | [D11](#d11-secrets-external-secrets-operator-1password-sdk-provider-vault-changed-by-d25) | Secrets: External Secrets Operator, 1Password SDK provider | vault changed by D25 |
|  | [D25](#d25-vaults-the-cluster-reads-its-own-vault-with-a-read-only-account) | Vaults: the cluster reads its own vault with a read-only account |  |
|  | [D49](#d49-externalsecrets-refresh-once-a-day-the-1password-request-budget) | ExternalSecrets refresh once a day: the 1Password request budget |  |
|  | [D66](#d66-agents-read-with-their-own-credentials-the-owner-keeps-the-administrator-files) | Agents read with their own credentials; the owner keeps the administrator files |  |
|  | [D71](#d71-the-secret-store-serves-a-list-of-namespaces) | The secret store serves a list of namespaces |  |
|  | [D76](#d76-the-web-interface-of-the-flux-operator-is-off) | The web interface of the Flux Operator is off |  |
| Storage and state | [D14](#d14-storage-local-path-provisioner-on-a-second-virtual-disk) | Storage: local-path-provisioner on a second virtual disk |  |
|  | [D24](#d24-object-storage-one-bucket-homelab-a-prefix-per-use-its-last-sentence-replaced-by-d54) | Object storage: one bucket `homelab`, a prefix per use | its last sentence replaced by D54 |
|  | [D35](#d35-storage-details-the-upstream-oci-chart-the-whole-data-disk-delete-on-release) | Storage details: the upstream OCI chart, the whole data disk, Delete on release |  |
|  | [D54](#d54-opentofu-state-a-key-of-its-own-for-bucket-homelab-and-object-versions-for-30-days) | OpenTofu state: a key of its own for bucket `homelab`, and object versions for 30 days |  |
|  | [D56](#d56-priority-for-pods-with-a-local-volume) | Priority for pods with a local volume |  |
| Databases | [D27](#d27-first-database-fixed-parameters-archive-name-changed-by-d45-backup-target-set-by-d48) | First database: fixed parameters | archive name changed by D45, backup target set by D48 |
|  | [D36](#d36-database-details-oci-charts-the-minimal-image-the-endpoint-from-a-secret) | Database details: OCI charts, the minimal image, the endpoint from a Secret |  |
|  | [D39](#d39-application-databases-one-cloudnativepg-cluster-per-application-availability-added-by-d44-archive-name-changed-by-d45) | Application databases: one CloudNativePG cluster per application | availability added by D44, archive name changed by D45 |
|  | [D59](#d59-postgresql-19-in-place-with-a-new-archive-generation) | PostgreSQL 19 in place, with a new archive generation |  |
|  | [D67](#d67-failure-drills-run-in-a-temporary-cluster-outside-flux) | Failure drills run in a temporary cluster outside Flux |  |
|  | [D68](#d68-what-the-first-failure-drills-decided-for-the-databases-service-level-extended-by-d74) | What the first failure drills decided for the databases | service level extended by D74 |
|  | [D73](#d73-the-operator-of-cloudnativepg-and-its-backup-plugin-run-twice) | The operator of CloudNativePG and its backup plugin run twice |  |
|  | [D74](#d74-postgres-replicates-synchronously-keycloak-db-does-not-service-level-for-a-lost-node) | `postgres` replicates synchronously, `keycloak-db` does not; service level for a lost node |  |
| Backups and rebuild | [D15](#d15-database-backup-cloudnativepg-barman-cloud-plugin-to-object-storage) | Database backup: CloudNativePG Barman Cloud Plugin to object storage |  |
|  | [D16](#d16-no-other-backups) | No other backups |  |
|  | [D37](#d37-gate-step-6-of-phase-7-is-split-the-retention-delete-closes-the-gate-the-plugins-own-run-is-a-follow-up) | Gate step 6 of phase 7 is split: the retention delete closes the gate, the plugin's own run is a follow-up |  |
|  | [D45](#d45-a-rebuilt-cluster-recovers-its-databases-and-archives-under-a-new-server-name-source-kept-current-since-2026-12-25) | A rebuilt cluster recovers its databases and archives under a new server name | source kept current since 2026-12-25 |
|  | [D48](#d48-backups-run-on-the-primary) | Backups run on the primary |  |
| Login and applications | [D38](#d38-identity-provider-keycloak-installed-by-its-own-operator) | Identity provider: Keycloak, installed by its own operator |  |
|  | [D40](#d40-keycloak-memory-1-gib-requested-2-gib-limit) | Keycloak memory: 1 GiB requested, 2 GiB limit |  |
|  | [D41](#d41-start-page-homepage-with-its-own-oidc-login-against-keycloak-realm-lab) | Start page: Homepage with its own OIDC login against Keycloak realm `lab` |  |
|  | [D43](#d43-grafana-login-grafanas-own-oidc-against-keycloak-realm-lab) | Grafana login: Grafana's own OIDC against Keycloak realm `lab` |  |
|  | [D72](#d72-ten-wrong-passwords-lock-a-keycloak-user-for-a-minute) | Ten wrong passwords lock a Keycloak user for a minute |  |
| Monitoring, alerts, logs | [D42](#d42-monitoring-victoria-metrics-k8s-stack-prometheus-format-scraping-otlp-later-one-sentence-of-its-reason-replaced-by-d46-the-etcd-scheduler-and-controller-manager-part-by-d53) | Monitoring: victoria-metrics-k8s-stack, Prometheus-format scraping, OTLP later | one sentence of its reason replaced by D46; the etcd, scheduler and controller manager part by D53 |
|  | [D46](#d46-monitoring-is-the-labs-own-obenhub-is-a-later-reader-not-a-dependency) | Monitoring is the lab's own; obenhub is a later reader, not a dependency |  |
|  | [D47](#d47-alert-delivery-alertmanager-from-the-chart-a-dead-mans-check-outside-default-rules-stay-unpinned) | Alert delivery: Alertmanager from the chart, a dead man's check outside, default rules stay unpinned |  |
|  | [D50](#d50-backup-and-database-alerts-series-labels-and-thresholds-its-gap-on-volume-fill-corrected-by-d64) | Backup and database alerts: series, labels and thresholds | its gap on volume fill corrected by D64 |
|  | [D51](#d51-logs-budget-512-mib-for-the-logs-pods-2560-mib-for-observability) | Logs budget: 512 MiB for the logs pods, 2560 MiB for observability |  |
|  | [D52](#d52-logs-retention-7-days-at-most-8-gib-on-the-10-gib-volume) | Logs retention: 7 days, at most 8 GiB, on the 10 GiB volume |  |
|  | [D53](#d53-control-plane-metrics-etcd-on-an-open-plain-http-port-scheduler-and-controller-manager-on-all-addresses) | Control plane metrics: etcd on an open plain-HTTP port, scheduler and controller manager on all addresses |  |
|  | [D55](#d55-obenhub-reader-a-role-per-cluster-one-password-no-network-policy-network-policy-changed-by-d69) | obenhub reader: a role per cluster, one password, no network policy | network policy changed by D69 |
|  | [D61](#d61-platform-alerts-from-kube-state-metrics-and-a-short-telegram-message) | Platform alerts from kube-state-metrics, and a short Telegram message |  |
| Updates, CI and ways of working | [D17](#d17-upgrades-by-hand-with-talosctl-version-bumps-proposed-by-renovate) | Upgrades: by hand with talosctl, version bumps proposed by Renovate |  |
|  | [D18](#d18-documentation-site-markdown-in-docs-built-with-zensical) | Documentation site: Markdown in `docs/`, built with Zensical |  |
|  | [D19](#d19-agents-opus-architect-sonnet-implementers-haiku-for-mechanical-work-architect-pinned-by-d65) | Agents: Opus architect, Sonnet implementers, Haiku for mechanical work | architect pinned by D65 |
|  | [D22](#d22-change-flow-short-branches-squash-merged-pull-requests-releases-by-release-please-what-a-release-marks-changed-by-d64) | Change flow: short branches, squash-merged pull requests, releases by release-please | what a release marks changed by D64 |
|  | [D23](#d23-dependency-updates-renovate-proposes-the-architect-triages-schedule-and-release-age-changed-by-d57-who-merges-what-d64) | Dependency updates: Renovate proposes, the architect triages | schedule and release age changed by D57; who merges what: D64 |
|  | [D44](#d44-review-follow-ups-of-2026-11-17-additions-to-d23-d32-and-d39-its-part-on-d23-is-in-the-table-of-d64) | Review follow-ups of 2026-11-17: additions to D23, D32 and D39 | its part on D23 is in the table of D64 |
|  | [D57](#d57-renovate-no-release-age-for-ghcr-quay-and-talos-all-of-monday-who-merges-what-d64) | Renovate: no release age for GHCR, Quay and Talos, all of Monday | who merges what: D64 |
|  | [D63](#d63-what-a-green-check-proves-schemas-talos-config-secrets-tool-checksums) | What a green `check` proves: schemas, Talos config, secrets, tool checksums |  |
|  | [D64](#d64-rules-brought-in-line-with-practice-who-merges-what-releases-one-correction) | Rules brought in line with practice: who merges what, releases, one correction |  |
|  | [D65](#d65-agent-limits-a-hook-against-plain-mistakes-and-a-pinned-architect) | Agent limits: a hook against plain mistakes, and a pinned architect |  |

## D01 Node OS: Talos Linux, three nodes, each control plane and worker

Over: a kubeadm or k3s cluster on a general-purpose distribution.
Reason: immutable, API-driven nodes make upgrades and rebuilds repeatable.
Three nodes on one host give no redundancy; they exist to practise upgrades,
drains and quorum. Evidence: owner's choice, 2026-11-14.

## D02 VM provisioning: OpenTofu with bpg/proxmox, not Terraform

Reason: OpenTofu has client-side state encryption; Terraform has only
server-side options, and its state holds secrets in plain text. State has to
live off a disposable workstation, so encryption decides it. Licence is not
the reason: the BUSL permits private use. Cost: bpg/proxmox supports
OpenTofu but does not exercise it in CI. Evidence: docs (opentofu.org state
encryption; bpg provider index), 2026-11-14.

## D03 Proxmox access: a token confined to pool `homelab`

Over: the administrator token. Role `HomelabVM` on `/pool/homelab` (which
contains storage `local-zfs`), `PVESDNUser` on `/sdn/zones/localnat/k8s`,
`HomelabImageRead` (Datastore.Audit) on `/storage/local`. Evidence: tested
2026-11-15 with a throwaway VM: create with disk import, resize, start,
guest agent, stop and destroy all succeeded; reading, stopping and creating
guests outside the pool returned 403. Exact privileges: `docs/host.md`.

## D04 Network: a dedicated SDN VNet `k8s`, 10.0.6.0/24

Over: sharing `vnet0` (10.0.0.0/24) with the unrelated lab guests and the
agent box. Reason: a wrong virtual IP or address announcement must not be
able to disturb those guests, and the lab gets its own address plan.
Evidence: tested 2026-11-15: applying the SDN change lost 0 of 150 pings on
`vnet0` (twice); the box reaches the new subnet through the host gateway.
The subnet was first created as 10.0.1.0/24 and moved to 10.0.6.0/24 at the
owner's request the same day; the node test in D05 ran on the first one.

## D05 Node image: Image Factory `nocloud` qcow2, addresses from cloud-init

Over: the metal ISO from the Talos Proxmox guide. Reason: nodes come up at
known static addresses on first boot without DHCP discovery, snippets or
SSH to the host. Schematic: `siderolabs/qemu-guest-agent` only. Evidence:
tested 2026-11-15 with Talos v1.14.6: the VM answered
`talosctl get disks --insecure` at the address set in `ipconfig0`; the
install disk is `/dev/sda`. Not yet tested: applying a machine config and
upgrading on this image (phase 2).

## D06 Machine configuration: talosctl patches, secrets from 1Password (shape of the secrets changed by D30)

Over: talhelper (archived 2026-08-26), the siderolabs/talos OpenTofu
provider (cluster secrets land in state; open upgrade issues), Omni. Plain
YAML patch files with `op://` references, rendered by `op inject` and merged
with `talosctl machineconfig patch`. No template engine: three identical
nodes do not need one. Evidence: reference (both home-ops repositories use
this shape with a template engine on top), docs.

## D07 API endpoint: Talos layer-2 virtual IP 10.0.6.10

Over: a DNS name or an external load balancer. Reason: documented Talos
feature for control planes on one layer-2 segment; no extra component.
Evidence: docs (Layer2VIPConfig, Talos v1.14 reference). Not yet tested.

## D08 CNI: Cilium replacing kube-proxy, installed during bootstrap

Reason: Talos nodes do not become Ready without a CNI, so Cilium cannot wait
for Flux. Talos v1.14 form: delete the `KubeFlannelCNIConfig` document and
set `KubeProxyConfig` `enabled: false`. Evidence: docs (Talos Cilium guide),
reference (cluster-template uses exactly this pair).

## D09 Bootstrap: Cilium, then Flux Operator, then a FluxInstance

Over: the longer bootstrap lists of the reference repositories (CoreDNS,
Spegel, cert-manager, External Secrets). Everything else is installed by
Flux. CoreDNS stays the one Talos deploys. Bootstrap is a set of mise tasks.
The chart version and values Cilium is bootstrapped with live in
`kubernetes/apps/kube-system/cilium/app/`, created in phase 2 because
phase 2 uses them. Phase 3 points Flux at the same files, so Flux adopts
the release instead of reinstalling it. Evidence: reference (home-ops bootstrap README), judgment
for the shorter list.

## D10 GitOps: Flux from the public repository, polling

No Git credential (the repository is public) and no webhook receiver (the
cluster is not reachable from the internet). Evidence: docs (Flux
GitRepository: `secretRef` optional for public repositories).

## D11 Secrets: External Secrets Operator, 1Password SDK provider (vault changed by D25)

Over: 1Password Connect, which the External Secrets documentation marks as
superseded. One `ClusterSecretStore` on vault `homelab`, authenticated by
that vault's own service account. The service-account token is the single
secret applied by hand at bootstrap. Evidence: docs, reference (buroa).

## D12 Ingress: Envoy Gateway behind the Tailscale operator (replaced by D21)

The Envoy proxy Service is `type: LoadBalancer` with
`loadBalancerClass: tailscale`; nothing is exposed on the public address.
Over: Tailscale Ingress class (bypasses Gateway API), Cilium Gateway API
(would drop a component, but the Tailscale guide and both reference
repositories use Envoy Gateway), a subnet router. Evidence: docs (Tailscale
"bring your own Gateway API" guide). The operator has no native Gateway API
support.

## D13 TLS and names: cert-manager wildcard for `*.lab.savdert.com` (record target changed by D21)

DNS-01 through Cloudflare. One public wildcard A record points at the
tailnet address of the gateway, so no internal resolver or ExternalDNS is
needed. Over: `ts.net` certificates (one name per device), split DNS with an
internal resolver (the Tailscale guide's way; more components). Cost: a
tailnet address is visible in public DNS; it is not routable from outside.
Evidence: docs for cert-manager and Envoy Gateway; the public record
pointing at a tailnet address is judgment and is proven in phase 5.

## D14 Storage: local-path-provisioner on a second virtual disk

A Talos `UserVolumeConfig` on `/dev/sdb`, mounted under `/var/mnt`. Over:
proxmox-csi-plugin (volumes can move between nodes, but it puts a Proxmox
credential with disk-allocation rights inside the cluster, next to
unrelated guests), ZFS or LVM inside the VM, democratic-csi over SSH.
Consequence: volumes are bound to a node. CloudNativePG is designed for
this (one instance per node, switchover on drain). A single-replica
application waits for its node to return. No CSI snapshots. Evidence: docs
(Sidero local storage guide), judgment.

## D15 Database backup: CloudNativePG Barman Cloud Plugin to object storage

Kept because backup and point-in-time recovery drills are a purpose of the
lab, not because the data matters: this is a lab and losing it is
acceptable to the owner. Over: in-tree `barmanObjectStore` (deprecated,
removal announced for 1.32), volume snapshots (not available with D14), an
object store inside the cluster (one more component, and a restore from the
same disks is a weaker drill). Target: an S3-compatible bucket outside the
host. Evidence: docs (CloudNativePG backup page, plugin documentation).

## D16 No other backups

No etcd snapshot schedule, no vzdump, no volume backup for applications. If
the cluster is lost it is rebuilt from this repository; application data in
it is disposable. An etcd snapshot and restore can be run once as a drill;
it is not a standing job. Evidence: owner's statement, 2026-11-15. For the
record: the host's ZFS pool is a two-disk stripe and has no backup jobs.

## D17 Upgrades: by hand with talosctl, version bumps proposed by Renovate

`talosctl upgrade` and `talosctl upgrade-k8s` as mise tasks. Over: an
upgrade controller (tuppr). Reason: practising upgrades is a purpose of the
lab; a controller hides the procedure. Renovate runs as the hosted GitHub
app. Evidence: docs, reference (home-ops keeps manual tasks as well).

## D18 Documentation site: Markdown in `docs/`, built with Zensical

Published to GitHub Pages by a workflow. Over: MkDocs Material (maintenance
mode until 2027-05), Astro Starlight (needs a Node project and front matter
on every page), Docusaurus, mdBook. Zensical is the Material team's
successor and reads `mkdocs.yml`, so the content stays plain Markdown and
MkDocs Material remains a drop-in fallback. Evidence: `mise run docs:build`,
part of `check`.

## D19 Agents: Opus architect, Sonnet implementers, Haiku for mechanical work (architect pinned by D65)

Project agents in `.claude/agents/`. Reason and routing rules are in
`AGENTS.md`. Evidence: docs (Claude Code subagents; Anthropic's model
selection guidance, 2026-11-09): spec-driven work suits Sonnet, small
models suit work where a mistake is cheap to spot, judgment and edits that
depend on it stay on the main model.

## D20 Node size: 2 vCPU, 8 GiB, 20 GiB system disk, 100 GiB data disk

Host on 2026-11-15: 12 threads with a load average near 10, 126 GiB RAM
with 48 GiB free, 1.5 TiB free on the pool. CPU is the scarce resource, so
nodes start at 2 vCPU. Evidence: tested (host inventory through the API).

## D21 Ingress: Envoy Gateway on a Cilium-announced address, reached through the existing Tailscale subnet router

Replaces D12. The Proxmox host is already a Tailscale subnet router that
advertises 10.0.0.0/24, and the tailnet policy grants members access to
it. The lab subnet 10.0.6.0/24 is advertised the same
way since 2026-11-15. The Envoy proxy Service is a `LoadBalancer` whose address comes from a
Cilium LB-IPAM pool (10.0.6.20 to 10.0.6.29) and is announced on the VNet
with Cilium layer-2 announcements. The wildcard record `*.lab.savdert.com`
points at 10.0.6.20. Over: the Tailscale operator (an OAuth client with
write scopes stored in the cluster, extra tags, a proxy per Service, and an
open question about Cilium socket load balancing). Envoy Gateway is kept
over Cilium's built-in Gateway API although the original reason (the
Tailscale guide) is gone: both reference repositories run Envoy Gateway on
Cilium clusters, and its upgrades stay independent of CNI upgrades, which
this lab rehearses. The price is one controller and one proxy deployment.
Gains: no Tailscale
component or credential in the cluster, and the owner's devices also reach
the Kubernetes and Talos APIs. Cost: every tailnet member with the grant
reaches the whole subnet; the APIs have their own authentication. Guests on
`vnet0` can also reach the subnet through the host. Evidence: tested
2026-11-15 (policy and device routes read with the read-only Tailscale
client). Layer-2 announcement on the Proxmox bridge is proven in phase 5.

## D22 Change flow: short branches, squash-merged pull requests, releases by release-please (what a release marks changed by D64)

Modelled on the owner's obenhub repository. Every change is a short-lived
branch and a pull request, squash-merged; no direct pushes to `main` after
the first commit. The architect merges an ordinary pull request when the
required checks are green and the audit passed. release-please keeps one
release pull request open that accumulates the changelog; it is merged only
by the owner, when the architect reports that a phase is closed. Flux
follows `main`, not release tags: there is one cluster and it is where the
gates are proven, so it has to run what is on `main` before a release can
be declared. A release therefore marks a verified state; it does not deploy
anything. Over: one long pull request per phase (the cluster would run an
unmerged branch, or the gate would be proven only after the merge), Flux
following tags (same problem). Evidence: reference (obenhub `AGENTS.md`,
`CONTRIBUTING.md`), judgment.

## D23 Dependency updates: Renovate proposes, the architect triages (schedule and release age changed by D57; who merges what: D64)

At the start of every session and before closing a phase the architect
reads the Dependency Dashboard issue and the open Renovate pull requests.
It merges on its own: GitHub Actions digests, mise tools, documentation
tooling, and patch updates of charts and images, once checks are green,
and confirms the cluster is healthy afterwards. It prepares but does not
merge: Talos, Kubernetes, Cilium, Flux, CloudNativePG and PostgreSQL minor
or major updates. Those are upgrade drills; the owner decides when, and the
architect writes what changes and the procedure. Renovate configuration
problems (wrong grouping, missed files, noise) are fixed by the architect.
Evidence: owner's instruction 2026-11-15, reference (obenhub
`renovate.json` for schedule, release age and grouping).

## D24 Object storage: one bucket `homelab`, a prefix per use (its last sentence replaced by D54)

Oracle Object Storage through its S3-compatible endpoint, region
us-ashburn-1, path-style addressing. Prefixes: `tofu/` for OpenTofu state,
`cnpg/<cluster>/` for database backups. Evidence: tested 2026-11-15 with
aws-cli 2.40: upload and listing work; a conditional write
(`If-None-Match: *`) on an existing key returns 412, which is what
OpenTofu's `use_lockfile` relies on; a multi-object delete fails with the
client's default CRC32 checksum and succeeds with CRC32C. The last point
matters for backup retention in phase 7: a second test with
`AWS_REQUEST_CHECKSUM_CALCULATION=when_required`, the setting the
CloudNativePG plugin documents for S3-compatible stores, was refused in the
same way. Uploads and single-object deletes work with either setting. If
the plugin's retention cannot delete on this store, the fallback is fixed:
no retention policy in CloudNativePG and an Oracle lifecycle rule that
expires objects under `cnpg/` after 14 days. The access key currently in
1Password can read every bucket of the account, not only this one.

## D25 Vaults: the cluster reads its own vault with a read-only account

Changes D11. Vault `homelab` holds what builds the lab (the Proxmox token,
the state passphrase, the Talos cluster secrets) and its service account
can write. Giving that account to External Secrets would let any workload
that can create an `ExternalSecret` read the Proxmox token and the cluster
CA keys, which is what D14 avoided for storage. The cluster therefore gets
vault `homelab-cluster` with a separate read-only service account; only
`cloudflare-dns` and later the bucket-limited `object-storage` live there.
Evidence: judgment, prompted by the external design review of 2026-11-15.

## D26 Cilium settings fixed from the first install

`rollOutCiliumPods: true` and `operator.rollOutPods: true`, so that a
changed setting (LB IPAM and layer-2 announcements in phase 5) restarts
the agents without a manual step, and Hubble disabled until monitoring is
chosen in phase 9, so that no certificate regeneration changes the release
on every reconciliation. Evidence: judgment; the chart defaults behind it
(`rollOutCiliumPods: false`, Hubble certificates generated by Helm) come
from the external design review and are confirmed against the chart's
values in phase 2 before they are relied on.

## D27 First database: fixed parameters (archive name changed by D45, backup target set by D48)

Namespace `database`, cluster `postgres`, three instances with pod
anti-affinity across nodes, 10 GiB per instance on the default storage
class with WAL on the same volume, a daily base backup at 03:00 UTC and
continuous WAL archiving to `cnpg/postgres/`, retention 7 days (or the
fallback in D24). The PostgreSQL major version is the newest that the
current CloudNativePG release lists as supported. Evidence: judgment; sized
for 8 GiB nodes and a drill, not for data.

## D28 Node VMs carry no Proxmox tags

Changes the node table in [Architecture](architecture.md), which listed the
tags `homelab` and `talos`. Over: granting the token `VM.Config.Options` on
`/vms/201` to `/vms/203`, which would give it rights outside pool
`homelab` (D03); and adding the tags in a second apply, which a fresh
environment could not reproduce in one run. Reason: membership of pool
`homelab` already marks the lab's VMs; the tags were only a label.
Evidence: tested 2026-11-15 with the `tofu` token on Proxmox VE 9.2.26.
Creating VM 201 with `pool=homelab` and `tags=homelab;talos` was refused
with `403 Permission check failed (/vms/201, VM.Config.Options)`; the same
create without tags, and with each other option bpg/proxmox 0.122.0 sends,
succeeded; setting the tags on the existing VM afterwards also succeeded.
Inferred, not read in the Proxmox source: at creation Proxmox checks the
tag right on `/vms/<id>` before the VM is a pool member, so the pool's
rights do not apply yet.

## D29 Kubernetes version: 1.36, the newest minor both Talos and Cilium list

Over: 1.37.1, the default of `talosctl` v1.14.6. Talos v1.14 supports
Kubernetes 1.33 to 1.37; Cilium 1.20.4 lists 1.33 to 1.36 as tested and
says nothing about 1.37. The cluster runs 1.36.6, the newest 1.36 kubelet
image on 2026-11-15. The move to 1.37 is an upgrade drill (D23) once a
Cilium release lists it. The version is `KUBERNETES_VERSION` in
`mise.toml`; Renovate tracks it through the kubelet image. `kubectl` 1.37
stays: one minor version of skew is supported. Evidence: docs (Talos v1.14
support matrix; `talos114.go` at v1.14.6 allows 1.32.0 to 1.37.99; Cilium
stable compatibility page), tested (`talosctl gen config` default, kubelet
tags on ghcr.io).

## D30 Talos and Kubernetes credentials are regenerated, not stored

Changes D06 in one point: the cluster secrets are not `op://` references
inside the patch files, rendered by `op inject`. The patches hold no
secret; the secrets file is read whole with `op read` and passed to
`talosctl gen config --with-secrets`.

Decided in phase 2 as the roadmap asked. `talosconfig` is derived from the
cluster secrets (`mise run talos:config`) and `kubeconfig` is fetched from
the cluster with it (`mise run talos:kubeconfig`). Both are written to the
repository root, which `.gitignore` excludes, and `mise.toml` points
`TALOSCONFIG` and `KUBECONFIG` at them (in an agent's session at read-only
files, D66). Nothing else holds them, so a box
rebuild loses nothing that cannot be recreated in two commands.

The secrets are one concealed field `secrets` in item `talos`, holding the
whole `talosctl gen secrets` file, instead of one field per key. The file
is always used as a whole (`gen config --with-secrets`), and passing it
whole avoids the partial certificate merge that home-ops documents for
patches that carry only a key. It is written only to a private tmpfs
directory that is removed when the command ends. Evidence: judgment;
reference (home-ops `talos/README.md` on the `ca` merge).

## D31 Installer image: the `nocloud` installer of the node schematic

Over: `metal-installer`, which `talosctl gen config` and the Talos Proxmox
guide use. The Image Factory serves a separate installer per platform;
for schematic `ce4c9805...` at v1.14.6 the `nocloud-installer` and
`metal-installer` manifests have different digests. The nodes boot the
`nocloud` image and take their addresses from cloud-init (D05), so the
installed system must stay on that platform. The image is set in
`talos/patches/cluster.yaml` and used by both install and upgrade.
Evidence: tested 2026-11-15: the registry manifests on factory.talos.dev,
and `talosctl upgrade` of k8s-1 with this image, after which the node
reported platform `nocloud`, address 10.0.6.11/24 and hostname `k8s-1`
([Cluster](guide/02-cluster.md), "Upgrade rehearsal").

## D32 Flux layout: a plain FluxInstance at an exact version, values kept in a values file (where values live changed by D44)

Over: the `flux-instance` Helm chart and inline `spec.values`, which
onedr0p/home-ops and buroa/home-ops use, and a `2.10.x` range in the
FluxInstance. The FluxInstance is one short manifest
(`kubernetes/apps/flux-system/flux-instance/app/fluxinstance.yaml`) that
bootstrap applies once and Flux then reconciles from Git; a chart around it
adds a release and a values layer without adding a setting the lab uses.
The Flux version is exact so that it moves only through a Renovate pull
request (custom manager on the `# renovate:` comment, upgrade drill for
minor and major, D23, which also covers the flux-operator chart); a range
would let the operator upgrade Flux on its own. The Flux CLI in `mise.toml`
is a separate pin and arrives as its own pull request; the two are merged
together. Chart values stay in `values.yaml` next to the HelmRelease, so
`bootstrap:cilium` uses the file as it is; Flux reads it through a
`configMapGenerator` ConfigMap whose hashed name `kustomizeconfig.yaml`
writes into `spec.valuesFrom`, so a changed value changes the HelmRelease
and starts an upgrade without waiting for its interval. The sync path is
`kubernetes/apps` with an explicit `kustomization.yaml` that lists the
namespace directories, as in the references, but written out instead of
generated. Evidence: docs (fluxoperator.dev FluxInstance reference:
`version` takes a semver range or an exact version; the operator creates
GitRepository and Kustomization `flux-system`, default interval 1m),
reference (both home-ops repositories, read 2026-11-15), tested
(`kubectl kustomize` renders the hashed ConfigMap name into the
HelmRelease).

## D33 Chart versions: helm-controller does not append the artifact digest

Over: the default, in which helm-controller appends the first twelve
characters of the OCI artifact digest to the chart version of every
HelmRelease that uses `chartRef` to an OCIRepository
(`cilium@1.20.4+712e1f65bf30`, label `cilium-1.20.4_712e1f65bf30`); a `postRenderers` patch per release that
rewrites the label; and `spec.chart` with a HelmRepository of type `oci`,
which would give up the OCIRepository layout of D32. Cilium and
flux-operator write the chart version into the pod label `helm.sh/chart`,
so with the default the first reconciliation after bootstrap changed every
pod template and rolled all Cilium agent, Envoy and operator pods and the
flux-operator pod, although chart and values were identical. The feature
gate `DisableChartDigestTracking=true` is set on helm-controller through
`spec.kustomize.patches` of the FluxInstance, so on a rebuild it is in
force before the first HelmRelease exists. On this cluster it came after
the first adoption and costs one more roll. The HelmRelease
API has no field for this; the gate is the documented switch. The price: a
chart pushed again under the same tag no longer starts an upgrade. The lab
does not rely on that, since chart tags move only through Renovate pull
requests (D23). Evidence: tested (lab cluster 2026-11-15: Helm revisions 1
and 2 of `cilium` and `flux-operator` differ in the pod templates only in
`helm.sh/chart` (object metadata also gains Flux ownership labels), pods
rolled at 14:55 UTC; kind cluster with flux-operator 0.62.1 and Flux
2.10.0, gate set from the same FluxInstance: flux-operator adopted at
revision 2 with chart `flux-operator@0.62.1`, deployment generation and
pod UID unchanged; the kind cluster ran on the agent box, not on this
host; lab cluster after the merge: a forced Helm upgrade of `cilium`,
revision 3 to 4, left the DaemonSet, Envoy and operator generations and
every pod UID unchanged, [Flux](guide/03-flux.md), "Check"), docs
(helm-controller v1.7.1: `docs/spec/v2/helmreleases.md`,
"Chart reference"; changelog 1.3.0, pull request 1212; and the source,
`mutateChartWithSourceRevision` in
`internal/controller/helmrelease_controller.go` and
`internal/features/features.go`), reference (onedr0p/home-ops sets the
same gate in its FluxInstance).

## D34 Gateway API CRDs: from the Envoy Gateway chart, upgraded with it; certificates are explicit

Over: the CRD-only chart `gateway-crds-helm` in its own Kustomization, and
the upstream Gateway API release applied as a Flux Kustomization. The
Envoy Gateway chart `gateway-helm` installs the Gateway API CRDs
(experimental channel, the version Envoy Gateway is built against:
Gateway API 1.6.1 in the CRDs of Envoy Gateway 1.10.0) and its own CRDs by
default, from the `crds/` directory of its subchart `crds`. Helm applies files in `crds/` on
install only, and helm-controller's default `upgrade.crds` is `Skip`, so
the HelmRelease sets `install.crds` and `upgrade.crds` to
`CreateReplace`: a Renovate update of Envoy Gateway then moves CRDs and
controller together, which is the order the Envoy Gateway upgrade notes
require. A separate chart would add a second version to keep in step with
the first; upstream Gateway API is already one minor ahead (1.7.0) of what
Envoy Gateway supports. cert-manager does not use Gateway API: the
wildcard certificate is an explicit `Certificate` that the `Gateway`
references by Secret name, so cert-manager runs without
`config.gatewayAPI.enabled` and depends on no Gateway API CRD version.
That removes the start-up ordering the roadmap's criterion guards against.
The order that remains is expressed with `dependsOn`: the `Certificate`,
the `Gateway` and its route are applied together after the Envoy Gateway
Kustomization is Ready; the `Gateway` waits for the certificate Secret, and
the Kustomization is Ready only when the `Certificate` is Ready and the
`Gateway` is Programmed. Evidence: docs (Envoy Gateway
"Install with Helm" and v1.10.0 release notes; cert-manager "Gateway API"
usage page; `kubectl explain helmrelease.spec.upgrade.crds` on the lab
cluster, 2026-11-15), source (`gateway-helm` 1.10.0 pulled and read:
`Chart.yaml` dependency `crds` with condition `crds.enabled`, CRDs under
`charts/crds/crds/`), reference (onedr0p/home-ops installs `gateway-helm`
with its default CRDs and references the certificate Secret from the
`Gateway`; it does not enable Gateway API in cert-manager).

## D35 Storage details: the upstream OCI chart, the whole data disk, Delete on release

Over: the kustomize base `github.com/rancher/local-path-provisioner/deploy`
that the Sidero local storage guide applies with three patches, and
OpenEBS hostpath, which buroa/k8s-gitops uses for the same purpose. The
project publishes its Helm chart to
`oci://ghcr.io/rancher/local-path-provisioner/charts/local-path-provisioner`
(tags are the release versions, `0.0.37` current; release candidates and
`0.0.0-master` sit beside them), so it fits the OCIRepository layout of
D32 and Renovate's flux manager; the chart sets the path, the default
class and the helper image through values instead of patches. OpenEBS is
a different product from the one D14 chose. The Talos `UserVolumeConfig`
`local-path-provisioner` selects `!system_disk` with `minSize: 50GB` (the
CD-ROM with the cloud-init data is 4 MB) and has no `maxSize`, so it takes
all of `/dev/sdb`. It does not name `/dev/sdb`: device names are not
stable, and each node has exactly one non-system disk; a second data disk
would need a narrower selector. Defaults give XFS and a
`nosuid,nodev,noexec` mount at `/var/mnt/local-path-provisioner`, so a
workload cannot run a binary from its volume; PostgreSQL data needs no
exec. It applied without a reboot on all three
nodes. The StorageClass keeps the chart's `reclaimPolicy: Delete` and
`WaitForFirstConsumer`: deleting a claim deletes its directory, which suits
a lab whose data is disposable and whose databases are restored from
object storage (D15). The helper pods' image is pinned (chart default
`busybox:latest`). Evidence: docs (Sidero "Local storage" guide and
`UserVolumeConfig` reference, v1.14), source (chart 0.0.37 pulled from the
OCI registry and its templates read; tag list read from ghcr.io), command
output (`talosctl get volumestatus` and `mountstatus` on the lab nodes,
2026-11-16), reference (onedr0p/home-ops uses Rook-Ceph, buroa/k8s-gitops
OpenEBS hostpath under `/var/mnt`).

## D36 Database details: OCI charts, the minimal image, the endpoint from a Secret

CloudNativePG 1.30.1 (chart `cloudnative-pg` 0.29.1) and the Barman Cloud
Plugin v0.16.0 (chart `plugin-barman-cloud` 0.9.0), both from
`oci://ghcr.io/cloudnative-pg/charts/`, so they fit the OCIRepository
layout of D32. Both run in `cnpg-system`: the plugin must share the
operator's namespace, and v0.16.0 needs operator 1.30 or newer, so the two
are upgraded together; Renovate marks minor and major updates of every
`cloudnative-pg` package as an upgrade drill. CloudNativePG 1.30 lists
Kubernetes 1.34 to 1.36 as supported and PostgreSQL 14 to 18; the image is
`ghcr.io/cloudnative-pg/postgresql:18.6-minimal-trixie`, over the
operator's default `18.6-system-trixie`: `system` is deprecated and exists
only to carry Barman, which now runs in the plugin's sidecar. Namespace
`database` enforces the `restricted` pod security level; CloudNativePG's
defaults match it, but its docs do not claim conformance, so this is
verified at the gate. The ObjectStore takes the endpoint from the
environment variable `AWS_ENDPOINT_URL_S3`, filled from the Secret, instead
of `endpointURL`: the endpoint carries the tenancy namespace and the
repository is public; path-style addressing as in D24, and the two
checksum variables at `when_required` as the plugin's "Object stores" page
documents. The sidecar reads its environment only when a pod is created
(plugin issue #918, open), so the ObjectStore is in place before the
Cluster. On retention, D24 stands and the test is moved forward: the
sidecar ships boto3 1.43.126 without `awscrt`, and boto3 computes CRC32C
only through the CRT, so no setting makes its multi-object delete use the
one checksum the store accepted. The test deletes one base backup with
`barman-cloud-backup-delete` inside the sidecar as soon as two backups
exist, instead of waiting a day for the retention policy; issue #770
(base backups not pruned, open) is a second reason to check the bucket and
not the plugin's status. Evidence: source (`Chart.yaml` of both charts
read from the OCI registry with `helm show chart`; the plugin's
`api/v1/objectstore_types.go`, `containers/sidecar-requirements.txt` and
CloudNativePG's `pkg/versions/versions.go` at the release tags), docs
(CloudNativePG supported releases, security, backup and recovery pages;
the plugin's installation, object stores and retention pages; the AWS SDK
data integrity reference), command output (the image tag answered 200
from ghcr.io, 2026-11-16), issues (plugin-barman-cloud #770, #918, #1049,
#1055).

## D37 Gate step 6 of phase 7 is split: the retention delete closes the gate, the plugin's own run is a follow-up

Owner's decision, 2026-11-16. The plugin cannot expire anything sooner than
a day: the ObjectStore accepts only `^[1-9][0-9]*[dwm]$`, and Barman's
recovery window keeps the newest backup that ended before the window start,
so a backup becomes obsolete only once a newer one is itself older than
the window. With one backup in the bucket on 2026-11-16, the earliest
plugin delete was about 2026-11-18 03:30 UTC. What step 6 was meant to
prove first, that the bucket accepts retention deletes of backups and WAL
(D24, D36), does not need the plugin's timer: `barman-cloud-backup-delete
-r "REDUNDANCY 2"` from the sidecar image (Barman 3.20.1) removed two
backups and WAL segments 1/7 to 2/B on 2026-11-16, through the per-object
fallback after `MissingContentMD5`, and a direct listing of the bucket
showed only the two kept backups and the WAL they need. That closes the
gate (step 6a). Whether the plugin's own run removes an expired backup
(issue #770: base backups not pruned, open) is step 6b, a follow-up that
does not hold phase 8. If it fails, the result is backups piling up in the
bucket, not lost data, and the fallback in D24 is applied in a small
change. Retention stays `1d` until 6b has been observed, then returns to
`7d` (D27). Evidence: command output (the Job and the listing in the
database guide, 2026-11-16), source (plugin v0.16.0
`internal/cnpgi/instance/retention.go`; Barman
`barman/retention_policies.py` as read at 3.12.1, while the sidecar runs
3.20.1), the CRD read from the cluster, issues
(plugin-barman-cloud #770, #1115).

## D38 Identity provider: Keycloak, installed by its own operator

The first application is Keycloak (26.8.2 when this was written), chosen
over authentik, ZITADEL, Kanidm, Ory, Authelia with LLDAP, Pocket ID,
Rauthy, Casdoor and Logto. The lab has two uses for an identity provider:
single sign-on for the owner's applications, and practice of enterprise
identity integration for databases and applications (LDAP and Active
Directory federation, Kerberos). Every candidate does OIDC; the second use
decides. Keycloak documents LDAP and Active Directory user federation and
a Kerberos bridge as standard features, is Apache-2.0 with no paid feature
tier, is a CNCF incubating project and is the base of Red Hat's commercial
build, so the skill carries over to enterprise environments.

authentik came closest: PostgreSQL only since 2025.10, Active Directory
and LDAP sources, and an LDAP outpost that a database could bind against.
It was not chosen because its Kerberos source is a preview, several
directory integrations need its enterprise licence, and enterprise
databases bind against Active Directory, which the lab will provide with a
directory server in a later phase in any case. ZITADEL has no LDAP server
and no Kerberos and moved to AGPL with v3; Kanidm keeps its state in an
embedded store outside CloudNativePG and has neither SAML nor Kerberos;
Ory keeps SAML in its enterprise edition and ships no login interface;
Authelia, Pocket ID and Rauthy lack SAML or directory federation; Casdoor
and Logto lack Kerberos. Keycloak is not a directory: LDAP, Kerberos and
Active Directory practice needs a directory server, which is a phase of
its own.

Installation: the official Keycloak Operator in single-namespace mode,
from the `keycloak-k8s-resources` kustomize resources at the release tag.
Rejected: the operator's Helm chart (documented as experimental), the
Bitnami chart (its images moved to an unmaintained legacy registry in
2025), codecentric's `keycloakx` chart (third party) and a plain
Deployment (an optimized start needs a custom image). One operator version
supports one Keycloak version; an upgrade sets the new image first, then
upgrades the operator. Deleting the operator's CRDs deletes every Keycloak
resource, so they are excluded from pruning. `KeycloakRealmImport` only
creates a realm and never updates one; how realm configuration is kept in
Git is decided when the first client is added. Evidence: docs (Keycloak
operator installation, basic deployment, advanced configuration, realm
import and sizing pages; the documentation and READMEs of every
candidate; all read 2026-11-16), judgment.

## D39 Application databases: one CloudNativePG cluster per application (availability added by D44, archive name changed by D45)

Each application that needs PostgreSQL gets its own CloudNativePG cluster,
over one shared cluster with a database per application. The CloudNativePG
FAQ recommends one cluster per database. Recovery and major upgrades act
on a whole cluster: a point-in-time restore of a shared cluster rewinds
every application in it, and an in-place major upgrade stops them all at
once. Cluster `postgres` (D27) stays the drill target, and a drill on it
does not touch application data.

An application cluster is named `<app>-db` and lives in the application's
namespace, because the application reads the generated `<app>-db-app`
Secret and Secrets do not cross namespaces. Defaults: two instances with
pod anti-affinity, so that a node restart during a manual upgrade (D17)
fails over instead of stopping the application; 5 GiB per instance with WAL
on the same volume; image and plugin as in D36; its own `ObjectStore`
writing to `cnpg/<app>-db/` (D24); a daily base backup and WAL archiving,
retention as for `postgres` (D27, D37). A shared Flux component for this is
extracted when the second application needs one, not before. The cost is
one more set of PostgreSQL pods and one more WAL archive per application.
Application data in these clusters is backed up by D15; D16 still holds
for volumes. Evidence: docs (CloudNativePG FAQ, bootstrap and upgrade
pages, read 2026-11-16 on GitHub for `main` and `release-1.30`), judgment;
bjw-s-labs/home-ops runs one cluster per application in the same way.

## D40 Keycloak memory: 1 GiB requested, 2 GiB limit

The `Keycloak` resource sets a memory request of 1 GiB and a limit of 2
GiB, over the operator's default request of 1700 MiB with the same limit.
A few minutes after a restart, with realm `master` and realm `gate` from
the phase gate and no application sessions, Keycloak's working set was 564
MiB; a second read about seven minutes after start gave 536 MiB (kubelet
stats summary, 2026-11-17; the cluster has no metrics API). Keycloak gives
the JVM heap 70% of the container limit, and needs about 300 MB outside
the heap on top (sizing guide), so the limit is kept and the heap stays as
it was. The request drops so that one Keycloak does not reserve almost a
quarter of a node's 7.1 GiB allocatable memory. The sizing guide's 1250 MB
base per pod includes 10,000 cached sessions, which a lab will not reach,
so a request below it is intended. No CPU request or limit: the same stats
read showed 1.3 cores in use shortly after start and under 15 millicores
for the database and operator pods. Evidence: tested (kubelet stats
summary of `keycloak-0`, 2026-11-17), docs (Keycloak memory and CPU
sizing), the owner's approval on 2026-11-17.

## D41 Start page: Homepage with its own OIDC login against Keycloak realm `lab`

The start page is Homepage (gethomepage.dev), installed from plain
manifests in the shape of its Kubernetes installation page; there is no
official chart. It comes before monitoring, which becomes phase 10; where
earlier records say "phase 9" for monitoring, they mean that phase.

The login is Homepage's own: since version 2.0 it has a gate with a
password or OIDC, and with it on, every page and API route needs a
session except the health check. It signs in against a new Keycloak realm
`lab` with a confidential client `homepage`; realm `master` stays for
administration. Not chosen: an Envoy Gateway `SecurityPolicy` with OIDC
(an alpha API, and Envoy itself would have to reach the issuer) and
oauth2-proxy (one more Deployment). Either becomes the subject of a new
record when an application without its own login arrives. Homepage
checks no claims, so whoever can sign in to realm `lab` gets in; the
realm holds only user `owner`.

Realm `lab`, the client and the user are created by a `KeycloakRealmImport`
in Git, with the client secret and the password passed as placeholders from
a Secret. The operator imports only a realm that does not exist yet; a
later change to the resource does not change the realm, so changes after
the first import are made with `kcadm.sh` and written back into the
resource.

Evidence: docs (Homepage installation pages, "Security / Authentication",
read and checked 2026-11-17 for v2.8.0; Keycloak Operator realm import
page and the 26.8.2 source of the import Job; Envoy Gateway OIDC task for
v1.10), the owner's choice on 2026-11-17.

Outcome of the phase, 2026-11-17: Homepage runs with a read-only root file
system. It copies any file of `/app/src/skeleton` missing from
`/app/config` when `/api/validate` runs and exits when it cannot, so all
nine skeleton files of v2.8.0 are mounted from the ConfigMap; logs and the
Next.js cache are `emptyDir` volumes. Evidence: tested (the crash on the
cluster with eight files, reproduced and fixed with the same image under
Docker, then the phase gate).

## D42 Monitoring: victoria-metrics-k8s-stack, Prometheus-format scraping, OTLP later (one sentence of its reason replaced by D46; the etcd, scheduler and controller manager part by D53)

One HelmRelease of `victoria-metrics-k8s-stack` in namespace
`observability`: the VictoriaMetrics operator, a single-node VMSingle, a
VMAgent that scrapes, kube-state-metrics, node-exporter and the chart's
Grafana with the kube-prometheus dashboards it ships. Metrics are scraped in
Prometheus format; nothing is collected through OpenTelemetry in this phase.

Over:
- `kube-prometheus-stack`, which both reference repositories run. Both cap
  Prometheus at a 4 GiB memory limit, twice the phase's budget of 2 GiB for
  the whole tool, and run Grafana separately through grafana-operator.
- An OpenTelemetry-native stack (`opentelemetry-kube-stack`). It installs
  the OpenTelemetry operator and a collector but no storage and no Grafana,
  so it is two tools. Nothing in the cluster emits OTLP today: CloudNativePG,
  the kubelet, kube-state-metrics and node-exporter all expose Prometheus
  metrics, and the dashboards for them expect Prometheus names, which the
  collector's own receivers (kubeletstats) do not produce.

Reason: VictoriaMetrics accepts OTLP metrics over HTTP (protobuf) at
`/opentelemetry/v1/metrics`, and VictoriaLogs and VictoriaTraces are opt-in
parts of the same chart, so OpenTelemetry is added later without replacing
the store: a collector writes OTLP into the same VMSingle. The owner's
`obenhub` project already uses an OpenTelemetry Collector with
VictoriaMetrics, VictoriaLogs and VictoriaTraces as its reference backend,
so queries, rules and dashboards can move between the two. Neither chart
publishes memory figures, so "lighter than Prometheus" is an assumption;
the gate measures it.

Scraping:
- CloudNativePG through a `VMPodScrape` written in Git: the Cluster field
  `spec.monitoring.enablePodMonitor` is deprecated, and the operator's
  conversion of Prometheus Operator resources needs their CRDs, which the
  VictoriaMetrics operator does not install. The conversion is turned off
  and those CRDs are not installed. A second `VMPodScrape` scrapes the
  CloudNativePG operator, whose metrics the dashboard's operator panels use.
- Talos: kube-proxy is not scraped (Cilium replaces it). etcd, the
  scheduler and the controller manager are not scraped in this phase: etcd
  serves metrics only after a machine config change (port 2381), and Talos
  documents no metrics endpoint for the other two. Each is a later change
  with its own record.

Evidence: docs (victoria-metrics-k8s-stack 0.98.1 Chart.yaml, values.yaml
and documentation page; VictoriaMetrics operator Prometheus integration and
OpenTelemetry ingestion pages; CloudNativePG monitoring page; Talos etcd
metrics page; opentelemetry-kube-stack 0.27.1 Chart.yaml; all read
2026-11-17), reference (buroa/home-ops and onedr0p/home-ops observability
HelmReleases, kube-prometheus-stack 93.3.1), the owner's `obenhub` ADR 0002,
judgment. The owner left the choice to the architect on 2026-11-17.

Settled while building, 2026-11-17:
- vmalert stays and evaluates the chart's recording and alerting rules,
  which the dashboards use; Alertmanager is off and vmalert runs with
  `-notifier.blackhole`, so alerts go nowhere until a receiver is chosen.
- VMSingle keeps 30 days in a 20 GiB volume (the chart's default size) on
  local-path; the data disk has 100 GiB per node.
- The release is named `vm`: the subcharts name their objects after the
  release, so Grafana's Service is `vm-grafana`.
- The VictoriaMetrics CRDs stay plain (the default, `crds.plain: true`):
  the operator chart's `crds` subchart carries them in its `crds/`
  directory; templated CRDs fail the first install, because Helm maps the
  VMAgent and VMSingle of the same release before any CRD exists (tested in
  a throwaway kind cluster, 2026-11-17). Flux upgrades them
  (`upgrade.crds: CreateReplace`), and the chart's uninstall hook that
  deletes them is off.
- Accepted: the chart's sync Job downloads the dashboards and rules from
  upstream `master` branches at every install and upgrade, so they are not
  pinned and the install needs GitHub. Pinning them would mean keeping
  copies in Git, which the lab does not need.

## D43 Grafana login: Grafana's own OIDC against Keycloak realm `lab`

Grafana signs in with its generic OAuth against
`https://keycloak.lab.savdert.com/realms/lab`, confidential client
`grafana`, in the pattern of D41: no proxy in front, and every user of
realm `lab` (only `owner`) gets the Grafana role Admin. The login form
stays for the local `admin` user as the way in when Keycloak is down; its
password and the client secret come from 1Password item `grafana` in vault
`homelab-cluster` through an `ExternalSecret`.

Realm `lab` exists, so the operator will not import it again (D41): the
client is created with `kcadm.sh` and written back into the
`KeycloakRealmImport`, so that a rebuilt cluster gets it.

Evidence: judgment (D41 left an application with its own login to its own
OIDC), docs to be read in phase 10 (Grafana generic OAuth for the pinned
version).

## D44 Review follow-ups of 2026-11-17: additions to D23, D32 and D39 (its part on D23 is in the table of D64)

The project review of 2026-11-17 found three records that no longer cover
what was built. They stay as they are; this record adds to them.

D23, the remaining charts and images. cert-manager, External Secrets,
Envoy Gateway, victoria-metrics-k8s-stack, Homepage, local-path-provisioner
and its helper image are covered by D23 for patch updates only; D23
names no rule for their minor and major updates. Their minor updates are
merged by the architect when the release notes show no change to a
value the lab sets, followed by the usual check that Flux reconciled;
otherwise, and for every major update, they are prepared as an
upgrade drill. Keycloak and the Keycloak Operator are upgrade drills for
minor and major updates, as `.renovaterc.json5` already labels them.

D32, where chart values live. A `values.yaml` next to the HelmRelease is
required where something outside Flux reads the same values (Cilium,
through `bootstrap:cilium`); local-path-provisioner keeps its file. Other
releases set their few values inline in `spec.values` (cert-manager,
victoria-metrics-k8s-stack) or none. A new release uses inline values
unless the same reason applies.

D39, availability. Two database instances protect the data and let the
database fail over during a node restart. Keycloak itself runs one
instance, so a restart of its node still restarts the application.

Evidence: review of 2026-11-17 (V12, V17 and the accepted risk on D39),
checked against `.renovaterc.json5` and the HelmReleases under
`kubernetes/apps/`.

## D45 A rebuilt cluster recovers its databases and archives under a new server name (source kept current since 2026-12-25)

On a rebuild both CloudNativePG clusters, `postgres` and `keycloak-db`,
bootstrap with `bootstrap.recovery` from an `externalClusters` entry that
reads their previous archive through the Barman Cloud plugin
(`barmanObjectName: object-storage`, `serverName` the previous name), and
archive under a new name in `spec.plugins[].parameters.serverName`. This
extends the prefix of D24 and D39: `cnpg/<server name>/`, where the
server name defaults to the cluster name. Names count generations: the
first archive is the cluster's own name (from `destinationPath
s3://homelab/cnpg/` and the default; the gate lists the bucket), the next
`<cluster>-g2`, then `-g3`. Each rebuild is one pull request that moves
the source to the last archive and the target to the next generation; it
is merged only after the old cluster is gone: merged earlier, Flux's
apply fails, because a running cluster refuses a second bootstrap method
(tested below).

Over: starting empty under a new name (loses Keycloak's realms, users and
clients, which `KeycloakRealmImport` does not re-create once the realm
exists, D41), and `cnpg.io/skipEmptyWalArchiveCheck` on the old name
(the documentation strongly discourages it: two timelines in one archive).

The old archive is kept as the restore point of the previous generation.
The plugin's retention is assumed to act only on the server name in use,
so the old prefix is not pruned; it is deleted by hand, with the owner's
approval, once the new generation has a completed base backup and the
drill has passed.

Evidence: docs (CloudNativePG recovery page: the empty-archive safety
check, "ensure that each cluster uses a unique serverName"; plugin usage
page: recovery through `externalClusters[].plugin` does not enable WAL
archiving, `spec.plugins` with `isWALArchiver` does; Keycloak's CNPG
recovery guide uses a different `serverName` for the recovered cluster
"to prevent accidental overwrites"; read 2026-11-17), tested (a server-side dry run of the
recovery manifest against the running `postgres` was refused with
`spec.bootstrap: Forbidden: Only one bootstrap method can be specified at
a time`, because the running cluster carries the defaulted `initdb`; the
same manifest under a new name was accepted). Assumptions, to be
proven in phase 11: retention per server name; that a cluster created
by recovery reconciles cleanly with `bootstrap.recovery` still in Git;
that the regenerated
`<cluster>-app` Secret matches the recovered role.

Changed on 2026-12-25. The source in Git no longer waits for the rebuild:
it names the generation the running cluster writes, and moves with it
once a new generation has its first completed base backup. A rebuild then
changes only the archive name. Left at the generation before, as it was
until this date, a rebuild that forgot the source would have read an
archive of PostgreSQL 18 with the image of 19, and for `keycloak-db`
data of November. With source and archive name equal, a forgotten change
is expected to stop at the empty-archive check instead (documentation,
not run). The refusal described above no longer protects against an early
merge: only the archive name changes, a running cluster accepts that and
starts writing to the next generation. Tested: a server-side dry run of both changes against the
running clusters is accepted, because `bootstrap` itself does not change.

## D46 Monitoring is the lab's own; obenhub is a later reader, not a dependency

The lab builds and runs its monitoring by itself, as if the owner's
`obenhub` project did not exist: its own store, rules, dashboards, alert
delivery, logs and host metrics, all in this repository and deployed by
Flux (phases 12 to 16 of the roadmap). Nothing here consumes obenhub's
packs, Collector configuration or backends, and no phase waits on obenhub.

Later, obenhub may use this cluster as a long-running target. That work
belongs to obenhub (its `docs/roadmap.md`, "Homelab as a long-running
target") and waits until obenhub's open items close (owner, 2026-11-17).
When it starts it attaches beside the lab's monitoring without changing
it: obenhub's own Collector reads the databases and sends OTLP to
obenhub's gateway and store. What the lab then provides is a phase of its
own here, opened at that time and not built before: a namespace, a
monitoring role on the databases, and the network path to the gateway.

This replaces the candidate "an OpenTelemetry Collector shared with the
owner's `obenhub`" in the handoff, and replaces one sentence of D42's
reason, that "queries, rules and dashboards can move between the two":
they are not shared between the two projects. The rest of D42 stands,
including that a collector can later write OTLP into the same VMSingle.

Division of work:

| Concern | Lab (this repository) | obenhub |
|---|---|---|
| Kubernetes, Cilium, Flux, Keycloak, Gateway metrics | yes | no |
| Alert delivery, dead man's switch | yes | no |
| Backup and WAL archive alerts for the lab's clusters | yes | no |
| Proxmox host and ZFS | yes | no |
| Logs | yes | no |
| PostgreSQL internals through OpenTelemetry (pack queries, naming contract) | no | later, reading this cluster |
| Whether pack thresholds hold on a cluster that runs for weeks | no | later |

Over: running the lab's monitoring through obenhub. Its labs are
disposable and broken on purpose, they live on the agent box, which is
itself rolled back to a snapshot, and its ADR 0001 delays breadth and
packaging; a permanent service does not fit there. Also over: loading
obenhub's rules into the lab's vmalert now. They expect the Collector's
metric names and `service.instance.id` grouping, while the lab scrapes
the CloudNativePG exporter in Prometheus format (D42), so they would not
evaluate without a second collection path.

Reason: the two projects fail differently. The lab needs to be told when
a backup stops or the pool degrades, today, with as few parts as
possible. obenhub needs a target that is not reset between runs. Keeping
the first independent of the second means neither blocks the other.

Gaps this decision is based on, read in this repository on 2026-11-17:
alerts go nowhere (`notifier.blackhole`, D42); nothing checks that a
backup succeeded; the Proxmox host and its striped pool are not
monitored (host notes: no redundancy, no scheduled backups); the
monitoring runs inside the cluster it watches, on one host, so a dead
host is silent; no logs; dashboards and rules follow upstream `master`
(D42).

Evidence: judgment; reference (obenhub ADR 0001, 0002, 0005 and 0006,
`lab/k8s/otel/agent-values.yaml`, `lab/mon/otelcol-gateway-mtls.yaml`,
read 2026-11-17); owner's decision 2026-11-17. Assumption: the box
(10.0.0.11) and the lab subnet reach each other through the host (D21),
so obenhub's gateway needs no new network; not tested for this purpose.

## D47 Alert delivery: Alertmanager from the chart, a dead man's check outside, default rules stay unpinned

Phase 12 decisions, taken after its "Read first" list on 2026-11-19.
This completes D42's "until a receiver is chosen": its blackhole flag
and its Alertmanager switched off are replaced; the rest of D42 stands.

- **Alertmanager** is the chart's `VMAlertmanager` (`alertmanager.enabled`,
  one replica, image v0.34.2 from the chart's `global.versions`). Its
  whole configuration is the key `alertmanager.yaml` of
  a Secret that an `ExternalSecret` renders from item `alertmanager` in
  vault `homelab-cluster`; `alertmanager.spec.configSecret` names it, so
  the chart's own `alertmanager.config` is ignored and the chart creates
  no Secret of its own. The Monzo template is switched off; the receivers
  use their default messages.
- **vmalert** loses `notifier.blackhole`. vmalert refuses to start when
  the blackhole flag and a notifier are both set, and the chart does not
  drop the flag when it adds the Alertmanager notifier, so the two change
  in one commit.
- **Routes.** `Watchdog` goes to a webhook receiver whose URL is the ping
  URL of check `homelab-watchdog` on healthchecks.io, with
  `send_resolved: false` and `group_interval` and `repeat_interval` of
  one minute. The check has a period of 300 s and a grace of 300 s, so
  silence pages the owner within ten minutes, by email and Bark, outside
  the host. `perp-live` uses a grace of 900 s; 300 s is enough here
  because the Watchdog arrives every one to two minutes (judgment).
  Assumption until gate 2: healthchecks.io takes Alertmanager's JSON
  POST as a success ping (its docs accept POST and store the body). That
  body, the alert's labels and annotations, is kept in the check's ping
  log outside the host; it holds no secret. Alerts with severity `info`
  or `none` go to a receiver with no integration (the kube-prometheus convention; `InfoInhibitor` exists to
  mute them). Everything else goes to Telegram through the lab's own bot,
  grouped by `alertname` and `namespace`.
- **Silences and notification state** live in an `emptyDir`. A restart
  loses silences and may repeat one notification; a volume would bind the
  pod to one node (D35) for state that is cheap to lose.
- **No `HTTPRoute`.** Alertmanager has no login; it is reached with
  `kubectl port-forward`.
- **Default rules and dashboards stay unpinned (D42 stands).** The
  criterion was whether default alerts had to be switched off: on
  2026-11-19 the 148 alerting rules of the 33 synced `VMRule` objects
  fired `Watchdog` only, and no rule group had an evaluation error. Once
  the chart's `alertmanager` source is enabled its rules are added too; a
  default alert that fires without a fault later is a reason to revisit
  this.
- **Platform alerts are a gap.** External Secrets, cert-manager and the
  Flux controllers are not scraped (no scrape object, no `up` series on
  2026-11-19), so none of their alerts can be taken now. Recorded here; a
  later phase that scrapes them adds the alerts.
- **A rule for silent scraping.** `Watchdog` (`vector(1)`) proves vmalert,
  Alertmanager and the way out, not that samples arrive. One lab rule
  fires when no `up` sample is fresh; gate 6 proves its expression.
- **The fault for gate 3** is a temporary Deployment with an image that
  cannot be pulled, in a temporary namespace. The default rules
  (`KubePodNotReady`, `KubeDeploymentReplicasMismatch`, both with `for:
  15m`) fire on it; deleting the namespace resolves them.
- **Stopping the Watchdog for gate 4.** vmalert is stopped, since it is
  the source of the alert. `VMAlert` has a `paused` field
  (`kubectl explain`, no description there); the operator source at
  v0.75.2 says "all actions on the underlying managed objects are not
  going to be performed, except for delete actions". So the plan is: suspend
  the HelmRelease, set `paused`, scale the vmalert Deployment to zero;
  undo in reverse. Assumption until gate 4 runs: the operator leaves the
  scaled Deployment alone while paused.

The healthchecks.io account is the owner's (phase 12, "Needs from the
owner"). It held five checks of the free plan's twenty on 2026-11-19 and
two integrations, an email and a webhook named `bark`. The check
object of the API carries its integrations (`channels`): `perp-live-loop`,
the `perp-live` dead man, has two. `homelab-watchdog` is created with the
same list, read from that check at creation time.

Evidence: source (chart 0.98.1 `values.yaml` and
`templates/victoria-metrics-operator/vmalertmanager/vmalertmanager.yaml`;
vmalert v1.156.0 `app/vmalert/notifier/init.go`; operator v0.75.2
`api/operator/v1beta1/vmextra_types.go`); docs (Alertmanager
configuration; healthchecks.io ping and management API, pricing); command
output on 2026-11-19 (`kubectl get vmrule`, vmalert `/api/v1/alerts` and
`/api/v1/rules`, `count by (job) (up)`, `kubectl explain
vmalert.spec.paused`, healthchecks.io `GET /api/v3/checks/` and
`/api/v3/channels/`; `op item create` reading the item from stdin, in a
dry run); judgment for routes and storage.

## D48 Backups run on the primary

Both CloudNativePG clusters set `spec.backup.target: primary`, so every
backup, scheduled or taken by hand with `kubectl cnpg backup` (as the
rebuild drill does), runs on the primary. The default,
`prefer-standby`, took every daily backup on a replica; a backup from a
standby does not switch the WAL on the primary (CloudNativePG 1.28,
"Backup"), and on an idle primary `archive_timeout` never switches it
either, so the backup's last segment stays unarchived and the backup
cannot be restored. Seen on 2026-11-19: both remaining `postgres-g2`
backups (from `postgres-2`) ended in `...1C`, which had not been
archived since 2026-11-17 14:48; the plugin's retention had meanwhile
deleted the older backup. A manual `pg_switch_wal()` on the primary
archived `...1C` at 03:52 UTC. An on-demand backup with `target: primary`
ran on `postgres-1` and its end segment `...1E` was archived at once.
That Backup, `postgres-primary-test-20261119`, is left to retention like
the scheduled ones.
`keycloak-db` was not affected, because Keycloak writes often enough,
but it gets the same setting so that both clusters behave alike.

Cost: the backup reads the primary's disk. The databases are small
(about 4 MiB compressed for `postgres`); judgment: negligible here.
Over: `target: primary` on the two `ScheduledBackup` objects only (manual
backups would keep the default); a job that runs `pg_switch_wal()` after
each backup (one more moving part for what one field does); relying on
`archive_timeout` (it switches only after WAL was written).

Recorded for phase 13: its backup alerts should also catch a completed
backup whose last segment is not archived.

Evidence: docs (CloudNativePG 1.28 "Backup": the default target and the
missing WAL switch on standby backups; the cluster runs 1.30.1, and that
the page still holds there is an assumption, supported by the behaviour
seen); `kubectl explain cluster.spec.backup.target` (empty means
`prefer-standby`); reference (cloudnative-pg issue
#10416, the same symptom, fixed by `pg_switch_wal()` or `target:
primary`); command output on 2026-11-19 (`Backup` status begin and end
WAL, `pg_stat_archiver`, `archive_status/*.done`).

## D49 ExternalSecrets refresh once a day: the 1Password request budget

Decided 2026-11-25 by the owner, investigated and applied from the
perp-live session (a different repository on the same workstation).
Every ExternalSecret sets `refreshInterval: 24h` instead of `1h`. Nothing
else changes: same items, fields, keys and values; no store change.

Why. The 1Password account is on the individual plan: service accounts
share one budget of 1,000 requests a day for the whole account (per token
1,000 reads an hour), and every service account counts against it: this
cluster's `homelabcls`, the workstation's `dotfiles`, the trading host's
`live`. When the budget is gone, every service account is refused until
the daily window resets: the trading host's alerts and the workstation's
`op` calls stop with it. The account was at 750 of 1,000 by 18:53 UTC on
2026-11-25 and had run out on 2026-11-13.

Measured on 2026-11-25 (`op service-account ratelimit` every 5 minutes,
plus a trace of every `op` process on the workstation):

- The account count rose by 44 between 19:40 and 19:55 UTC while the
  workstation token's hourly count stayed 0 and the trading host ran
  nothing. The 8 ExternalSecrets' `status.refreshTime` were 19:45:41 to
  19:50:08, and the owner's console showed `homelabcls` last accessed at
  19:50:04 UTC.
- 8 ExternalSecrets carry 22 `data[].remoteRef` entries. One uncached
  1Password item read measured 2 requests (`op item get --cache=false`
  raised the token and account counts by 2), so 22 x 2 = 44 per hourly
  refresh, about 1,056 a day: more than the account's whole budget.
  Assumption: the split of 2 per remoteRef is inferred from the CLI read
  and the observed total; ESO uses the Go SDK, and the 44 could also
  divide per item or per ExternalSecret. The store's client also reads
  the vault once per controller start or store change, not counted here.
- The provider resolves each remoteRef separately: one SDK
  `Secrets().Resolve` per reference, no batching (ESO v2.15.0
  `providers/v1/onepasswordsdk/client.go`).

At 24h the cluster costs about 44 requests a day. A value changed in
1Password reaches the cluster within a day, or at once with
`kubectl -n <ns> annotate externalsecret <name>
external-secrets.io/force-sync=$(date +%s) --overwrite`. Any change of
the ExternalSecret's labels or annotations forces a sync (ESO v2.15.0
`GetResourceVersion` in `pkg/controllers/util/util.go`,
`shouldRefreshPeriodic` in
`pkg/controllers/externalsecret/externalsecret_controller.go`), so the
guide's old unprefixed `force-sync=` worked too; the prefixed name is the
constant `AnnotationForceSync` in `externalsecret_types.go` and is used by
convention. A deleted target Secret is recreated at once (the controller
treats a missing Secret as invalid and syncs). The merge of this change
itself makes all 8 refresh once (the spec changes), about 44 requests.

Considered and not taken:

- `dataFrom: extract` per item (fewer requests for items with several
  fields): it writes every field of the item into the Secret, not only
  the keys the workloads use, so Secrets change. By the item table in
  `architecture.md`, `object-storage` has five fields and both of its
  ExternalSecrets read four (no `bucket`); `realm-lab` and `alertmanager`
  rename keys. The candidates (both `object-storage`, `homepage`,
  `keycloak-admin`, `grafana`) carry 15 remoteRefs, about 30 requests a
  day at 24h. An extract of an item named by title is one `Items().List`
  plus one `Items().Get` (ESO v2.15.0 `client.go`); the list is cached
  only with the store `cache`, which this store does not set, so about 4
  requests per extract if each SDK call costs 2 (inferred, not
  documented): five extracts about 20 a day. About 10 a day saved,
  against changed Secrets.
- The store's experimental `cache` (`spec.provider.onepasswordSDK.cache`,
  default ttl 5m): it only helps references repeated inside the ttl, and
  a ttl long enough to matter makes `force-sync` return the cached old
  value after a rotation.
- `refreshPolicy: OnChange` (no provider call until the ExternalSecret
  changes): zero steady-state cost; an edited or deleted target Secret
  is still repaired, but a value changed in 1Password never arrives
  without a manual force-sync. 24h is cheap enough and keeps that.
- 1Password Connect: rejected by D11 (marked superseded in the External
  Secrets documentation).

Rule from here: a new ExternalSecret uses `refreshInterval: 24h`; count
its fields x 2 against the daily budget before adding it. Check the
account with `op service-account ratelimit` (it does not consume quota).

Evidence: command output on 2026-11-25 (`op service-account ratelimit`
samples, `kubectl get externalsecrets -A` refresh times, the owner's
1Password service-account list); ESO v2.15.0 source and docs
(external-secrets.io/v2.15.0/provider/1password-sdk/, the files named
above); 1Password rate limits (1password.dev/service-accounts/rate-limits/,
2026-11-25: individual and families 1,000 a day per account, 1,000 reads
an hour per token).

## D50 Backup and database alerts: series, labels and thresholds (its gap on volume fill corrected by D64)

Decided 2026-12-02 in phase 13, by the architect; the owner opened the
phase that day by asking to close as many phases as possible (written in
Turkish, translated).

One `VMRule`, `cnpg-rules` in `kubernetes/apps/observability/cnpg-monitoring/app/`,
with six alerts, all severity `warning` so that they reach Telegram (D47):

| Alert | Fires when | For |
|---|---|---|
| `CNPGBackupMissing` | newest completed backup older than 26 h, or 0 (never), or no backup series for a cluster that is up | 10m |
| `CNPGBackupFailed` | the plugin's last failed backup is newer than its last completed one | 1m |
| `CNPGWALArchivingFailing` | `last_failed_time` newer than `last_archived_time` in `pg_stat_archiver` | 5m |
| `CNPGWALArchiveBacklog` | more than 10 files in `archive_status` waiting (`ready`) | 15m |
| `CNPGInstancesNotReady` | the Cluster's `status.readyInstances` below `spec.instances`; a missing `readyInstances` counts as 0 | 5m |
| `CNPGReplicasNotStreaming` | the primary streams to fewer than `spec.instances - 1` replicas | 5m |

Series. Backups: the Barman Cloud plugin's three gauges
(`barman_cloud_cloudnative_pg_io_last_available_backup_timestamp`,
`..._last_failed_backup_timestamp`, `..._first_recoverability_point`),
unlabelled, read by the instance manager and exported on port `metrics`
of every instance, replicas included (seen on all five pods 2026-12-02;
the existing `VMPodScrape` collects them). A server without a backup
reports 0, not an absent series (plugin v0.16.0
`internal/cnpgi/instance/metrics.go`, commit `cd3b9fa`). The
`cnpg_collector_*backup*` gauges read 0 with plugin backups and are not
used. Archiving: `cnpg_pg_stat_archiver_*` of the default monitoring
queries, on the primary only (the query's predicate; seen: no such series
on `postgres-2`); its times are -1 before the first event, so a
cluster that never archived fires once an attempt has failed
(CloudNativePG `config/manager/default-monitoring.yaml`, branch
`release-1.30`). The rules are the lab's own; the archiving expression
follows the shape of CloudNativePG's sample `LastFailedArchiveTime`
(`docs/src/samples/monitoring/prometheusrule.yaml`, branch `release-1.30`,
Apache-2.0 per the repository, file not copied).

Labels. Most instance series carry no cluster name, so `VMPodScrape`
`cnpg-instances` copies the pod label `cnpg.io/cluster` into
`cnpg_cluster`; not `cluster`, which `cnpg_collector_up` already carries
and which a relabel would turn into `exported_cluster` on that series.
What a Cluster declares is not in any exporter: kube-state-metrics (the
chart's own) gets a custom resource state configuration for
`postgresql.cnpg.io/v1` `Cluster` that exports
`cnpg_cluster_spec_instances` and `cnpg_cluster_status_ready_instances`
with the same two labels, and list and watch on `clusters`.

Thresholds. Backups run daily at 03:00 and 03:30 UTC and take minutes;
26 hours leave two of slack. In the 14 days before the phase at most 1
file waited in `archive_status` on any pod; 10 for 15 minutes is far from
that. `seconds_since_last_archival` is not alerted on: an idle `postgres`
went 86,000 s without archiving, which is normal.

Left out, as gaps:
- Volume fill. `kubelet_volume_stats_*` has no series for the
  local-path volumes (query on 2026-12-02 returned none; local-path
  volumes are host paths, community sources only).
- A completed backup whose last WAL segment is not archived (D48). No
  metric gives a backup's end segment; D48 removed the cause with
  `target: primary`, whose backups switch the WAL. Checked by hand in the
  rebuild drill.

Tests. `vmrule.test.yaml` beside the rule, run by `mise run lint:alerts`
(part of `check`) with `vmalert-tool` 1.156.0, the vmalert version the
chart runs, from the `vmutils` archive through mise's GitHub backend, and
`yq` to take the groups out of the `VMRule`. vmalert-tool evaluates from
2000-01-01T00:00:00Z, so timestamps compared with `time()` are written
from 946684800 (seen: `time()` returned 946685100 at `eval_time: 5m`).
Each threshold was changed once to confirm that the tests fail.

A new cluster fires `CNPGBackupMissing` until its first backup, a
rebuild's `-g3` clusters included; the rebuild guide takes an on-demand
backup right after the restore, which clears it.

The vmalert-tool pin and the chart's vmalert move separately under
Renovate; the comment in `mise.toml` asks to keep them together, nothing
enforces it.

Over: CloudNativePG's chart rules (`charts/cluster/prometheus_rules`,
Helm templates per namespace, no backup or archive rule); counting
instance pods instead of reading `spec.instances` (a deleted pod and a
smaller cluster look the same); a fixed instance count per cluster in the
rule (a second place to change).

Evidence: command output on 2026-12-02 (instance pod `/metrics`, VMSingle
label values, `kubectl get backup -A`, the 14-day maxima above);
docs (plugin-barman-cloud "Observability"; vmalert-tool page); source
(plugin v0.16.0 `metrics.go`; CloudNativePG `default-monitoring.yaml`;
kube-state-metrics chart 8.6.0 `values.yaml` and `templates/role.yaml`
in victoria-metrics-k8s-stack 0.98.1); reasoned (thresholds).

## D51 Logs budget: 512 MiB for the logs pods, 2560 MiB for observability

Decided 2026-12-03 in phase 15, by the architect; the owner asked that
day to open phase 15 (written in Turkish, translated). Adds a logs budget
next to D42's 2048 MiB for metrics; D42 stands.

- **Memory.** The logs pods (VictoriaLogs and the three vlagent pods) stay
  under 512 MiB of working set together. The whole `observability`
  namespace, metrics and logs, stays under 2560 MiB: the command of phase
  10, gate 5, keeps its form and its threshold becomes 2560 for every
  later gate that runs it. Measured before the logs were built (kubelet
  stats summary, 2026-12-03 16:15 UTC): `observability` 1554 MiB; the
  nodes had 2882, 4174 and 3421 MiB available, 10477 MiB together, so the
  2560 MiB total is a quarter of what is free.
- **Limits.** VictoriaLogs 512 MiB, each vlagent 256 MiB: ceilings, not
  the budget. CPU limits are 1 on all of them, not lower: a 200m limit
  throttled vmagent at 0.05 CPU on average (phase 12, gate 5).
- **CPU (D20).** The logs pods together use less than 0.2 CPU on average,
  a tenth of one node, read from the same stats summary
  (`usageNanoCores`). If the collector takes more, the next step is
  `collector.excludeFilter` for chatty namespaces, not a CPU limit.
- **Retention and volume size** follow from one day of measured
  ingestion and get their own record. Until then: 7 days, at most 8 GiB
  on a 10 GiB volume. A larger volume means deleting the StatefulSet and
  its PVC (the claim template is immutable and local-path does not
  expand); only logs are lost.
- **Grafana plugin.** The VictoriaLogs datasource plugin is installed from
  grafana.com at every Grafana start. A grafana.com outage may keep
  Grafana from starting (assumption, not tested); D42 already accepts a
  network dependency for the dashboards' sync Job.

Evidence: tested (stats summary above, node allocatable 1950m CPU and
7245 MiB each); chart values read in victoria-logs-single 0.13.14 and
victoria-logs-collector 0.3.10 (`helm template`); reasoned (the numbers).

## D52 Logs retention: 7 days, at most 8 GiB, on the 10 GiB volume

Decided 2026-12-04 in phase 15, by the architect, from one day of
measured ingestion. Confirms the provisional values of D51; nothing in
the cluster changes.

- **Measured.** VictoriaLogs metrics and LogsQL on 2026-12-04 at 16:00
  UTC, 23.4 hours after the pod started: about 36,000 log lines in 24
  hours (`_time:24h | stats count()`; `vl_rows_ingested_total` 32,408),
  5.8 MB of message text, 34 MB received from vlagent
  (`vl_bytes_ingested_total`) and 3.9 MB on disk
  (`vl_data_size_bytes`, storage plus indexdb). By namespace
  (`stats by (kubernetes.pod_namespace) count()`), `kube-system`,
  `observability` and `flux-system` write most lines.
- **Retention.** 7 days (`retentionPeriod: 7d`). Enough to read the logs
  of a pod that failed over a weekend; at the measured rate it is about
  30 MB. Longer retention would cost little disk but has no use the
  roadmap names; it is a one-line change when one appears.
- **Disk ceiling.** `retentionDiskSpaceUsage: 8` (GiB) stays: below the
  10 GiB claim, and only a burst of more than 250 times the measured rate
  reaches it, after which the oldest days are dropped first. The volume
  lives on the 100 GiB data disk (D14, D35; `/dev/sdb1` at
  `/var/mnt/local-path-provisioner`, 107 GB in `talosctl get
  volumestatus`), where local-path used 0.6, 1.3 and 4.1 GB on the three
  nodes (`talosctl usage`), so 8 GiB more fits on any of them.
- **Volume.** The claim stays at 10 GiB. A smaller one would mean
  deleting the StatefulSet and its claim (the claim template cannot
  change in place) for no gain on that disk.

Evidence: tested (the metrics, queries and `talosctl` output above,
2026-12-04); reasoned (the numbers).

## D53 Control plane metrics: etcd on an open plain-HTTP port, scheduler and controller manager on all addresses

Decided 2026-12-04 in phase 16, by the architect. The rolling change was
approved by the owner the same day.

- **etcd on 2381, plain HTTP.** `cluster.etcd.extraArgs.listen-metrics-urls:
  http://0.0.0.0:2381` in `talos/patches/controlplane.yaml`, from the
  [Sidero guide](https://docs.siderolabs.com/kubernetes-guides/monitoring-and-observability/etcd-metrics).
  Talos 1.14 has no etcd document of its own; `cluster.etcd` is still the
  place ([document map](https://docs.siderolabs.com/talos/v1.14/reference/configuration/document-map)).
  Talos does not restart etcd on a config change
  ([editing the configuration](https://docs.siderolabs.com/talos/v1.14/configure-your-talos-cluster/system-configuration/editing-machine-configuration)),
  so each node was rebooted, one at a time.
- **Not port 2383.** Talos 1.14 already serves etcd metrics on 2383, but
  the port asks for a client certificate (seen with `curl -v`: the server
  sends a certificate request). A certificate of the etcd CA opens all
  of etcd, not only its metrics; keeping one in the scraper is a larger
  exposure than an open metrics port.
- **The port stays open, no policy.** The roadmap's default was a Cilium
  policy that admits only vmagent. A policy on a host port needs Cilium's
  host firewall, which is off here; the Talos ingress firewall can only
  admit per port when its default action is `block`, which then has to
  list every other port of the node
  ([ingress firewall](https://docs.siderolabs.com/talos/v1.14/networking/ingress-firewall)).
  Either is a cluster-wide change larger than this phase. 2381 serves
  `/metrics` and `/health` only, no keys or values. Outside the cluster
  the node subnet is reachable only through the Proxmox host (the agent
  box and the tailnet); inside it, any pod can reach the port, as it can
  the other node ports, since no policy covers host ports. Revisit if
  the subnet is opened wider or the lab runs workloads it does not trust.
- **Scheduler and controller manager kept.** Talos 1.14 generates
  `KubeSchedulerConfig` and `KubeControllerManagerConfig` documents and
  starts both with `--bind-address=127.0.0.1` (seen in the pods'
  command). `extraArgs.bind-address: 0.0.0.0` in those documents was
  accepted: after `apply-config`, without a reboot, ports 10257 and 10259
  listened on all addresses (`talosctl netstat -l`). Both ports are HTTPS
  and check the scraper's token; vmagent's ClusterRole already allows
  `get` on `/metrics`. Their serving certificates are self-signed by the
  components, so the scrape skips verification.
- **Scraping.** victoria-metrics-k8s-stack 0.98.1 writes Endpoints with
  the three node addresses (`endpoints:` of `kubeEtcd`, `kubeScheduler`,
  `kubeControllerManager`); its default selectors look for pods Talos
  does not run. Switching the components on also switches on their rule
  groups and dashboards (etcd, scheduler, controller manager).
- **The scheduler's recording rules are off.** Group
  `kube-scheduler.rules` records latency quantiles from histograms that
  move only when a pod is scheduled, over a 5-minute rate window, so
  five idle minutes empty them; on 2026-12-04 the lab scheduled none in
  an hour (`increase(scheduler_schedule_attempts_total[1h])` was
  0), the nine recordings returned nothing and `RecordingRulesNoData`
  fired. Nothing reads them: no ConfigMap in the cluster, the Grafana
  dashboards among them, and no VMRule expression mentions
  `cluster_quantile:scheduler` (searched 2026-12-04), so the group is
  disabled rather than the alert.

Evidence: tested (the rollout on 2026-12-04: `talosctl etcd members`,
`talosctl service etcd`, `talosctl netstat -l`, `curl` on 2381 of each
node; the vmalert rules and alerts, and the search for the scheduler's
recordings); read (the pages linked above, the chart's values and
templates).

## D54 OpenTofu state: a key of its own for bucket `homelab`, and object versions for 30 days

Decided 2026-12-04 by the owner, on the architect's proposal; carried out
by the architect in the owner's OCI tenancy the same day. Replaces the
last sentence of D24.

- **The problem.** The state key in vault `homelab` was a customer secret
  key of the tenancy administrator (display name `obsidian`, 2024), so
  it read every bucket of the account (`aws s3api list-buckets` listed
  six). And the cluster's bucket-limited key (D24, `homelab-cnpg`) can
  delete under `tofu/`, because the limit is per bucket, while the
  bucket had no versioning: a lost or overwritten state could not be
  brought back.
- **A key of its own.** OCI user `homelab-tofu` (only customer secret
  keys allowed), group `homelab-tofu`, policy `homelab-tofu` with the
  same two statements as `homelab-cnpg`: `read buckets` and `manage
  objects` where `target.bucket.name='homelab'`. Its key,
  `homelab-tofu-2026-12-04`, replaced `access-key` and `secret-key` of
  item `object-storage` in vault `homelab`. The new key took about 70 s
  to be accepted. Narrowing to the prefix `tofu/` was not attempted.
- **The administrator key stays.** It is the owner's, and a copy is in
  item `OCI S3 Bucket` of vault `dotfiles`; whether to revoke it is the
  owner's choice.
- **Object versions.** Versioning is on for bucket `homelab`; a lifecycle
  rule `delete-previous-versions-30d` deletes previous versions after 30
  days, which needs policy `homelab-lifecycle` (`Allow service
  objectstorage-us-ashburn-1 to manage object-family` in the bucket).
  The bucket held 175 MB in 2,449 objects, so 30 days of old backup
  versions cost little.

Evidence: tested 2026-12-04: with the new key `homelab` lists and
`dokploy`, `general` and `obsidian` are refused; `mise run infra:plan`
reports no changes before and after versioning was switched on (plan
takes the lock file); `get-bucket-versioning` returns `Enabled`; both
CloudNativePG clusters report `ContinuousArchiving` true afterwards. Not
tested: a second `tofu` run refused by a held lock with versioning on.

## D55 obenhub reader: a role per cluster, one password, no network policy (network policy changed by D69)

Decided 2026-12-06 in phase 17, by the architect's delegate for obenhub,
under the owner's authorisation of 2026-11-30 (D46 names the three parts).

- **Namespace `obenhub`**, pod security `restricted`, as `database` and
  `keycloak`: the Collector needs no privilege.
- **A managed role on each cluster.** `obenhub_monitor`, `login`,
  `connectionLimit: 10` (per instance; assumption from obenhub's design:
  its Collector holds about one connection per receiver and database),
  `inRoles: [pg_monitor]`, through `spec.managed.roles` of
  CloudNativePG, not SQL by hand, so a rebuilt cluster gets it back from
  Git. `pg_monitor` (PostgreSQL 18, "Predefined Roles") is
  `pg_read_all_settings`, `pg_read_all_stats` and `pg_stat_scan_tables`:
  no table data, but other roles' query text in `pg_stat_activity`. The field
  `passwordSecret` must name a `kubernetes.io/basic-auth` Secret with
  `username` and `password` in the cluster's own namespace (`kubectl explain
  cluster.spec.managed.roles.passwordSecret`, operator 1.30.1).
- **One 1Password item, three ExternalSecrets.** Item `obenhub-monitor` in
  vault `homelab-cluster`, field `password`, the pattern of D25 and D39:
  Secrets do not cross namespaces, so the same item is delivered to
  `database`, `keycloak` (for the operator) and `obenhub` (for the
  Collector). The username is fixed in the template; the label
  `cnpg.io/reload` is set so a changed password is picked up promptly
  (CloudNativePG 1.30 "Database role management"; without it at the next
  reconciliation). Roles are reconciled by SQL on the primary
  (`roles/runnable.go` at v1.30.1), so adding one should restart nothing
  (read in source, not run; gate 4 of phase 17 confirms it). The inline
  form is used rather than the `DatabaseRole` resource that the 1.30
  documentation also offers: the role belongs to the Cluster it is
  granted on, and the existing manifests keep all of a Cluster in one
  object.
- **pg_hba admits the role.** `pg_hba.conf` of `postgres-1` (read with
  `kubectl exec`, 2026-12-06) ends with `host all all all scram-sha-256`,
  and `password_encryption` is `scram-sha-256`. Only `streaming_replica` and
  the pooler user need certificates. So the role connects from any pod
  address, with or without TLS; obenhub is asked to use `sslmode=require`
  (`ssl` is on). `keycloak-db-1` has the same last line (read the same day).
- **No network policy.** Read on 2026-12-06: no `CiliumNetworkPolicy` or
  `CiliumClusterwideNetworkPolicy` exists; the only `NetworkPolicy` objects
  are Flux's in `flux-system` and the one Keycloak's operator writes in
  `keycloak`, which selects the Keycloak pods (`app=keycloak`, ingress
  only), not the database pods. Cilium enforces a pod only when a policy
  selects it, so the database pods and the new namespace are open. No host
  firewall is configured in the Cilium values. Adding a default deny for
  this one reader would change every existing path; it is not added. The
  ports the reader uses, for the record: 5432 and 9187 on the cluster
  pods, and TCP 64318 on `10.0.0.11`, the obenhub gateway on the agent box
  (port chosen by obenhub's architect, assumption until its stack lands;
  reachability through the host is D46's untested assumption). If a policy
  appears later, it must admit these three.
- **Scope.** No Collector, no ServiceMonitor, nothing in `observability`,
  no change to existing roles. The monitoring role does not get
  `pg_read_all_data`.

Evidence: read (the Cluster manifests, `kubectl get` of the policy
objects and namespaces, `pg_hba.conf`, `kubectl explain` of the managed
role fields, the CloudNativePG 1.30 role documentation and source,
2026-12-06); tested (server-side dry run of the changed
manifests, which the cluster accepted); not tested: the role's
creation, a connection from `obenhub`. Those are the
gate of phase 17.

## D56 Priority for pods with a local volume

Decided 2026-12-21, between phases, after a reboot of the Proxmox host.

- **What happened.** Most pods were scheduled to k8s-3, whose CPU requests
  reached 1950m (100 %). `postgres-3` and `keycloak-db-1` have their
  volumes there (D35) and stayed `Pending` ("Insufficient cpu"): the pods
  that could have moved had priority 0, the same as the databases, and
  the scheduler evicts only pods of a lower priority. Seven Flux
  Kustomizations waited behind them. Deleting two pods that can run
  anywhere fixed it by hand.
- **Decision.** PriorityClass `local-volume` (value 1000, not the global
  default) for every permanent workload with a local-path volume: clusters
  `postgres` and `keycloak-db`, VMSingle and VictoriaLogs. When their node
  is full, the scheduler evicts pods of priority 0 there.
- **Why not only the databases.** The victims would then include VMSingle,
  which is bound to k8s-3 in the same way and would be the next pod stuck.
- **Where.** Next to local-path-provisioner. The Flux Kustomizations of all
  four workloads depend on it, directly or through `keycloak`, so the
  class exists before a pod names it.
- **Existing database pods need a restart.** CloudNativePG 1.30.1 sets the
  class only when it creates a pod and does not compare it afterwards
  (`ComparePodSpecs` in `pkg/specs/podspec_diff.go`), so changing it on a
  running cluster does nothing by itself: `kubectl cnpg restart` for each
  cluster, replicas first, then a switchover. VMSingle and VictoriaLogs
  restart on their own, with a short gap in metrics and logs.
- **Limits.** Any pod of priority 0 on the full node can be evicted. A
  single-replica one (`envoy-gateway`, `vmagent`, `keycloak-0`) is away
  until it runs on another node. A DaemonSet pod with requests (log
  collector, obenhub agent) waits until its own node has room. Clusters
  made for a restore drill have no class. The class does not spread pods
  after a reboot. A descheduler would, but is one more component for
  something this rare.

Evidence: read (scheduler events, node requests and pod priorities on
2026-12-21; `kubectl explain` of `priorityClassName` for Cluster and
VMSingle; values of chart victoria-logs-single 0.13.14; the operator's
source at v1.30.1); not tested: an eviction by this class on a full node.

## D57 Renovate: no release age for GHCR, Quay and Talos, all of Monday (who merges what: D64)

Decided 2026-12-22, between phases. Changes the schedule and the release
age that D23 took from the reference; who merges what stays as in D23 and
D44.

- **What happened.** From 2026-11-15 to 2026-12-22 Renovate opened no
  update pull request. The Dependency Dashboard held every update from
  `ghcr.io` and `quay.io`, and Talos, under "Pending Status Checks", and
  the rest under "Awaiting Schedule".
- **Release age.** Those two registries give no release date, and since
  Renovate 42 an update without one is held while `minimumReleaseAge` is
  set. `minimumReleaseAgeBehaviour: "timestamp-optional"` lets them
  through. Sources that give a date keep the three days.
- **What is lost.** A bad or malicious release of these charts and images
  is no longer held back for three days by Renovate. The architect reads
  the release notes and merges one only when it is three days old; a
  security fix may go earlier, and the pull request says so.
- **Schedule.** All of Monday instead of 00:00 to 06:00. The hosted app
  runs a repository without a merged Renovate update once a day, at a time
  it chooses, and every four hours after the first merge.
- **Over.** Ticking the boxes of the dashboard by hand every week, which
  works but hides new updates among the held ones, and no release age at
  all, which would also drop the delay where a date exists.

Evidence: read (Renovate documentation: `minimumReleaseAgeBehaviour`,
minimum release age, job scheduling of the hosted app; the docker
datasource source; the Talos preset, which returns only a version; issue
#6 on 2026-12-22); tested (`renovate-config-validator --strict`); assumed:
that the daily run missed the old window; not tested: the next scheduled
run, on Monday 2026-12-28.

## D58 Kubelet: delete unused images from 70 percent disk use

- **What happened.** On 2026-12-22, after a day of upgrades, the system
  disk of k8s-1 filled with old images. The node reported DiskPressure from
  20:55:37 to 21:00:33 UTC and took no new pods; a restore test waited for
  it. No running pod was evicted.
- **Why.** By default the kubelet deletes unused images from 85 percent
  use, and reports DiskPressure below 15 percent free. That is the same
  level, and it looks for images to delete only every five minutes, so the
  pressure can come first.
- **Choice.** `imageGCHighThresholdPercent: 70` and
  `imageGCLowThresholdPercent: 60` on every node, in
  `talos/patches/cluster.yaml`. On the 17.1 GB partition cleaning starts at
  about 12 GB and leaves about 2.5 GB before the node refuses pods.
- **What is lost.** An old image may be gone when a rollback needs it and
  is then downloaded again.
- **Over.** A larger system disk, which only delays the same event; a
  maximum image age, which would delete images although there is room; and
  other eviction thresholds, which would let the disk get fuller.

Evidence: measured (`/configz` of the three kubelets: 85, 80, 15 percent;
node conditions and disk use on 2026-12-22); read (Kubernetes 1.36 source
of the image garbage collector and its defaults, node-pressure eviction;
Talos v1.14 `KubeletConfig`); tested (`talos:apply --dry-run` on every
node: these two values are the only difference, no reboot);
tested (applied to the three nodes on 2026-12-22, no pod restarted; the
first cleanup on k8s-3 took its disk from 75 to 48 percent).

## D59 PostgreSQL 19 in place, with a new archive generation

- **Choice.** Cluster `postgres` goes from 18.7 to 19.0 with the in-place
  major upgrade of CloudNativePG: a new `imageName` in Git, and the operator
  stops the cluster, runs `pg_upgrade` on the primary's volume and builds
  the replicas again. The same pull request moves the archive `serverName`
  from `postgres-g2` to `postgres-g3`, which extends the generations of D45
  from rebuilds to major upgrades.
- **Why a new generation.** WAL of 18 cannot be replayed by 19 or the
  reverse. One archive with both would hold restore points that need
  different images. `postgres-g2` stays as the restore point of 18. (Deleted on
  2027-01-01 by the owner's decision, together with the two folders of
  generation 1, after a week on 19.)
- **`keycloak-db` stays on 18** until Keycloak supports 19; a Renovate rule
  holds it there.
- **What is lost.** About five minutes in which the whole cluster is down,
  reads included. Once 19 has taken writes, going back to 18 means
  restoring `postgres-g2`, which ends at the WAL switch before the merge,
  and losing everything after it. The plugin also deletes the `Backup`
  objects of the old generation; its files in the bucket stay.
- **The last WAL of 18 can land under the new name**, because both fields
  change while 18 still runs (seen on kind in a failed attempt). So a WAL
  switch is forced just before the merge, and a restore on 19 starts from
  the first base backup of 19. After a failed attempt a retry needs the next
  name, and the old generation a new base backup right after the revert.
- **Over.** Logical replication into a second cluster, which avoids most
  of the interruption but needs a second set of volumes and a change of
  the name clients use, for a practice database; and dump and restore,
  which is slower with more data and also needs a second cluster.

Evidence: tested (kind, 2026-12-24: three instances, forward, a failed
attempt and the way back; the lab, 2026-12-25: the last backup restored on
18.7 in 77 s and upgraded to 19.0 in 73 s with one instance, hashes of all
user tables identical, `pg_dump` and writes worked). Replicas and
archiving were proven by the upgrade itself on 2026-12-25 (about 4 min 50 s
without the database; the first backup in `postgres-g3` restored with the
same hashes).
Read: CloudNativePG 1.31, "PostgreSQL Upgrades" (the plugin does not
separate archives by itself; replicas are cloned again; no recovery to a
point in time across major versions); PostgreSQL 19.0 release notes,
"Migration to Version 19"; Keycloak's database page, which lists
PostgreSQL 14 to 18. That the alternatives are not worth their cost here is
judgment.

## D60 CPU weight 300 for the lab nodes, and no reboots by the provider

- **Choice.** `cpu.units = 300` on the three nodes; Proxmox's default is 100
  with cgroups v2. It is a weight, not a limit or a reservation: it only
  matters while the host has more work than threads.
- **Why.** The host has 12 threads and 36 vCPUs assigned; in the week before
  2026-12-25 its CPU use averaged 64 percent. The nodes lost 9 to 15 percent
  of their CPU time to steal, and etcd's fsync p99 was near 110 ms. The owner
  approved the change on 2026-12-25. Less steal is the expected effect; the
  fsync times may not move, because the disks are shared too and a CPU
  weight does not act on them.
- **Why 300.** With all 12 guests busy, 12 threads shared by weight give a
  guest with weight 300 about 300 / (3 x 300 + 9 x 100) x 12 = 2 threads,
  exactly the two vCPUs of a node. A higher weight gives nothing more. This
  assumes that the other guests have the default weight and that nothing
  else on the host competes, such as ZFS threads.
- **What it costs.** The other guests, the agent box included, get less CPU
  while the host is saturated: with every guest busy, two thirds of a thread
  each instead of one.
- **`reboot_after_update = false`.** The provider counts a change of `units`
  as one that needs a reboot, and restarts the VM by default. Nodes are
  restarted one at a time after a drain, never by an apply. The apply then
  warns that a reboot is required. For `units` it is assumed not to be:
  Proxmox should set the weight on the running VM. The pending values of
  the VM show whether it did.
- **Over.** Fewer vCPUs elsewhere (the other guests are not the lab's), and
  accepting the noise.

Evidence: tested (host figures read through the API, node steal and fsync in
VictoriaMetrics, 2026-12-25). Read: the provider's documentation and
`proxmoxtf/resource/vm/vm.go` at v0.127.0. Judgment: that steal is worth
reducing on a practice cluster.

## D61 Platform alerts from kube-state-metrics, and a short Telegram message

- **Choice.** kube-state-metrics, which already reads the CloudNativePG
  clusters (D50), also reads the `Ready` condition of every Kustomization,
  HelmRelease, GitRepository, OCIRepository, ExternalSecret,
  ClusterSecretStore, Certificate and ClusterIssuer, and the renewal time of certificates.
  Three rules in group `platform.rules` use it. It is meant to close the gap
  that D47 left.

| Alert | Fires when | For |
|---|---|---|
| `PlatformObjectNotReady` | `Ready` is not `True`, or there is no such condition; suspended Flux objects are left out | 20m |
| `CertificateRenewalOverdue` | `status.renewalTime` passed more than a day ago | 10m |
| `PlatformStateMissing` | the series of one of the eight kinds, or the renewal times, are absent | 15m |

- **State, not events.** Flux's own `Provider` and `Alert` report events,
  cover Flux only and would need a second way to Telegram. Scraping the
  controllers would add targets and does not give the condition of an object.
- **20 minutes.** `Ready` is `Unknown` during a rollout and `False` while a
  dependency is not ready; the longest timeout of a Kustomization is 15m.
  The rule drops the label `ready`, so that an object going back and forth
  between the two does not start again. A rebuild, or a slow start of a
  long dependency chain, can still fire it.
- **Renewal time, not days left.** The lifetimes here differ (90 days, and
  Let's Encrypt shortens its own), and cert-manager already knows when it
  meant to renew. A day late still leaves weeks.
- **What it does not see.** An ExternalSecret is read once a day (D49), so a
  deleted item shows up to a day later. The store reads the vault only when
  its controller starts or it changes (D49), so it can stay `Ready` while
  1Password is unreachable.
- **Message.** Alertmanager replaces a Telegram message over 4096 characters
  with an error text. The lab's template replaces the default message of
  D47: for each alert the description, or else the summary, cut at 250
  characters, and the pod, node or instance; ten alerts at most. The
  description comes first because 105 of the 174 rules that reach Telegram
  name the failing object only there (counted on 2026-12-25).

Evidence: read (kube-state-metrics 2.20.0, `customresourcestate-metrics.md`;
the Flux monitoring example, for the shape of the condition label; the
controllers' sources for the behaviour of `Ready`; 2026-12-25). Tested: unit
tests of the rules; the message rendered with `amtool` 0.35.0, 3235
characters for 40 alerts with long texts; the metric configuration run in
kube-state-metrics 2.20.0 against the lab, one series for each object; and
the gate of phase 19 on 2026-12-25. Open: when Telegram delivery itself
fails, nothing else reports it (the owner does not need that for now).

## D62 Guard rails: volumes are not pruned, failed releases retry, fewer readers of Secrets

Decided 2026-12-25, between phases, from the review of the same day.

- **Pruning.** The two PostgreSQL `Cluster` objects and the namespaces
  `database`, `keycloak` and `observability` carry
  `kustomize.toolkit.fluxcd.io/prune: disabled`. A wrong merge that drops
  one of them, or its Kustomization, leaves it running; without the
  annotation the local volumes would go with it. Removing one on purpose is
  a step by hand. The metrics volume belongs to its `VMSingle` and still
  goes with the HelmRelease; the claim of the logs has no owner and stays.
- **Retries.** helm-controller runs with `DefaultToRetryOnFailure=true`. By
  default one failed install or upgrade is final until the chart or the
  values change. Now it is tried again every five minutes, without rollback
  or uninstall. One gate instead of a `strategy` in every HelmRelease. A
  release that keeps failing still reaches `PlatformObjectNotReady` (D61),
  assumed from its `for` of 20 minutes, not tested.
- **Monitoring without Keycloak.** Kustomization `victoria-metrics` no
  longer waits for `keycloak-realm-lab`. The login needs the realm when
  somebody signs in, not when Grafana starts, and monitoring has to be
  changeable while Keycloak is down. `local-path-provisioner`, which came
  through Keycloak, is now named. In a rebuild monitoring starts while the
  databases still recover, so their alerts may fire meanwhile (assumed).
- **Secrets.** The chart let Grafana and kube-state-metrics read every
  Secret in the cluster. Grafana gets a Role in `observability`
  (`rbac.namespaced`), and its sidecars look for ConfigMaps only. The
  chart's Role still names Secrets, so Grafana can read those of its own
  namespace, Alertmanager's among them. kube-state-metrics loses the
  collector `secrets`, and with it the Secret count in two dashboards.
- **`smartShutdownTimeout: 180`** on both clusters: the value they already
  have. CloudNativePG 1.31 made the default 0, so a cluster rebuilt from
  Git would have behaved differently. Whether 0 is better is for a drill.

Evidence: read (helm-controller v1.7.3: `features.go`, `atomic_release.go`,
HelmRelease specification; kustomize-controller v1.10.3: Kustomization
specification and controller; CloudNativePG 1.31.0 release notes and
source; the Grafana and kube-state-metrics charts inside
victoria-metrics-k8s-stack 0.101.0). Tested: the chart rendered with the
old and the new values differs only in these roles, the sidecars' resource
and the list of collectors; before the change `kubectl auth can-i list
secrets -A` said yes for both service accounts.

## D63 What a green `check` proves: schemas, Talos config, secrets, tool checksums

Until now `check` only proved that every kustomization builds. A misspelt
field, a Flux path that does not exist or a Talos patch that Talos refuses
passed, and showed up in the cluster after the merge.

- **kubeconform with the datreeio CRDs-catalog**, over the `flux schema`
  plugin (it also checks CEL rules, but installs outside `mise.toml`) and
  over schemas exported from the cluster (large, and stale after every
  upgrade). The catalog is pinned to a commit. Its schemas are not
  tied to the versions that run here, so it can accept a field this cluster
  does not know, or refuse a new one. A kind without a schema fails.
- **Talos**: every node's config is rendered with throwaway secrets and
  passed to `talosctl validate --strict`.
- **gitleaks on the whole history**, with two rules of our own for Proxmox
  and Telegram tokens, which the defaults missed. It knows patterns, not
  secrets: another form passes. The project gets only security patches
  from now on; its author works on Betterleaks. Look again when a rule is
  missed.
- **`mise.lock`** for linux-x64 and macos-arm64. mise-action installs with
  `--locked` when the file exists. Renovate is documented to update it with
  `mise.toml`; that the hosted app does so here is an assumption until its
  first tool pull request changes both files.
- **renovate-config-validator** runs in its own workflow, only when the
  configuration or `mise.toml` changes: it downloads all of Renovate.
- **Required checks accept GitHub Actions only** (`integration_id` 15368).

Not covered: chart values. What a chart upgrade changes is still read from a
rendered diff by hand.

Renovate also proposes the catalog commit without a release age, like the
other sources that give no date (D57).

Evidence: docs (Flux CLI plugin flux-schema, mise lockfile, mise-action, Renovate mise manager and
config validation, kubeconform README, gitleaks README), 2026-12-25.
Tested the same day: 136 of 136 resources valid; `instancez:` in a Cluster,
`kind: Certificat`, `extraArg:` in a Talos patch, a wrong Flux path and
generated GitHub, Proxmox and Telegram tokens each fail their task; Renovate 45.53.0 run
locally extracts both new pins.

## D64 Rules brought in line with practice: who merges what, releases, one correction

Decided 2026-12-25, between phases, from the review of the same day.

**Who merges what.** The rule was spread over D23, D44 and D57. In one table:

| Update | Who |
|---|---|
| GitHub Actions, mise tools, documentation tooling | architect |
| OpenTofu providers | architect, if `mise run infra:plan` shows no changes; otherwise a drill |
| Patch of a chart, an image, Flux, the Keycloak Operator or a Grafana plugin | architect |
| Minor of cert-manager, External Secrets, Envoy Gateway, the VictoriaMetrics and VictoriaLogs charts, the VictoriaLogs plugin of Grafana, Homepage, local-path-provisioner and its helper image | architect, if the release notes show no change to a value the lab sets; otherwise a drill |
| Major of any of those | drill |
| Minor or major of Talos, Kubernetes, Cilium, Flux, CloudNativePG, PostgreSQL, Keycloak, and of their command-line clients | drill |
| Patch of Talos or the kubelet | drill, a short one |
| Anything not listed | drill |

For a drill the architect writes down what changes and the procedure, and the
owner decides when. Every row waits for the three days of D57. After a merge
that touches `kubernetes/` the architect checks the cluster.

- **Talos and kubelet patches are new as a drill.** Merging one changes a
  pin in Git and nothing on the nodes; those follow with a command that
  restarts them. Without a label such a pull request looked routine, and a
  merge alone would have left the cluster behind Git. They now carry
  `upgrade-drill`.
- **OpenTofu providers are new.** They were merged this way (#121) without a
  rule. The merge changes nothing by itself.
- **The VictoriaLogs charts and plugin are new.** They came after D44 and are
  treated like the metrics chart, which D44 names.
- **`vmalert-tool` leaves the dev tools group.** It has to match the vmalert
  that the chart runs (D50). Its pull request waits for the chart and is
  merged with or after it.

**Releases.** D22 let a release mark only a closed phase. Versions 0.16.1 to
0.19.0 closed none; they were maintenance, checked on the cluster. A release
now marks a verified state of `main`, by either way. The owner still merges it.
Dependency updates stay hidden in the changelog on purpose: they are `chore`,
and Git and the pull requests hold them.

**Correction of D50.** It lists volume fill as a gap. It is true that a
single local-path volume has no series. But the volumes of a node share one
disk, local-path does not enforce the size of a claim, and node-exporter
reports that disk: `node_filesystem_avail_bytes` for
`/var/mnt/local-path-provisioner` on all three nodes. The chart's
`NodeFilesystem*` rules match it, first at 15 percent free with a falling
trend, and at 5 percent in any case. What remains a gap is which volume
fills the disk.

Over: a new label for the patches (a second word for "merging is not
enough"), and one group of `vmalert-tool` with the chart (their version
numbers differ, and the chart follows days later).

Evidence: command output on 2026-12-25 (the VMSingle query for the mount
point and the expressions in `vm-rule-node-exporter`); the review's list of
releases; pull requests #117 and #121. Judgment: the split of the table.
Not tested: a firing disk alert, and the labels on a real pull request of the
hosted Renovate app.

## D65 Agent limits: a hook against plain mistakes, and a pinned architect

Decided 2026-12-25, in phase 20.

**Model.** The architect is `claude-opus-5-6`, by full name, instead of the
alias `opus` (D19). The alias moves to a new version by itself, so the model
that makes the decisions could change without a commit. Renovate does not
track it; a new version is a pull request by hand. A model chosen with
`/model` still wins over the setting. The subagents keep their aliases: their
work is specified and checked. The owner's decision.

**Hook.** `.claude/hooks/guard.py` works in a subagent with a list of reading
commands for the cluster tools (`kubectl`, `talosctl`, `flux`, `helm`,
`cilium`, `tofu`, `op`) and refuses the rest, because AGENTS.md treats an
unlisted command that may write as a listed one. For `mise`, `gh`, `aws`,
`curl`, `wget` and `rclone` it refuses the known forms that write. In every session
it refuses shell tracing, and the merge of a release, of a pull request that
is not green, or of one without a passing `Audit:` line. `kubectl exec` is refused in subagents even for reading: its text
does not show which it is. It is a seat belt, not a boundary: it
reads the text of a command, so a script file, text piped into a shell or an
unknown tool passes, and the agent can edit it.

Over: `Bash(...)` deny rules (they apply to the main session as well, and
cannot look up a pull request).

Evidence: tested on 2026-12-25 in `bypassPermissions` mode: a subagent was
refused before the command ran, the main session was not, and the Read tool
was refused `talosconfig`. Documentation (Claude Code, hooks, permissions and
model configuration): `onFailure: "block"` and the alias. Tested on 2026-12-26:
a session started through Remote Control, and a hook that crashes in a live
session (both in the [guide](guide/20-agent-limits.md)).

## D66 Agents read with their own credentials; the owner keeps the administrator files

Decided 2026-12-25, in phase 20. The owner's decision: the read-only files are
the default for agents only. The phase first planned them for everyone, with
other names for the administrator files.

**Which file.** Claude Code sets `CLAUDECODE=1` in the commands it runs. With
it, `mise.toml` points `KUBECONFIG` and `TALOSCONFIG` at `kubeconfig.reader`
and `talosconfig.reader`. A `SessionStart` hook exports the same paths for
commands that run without mise. `LAB_ADMIN=1 mise exec -- <command>` chooses
the administrator files for one command. `talos/talos.sh` and the `bootstrap:*`
tasks choose them by themselves, so a rebuild does not need the reader first.
A missing or expired file fails; nothing falls back to the administrator.

**What it may do.** On Talos the role `os:reader`. On Kubernetes the service
account `lab-reader` with the role `view` and a role of its own for what `view`
leaves out: nodes, volumes, storage, leases, RBAC, CRDs, API services,
admission rules, ClusterIssuers, and the objects of CloudNativePG, Barman
Cloud, Cilium, Gateway API, Envoy Gateway, Keycloak and Flux Operator. A secret
value written straight into such an object, or into one that `view` covers
(VictoriaMetrics and External Secrets have fields for it), would be readable;
the manifests hold references only. No Secrets, no `exec`, and no proxy to nodes or services, because a proxy passes
more than reads. So metrics, `kubectl cnpg status` and `talosctl health` need
`LAB_ADMIN=1`. The last one was expected to work: the call is allowed, but its
etcd step is denied.

**Life.** 90 days for both; `mise run talos:reader` renews them. A token,
because deleting the account revokes it; a client certificate of Kubernetes
cannot be revoked. The Talos certificate cannot be revoked alone either, so the
90 days are its limit.

Over: read-only files for everyone (the owner would choose the administrator
file for every change, and the order of the rebuild would change), and
`os:operator` for `talosctl health` (it may also reboot).

This too is a seat belt: the administrator files stay on the box, and an agent
that names them is administrator.

Evidence: tests on 2026-12-25 in a scratch project: a Claude session, its
subagent, `mise exec` and the mise shims got the read-only path, and without
`CLAUDECODE` the administrator path; `talosctl` with a one-hour `os:reader`
certificate; the token lifetime that the API server grants (8760 h was not
shortened).

## D67 Failure drills run in a temporary cluster outside Flux

Decided 2026-12-26, in phase 21.

- **Choice.** The files of the drills are in `drills/`, a directory that Flux
  does not read. The architect applies them with `kubectl apply -k drills`
  and deletes the namespace afterwards. This is an exception to "the cluster
  changes through merged pull requests", for namespace `drill` only: Flux
  would repair what a drill breaks, and between drills nothing should run.
- **The files are checked and kept current** like those under `kubernetes/`:
  the same lint tasks build and validate them, and Renovate moves the image in
  the same pull request as that of cluster `postgres`.
- **`drills/run.py` has the namespace fixed in it.** It takes no argument that
  could name another cluster.
- **The bucket key.** `drill` gets the Secret `object-storage` through its own
  `ExternalSecret`, the same key as the live clusters (D25). It can also
  reach their archives. Only the Barman Cloud plugin uses it, under a
  `serverName` that starts with `drill-`; no script reads it. A key of its own
  would reach as far, because access is granted per bucket (D54).
- **A client of its own.** `drills/writer.pl` records what the client was told
  on a volume outside the database. `pgbench` cannot do this: a client that
  loses its connection stops. Two of them run at once, because a server that is
  shutting down refuses new connections while it still serves the open ones:
  one keeps its session, the other connects again for every row.
- **Over.** The cluster in namespace `database`, which needs no second Secret
  but puts commands that kill pods next to the live cluster; and a `kind`
  cluster on the box, which has no local volumes on three machines and no
  CloudNativePG setup like that of the lab.

Evidence: `writer.pl` was tested on 2026-12-26 against a container of the
19.0 image that was killed, made read-only and frozen: 2111 acknowledged rows,
none missing, and the interruptions were in the record. `run.py` was tested
the same day against such a container behind a stand-in for `kubectl`, not yet
against a cluster: in a smart shutdown of 12 s the open session was interrupted
for 3.2 s and new connections for 15.3 s. PostgreSQL 19 documentation,
`pgbench`. That Flux would repair a drill is judgment.

## D68 What the first failure drills decided for the databases (service level extended by D74)

Decided 2026-12-26, at the end of phase 21. The measurements are in
[Database drills](guide/21-database-drills.md).

- **`smartShutdownTimeout` should be 0, not 180** (D62 left this to a drill).
  With 180, a primary whose pod is deleted serves its open sessions for three
  minutes and refuses every new one: about 200 s in three of three runs. With 0
  it was 17 to 22 s for both, in three of three, and no acknowledged commit
  was lost either way. The change to `postgres` and `keycloak-db` is a pull
  request of its own, because this phase does not touch them.
- **Service levels for `postgres`**, first version, for a primary
  whose pod or process is lost (losing a node was not measured): no write for at most 60 s (measured: 17 to 32 s with
  `smartShutdownTimeout` 0 or a crash), and as target no more than the
  acknowledged commits of the last second lost (measured: one commit in one run of twelve crashes and deletions;
  replication is asynchronous). A planned switchover is not faster: 15 to 24 s.
  Deleted rows back within 15 minutes of knowing the time (measured: 8 min
  12 s with an hour of WAL). A base backup of the same day can mean more WAL,
  so this holds only while `postgres` writes little.
- **Query statistics on `postgres`: yes**, with the pull request above. On
  `drill` their cost in throughput was smaller than the noise of the
  host (memory was not measured), and without them
  a slow query cannot be found afterwards. Loading the library restarts every
  instance, so one interruption serves both changes.
- **A replica that the operator fences as diverged is rebuilt**, not repaired:
  `kubectl cnpg destroy <cluster> <instance>` took 48 s. In the one case seen,
  the replica had already followed the new primary, so the fence was probably
  a false alarm; lifting it does not help, because the operator fences again.

Over: synchronous replication, which would remove the loss, stays with the
phase that measures its cost.

Evidence: tested (2026-12-26 on cluster `drill`, CloudNativePG 1.31.0,
PostgreSQL 19.0). Read: the source of release 1.31 for the detection of
diverged replicas (`pkg/postgres/wal.go`, `diverged_replicas.go`). The limits
of 60 s, one second and 15 minutes are judgment on top of the measurements.

## D69 Pods are denied the private network of the host, the tailnet and four ports everywhere; the rest stays open

Decided 2026-12-27, in phase 22. Replaces "No network policy" of D55.

- **One deny policy, no default deny.** `deny-host-egress`, a
  `CiliumClusterwideNetworkPolicy` in `cilium-config`, denies every pod
  `10.0.0.0/24` (the host and its other guests), `10.0.6.1` (the same host as
  gateway of the nodes) and `100.64.0.0/10` (the tailnet). Before it, a pod in
  `default` opened connections to Proxmox and SSH on the host and to SSH on the
  agent box.
- **obenhub keeps one port.** Pods in namespace `obenhub` reach TCP 64318 on
  `10.0.0.11` (D55). A deny wins over an allow, so the exception is a second
  rule for that namespace, which denies the other TCP ports and all UDP ports
  of that address. ICMP to it stays open.
- **Open on purpose.** Host-network pods (Cilium, node-exporter, the control
  plane) are not selected; closing them needs the host firewall of Cilium,
  which can lock the nodes out. The policy denies nothing between namespaces, so a
  pod still reaches the port of every database; the password is the limit there.
- **Four ports on every address.** The host also has an address outside these
  ranges, which the rules above do not cover. So pods are denied TCP 22, 111,
  3128 and 8006 and UDP 111 (SSH, rpcbind, SPICE and the web interface of
  Proxmox) to every address outside the cluster. A rule by port keeps the
  address out of a public repository. The price: a pod cannot use SSH to the
  internet (Git over SSH, for example); none does today. Other ports of the
  host stay open on that address.
- **Phase 14 needs an exception.** Its exporter on `10.0.6.1` would be scraped
  by vmagent, a pod that this policy denies.
- **Over.** Default deny for every namespace: each new application would need
  its own list, and the gain in a cluster with one operator is small.

Evidence, all of 2026-12-27. Tested with TCP probes from a pod in `default`
and one in `obenhub`: every target open before; with the two rules for the
ranges live, the ranges closed, TCP 64318 open for `obenhub`, and DNS, the
internet, the API and `10.0.6.20` open. The rule for the four ports was tested
in a separate namespaced policy bound to these two pods: the ports answered on
the other address of the host before it, UDP 111 included, and not with it.
Its probe as part of the policy is gate 1 of phase 22. Read, not probed: the
policy map of a collector, which leaves TCP 64318 as the only TCP or UDP port
to `10.0.0.11`. Neither probed nor read: the tailnet range on a real address.
Also read: Cilium 1.20 documentation and source on deny rules and
`enableDefaultDeny`; the connection tables of the three nodes.

## D70 Charts are pinned by digest, next to the tag

Decided 2026-12-27, in phase 22.

- **Why.** A tag can be moved. With D33 a moved chart tag starts no upgrade by
  itself, but the new content arrives unseen with the next upgrade, with a
  changed value, or in a rebuild. It has happened: tag 0.0.5 of the dashboards
  chart gave another digest and another dashboard file on 2026-12-27 than when
  it was installed on 2026-11-17.
- **How.** `ref.digest` next to `ref.tag` in the `OCIRepository`. Flux fetches
  the digest and does not look at the tag; the tag stays for people and for
  Renovate, whose flux manager moves both together. All twelve are pinned, and the two
  tasks that install Cilium and flux-operator before Flux exists use the digest
  too.
- **A digest update without a new version means that a tag was moved.** It is
  not routine: find out why before merging it. Renovate labels it `moved-tag`. Merging it does not deploy
  the new content by itself either (D33).
- **What it does not cover.** The container images inside a chart keep the
  tags or digests the chart gives them.
- **The Keycloak Operator stays on its tag.** The phase planned
  `ref.commit`, and it cannot work: the commits of its releases (26.7.0 to
  26.8.4 were checked) are on no branch of the upstream repository, only on
  their tags, and source-controller looks for a commit on the branches. The
  source would fail, and a rebuild would not get the operator. The owner
  accepted the risk of a moved tag on 2026-12-27. The other way, a copy of its
  manifests in this repository, would add manual work to every update of
  Keycloak.
- **Over.** Signature checks with cosign for every source: more to configure and
  to keep current per publisher, and a digest that a person merged closes the
  same gap.

Evidence, 2026-12-27. Read: the Flux documentation, source-controller 1.10.3
and helm-controller 1.7.3. Tested: a clone with the Git library of
source-controller 1.10.3 finds tag 26.8.4 and fails with its commit; a local dry
run of Renovate 45.53.0 on a copy with an older chart proposed 0.0.5 to 0.0.6
with the matching digest, and a digest update for a wrong digest of 0.0.5.
Live: the chart of the CloudNativePG dashboards was pinned first; its source
reported the digest and the Helm revision did not change.

## D71 The secret store serves a list of namespaces

Decided 2026-12-27, in phase 22.

- **`conditions.namespaces` on `ClusterSecretStore` `onepassword`**: the six
  namespaces that have an ExternalSecret, and `drill`, which exists only during
  a failure drill (D67). Before, a manifest in any namespace could read every
  item of vault `homelab-cluster`.
- **What it does not do.** A listed namespace still reads the whole vault. The
  limit is against a namespace that has no business with secrets, for example
  that of a chart written by others.
- **The price.** A new application with a secret needs one more line. The page
  "Add an application" has the step.
- **Over.** A label on the namespaces: whoever writes the manifest of a
  namespace could give it the label, and the list would be in no single place. One
  store and one vault per namespace: a service account each, for one operator.

Evidence, 2026-12-27. Read: `kubectl explain`, the External Secrets
documentation and the source of 3.0.0 (a refused ExternalSecret reports an error
and its Secret stays). Tested: a server-side dry run. The refusal itself is
gate 5 of phase 22.

## D72 Ten wrong passwords lock a Keycloak user for a minute

Decided 2026-12-27 by the owner, in phase 22.

- **Realms `lab` and `master`.** Brute force detection is on, with a temporary
  lockout: `failureFactor` 10, `waitIncrementSeconds` 60,
  `maxFailureWaitSeconds` 900, `maxDeltaTimeSeconds` 43200. Before, Keycloak
  accepted any number of wrong passwords.
- **Why these values.** Ten attempts forgive typing errors, and the longest wait
  is 15 minutes, so nobody has to be unlocked by hand. Guessing gets slow: after
  the first ten, about one attempt a minute, and fewer later. Two wrong
  passwords within one second also lock the user for a minute; that is a
  default of Keycloak, and it stays.
- **The price.** Whoever knows a user name can lock that user out, the
  administrator too. The tailnet, the guests on `vnet0` and every pod in the
  cluster reach the login page. Someone who is already logged in is not asked for the password.
- **Two places.** `KeycloakRealmImport` does not change an existing realm (D41),
  so the values were set with `kcadm.sh`. For `lab` they are also in
  `realmimport.yaml`, for a realm that is created new. No file describes
  `master`: a rebuild without the backup of `keycloak-db` has to set it again.
- **Over.** A permanent lockout: one person could shut the only administrator
  out until someone repairs the database.

Evidence, 2026-12-27. Tested with a temporary user in `lab`: not locked after
nine wrong passwords, locked after ten, the right password refused while
locked and accepted 75 s later. Read: the settings of both realms before and
after, and in the source of 26.8.4 the lock after two quick failures. Not
tested: that lock, a lockout in `master`, and how the wait grows after more
failures.

## D73 The operator of CloudNativePG and its backup plugin run twice

Decided 2026-12-28, in phase 23, from its measurements.

- **Two replicas of each, never two of the same on one node.** Only the operator
  promotes a replica. It ran once, and so did the Barman Cloud plugin. When their
  node died together with the primary, nothing was promoted until Kubernetes
  had moved the pods.
- **Why the plugin too.** The operator loads the plugins of a cluster before
  it looks at the instances, and stops there when one does not answer. A second
  operator alone would wait for the plugin of the dead node.
- **The price.** Two more pods. An upgrade of the plugin still stops both
  replicas at once, because its chart allows only `Recreate`. It should not be
  upgraded while a node is down: Kubernetes would wait for the pod of the dead
  node before it starts new ones, and without the plugin nothing fails over.
  The operator can be upgraded then, because its rollout removes a pod before
  it adds one.
- **Over.** A shorter eviction time for the two pods: still one copy, and a
  short network fault would move it.

| Three runs each, primary on the stopped node | Seconds without a write |
|---|---|
| operator and plugin on another node | 106, 84, 88 |
| operator and plugin on the stopped node | 460, 408, 400 |
| the same with two replicas of each, 2026-12-28 | 90, 83, 90 |

Evidence. Tested 2026-12-27 and 2026-12-28: the runs above. In the first two rows
both pods were always on the same node, so the share of each was not measured. Read: the source of CloudNativePG
1.31.0 (`internal/controller/cluster_controller.go`), its issue 11655 (open, the
same effect with the plugin alone), and the release notes of plugin 0.16.0,
which allow several replicas. Not tested: an upgrade while a node is down (read
in the source of the Deployment controller of Kubernetes 1.36).

## D74 `postgres` replicates synchronously, `keycloak-db` does not; service level for a lost node

Decided 2026-12-28, in phase 23. D68 left both open.

- **`postgres`: `method: any`, `number: 1`, `dataDurability: required`, with
  `failoverQuorum`.** A commit is acknowledged when one of the two replicas has
  it, and a replica is only promoted if no such commit can be missing on it.
- **What it saves.** A primary that the network had cut off went on
  acknowledging writes for about 11 s, and 508 to 742 of these commits were lost,
  in four of four runs. With `required` none was, in eleven runs of five kinds.
- **What it costs.** `pgbench` was about 30 percent slower (126 transactions per
  second instead of 179), far above what `postgres` needs. With both
  replicas away writes stop. With one replica away, as in a node upgrade
  or while a replica is rebuilt, writes go on but nothing is promoted by itself
  if the primary fails too: the operator cannot know that the last replica
  has every commit. Repairing a missing replica is therefore urgent, and node
  work is done one node at a time.
- **Why not `preferred`.** It was still 20 percent slower than none,
  and gives the promise up when it is needed. It did not keep the writes going
  either when the network to the replicas was cut.
- **`keycloak-db` stays asynchronous.** It has two instances, so `required` would
  stop logins whenever its one replica restarts.
- **Service level for `postgres` when its node is lost:** no write for at most
  120 s, and no acknowledged commit lost, as long as both replicas were healthy
  before. Measured: 83 to 90 s with two operators and
  asynchronous replication, 100 to 105 s with `required` and one operator on
  another node. `required` with two operators was not measured. For a lost pod or
  process D68 stays, but the second of lost commits that it allows is now none
  (measured for a pod deleted by force, inferred for the others).
- **Known limits, open upstream on 2026-12-28.** A replica that is still being
  cloned can confirm commits (12309): if the primary and the other replica fail in that
  time, they can be lost. After the loss of the primary and a replica together
  the operator may also fail to create the missing replica again (11729). A switchover does not check that enough
  replicas are healthy (11967). A former primary may not rejoin while clients
  hold every connection (12322).

Evidence. Tested 2026-12-27 and 2026-12-28 on cluster `drill`
(guide 23): the failures, `pgbench`, turning the
setting on and off without a restart of PostgreSQL, and a new cluster with
`required` from an archive, ready with three instances after 202 s. That one had
no WAL archive of its own and no managed role, which `postgres` has. Read: the
documentation and source of CloudNativePG 1.31. Judgment: the 120 s. Not tested:
the setting on `postgres` itself under a failure, and a failover with
`failoverQuorum` after two instances are lost.

## D75 If one service ever has to be public: a plan, nothing is built

Written 2027-01-01. The owner uses the lab alone, over the tailnet, and sees a
small chance that one service will have to be reachable for others. This record
is the plan for that day, so that it is not improvised. Building it is a phase
with its own gate, and the facts below are read again first.

- **First question: who needs it?** For a few known people, no public service:
  they are invited into the tailnet. Before the first invitation the tailnet
  policy is narrowed, because today it opens both subnets to every member. A
  grant for invited users names one address and port, `10.0.6.20/32` and
  `tcp:443`. Sharing a single machine does not work here: a shared machine does
  not pass on the subnets behind it. Behind that address are all names of the
  gateway, so each application's login still counts.
- **If it must be public: Cloudflare Tunnel.** `cloudflared` runs in the
  cluster and only opens connections outward (port 7844), so the host needs no
  open port and its address stays out of DNS. The price: Cloudflare ends the TLS
  connection and can read the traffic, a request body is limited to 100 MB on
  the free plan, and serving video or other large files is not allowed there.
- **A second Gateway, not the existing one.** The listener of Gateway `lab`
  accepts routes from every namespace; a tunnel to it would publish Grafana and
  Keycloak with the application. The public Gateway has a Service of type
  `ClusterIP`, accepts routes only from namespaces with one label, and is the
  only thing the tunnel points at.
- **A name of one level,** `app.savdert.com`. The free certificate of Cloudflare
  does not cover `app.lab.savdert.com`.
- **Keycloak stays private.** A public login would need a public host name, and
  with it a new issuer: every client would have to change, everyone would log
  in again, and passkeys might have to be registered again. So the public
  application uses a login of its own, or Cloudflare Access in front of it
  (one-time PIN by email; free for up to 50 users).
- **Before it opens:** a network policy that lets the application reach its own
  database and nothing else in the cluster (D69 denies nothing between
  namespaces); a rate limit in Envoy Gateway, which needs no Redis but counts
  for each proxy separately; a way to apply a security fix on the day it comes
  out, not on Monday (D57); and a new answer to "the data is disposable" (D16),
  which does not hold for the data of other people.
- **Over.** Tailscale Funnel: beta, and only under a `ts.net` name; good enough
  to show something for an hour. Pangolin on a rented server: one more public
  product to patch. A forwarded port on the Proxmox host, or a proxy of our own
  on a rented server: the last resort, because the host also runs guests that
  are not part of the lab.

Evidence: read on 2026-12-31 (Cloudflare documentation on tunnels and firewalls,
Universal SSL, Workers limits for the size of a request, one-time PIN, plans,
service-specific terms; Tailscale documentation on Funnel, sharing and grants;
Envoy Gateway on `EnvoyProxy` and local rate limits; Gateway API on
`allowedRoutes`; Keycloak on the hostname, OpenID Connect Core on the issuer);
read in this repository (`gateway.yaml`, D69); owner's statement of 2026-12-25 on
who uses the lab. Assumptions: that the grant for invited users works as
written, no example of it was found; which client address Envoy sees behind the
tunnel, on which the rate limit depends.

## D76 The web interface of the Flux Operator is off

Decided 2027-01-01. The chart turns it on by default, without a login, and it
reads objects with the operator's service account, which is bound to
`cluster-admin`. The chart's network policy lets every namespace reach it.
Until version 0.66.0 a request for the kind `secret` in lowercase returned the
values of a Secret unmasked (GHSA-f4ch-4696-rx5x, moderate), to anyone in the
cluster who knew its name and namespace. The lab ran 0.65.0.

- **Choice.** `web.enabled: false` in the HelmRelease, and the same values in
  `bootstrap:flux`, so that a rebuild never starts with it on. This also removes
  the chart's network policy for port 9080 and two roles that can read
  everything.
- **Why not only the upgrade.** 0.66.0 fixes this one way to read a Secret. An
  interface without a login and with these rights stays a risk, and nobody uses
  it: the `flux` command shows the same, and alerts report what is not Ready.
- **Over.** A login for the interface through Keycloak: one more client and one
  more thing to keep up to date, for something that is not needed.

Evidence: read (the advisory, the chart); rendered (0.65.0 with and without the
value); seen on the cluster on 2027-01-01 (port 9080 on the Service, the network
policy, the binding to `cluster-admin`), and after the change the same day
(the operator starts no web server, the policy and both roles are gone; the port
is still listed in the Service, see [Flux](guide/03-flux.md#when-it-goes-wrong)). Not tested: reading a Secret through
it. Whether it was ever used that way is not known.
