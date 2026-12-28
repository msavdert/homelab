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

## Phase 0: repository foundation

The repository checks every change, publishes its documentation, cuts
releases and receives update pull requests. The model is the owner's
`obenhub` repository (`/home/agent/work/obenhub` on the box); copy its
mechanics and leave what is specific to that project.

**Needs from the owner**
- When the release pull request exists: approve its workflow run in the
  Actions tab so that the required checks run on it (obenhub works the same
  way). Commit and push permission is granted (see `AGENTS.md`), and the
  owner has installed the Renovate app.

**Read first**
- In obenhub: `AGENTS.md` (the change flow), `CONTRIBUTING.md` (ruleset and
  release notes), `.github/workflows/` (`ci.yml`, `pr-title.yml`,
  `release-please.yml`, `docs.yml`), `release-please-config.json`,
  `renovate.json`, `.github/pull_request_template.md`,
  `scripts/check-commits.sh`.
- Zensical: "Publish your site" at zensical.org, for the Pages workflow.
- Renovate: the `terraform`, `flux`, `github-actions` and `mise` managers,
  and how `home-operations/renovate-presets` tracks Talos versions
  (`apps/talosFactory.json5`).
- GitHub: repository rulesets API, to create the `main` ruleset from the
  command line.
- release-please: which commit types open a release pull request, and how
  obenhub gets the required checks to run on that pull request
  (`CONTRIBUTING.md` there: its workflows need an approval in the Actions
  tab because the pull request is opened with the workflow token).

**Build**
- `mise.toml`: pinned versions of `opentofu`, `talosctl`, `kubectl`, `helm`,
  `flux2`, `cilium-cli`, `uv`; tasks `docs:serve`, `docs:build` and
  `check`. `check` runs what can be validated without a cluster; in this
  phase that is the documentation build, `python3 -m py_compile` and
  `ruff check` on `infra/host/prepare.py`. Later
  phases add `tofu validate`, `tofu fmt -check` and a Kubernetes manifest
  build.
- Workflows, every action pinned by full commit SHA, `permissions: {}` at
  the top: `ci.yml` (job `check`), `pr-title.yml` (job `semantic-title`),
  `release-please.yml`, `docs.yml` (build on pull requests, deploy to Pages
  on `main`).
- release-please in `simple` mode, tags `vX.Y.Z`, starting at 0.1.0.
- `.renovaterc.json5`: recommended presets, semantic commits, dependency
  dashboard, pinned action digests; schedule before 6am on Monday
  (Europe/Istanbul); minimum release age 3 days; groups for GitHub Actions
  and for mise tools; OpenTofu providers resolved from
  `registry.opentofu.org`. Renovate opens an onboarding pull request
  once the repository has a commit; put this configuration into that pull
  request's branch and merge it, or, if the configuration reached `main`
  another way, close the onboarding pull request.
- Pull request template: summary, how it was verified, checklist.
- GitHub settings: squash merge only, delete branches after merge, Pages
  from the workflow, GitHub Actions allowed to create pull requests (for
  release-please), and a ruleset on `main` that requires a pull request
  (no approvals), the checks `check` and `semantic-title`, linear history,
  and blocks force pushes and deletion.

**Gate**
```
mise install && mise run check                              # exits 0
curl -sI https://msavdert.github.io/homelab/ | head -1      # HTTP/2 200
opgh api repos/msavdert/homelab/rules/branches/main --jq '.[].type' | sort
```
The last command lists at least `deletion`, `non_fast_forward`,
`pull_request`, `required_linear_history` and `required_status_checks`,
and the ruleset's own record (`opgh api repos/msavdert/homelab/rulesets`
for its ID, then `.../rulesets/<id>`) has an empty `bypass_actors` list.
To see `semantic-title` fail, open a pull request titled `bad title` from
a throwaway branch, look at the check, and close it.
A pull request with a title that is not a Conventional Commit fails
`semantic-title`. A release pull request opened by release-please exists
(it appears only after a `feat` or `fix` commit reaches `main`; the first
commit of the repository is a `feat`), and its required checks have run.
The Dependency Dashboard issue exists and lists no configuration error.

**Guide**: `docs/guide/00-repository.md`: how a change travels from branch
to release, written for the owner.

## Phase 1: nodes

Three virtual machines exist and run Talos in maintenance mode.

**Needs from the owner**: nothing. The token `homelab@pve!tofu` exists
and holds exactly the four permission paths in [Host](host.md) (checked
2026-11-15). The state passphrase is in `op://homelab/tofu-state/password`.

**State backend** (D24): the `s3` backend on bucket `homelab`, key
`tofu/homelab.tfstate`, endpoint, region and keys from
`op://homelab/object-storage` (`endpoint`, `region`, `access-key`,
`secret-key`), path-style addressing, `use_lockfile = true`. All three
items OpenTofu needs (`proxmox-tofu`, `tofu-state`, `object-storage`) are
in vault `homelab`, so the tasks run one `op run` with that vault's token. The bucket was
tested with aws-cli: conditional writes are honoured, which is what the
lock file needs.

**Read first**
- bpg/proxmox provider documentation for `proxmox_virtual_environment_vm`:
  the `disk` block with `import_from`, the `initialization` block
  (`ip_config`, `dns`), `efi_disk`, `agent`, `pool_id`. The VM that the host
  test created through the raw API is the reference for the values
  ([Architecture](architecture.md), "Nodes").
- OpenTofu: state encryption (`pbkdf2` key provider, `aes_gcm` method,
  `TF_ENCRYPTION`), the `s3` backend options for non-AWS stores.
- One public repository that creates Talos VMs with this provider, for the
  resource shape only.

**Build**
- `infra/`: provider and backend configuration, one `for_each` over a map of
  the three nodes. No modules, no variables file for a second environment.
- mise tasks `infra:plan` and `infra:apply` that inject credentials with
  `op run`, and `infra:pool`, which lists the members of pool `homelab`
  through the API with the `tofu` token.

**Prove here**
- State locking with `use_lockfile` through OpenTofu itself: start a second
  `tofu plan` while one holds the lock and see it refused. The raw
  conditional write was tested; OpenTofu's use of it was not.
- Which checksum settings the backend needs on this store (the
  `skip_s3_checksum` option and the `AWS_REQUEST_CHECKSUM_CALCULATION`
  variable). A multi-object delete with the default CRC32 checksum was
  refused in the bucket test.
- That nothing readable is stored: download the state object and confirm it
  is not plain JSON.
- A fresh clone can run `infra:plan` and reports no changes.

**Gate**
```
for ip in 10.0.6.11 10.0.6.12 10.0.6.13; do talosctl get disks --insecure --nodes $ip; done
```
Each lists `sda` (22 GB: talosctl shows 20 GiB in decimal units, rounded) and `sdb` (107 GB).
```
git clone https://github.com/msavdert/homelab /tmp/fresh && cd /tmp/fresh && mise run infra:plan   # "No changes"
mise run infra:pool        # a task that lists the pool members with the tofu token
```
The pool lists exactly the VMs 201, 202 and 203 and the storage
`local-zfs`.

**Guide**: `docs/guide/01-nodes.md`.

## Phase 2: cluster

Kubernetes runs on the three nodes with Cilium.

**Needs from the owner**: nothing. The `homelab` vault service account
can create items (tested 2026-11-15 by creating `tofu-state`).

**Read first**
- Talos v1.14 documentation: the multi-document machine config
  (`KubeFlannelCNIConfig`, `KubeProxyConfig`, `KubeNodeConfig`,
  `Layer2VIPConfig`, `UnattendedInstallConfig`, `UserVolumeConfig` is for
  phase 6), "Deploying Cilium CNI", "Workloads on control plane", the
  `nocloud` platform page, and the Image Factory page for the installer
  image name of a `nocloud` schematic.
- onedr0p/home-ops: `talos/README.md`, `talos/cluster.yaml.j2`,
  `bootstrap/README.md`, `bootstrap/helmfile/`. Take the patch structure
  and the way bootstrap reads the chart version from the Flux files. Leave
  the template engine.
- Cilium documentation and the chart's `values.yaml` for the current
  release: the Talos-specific values, and the defaults of
  `rollOutCiliumPods`, `operator.rollOutPods` and `hubble.*` that D26 is
  based on. If a default differs from what D26 assumes, keep the intent of
  D26 (a changed setting restarts the agents; nothing regenerates on every
  reconciliation) and note the difference in the decision record.

**Build**
- `talos/`: `schematic.yaml`, a cluster patch, a control-plane patch, one
  small patch per node; mise tasks to render, apply, bootstrap, fetch
  kubeconfig, and to upgrade one node. The per-node patch contains only the
  hostname (`k8s-1` to `k8s-3`), set explicitly so that it does not depend
  on what the `nocloud` platform or Talos's automatic hostname provides.
  The address, gateway and resolvers come from cloud-init. Everything else
  is in the shared patches.
- Cilium values as fixed in D08 and D26.
- Cluster secrets generated once with `talosctl gen secrets`, stored in
  item `talos`, deleted from disk.
- `kubernetes/apps/kube-system/cilium/app/`: the chart reference and the
  values file. They are created here because this phase installs Cilium
  from them with Helm; phase 3 adds the Flux objects that point at the same
  files. This is the only part of `kubernetes/` that phase 2 creates.

**Decide here**
- Whether `talosconfig` and `kubeconfig` are regenerated on demand from
  1Password or kept on disk outside the repository. Prefer regeneration; it
  survives a box rebuild.

**Prove here**
- The `nocloud` disk image accepts a machine config and keeps its static
  address and hostname afterwards.
- The virtual IP comes up after bootstrap and moves when its holder
  reboots.
- Talos v1.14 `workloadIsolation` does not prevent ordinary pods on
  control-plane nodes.
- `talosctl upgrade` to the same version with the factory installer image
  works on one node (rehearsal of the upgrade path).

**Gate**
```
kubectl get nodes -o wide                    # three nodes Ready
talosctl -n 10.0.6.11 etcd members           # three members
cilium status --wait                         # OK, kube-proxy replacement on
kubectl get nodes -o jsonpath='{.items[*].spec.taints}'      # empty: no control-plane taint
kubectl create deployment gate --image=registry.k8s.io/pause:3.10 --replicas=3
kubectl rollout status deployment/gate --timeout=2m          # ordinary pods run on these nodes
kubectl delete deployment gate
```
Virtual IP failover, observed while it happens. Find the node that holds
10.0.6.10 (`talosctl get addresses` on each node), then:
```
( while true; do printf '%s %s\n' "$(date +%T)" "$(curl -sk -m 2 -o /dev/null -w '%{http_code}' https://10.0.6.10:6443/version)"; sleep 1; done ) > vip.log &
talosctl -n <holder> reboot
kubectl wait --for=condition=Ready nodes --all --timeout=10m
kill %1; awk '{print $2}' vip.log | sort | uniq -c
```
The log shows answers before and after the reboot and a gap of failed
requests (code 000) shorter than 60 seconds in between. A clean reboot
hands the address over before the node goes down, so the gap can be
zero; check that the holder rebooted (its uptime) and that another node
holds the address afterwards. A hard stop of the holder leaves a gap of
about a minute (measured 2026-11-15, [Cluster](guide/02-cluster.md)).

**Guide**: `docs/guide/02-cluster.md`, including how to rebuild the cluster
from nothing.

## Phase 3: Flux

The cluster reconciles from this repository.

**Read first**
- Flux Operator documentation: `FluxInstance`, sync from a public Git
  repository.
- onedr0p/home-ops and buroa/home-ops: `kubernetes/` tree, one application
  directory in full (`ks.yaml`, `app/kustomization.yaml`,
  `helmrelease.yaml`, `ocirepository.yaml`). Take the layout
  `kubernetes/apps/<namespace>/<app>/`. Leave components the lab does not
  have.
- Renovate `flux` manager: which file patterns must be configured.

**Build**
- `kubernetes/`: the Flux entry point and Cilium as the first managed
  application, using the same values as bootstrap.
- Bootstrap tasks for flux-operator and the FluxInstance.

**Prove here**
- Flux takes over the existing Cilium release without restarting the agent
  pods.

**Gate**
```
flux get kustomizations -A        # all Ready
flux get helmreleases -A          # cilium Ready
```
Then merge a pull request that changes one Cilium value that is visible in
the cluster (for example a pod annotation), run nothing by hand, and within
the sync interval:
```
flux get kustomizations -A        # revision equals `git rev-parse origin/main`
kubectl -n kube-system get ds cilium -o jsonpath='{.spec.template.metadata.annotations}'   # shows the new value
```

**Guide**: `docs/guide/03-flux.md`, including "how to add an application".

## Phase 4: secrets

A secret from 1Password appears in the cluster.

**Needs from the owner** (D25)
- A 1Password vault `homelab-cluster` and a service account that can only
  read it.
- That account's token in vault `homelab`, item `eso-service-account`,
  field `credential`.
- A copy of item `cloudflare-dns` in vault `homelab-cluster`.

The read-write account of vault `homelab` is never given to the cluster.

**Read first**
- External Secrets Operator: the 1Password SDK provider page.
- buroa/home-ops: `kubernetes/apps/external-secrets/external-secrets/stores/onepassword.yaml`
  and `bootstrap/kustomize/apps/external-secrets/secret.yaml`.

**Build**
- External Secrets Operator through Flux, one `ClusterSecretStore`.
- One `ExternalSecret` named `eso-gate` in namespace `external-secrets`
  that copies the `credential` field of `cloudflare-dns`. It exists to
  prove the path and is removed in phase 5, when cert-manager gets the
  real one.
- A bootstrap task that creates the `external-secrets` namespace if it does
  not exist and applies the token from `eso-service-account` as a Secret
  with `op inject`. It must work on a cluster where Flux has not run yet,
  because a rebuild runs it before Flux.

**Gate**
```
kubectl get clustersecretstore                       # Ready
kubectl -n external-secrets get externalsecret eso-gate               # SecretSynced
kubectl -n external-secrets get secret eso-gate -o jsonpath='{.data.credential}' | base64 -d | sha256sum
OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)" op read op://homelab/cloudflare-dns/credential | tr -d '\n' | sha256sum
```
The two hashes are equal. The value itself is never printed.

**Guide**: `docs/guide/04-secrets.md`, including "how to add a secret".

## Phase 5: ingress

One test service answers over the tailnet with a valid certificate.

**Needs from the owner**
- The owner's own device for the positive test. The tailnet side is done:
  the subnet router advertises 10.0.6.0/24 and the policy grants members
  access to it (checked 2026-11-15, see `notes/history.md`).

**Read first**
- Cilium documentation for the current release: "LoadBalancer IP Address
  Management (LB IPAM)" and "L2 Announcements": the Helm values to enable
  them, `CiliumLoadBalancerIPPool`, `CiliumL2AnnouncementPolicy`, and the
  note on Kubernetes client rate limits.
- Envoy Gateway: installation with Helm, `GatewayClass`, `EnvoyProxy`
  settings for the proxy Service (a fixed load-balancer address), TLS with
  cert-manager.
- cert-manager: Cloudflare DNS-01 issuer, Gateway API support
  (`enableGatewayAPI`), and that the Gateway API CRDs must exist first.
- How the reference repositories install the Gateway API CRDs and Envoy
  Gateway (`kubernetes/apps/network/envoy-gateway/` in onedr0p/home-ops).

**Build**
- Cilium: enable LB IPAM and layer-2 announcements; a pool 10.0.6.20 to
  10.0.6.29; an announcement policy for the node interface.
- cert-manager with a Let's Encrypt `ClusterIssuer` using the token from
  item `cloudflare-dns`, delivered by External Secrets.
- Envoy Gateway, one `Gateway` at 10.0.6.20 with the wildcard certificate
  for `*.lab.savdert.com`, an echo service with an `HTTPRoute`.
- The DNS record `*.lab.savdert.com`, type A, value 10.0.6.20, not proxied.

The DNS record is created by a small idempotent script behind the mise task
`dns:apply`, in the style of `infra/host/prepare.py`, using the Cloudflare
API with the token in `cloudflare-dns`. It is one static record: no
controller in the cluster and no second OpenTofu root.

**Decide here**
- Who installs the Gateway API CRDs: the Envoy Gateway chart or a separate
  Flux Kustomization. Criterion: the CRDs must exist before cert-manager
  starts with Gateway API support and before any `Gateway` is applied, and
  a Renovate update of Envoy Gateway must not silently change the CRD
  version cert-manager depends on. Do what onedr0p/home-ops does unless it
  fails that criterion, and express the order with `dependsOn`.

**Prove here**
- Cilium answers ARP for 10.0.6.20 on the Proxmox VNet bridge and the
  address moves when the announcing node goes away.
- A public DNS record with a private address resolves on the owner's
  device. Some home routers drop such answers (DNS rebinding protection).
  If that happens, the fallback is a global nameserver override in the
  tailnet's DNS settings (for example 1.1.1.1), which bypasses the router;
  record which was needed.
- The certificate is issued with DNS-01 by the token in `cloudflare-dns`.
  The token was checked on 2026-11-15: it sees only zone `savdert.com` and
  can create and delete a record.

**Gate**
```
# from the agent box (it reaches the subnet through the host):
curl -sS -m 10 https://echo.lab.savdert.com/ -o /dev/null -w '%{http_code} %{ssl_verify_result}\n'    # 200 0
# from the owner's device on the tailnet: the same command, same result
# from the owner's device with Tailscale switched off:
curl -sS --connect-timeout 5 https://echo.lab.savdert.com/; echo "exit $?"                           # exit 7 or 28 (no route), not 6 (DNS)
```
Address failover, observed while it happens, from the agent box:
```
kubectl -n kube-system get lease | grep l2announce          # shows which node announces 10.0.6.20
( while true; do printf '%s %s\n' "$(date +%T)" "$(curl -s -m 2 -o /dev/null -w '%{http_code}' https://echo.lab.savdert.com/)"; sleep 1; done ) > lb.log &
talosctl -n <that node> reboot
kubectl wait --for=condition=Ready nodes --all --timeout=10m
kill %1; awk '{print $2}' lb.log | sort | uniq -c
```
The log shows 200 before and after and a gap shorter than 60 seconds.

**Guide**: `docs/guide/05-ingress.md`, including "how to expose a service"
and how the tailnet reaches the lab.

## Phase 6: storage

A volume keeps its data across a node reboot.

**Read first**
- Sidero "Local storage" guide and the Talos `UserVolumeConfig` reference.
- local-path-provisioner: `nodePathMap` and the Helm chart or manifest
  source the reference repositories use.

**Build**
- `UserVolumeConfig` on `/dev/sdb` for all nodes; local-path-provisioner
  through Flux with its path set to the volume's mount point; one
  StorageClass, set as default.
- The provisioner's namespace is labelled
  `pod-security.kubernetes.io/enforce: privileged`: its helper pods mount
  host paths, which the default pod security level refuses (Sidero local
  storage guide).

**Gate**
```
kubectl apply -f <a test pod with a 1Gi PVC that writes a timestamp to /data/proof>
kubectl exec storage-test -- cat /data/proof                 # note the value and the node
kubectl exec storage-test -- df -h /data                     # about 100G: the data disk, not the 20G system disk
talosctl -n <that node> get mountstatus                      # lists the user volume on /dev/sdb
talosctl -n <that node> reboot
kubectl wait --for=condition=Ready pod/storage-test --timeout=10m
kubectl exec storage-test -- cat /data/proof                 # same value, same node
kubectl delete -f <the test manifest>
kubectl get pv                                               # the test volume is gone
```
The test manifest is applied by hand and is not committed.

**Guide**: `docs/guide/06-storage.md`, stating plainly that volumes are
bound to a node and what that means during a drain.

## Phase 7: first database

A PostgreSQL cluster runs, is backed up and is restored to a point in time.

**Needs from the owner**
- An access key that can reach only bucket `homelab`, stored in vault
  `homelab-cluster` as item `object-storage` (`access-key`, `secret-key`,
  `endpoint`, `region`, `bucket`). The key the workstation uses reaches
  every bucket of the account and is not given to the cluster.

**Read first**
- CloudNativePG documentation for the current release: installation,
  the Barman Cloud Plugin (`ObjectStore`, plugin configuration on the
  `Cluster`), recovery and `recoveryTarget`.
- The plugin's "Object stores" page: the checksum environment variables for
  S3-compatible stores (`AWS_REQUEST_CHECKSUM_CALCULATION`,
  `AWS_RESPONSE_CHECKSUM_VALIDATION`).

**Build**
- The operator and plugin through Flux; the cluster with the parameters
  fixed in D27; scheduled base backup and WAL archiving to the bucket.

**Prove here**
- The bucket accepts the plugin's retention deletes. In the bucket tests a
  multi-object delete was refused both with the default checksum and with
  `when_required`, and accepted only with CRC32C (D24). By its source, the
  plugin's sidecar has no way to use CRC32C (D36). Test it early in the
  phase: take a second base backup with a manual `Backup`, delete the older
  one with `barman-cloud-backup-delete` inside the sidecar and check the
  bucket. If deletes fail, apply the
  fallback fixed in D24 and say so in the guide.

**Gate**
1. `kubectl cnpg status <cluster>`: three instances, continuous archiving
   working, a completed base backup.
2. With `psql` on the primary: insert a row, note `now()`, insert a second
   row. Force a WAL switch (`select pg_switch_wal()`).
3. Create a second `Cluster` with `bootstrap.recovery` from the object
   store and `recoveryTarget.targetTime` set between the two inserts.
4. `select` on the restored cluster returns the first row and not the
   second.
5. `kubectl drain` the node of the primary: `kubectl cnpg status` shows a
   replica promoted, and a `psql` through the `-rw` Service works again
   within a minute. `kubectl uncordon` the node; `kubectl cnpg status`
   shows three healthy instances again.
6. Retention: an expired base backup and its WAL are gone from the bucket.
   Split in two by D37:
   - 6a, closes the gate: `barman-cloud-backup-delete` with a retention
     policy (`REDUNDANCY 2`), run from the sidecar image against the
     bucket, removes the older backups and the WAL before the oldest kept
     backup; a direct listing of the bucket confirms it.
   - 6b, a follow-up that does not hold the next phase: the plugin's own
     retention run removes a backup that expired under `1d`, or the
     fallback in D24 is applied. Retention then goes back to `7d`.

**Guide**: `docs/guide/07-database.md`, written as a drill someone can
repeat.

## Phase 8: first application: Keycloak

Keycloak answers over the tailnet and keeps its data in its own
CloudNativePG cluster, which is backed up.

The owner named Keycloak on 2026-11-16 (D38). From here the database track
(more drills: failover, major upgrade, replica cluster) and the
application track alternate; each addition is its own small phase with a
gate.

**Needs from the owner**
- Nothing new. The architect creates item `keycloak` in vault
  `homelab-cluster` (`username`, `password`, the password generated by
  1Password) with the `homelab` service account; the owner approved this
  on 2026-11-16.

**Read first**
- Keycloak Operator documentation for the pinned release: installation
  without OLM, the `Keycloak` resource (`db`, `http`, `hostname`, `proxy`,
  `ingress`, `bootstrapAdmin`, `resources`) and the upgrade order.
- The operator's CRD at that tag, for the field names the documentation
  shows only in part (`http.httpEnabled`, the keys of the database
  Secrets).
- Whether the operator and Keycloak pods meet the `restricted` pod
  security level, from their manifests.
- How Renovate updates a Flux `GitRepository` tag, so the operator version
  does not go stale.
- CloudNativePG: a `Cluster` and `ObjectStore` in an application
  namespace, with the `object-storage` item delivered there.

**Build**
- Namespace `keycloak`, pod security level `restricted`.
- The Keycloak Operator from `keycloak-k8s-resources` at the release tag,
  its CRDs excluded from pruning (D38).
- Cluster `keycloak-db` with the defaults of D39, backups to
  `cnpg/keycloak-db/`.
- An `ExternalSecret` from item `keycloak` for the bootstrap admin, and a
  `Keycloak` resource: one instance, the database from `keycloak-db-app`,
  hostname `keycloak.lab.savdert.com`, `X-Forwarded-*` headers, plain HTTP
  behind Envoy, the operator's own Ingress off.
- An `HTTPRoute` for `keycloak.lab.savdert.com` to the operator's Service
  on port 8080.

**Decide here**
- Memory request and limit for Keycloak, from its usage after start. The
  operator's default is 1700 MiB requested and a 2 GiB limit; the sizing
  guide gives 1250 MB as the base per pod. Decided: D40.
- Backup of application volumes: none needed. Keycloak keeps its state in
  `keycloak-db`, which D15 backs up; D16 stands.

**Prove here**
- Behind Envoy, Keycloak builds its URLs from the public name: the issuer
  in the discovery document is `https://keycloak.lab.savdert.com/realms/master`.

**Gate**
1. `kubectl cnpg status keycloak-db -n keycloak`: two instances on
   different nodes, continuous archiving working, a completed base backup;
   a listing of `cnpg/keycloak-db/` in the bucket shows it.
2. From the owner's device: `curl -s
   https://keycloak.lab.savdert.com/realms/master/.well-known/openid-configuration
   | jq -r .issuer` prints `https://keycloak.lab.savdert.com/realms/master`,
   and the admin console accepts the login from item `keycloak`.
3. With `kcadm.sh` in the Keycloak pod: create realm `gate` and user
   `gate-user` in it. Delete the Keycloak pod; once the new pod is ready,
   `kcadm.sh get realms/gate` and `kcadm.sh get users -r gate -q
   username=gate-user` return both.
4. `kubectl get ns keycloak --show-labels` shows
   `pod-security.kubernetes.io/enforce=restricted`, and the operator and
   Keycloak pods run in it.

**Guide**: `docs/guide/08-keycloak.md`.

## Phase 9: start page: Homepage

A start page for the lab's applications at `home.lab.savdert.com`, which
only a user of Keycloak realm `lab` can open.

The owner chose this before monitoring on 2026-11-17 and settled the login
the same day (D41).

**Needs from the owner**
- Nothing new. The architect creates items `homepage` and
  `keycloak-lab-user` in vault `homelab-cluster` with the `homelab`
  service account; the owner approved this on 2026-11-17.

**Read first**
- Homepage installation for Kubernetes and the authentication section of
  the installation page, for the pinned release: the manifests, the
  ClusterRole, `HOMEPAGE_ALLOWED_HOSTS` and the `HOMEPAGE_AUTH_*` and
  `HOMEPAGE_OIDC_*` variables. Done 2026-11-17 for v2.8.0.
- Homepage's Kubernetes configuration: `gateway: true` and the
  `gethomepage.dev/*` annotations on an `HTTPRoute`.
- Keycloak Operator `KeycloakRealmImport` at 26.8.2: the Job it runs,
  `placeholders`, and what happens when the realm exists. Done 2026-11-17.
- Keycloak's `RealmRepresentation`, for the client and user fields used in
  the import.

**Build**
- Item `homepage` (`oidc-client-secret`, `auth-secret`) and item
  `keycloak-lab-user` (`username` `owner`, `password`) in vault
  `homelab-cluster`, values generated by 1Password.
- In `keycloak`: an `ExternalSecret` for the client secret and the user,
  and a `KeycloakRealmImport` that creates realm `lab` with the
  confidential client `homepage` (standard flow, redirect URI
  `https://home.lab.savdert.com/api/auth/callback/homepage-oidc`) and user
  `owner`, the secrets passed as placeholders.
- Namespace `homepage`, pod security level `restricted`, with Homepage
  from plain manifests in the shape of the upstream page: ServiceAccount,
  read-only ClusterRole, ConfigMap, Deployment, Service, `HTTPRoute`. The
  image is pinned and Renovate's `kubernetes` manager updates it. Login by
  Homepage's own OIDC against
  `https://keycloak.lab.savdert.com/realms/lab`; the secrets from an
  `ExternalSecret` on item `homepage`.
- Services found from `HTTPRoute` annotations (`gateway: true`); the
  Keycloak route gets the first ones.

**Decide here**
- Whether Homepage runs with a read-only root file system, from a test.
  Record the outcome with D41. Decided: yes, with every skeleton file
  mounted (D41).

**Prove here**
- The Homepage pod reaches the issuer at `keycloak.lab.savdert.com` from
  inside the cluster, through the Gateway, and trusts its certificate.
- The realm import Job runs under pod security level `restricted`
  (it copies the Keycloak pod template, so it should).

**Gate**
1. Without a session the page is closed:
   `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n'
   https://home.lab.savdert.com/` does not return the dashboard; it
   redirects to the sign-in page.
2. `curl -s
   https://keycloak.lab.savdert.com/realms/lab/.well-known/openid-configuration
   | jq -r .issuer` prints `https://keycloak.lab.savdert.com/realms/lab`.
3. From the owner's device: the sign-in goes to Keycloak realm `lab`, the
   login from item `keycloak-lab-user` is accepted, and the page shows a
   Keycloak entry found from its `HTTPRoute`, with its status up.
4. Delete the Homepage pod; once the new pod is ready, step 3 works again
   without any manual step.
5. `kubectl get ns homepage --show-labels` shows
   `pod-security.kubernetes.io/enforce=restricted`, and the Homepage pod
   runs in it.

**Guide**: `docs/guide/09-homepage.md`.

## Phase 10: monitoring

Metrics for the nodes and the databases, and a Grafana at
`grafana.lab.savdert.com` that only a user of Keycloak realm `lab` can open.

The owner left the choice of tool to the architect on 2026-11-17. Settled:
`victoria-metrics-k8s-stack`, Prometheus-format scraping, OTLP later (D42);
Grafana's own OIDC against realm `lab` (D43).

**Needs from the owner**
- Nothing new. The architect creates item `grafana` (`admin-password`,
  `oidc-client-secret`, values generated by 1Password) in vault
  `homelab-cluster` with the `homelab` service account, and the Keycloak
  client with `kcadm.sh`, under the delegation of 2026-11-17.

**Read first**
- `victoria-metrics-k8s-stack` values for the pinned version: VMSingle
  retention and storage, VMAgent, `operator.disable_prometheus_converter`,
  the `kube*` scrape switches, alerting (vmalert, Alertmanager,
  `defaultRules`) and how flags reach VMSingle.
- The VictoriaMetrics operator chart's default resources and CRD handling
  under Flux.
- Grafana generic OAuth for the Grafana version the chart pins:
  `role_attribute_path`, `allow_assign_grafana_admin`, the redirect URI,
  and `envFromSecret` or `envValueFrom` for the secrets.
- The CloudNativePG Grafana dashboard: which metrics and datasource type it
  needs, and how it is loaded (chart `cluster` or the JSON through the
  Grafana sidecar).
- `VMPodScrape` for the CloudNativePG instances: label `cnpg.io/podRole:
  instance`, port `metrics`, all namespaces.

**Build**
- Item `grafana` in vault `homelab-cluster`; client `grafana` in realm
  `lab` (standard flow, redirect URI
  `https://grafana.lab.savdert.com/login/generic_oauth`), created with
  `kcadm.sh` and written into the `KeycloakRealmImport`.
- Namespace `observability`, pod security level `privileged` because
  node-exporter needs the host network and PID namespace; the other pods
  keep the chart's own security contexts.
- The chart from its OCI repository through an `OCIRepository` and one
  `HelmRelease`: VMSingle on local-path storage, VMAgent, kube-state-metrics,
  node-exporter, Grafana. kube-proxy, etcd, scheduler and controller manager
  scraping off; Prometheus conversion off (D42).
- A `VMPodScrape` for every CloudNativePG instance and one for the
  operator, the CloudNativePG dashboard, an `ExternalSecret` on item
  `grafana`, and an `HTTPRoute` through Gateway `lab`.

**Decide here**
- Whether vmalert and Alertmanager stay. The dashboards rely on recording
  rules that vmalert evaluates; Alertmanager has no receiver yet. Record
  the outcome with D42. Decided: vmalert stays, Alertmanager off (D42).
- Retention and the VMSingle volume size, from the chart default and the
  data disk (100 GiB per node). Decided: 30 days, 20 GiB (D42).

**Prove here**
- Grafana reaches the issuer at `keycloak.lab.savdert.com` from inside the
  cluster through the Gateway (Homepage did, phase 9).
- VMAgent scrapes every node's kubelet and cAdvisor on Talos.

**Gate**
1. `kubectl -n observability get pods` shows every pod ready, and
   `flux get hr -n observability` shows the release ready.
2. Every scrape target is up: `kubectl -n observability port-forward
   svc/<vmagent> 8429` and `curl -s localhost:8429/api/v1/targets | jq
   '[.data.activeTargets[] | select(.health != "up")] | length'` prints `0`.
3. Replication is in the store: the query
   `cnpg_pg_replication_streaming_replicas{namespace="database"}` against
   VMSingle returns 2 for the primary of cluster `postgres`.
4. From the owner's device: `https://grafana.lab.savdert.com` sends the
   sign-in to Keycloak realm `lab`, the login from item `keycloak-lab-user`
   is accepted, a node dashboard shows CPU and memory for `k8s-1` to
   `k8s-3`, and the CloudNativePG dashboard shows cluster `postgres` with
   two streaming replicas.
5. The tool fits its budget. The cluster has no metrics API (D40), so the
   kubelet's stats summary is read for each node and the working set of
   every pod in `observability` is summed:
   `for n in k8s-1 k8s-2 k8s-3; do kubectl get --raw
   /api/v1/nodes/$n/proxy/stats/summary; done | jq -s '[.[].pods[] |
   select(.podRef.namespace == "observability") | .memory.workingSetBytes]
   | add / 1048576'` prints less than 2048 (MiB).
6. Delete the VMSingle pod; once it is ready again, the query in step 3
   still returns data from before the deletion.

**Guide**: `docs/guide/10-monitoring.md`.

## Phase 11: rebuild and restore drill

Destroy the three nodes and rebuild the cluster from Git alone, with both
databases restored from their archives. This is the only way to prove
that Git and the bucket are enough to get the lab back (review of
2026-11-17, V1), and it is the database recovery practice the lab exists
for. Alerting, the phase the review placed before this one, is being
prepared by the owner separately and is not part of the roadmap yet.
(That was the state on 2026-11-17; alerting is now phase 12, and the
owner prepares nothing separately.)

The owner approved `tofu destroy` of the lab VMs (pool `homelab`, VMs 201
to 203) on 2026-11-17 for this drill only. Settled: both clusters
bootstrap by recovery from their previous archive and archive under a new
server name (D45).

**Needs from the owner**
- Nothing new. The drill starts after phase 7 follow-up 6b is closed, so
  that the plugin's retention run is seen on the old archive first.

**Read first** (done 2026-11-17, sources in D45)
- CloudNativePG recovery through the Barman Cloud plugin:
  `bootstrap.recovery.source`, `externalClusters[].plugin`, the empty
  archive check, `serverName`.
- What recovery does with the application database, its owner and the
  `<cluster>-app` Secret.
- Retention of the plugin when the server name changes.
- `talosctl upgrade-k8s`; how the installer image and the disk image
  relate after a Talos upgrade.
- flux-operator: how to tell that the FluxInstance is installed.

**Build** (before the destroy)
- `bootstrap:flux` ends when the two bootstrap releases are adopted and
  prints how to watch the rest (V10).
- `talos:upgrade-k8s` (D17, V11).
- A pull request, merged only after the destroy, that gives both clusters
  `bootstrap.recovery` from their current archive and a new server name
  (D45).

**Prove here**
- The plugin accepts the new server name as an empty archive and starts
  archiving; the old archive is untouched.
- Keycloak starts against the recovered `keycloak-db` with its realms,
  users and clients as before; the generated `keycloak-db-app` Secret
  works with the recovered role.
- A cluster created by recovery reconciles cleanly afterwards with
  `bootstrap.recovery` still in Git.
- New VMs boot from the disk image pinned in `infra/main.tf` and install
  the version from the installer image (V18).
- Flux adopts Cilium and flux-operator without a pod restart (D33).

**Gate**
1. Before the destroy: marker row and user exist, then a backup of each
   cluster completes after them.
   - `kubectl -n database exec postgres-1 -c postgres -- psql -d app -tc
     'select note from drill_marker'` prints the marker (run on the
     primary; created with `create table drill_marker`).
   - `kcadm.sh get users -r lab -q username=drill-marker` (Keycloak guide,
     check step 3) returns one user.
   - `kubectl get backup -A` shows a `completed` backup of each cluster
     younger than the markers.
   - A listing of `s3://homelab/cnpg/` shows prefixes `postgres/` and
     `keycloak-db/` only.
2. `tofu destroy` plan lists VMs 201 to 203 and nothing else; then the
   rebuild of guide 02, "Rebuild the cluster from nothing", with the
   recovery pull request merged after the destroy.
3. `kubectl get nodes` shows three nodes Ready; `flux get ks -A` and
   `flux get hr -A` show every object Ready.
4. `kubectl cnpg status` for `postgres` and `keycloak-db`: healthy, WAL
   archiving OK; `kubectl get cluster -A -o jsonpath` shows
   `ContinuousArchiving` True; a new backup of each completes.
5. The two commands of step 1 return the marker row and the user; the
   owner signs in to Grafana and Homepage through realm `lab`.
6. A listing of `s3://homelab/cnpg/` shows the old prefixes with their
   objects unchanged and new prefixes `postgres-g2/` and `keycloak-db-g2/`
   holding WAL and a base backup.
7. After one Flux interval, `flux get ks postgres keycloak` still Ready
   with the recovery manifest applied.
8. The time of each rebuild step is written into the guide.

**Guide**: `docs/guide/11-rebuild.md`.

## Phases 12 to 16: monitoring, the lab's own

Planned on 2026-11-17 from the gaps listed in D46. The lab builds these as
if the owner's `obenhub` did not exist (D46). They run in this order:
delivery first, because every later alert is worthless without it; then
the alerts that guard data (backups, the pool); then logs and the control
plane. Backups come before the host because they need nothing from the
owner and are what is left when a disk of the striped pool dies; logs
come after the host because they add writes to a pool whose health
nothing watches yet. The owner may swap 15 and 16. Built order in the
end: 12, 13, 15, 16; the owner deferred 14 on 2026-12-04, so logs run on
a pool whose health is not watched. Every phase that adds
pods to `observability` repeats the memory gate of phase 10. External facts below were read on
2026-11-17 and carry their source; anything marked unverified is checked
in the phase's "Read first" before it is built on.

## Phase 12: alert delivery and dead man's switch

An alert reaches the owner's phone, and silence from the lab raises an
alarm somewhere outside it. Today vmalert runs with `-notifier.blackhole`
and Alertmanager is off (D42); the whole stack sits in the cluster it
watches, on one host.

**Needs from the owner**
- One thing, asked for when the phase reaches it and not before (owner,
  2026-11-17): a Telegram bot of the lab's own. When the receiver is
  the next thing to build, the architect tells the owner; the owner
  creates the bot, sends it one message so that it may answer, and
  gives the token and chat id, or the name of the item holding them.
  Everything else in the phase goes on meanwhile and the owner prepares
  nothing else, the note in phase 11 included. The rest reuses what the
  owner already runs for
  `perp-live` on the agent box, read in that repository on 2026-11-17
  (`docs/decisions/0002-canary-monitoring.md`,
  `docs/operations/monitoring.md`, `src/perplive/alarm.py`):
  - Heartbeat: the owner's healthchecks.io account. Its API key and
    project ping key are item `Healtchecks API` (spelled so) in vault
    `dotfiles`; `perp-live` creates its checks through the management
    API and pings `hc-ping.com/<ping key>/<slug>`. Its dead man's check
    alarms by email and a Bark push, both outside the host.
  - Notification: Alertmanager's own Telegram receiver with the lab's
    new bot. The bot `perp-live` pushes through (item `Hermes`, vault
    `dotfiles`) is not used, so no secret of `dotfiles` is copied into
    the cluster.
- The architect creates one check, `homelab-watchdog` (tag `homelab`),
  and attaches the channels the `perp-live` check has; which those are
  is read from the account, not from `perp-live`'s code, where the owner
  attached them by hand. The authority is the owner's instruction of
  2026-11-17 to use this account. The account also holds the dead man
  of `perp-live`, and the API key can change every check in it, so:
  count the checks first, create this one and nothing else, never update
  or delete an existing check, and show the owner the exact API call and
  the 1Password item write (fields, not values) in the pull request
  description before running either. No reply is waited for (owner,
  2026-11-17); the rule asks that the owner sees the plan. This handles credentials and writes to
  a live system outside Flux, so it takes the audit of that tier
  ([Standards](standards.md)).
- What the cluster needs becomes item `alertmanager` in vault
  `homelab-cluster`: the new check's own ping URL, not the project ping
  key, which could keep every check of the account alive, and the
  notification credential. The API key and ping key are read with the
  workstation's own account, the only one that reads `dotfiles`; the
  item is written with the `homelab` account, the only one that writes
  `homelab-cluster`; values pass in memory, never through a file. The
  item and its fields go into the table of
  [Architecture](architecture.md), "Secrets". The cluster never reads
  vault `dotfiles`.

**Read first**
- The pinned chart's values `alertmanager.enabled`, `alertmanager.spec`,
  `alertmanager.spec.configSecret` (when set, `alertmanager.config` is
  ignored) and the template `vmalert/notifiers.yaml`, which wires vmalert
  to Alertmanager only when it is enabled. Unverified: whether
  `notifier.blackhole` conflicts with that wiring; plan to remove it.
- Whether the synced default rules contain an always-firing `Watchdog`:
  `kubectl get vmrule -A -o yaml | grep -n Watchdog`. Unverified; if it
  is missing, the lab adds its own.
- The Alertmanager version the chart ships and its receiver syntax for the
  chosen channel; the healthchecks.io ping API and that it accepts
  Alertmanager's webhook POST (unverified).
- How to stop the `Watchdog` from leaving the cluster for gate 4.
  Alertmanager is a `VMAlertmanager` object that the operator reconciles,
  so suspending the HelmRelease and scaling its StatefulSet is probably
  undone at once (unverified). Candidates: scale the operator to zero
  first, or pause the object, or stop vmalert. Confirm one on the running
  version and write it into the guide.
- healthchecks.io: how many checks the account already holds against the
  free plan's 20, whether the API key may attach existing channels to a
  new check, and a period and grace for `homelab-watchdog` that fit the
  `Watchdog` repeat interval (`perp-live` uses 300 s and 900 s).
- What fires today: `ALERTS{alertstate="firing"}` against VMSingle
  (unverified: that vmalert writes `ALERTS` back to the store in this
  chart; otherwise vmalert's own `/api/v1/alerts`). Every
  alert in that list is either fixed, or switched off with a reason (the
  rules for targets D42 does not scrape are the likely ones).

**Build**
- An `ExternalSecret` on item `alertmanager` that renders the Alertmanager
  configuration; Alertmanager with one replica, pointed at it.
- vmalert without the blackhole flag.
- A rule for the path the `Watchdog` does not cover. The `Watchdog` proves
  vmalert, Alertmanager and the way out; it says nothing about vmagent
  having stopped scraping (assumption: its expression does not depend on
  scraped series). One rule alerts when no fresh `up` samples arrive.
- Routes: `Watchdog` to the `homelab-watchdog` ping URL with
  `send_resolved: false`
  and a repeat interval shorter than the check's period; everything else
  to the owner's channel, grouped so that one fault is one message.

**Decide here**
- Nothing about the channel: ordinary alerts go to Telegram through the
  lab's own bot (owner, 2026-11-17). If the bot cannot post to the
  owner's chat, stop and ask; email has no credentials named anywhere
  and is not a silent fallback.
- Whether the default rules and dashboards stay unpinned (D42). Once rules
  page a person, a change upstream changes what pages without a pull
  request. Criteria: pin (copies in Git, or the chart's sync switched off)
  if the Read-first list shows default alerts that had to be switched off;
  otherwise keep D42 and say so.
- Whether Alertmanager gets an `HTTPRoute`. It has no login of its own;
  default is no route, port-forward only.
- Silences and notification state: `emptyDir` or a volume.
- Platform alerts the default rules may lack: an `ExternalSecret` that
  stops syncing, a certificate close to expiry, a Flux object that stops
  reconciling. Each needs its controller scraped; take the ones whose
  metrics are already in the store, record the rest as a gap.
- The real fault for gate 3: one the architect can provoke and undo
  without the owner, on something the default rules watch.

**Prove here**
- The stack still fits the 2048 MiB budget of D42 with Alertmanager added
  (1310 MiB measured after 7.5 h in phase 10). If not, stop and ask.

**Gate**
1. `kubectl -n observability get pods` shows every pod ready, `flux get hr
   -n observability` ready. The running vmalert pod's arguments, not only
   the `VMAlert` object, carry no `blackhole` and name the Alertmanager:
   `kubectl -n observability get pods -o yaml | grep -c blackhole` prints
   `0` (grep then exits 1), and vmalert's notifier list shows the
   Alertmanager address.
2. A synthetic alert (a temporary `VMRule` with `expr: vector(1)`, applied
   and removed by the architect) is delivered, and its resolution after
   removal: Alertmanager's notification counter for the receiver rises
   and its failure counter does not.
3. One alert of the default rules, provoked by the fault chosen in
   "Decide here", is delivered and so is its resolution, by the same
   counters.
4. Dead man: stop the `Watchdog` with the method confirmed in "Read
   first" and check that Alertmanager or vmalert is in fact down; the
   healthchecks.io API shows `homelab-watchdog` down within its grace
   time and a notification sent; this pages the owner once, by email and
   Bark, so say so beforehand. Undo it; the check is up again.
5. One hour later the firing alerts, read the way "Read first" settled,
   are `Watchdog` only, and vmalert reports no rule group with an
   evaluation error.
6. With vmagent stopped, the no-samples rule arrives; it resolves after
   vmagent is back.
7. The memory command of phase 10, gate 5, prints less than 2048.

**Guide**: `docs/guide/12-alerting.md`.

## Phase 13: backup and database alerts

The lab is told when a backup or WAL archiving stops, for both
CloudNativePG clusters. Today the only check is a person reading
`kubectl get backup -A`.

**Needs from the owner**
- Nothing new.

**Read first**
- The live `/metrics` of one instance pod of each cluster. Backups go
  through the Barman Cloud plugin, whose metrics
  `barman_cloud_cloudnative_pg_io_last_available_backup_timestamp`,
  `..._last_failed_backup_timestamp` and `..._first_recoverability_point`
  supersede the `cnpg_collector_*` ones
  ([plugin observability](https://cloudnative-pg.io/plugin-barman-cloud/docs/observability/)).
  Unverified: that the existing `VMPodScrape` on port `metrics` already
  collects them, and what the old names show with plugin backups.
- Which instances carry the backup series (primary only, or replicas
  too) and what a cluster shows that has never completed a backup: zero,
  or no series. The rules must alert in that case as well, not return
  nothing.
- The archiver series (`cnpg_pg_stat_archiver_*`, name inferred from the
  default monitoring queries; primary only) and
  `cnpg_collector_pg_wal_archive_status`.
- CloudNativePG's sample alert rules. Anything copied records file,
  licence and commit beside it.
- `vmalert-tool unittest` for the pinned vmalert version.

**Build**
- One `VMRule` in Git, the lab's own: last successful backup older than
  the daily schedule allows; a failed backup newer than the last
  successful one; WAL archiving failing or files waiting to be archived
  piling up; a cluster with fewer ready instances or streaming replicas
  than it declares.
- Unit tests for those rules. `vmalert-tool` is not in `mise.toml` today:
  add it there with a lint task that `check` depends on.

**Decide here**
- Thresholds, from the schedules (03:00 and 03:30 UTC daily) and what the
  series look like over a few days.
- Whether volume fill alerts belong here. Unverified: that kubelet volume
  statistics exist for local-path volumes.

**Prove here**
- Each alert fires on a real fault, on a throwaway CloudNativePG cluster
  in its own namespace: archiving fails, an on-demand backup fails. The
  real object-storage key can write the whole bucket, so the throwaway
  cluster never gets it: its `ObjectStore` carries a made-up access key
  in a Secret of its own, which cannot write anywhere, and the cluster
  and its server name are none of `postgres`, `postgres-g2`,
  `keycloak-db`, `keycloak-db-g2`. Unverified: that a cluster with a
  refused key starts and then reports failed archiving, rather than never
  becoming ready; if it does not start, change the fault (an unreachable
  endpoint) and keep the rule about the key. The throwaway cluster is
  removed in the same phase.
- What is proven live and what by unit test. Live, on the throwaway
  cluster: archiving failing, a failed backup, a cluster that never had
  a backup, and a missing replica (delete one of its instances). By unit
  test only: backup age, which would need a day of waiting, and that a
  later successful backup clears the failed-backup alert, which the
  throwaway cluster cannot produce without the real key. Its alerts
  resolve because its series end, which proves nothing about recovery.

**Gate**
1. vmalert lists the group with every rule healthy; `mise run check`
   passes with the unit tests.
2. On the throwaway cluster the alerts listed as live in "Prove here"
   each arrive on the owner's device; the unit tests cover the rest, a
   recovery after a failed backup among them.
3. A listing of `s3://homelab/cnpg/` before the throwaway cluster and
   after its removal shows the same prefixes (the check of phase 11,
   gate 1).
4. For `postgres` and `keycloak-db` the last-backup metric chosen in
   "Read first", queried from VMSingle, agrees with the newest
   `completed` object of `kubectl get backup -A`.
5. One day later, after the scheduled backups, nothing from this group
   fires.
6. The memory command of phase 10, gate 5, prints less than 2048.

**Guide**: `docs/guide/13-backup-alerts.md`.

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
6. The memory command of phase 10, gate 5, prints less than 2560 (D51).

**Guide**: `docs/guide/14-host.md`.

## Phase 15: logs

Pod logs, the PostgreSQL logs among them, are kept for a few days and can
be searched from Grafana after the pod is gone.

**Needs from the owner**
- Nothing new.

**Read first**
- The `victoria-logs-single` and `victoria-logs-collector` charts (the
  collector is a DaemonSet of `vlagent` that mounts `/var/log` and
  `/var/lib` read-only,
  [chart docs](https://docs.victoriametrics.com/helm/victoria-logs-collector/)):
  values, resources, and the namespace's pod security level.
- That pod logs on Talos are where the collector expects them. Unverified.
- The VictoriaLogs datasource for the pinned Grafana and how the chart
  installs a plugin.

**Build**
- VictoriaLogs with a volume on local-path, the collector, the Grafana
  datasource.

**Decide here**
- Retention and volume size, from one day of measured ingestion.
- The memory budget for logs, as a new record; the 2048 MiB of D42 was
  set for metrics. The record states the total for metrics and logs
  against what the nodes have free, and the CPU the collector takes on a
  host whose scarce resource is CPU (D20).

**Prove here**
- CloudNativePG's JSON log lines arrive with fields that can be filtered
  by cluster and instance.

**Gate**
1. Every pod ready, HelmReleases ready.
2. A query for one instance pod of `postgres` returns its PostgreSQL log
   lines.
3. A pod logs a marker line; once a query returns it, delete the pod;
   the line is still returned afterwards.
4. Memory of the logs pods is under the budget decided here (D51: 512
   MiB), and the memory command of phase 10, gate 5, prints less than
   2560.
5. Delete the VictoriaLogs pod; the marker line of step 3, whose pod no
   longer exists and cannot be read again, is still returned.

**Guide**: `docs/guide/15-logs.md`.

## Phase 16: control plane metrics

etcd, the scheduler and the controller manager are scraped, with their
default alerts and the etcd dashboard switched on. D42 left each as "a
later change with its own record".

**Needs from the owner**
- Approval of a rolling machine-configuration change on all three nodes,
  possibly with a reboot each; it is run like an upgrade drill (D23).

**Read first**
- The etcd patch in the Talos documentation for the running version:
  `cluster.etcd.extraArgs.listen-metrics-urls: http://0.0.0.0:2381`
  ([Sidero docs](https://docs.siderolabs.com/kubernetes-guides/monitoring-and-observability/etcd-metrics)).
  The port is plain HTTP without authentication.
- Scheduler and controller manager: no official Talos page was found;
  community reports use `bind-address: 0.0.0.0` in their `extraArgs`
  (ports 10259 and 10257, HTTPS). Unverified, as is a report that newer
  Talos versions reject these fields beside their own config documents.
- The chart's `kubeEtcd`, `kubeScheduler` and `kubeControllerManager`
  values with explicit endpoints; its selectors expect pods Talos does
  not run.

**Build**
- The machine-configuration patches, applied one node at a time with etcd
  health checked in between; the scrape switches and the dashboard.

**Decide here**
- The unauthenticated metrics port on the node address. Default: a
  Cilium policy that admits vmagent only; leaving it open is a recorded
  decision.
- Whether the scheduler and controller manager are worth the change if no
  documented way exists; etcd alone is an acceptable outcome.

**Prove here**
- The change needs no cluster rebuild, and a node returns Ready after it.

**Gate**
1. `talosctl etcd members` and `kubectl get nodes` are healthy after each
   node.
2. The etcd targets are up, three; so are the scheduler's and the
   controller manager's if "Decide here" kept them.
3. The etcd dashboard shows three members and a leader.
4. The default alerts of the components kept are loaded and none fires
   at rest.
5. The memory command of phase 10, gate 5, prints less than 2560 (D51).

**Guide**: `docs/guide/16-control-plane.md`.

## Phase 17: obenhub reader

What D46 left for later: a namespace, a read-only monitoring role on both
databases and the network path for the owner's `obenhub` project, which
attaches as a reader beside the lab's own monitoring. The owner authorised
this phase on 2026-11-30 and agreed the scope: the two clusters, their
CloudNativePG state and pod signals, nothing else. The lab's monitoring and
the behaviour of its clusters do not change. obenhub's Collector is
obenhub's own release in the namespace; its decisions are in obenhub's
ADR 0011.

**Needs from the owner**
- Nothing new. Item `obenhub-monitor` (field `password`) was created in
  vault `homelab-cluster` with the `homelab` token on 2026-12-06.

**Read first**
- CloudNativePG 1.30 "Database role management": `spec.managed.roles`,
  `passwordSecret`, the reload label. Read on 2026-12-06 from
  https://cloudnative-pg.io/docs/1.30/declarative_role_management/, the
  1.30 API reference and `internal/management/controller/roles/runnable.go`
  at v1.30.1: roles are reconciled by SQL on the primary only (no restart
  or switchover path in that file); `inherit` defaults to true, `login` to
  false (set explicitly); the Secret is `kubernetes.io/basic-auth`; the
  label `cnpg.io/reload: "true"` applies a password change promptly,
  without it at the next reconciliation.
- PostgreSQL 18, "Predefined Roles": `pg_monitor` is a member of
  `pg_read_all_settings`, `pg_read_all_stats` and `pg_stat_scan_tables`;
  it grants no table data, but `pg_read_all_stats` shows other roles'
  query text in `pg_stat_activity`.
- The `pg_hba.conf` of a running instance and the network policies in the
  cluster (done, see D55).

**Build**
- Namespace `obenhub`, restricted pod security.
- Managed role `obenhub_monitor` (`pg_monitor`, connection limit 10) on
  `database/postgres` and `keycloak/keycloak-db`.
- One ExternalSecret `obenhub-monitor` of type `kubernetes.io/basic-auth`
  in each of `database`, `keycloak` and `obenhub`, all from item
  `obenhub-monitor`, field `password`, in vault `homelab-cluster`.
- No network policy: none is enforced (D55). No Collector, no
  ServiceMonitor, nothing in `observability`.

**Decide here**
- Recorded as D55.

**Prove here**
- That a connection from a pod in namespace `obenhub` to
  `postgres-r.database` with the role's password is admitted and can read
  `pg_stat_activity` and `pg_stat_database` (assumption: `host all all all
  scram-sha-256` admits it, as read in `pg_hba.conf` on 2026-12-06).
- That a pod in `obenhub` reaches `10.0.0.11` on TCP 64318 once obenhub's
  gateway listens there (port chosen by obenhub, assumption).

**Architect steps before merge**
- Done 2026-12-06: item `obenhub-monitor` in vault `homelab-cluster`,
  field `password`, a generated password, written with the `homelab`
  token (vault `homelab-cluster` is read-only for the cluster's service
  account, see Architecture, "Secrets"). Without it the Kustomizations
  `postgres` and `keycloak` would wait for an ExternalSecret that cannot
  sync.

**Gate**
1. `kubectl get externalsecret -A` shows `obenhub-monitor` ready in
   `database`, `keycloak` and `obenhub`; the three Secrets have type
   `kubernetes.io/basic-auth`.
2. `kubectl get cluster -n database postgres -o jsonpath='{.status.managedRolesStatus}'`
   and the same for `keycloak-db` list `obenhub_monitor` as reconciled,
   not pending or cannot-reconcile.
3. A throwaway pod in `obenhub` (restricted) runs `psql` with the role
   against `postgres-r.database` and `keycloak-db-r.keycloak` with
   `sslmode=require` and reads `select count(*) from pg_stat_database`.
4. The restart counts of the database pods and the primaries
   (`postgres-2`, `keycloak-db-2` before the merge) are unchanged: adding
   the role restarted nothing and switched nothing over.
   `kubectl get pods -A` and the Flux Kustomizations show nothing
   degraded; the memory command of phase 10, gate 5, still prints less
   than 2560.
5. The Collector's TCP path to `10.0.0.11:64318` is tested when obenhub
   announces the listener; not part of the merge.

**Guide**: `docs/guide/17-obenhub-reader.md`.

## Phase 18: PostgreSQL 19 for cluster `postgres`

The first major upgrade of a database in this lab: cluster `postgres` from
18.7 to 19.0, in place. The owner approved it on 2026-12-25. `keycloak-db`
is not part of it (D59).

**Needs from the owner**
- Nothing more. The owner saw the plan, the expected interruption (about
  five minutes without the database) and what going back costs.

**Read first**
- PostgreSQL 19 release notes, "Migration to Version 19".
- CloudNativePG 1.31, "PostgreSQL Upgrades": offline in-place major
  upgrade.

**Build**
- One pull request changes `imageName` and the archive `serverName` of
  cluster `postgres` together.
- A Renovate rule that keeps `keycloak-db` on 18.
- After the upgrade, `ANALYZE` in every database and a new base backup: the
  operator does not carry the statistics over, and point-in-time recovery
  does not cross a major version (CloudNativePG docs).

**Decide here**
- Recorded as D59.

**Prove here**
- That the two replicas are built again from the upgraded primary, and
  that the cluster archives and backs up to `postgres-g3`. Both were seen
  only on kind (2026-12-24). A restore of the lab's own data was upgraded
  on 2026-12-25 with one instance and no archive: rows identical.

**Architect steps before merge**
- An on-demand backup of `postgres` completes on 18.7, and the hashes of
  all user tables are recorded.
- The prefix `cnpg/postgres-g3/` is empty, and no node has DiskPressure.
- Immediately before the merge, `select pg_switch_wal()`; the segment is
  seen in `pg_stat_archiver`, so `postgres-g2` is complete up to there.

**Gate**
1. `kubectl get cluster -n database postgres` is healthy with three of
   three ready; `show server_version` on every instance says 19.0; both
   replicas are `streaming`.
2. The hashes of all user tables equal those from before the upgrade, and
   `pg_dump` of every database ends without an error.
3. A forced WAL switch is archived, and an on-demand backup completes
   under `cnpg/postgres-g3/`.
4. That backup restores into a temporary cluster on 19.0 with the same
   hashes; the temporary cluster is deleted.
5. `obenhub_monitor` is reconciled and connected, the CloudNativePG metrics
   of all three instances are scraped with
   `cnpg_collector_last_collection_error` at 0, and no alert is firing.
6. Every Flux Kustomization is Ready on the merged commit, and
   `keycloak-db` is healthy on 18.7.

**Guide**: `docs/upgrades/postgresql-major.md`.

## Phase 19: platform alerts

The lab says so when it stops applying Git, stops syncing a secret or stops
renewing a certificate. Today all three are silent. Opened by the owner on
2026-12-25, to be finished before the wildcard certificate renews on
2027-01-16.

**Needs from the owner**
- For gate 5 only: permission to create one more check on healthchecks.io.
  The API key can change every check of the account, so the rule of phase 12
  holds: show the call first, create one check, touch no other. Without it
  the phase closes without gate 5, and the gap stays recorded. The owner
  decided on 2026-12-25 that it is not needed for now.

**Read first**
- kube-state-metrics custom resource state for the version the chart ships;
  the Flux monitoring example.
- When `Ready` changes in Flux, External Secrets and cert-manager.
- Alertmanager's Telegram receiver: template and length limit.

**Build**
- The `Ready` condition of Flux, External Secrets and cert-manager objects
  as series, rules on them, and unit tests.
- A Telegram message that stays below 4096 characters.
- With the owner's permission: a report outside Telegram when Telegram
  delivery fails.

**Decide here**
- Recorded as D61. The way of the delivery report is added to it.

**Prove here**
- That the series exist for every object of the eight kinds.
- That the memory budget of D51 still holds.

**Gate**
1. The number of `lab_platform_object_info` series equals the number of
   objects of the eight kinds; vmalert lists `platform.rules` with every rule
   healthy; `mise run check` passes with the unit tests.
2. In a temporary namespace: a Kustomization with a path that does not
   exist, an ExternalSecret whose store does not exist (not a missing item:
   its retries would use the daily 1Password requests, D49), and a
   Certificate whose issuer does not exist. Each fires
   `PlatformObjectNotReady`, and Alertmanager's Telegram counter rises with
   no failure. A second such Kustomization, suspended after it failed, does
   not fire. A temporary rule with forty alerts and long descriptions
   arrives as text, not as the length error. The owner confirms the
   messages.
3. The objects and the rule are deleted and the alerts resolve; no other alert fired.
4. `lab_platform_certificate_renewal_time` equals `status.renewalTime` of
   all certificates. The overdue rule is proven by unit test only.
5. With the owner's permission: failing Telegram delivery reaches the owner
   by another way, and the check recovers.
6. The memory command of phase 10, gate 5, prints less than 2560 (D51).

**Guide**: `docs/guide/19-platform-alerts.md`.

## Phase 20: agent limits

The rules on live systems and merges are only text today, and every command
runs with administrator credentials. This phase makes the plain mistake fail:
a hook refuses it, and the default credentials cannot do it. It is a seat
belt, not a security boundary. The agent has sudo on the box and can change
the hooks; the limits that hold are on the servers (D25, the Proxmox pool).

**Needs from the owner**
- The model of the architect: decided on 2026-12-25, a full model name that
  changes by pull request (D65).
- Not part of the gate: a healthchecks.io project for the lab alone. API keys
  are per project, and a check keeps its ping address when it is moved. Until
  then the key of the box can change checks of other projects.

**Read first** (done 2026-12-25)
- Claude Code hooks and permissions: project hooks also run inside
  subagents, with `agent_type` in the input. A hook that crashes or times out
  lets the call through unless it sets `onFailure: "block"`.
- Talos roles in the source of 1.14.9: `os:reader` may read logs,
  services and etcd status; it may not fetch a kubeconfig, read files, reboot
  or see the machine config.
- The `view` role on the cluster: it leaves out Secrets, nodes, and the
  objects of CloudNativePG, Barman Cloud, Cilium, Gateway API, Envoy Gateway
  and Keycloak.

**Build**
- A project hook with a test table that runs in `mise run check`. It refuses,
  in a subagent, the commands that AGENTS.md reserves for the architect
  (local dry runs and a `kind` cluster with its own `KUBECONFIG` pass); and
  in every session, shell tracing (`set -x`) and the merge of a release pull
  request, of one whose checks are not green, or of one without an `Audit:`
  line.
- `permissions.deny` for reading `kubeconfig`, `talosconfig` and the
  1Password token file with the file tools.
- Read-only credentials as the default of a Claude Code session, for agents
  only (the owner's decision, D66). The administrator files keep their names
  and are chosen per command. The tasks that write use them by themselves.
- Issue #6 locked, if Renovate can still update it.

**Decide here** (decided in D66)
- How the read-only kubeconfig is issued (service account token or client
  certificate) and how long it lives. Criteria: it can be revoked, and
  renewing it is one command.
- What the reader may do beyond `view`. The proxy to nodes and services is
  the hard case: the maintenance page reads metrics through it, and a proxy
  passes more than reads. Prefer leaving it out and using the administrator
  file for those commands.

**Prove here**
- That a hook refuses a call in `bypassPermissions` mode, and that the main
  session has no `agent_type`. The documentation states neither.
- That a session started through Remote Control loads the project hook.
- That the tasks that write find the administrator files in an agent's
  session, so that a rebuild does not need the reader first.

**Gate**
1. `mise run check` passes with the test table: every refused command and
   every allowed one, printed with its result.
2. Live, in a session started through Remote Control: a subagent is refused
   `kubectl exec` on a name that does not exist (`kubectl delete`, as first
   written, is declined by the subagent's own rules before the hook sees it);
   the main session is not refused `kubectl delete`.
   A hook that is made to crash blocks the call.
3. `gh pr merge` on the open release pull request is refused by the hook, and
   so is a test pull request without an `Audit:` line. Both stay open.
4. With the files an agent gets: `kubectl auth can-i` says no to `get secrets`,
   `delete pods` and `create pods --subresource=exec`; `talosctl reboot` is not run, and
   `talosctl get machineconfig` and `talosctl kubeconfig` are denied.
5. With the same files the daily reads work: nodes, `flux get`, database
   clusters, routes, pod logs, `talosctl services`, `talosctl etcd status`.
   `talosctl health` was on this list; Talos denies its etcd step to
   `os:reader` (D66), so it runs with `LAB_ADMIN=1`.
6. The tasks that write still work: `mise run talos:upgrade-k8s --dry-run`.
7. The Read tool refuses `kubeconfig` and `talosconfig`. If #6 is locked, the
   next Renovate run updates it.

**Guide**: `docs/guide/20-agent-limits.md`.

## Phase 21: losing a primary and losing data

The planned work on the databases has been practised: backup, restore,
switchover, upgrades. An unplanned failure has not. This phase measures what
the lab loses when a primary dies, and restores deleted rows into a running
cluster, which the page "Restore a database" describes but nobody has done
through `kubectl`. It is the first of the reliability phases from the review
of 2026-12-25; losing a node, a network split and synchronous replication
are not part of it.

Everything destructive happens in a temporary cluster `drill` in a namespace
of its own, with the same image, instance count and failover settings as
`postgres`. `postgres` and `keycloak-db` are not touched, apart from the one
decision on query statistics below.

**Needs from the owner**
- Nothing. The drills may send CloudNativePG alerts for namespace `drill` to
  Telegram; the architect says when they start and end.

**Read first** (done 2026-12-26)
- CloudNativePG 1.31, "Automated failover" and "Instance manager": failover
  starts at once (`failoverDelay` 0). The old primary gets a fast shutdown,
  or an immediate one if it does not answer, and returns as a replica. An
  immediate shutdown may lose commits; no number is given for asynchronous
  replication.
- The instance manager at 1.31 does not restart a killed `postgres` in place;
  it exits and the kubelet restarts the container. Whether a failover comes
  first is not documented.
- CloudNativePG, "PostgreSQL configuration": setting a `pg_stat_statements.*`
  or `auto_explain.*` parameter makes the operator load the library, and it
  creates the extension `pg_stat_statements` in every database.
- `pgbench` of PostgreSQL 19: a client whose connection is lost aborts and
  does not reconnect, also with `--continue-on-error`. It measures
  throughput, not an outage.
- libpq: `connect_timeout` is unlimited by default, so a client can hang on a
  dead address. The writer sets it.
- Recovery to a time fails when the archive holds no transaction after that
  time, so writes go on after the `DELETE`.
- The image `19.0-minimal-trixie` contains `pgbench`, `psql`, `perl`,
  `pg_stat_statements` and `auto_explain`, and no Python (seen in the image).

**Build**
- The manifests of `drill`: namespace, cluster of three instances with query
  statistics on, and an archive under a `serverName` of its own.
- A writer that runs inside the cluster. It commits numbered rows through
  `drill-rw`, one after the other, and records outside the database the
  number and time of every commit that was acknowledged, and separately of
  every commit whose result it never learned. A check compares the record
  with the table.
- One script that runs a failure while the writer runs and prints the
  outage, the lost commits and the new primary. The namespace is fixed in it.

**Decide here**
- Where the drill files live and how they are applied. Criteria: nothing of
  `drill` stays in the cluster between drills, and Flux does not repair what
  a drill breaks. Proposal: a directory outside `kubernetes/`, applied by the
  architect.
- How `drill` gets the key of the bucket. That key also reaches the archives
  of the live databases, so the criterion is that no script of this phase
  uses it directly; only the Barman Cloud plugin does.
- The first service levels for `postgres`: longest write outage and commits
  lost for an unplanned loss, time to restore. Set after the measurements,
  from the measurements.
- Whether `postgres` gets query statistics too. Criteria: the memory and
  throughput they cost on `drill`, and what a rolling restart interrupts.

**Prove here**
- That the writer is right. With no failure it reports no outage and no loss;
  and when a row that it recorded is deleted by hand, the check finds it.
- That a killed `postgres` process leads to a failover, or that it does not.
- That the outage can be told from the noise of the busy host: each failure
  is run at least three times and every result is shown, not only the mean.

**Gate**
1. The control run of the writer: no outage, no lost commit, and the deleted
   row is found.
2. Baseline with `pgbench`, three runs: transactions per second and 95th
   percentile latency, and the same with query statistics off.
   `pg_stat_statements` shows the statements of the run.
3. A table with three runs each of a planned switchover, `kubectl delete pod`,
   the same with `--grace-period=0 --force`, and `kill -9` of the postmaster:
   seconds without an acknowledged write, acknowledged commits lost, commits
   with an unknown result, whether the primary changed. After every run the
   cluster is back to three ready instances with two streaming replicas.
4. Rows are deleted from `drill` while the writer goes on. The page "Restore
   a database" is followed as written, steps 1 to 5, with "Some rows of one
   table": the deleted rows are back, no row written after the target time is
   missing, and the time from the `DELETE` to the last row is measured.
5. "A table that was dropped" and "The whole database" of the same page, once
   each, on `drill`.
6. Namespace `drill` and its volumes are gone. Every Flux Kustomization is
   Ready, `postgres` and `keycloak-db` are healthy with the same primary and
   the same archive as before, and no alert is firing.

The archive of `drill` stays in the bucket when the cluster is deleted; the
listing of its prefix is shown to the owner before it is removed.

**Guide**: `docs/guide/21-database-drills.md`; the page [Restore a
database](operate/restore-database.md) is corrected where the drill differs
from it, and its table gets the new dates.

## Phase 22: limits inside the cluster

A pod can open a connection to the Proxmox host and to the agent box, a
moved tag changes what runs without a pull request, Keycloak accepts any
number of wrong passwords, and every namespace can read the vault of the
cluster. This phase closes these four, findings G2, G3, G4 and G6 of the
review of 2026-12-25, with the smallest configuration for each. For moved tags
that holds for the charts; the Keycloak Operator stays on its tag, a risk the
owner accepted (D70). A default deny between namespaces is not part of it.

**Needs from the owner**
- Nothing before the start. The architect shows the network policy and the
  Keycloak commands before they reach the cluster. The owner logs in once
  after gate 4.

**Read first** (done 2026-12-27)
- Cilium 1.20, "Deny policies" and "Policy enforcement modes": a deny wins
  over every allow, so an exception belongs in the selector or in the deny
  rule. A policy with only deny rules still switches its pods to default
  deny, unless `enableDefaultDeny` is `false`. Rules by address do not apply
  between pods or to the nodes, and an `endpointSelector` does not select
  host-network pods. Read in the source: an open connection is checked
  again, so the policy cuts it; replies pass.
- The cluster on 2026-12-27: Cilium accepts `enableDefaultDeny: false`
  (`EnableNonDefaultDenyPolicies` is on). DNS leaves through the nodes to
  1.1.1.1 and 9.9.9.9, outside the denied ranges. The connection tables of
  the three nodes hold one use of these ranges by pods: the four collectors
  in `obenhub`, to `10.0.0.11:64318` (D55). A table shows recent connections
  only, not a weekly job.
- Flux: `commit` wins over `tag` in a `GitRepository`, `digest` over `tag` in
  an `OCIRepository`. Renovate updates tag and digest together. With a
  `commit` it does not read the tag, and by its source it would follow the
  default branch, so the Keycloak Operator would need a rule of its own.
- Keycloak 26.8: brute force detection is off by default. Someone who knows a
  user name can lock that user out. A `KeycloakRealmImport` does not change
  an existing realm.
- External Secrets 3.0.0: `conditions` limits the namespaces of a
  `ClusterSecretStore`. By its source, a refused `ExternalSecret` reports an
  error and its Secret stays.

**Build**
- One `CiliumClusterwideNetworkPolicy`, applied by `cilium-config`. It denies
  pods the ranges `10.0.0.0/24`, `10.0.6.1/32` and `100.64.0.0/10`. Pods in
  namespace `obenhub` keep TCP 64318 on `10.0.0.11` and no other TCP or UDP
  port there. Pods are also denied the ports 22, 111, 3128 and 8006 on every
  address outside the cluster (D69).
- `ref.digest` next to the tag of every `OCIRepository`, and a Renovate label
  for a digest that changes without a new version. The Keycloak Operator stays
  on its tag: a pin by commit was planned and cannot work (D70).
- Brute force detection with a temporary lockout in the realms `lab` and
  `master`, by `kcadm.sh`; the values of `lab` also in `realmimport.yaml`.
- `conditions` on the `ClusterSecretStore` with the namespaces that use it:
  `cert-manager`, `database`, `homepage`, `keycloak`, `obenhub` and
  `observability`, and `drill` for the drills (D67). The page "Add an application" gets the step.

**Decide here**
- The lockout values. Criteria: guessing is slow, a few typing errors do not
  lock the owner out, and a lockout ends by itself within minutes.
- What stays open on purpose: host-network pods, and the databases from
  every namespace. Record it with the reason.

**Prove here**
- That a deny rule by port range leaves exactly TCP 64318 open. No example of
  it was found in the documentation. If it fails, the exception becomes the
  whole address `10.0.0.11`, and the owner is told first.
- That Renovate moves the tag and the digest of a chart together. A local dry
  run against an older tag shows it.
- That a rebuild works with the policy: `cilium-config` comes before
  everything that needs the network. Read the order; the next rebuild proves
  it.

**Gate**
1. Before and after the policy, from a temporary pod in `default`: TCP to
   the Proxmox host (`10.0.0.1:8006` and `:22`), `10.0.0.11:22` and
   `10.0.6.1:22`, and to 22, 111, 3128 and 8006 on the other address of the
   host, which is read at run time and not written down. Open before, no
   connection after. A port that was closed before proves nothing and is replaced.
2. After the policy: the same pod resolves and reaches a public HTTPS address
   and the Kubernetes API. From a pod with the labels of namespace `obenhub`,
   `10.0.0.11:64318` answers and `10.0.0.11:22` does not. The collectors log
   no new export errors for ten minutes.
3. Every `OCIRepository` shows the pinned digest in its status, and no
   HelmRelease was upgraded by the pin. The Renovate dry run proposes tag and
   digest in one update.
4. `kcadm.sh get` shows the detection on in both realms. A temporary user in
   `lab` is locked after the chosen number of wrong passwords, and can log in
   again after the wait. The user is deleted; the owner logs in to Homepage
   and Grafana.
5. An `ExternalSecret` in `default` is refused by the store. Every existing
   one is synced again after a forced refresh and Ready.
6. Every Flux Kustomization is Ready, both databases are healthy and archive,
   a WAL file is archived after the policy, a test alert reaches Telegram,
   and no alert is firing.

**Guide**: `docs/guide/22-cluster-limits.md`.

## Phase 23: losing a node, a network split, synchronous replication

Phase 21 measured the loss of a primary's pod or process. This phase measures
what is left: the node under the primary dies, or the network cuts the
primary off, and what synchronous replication costs and saves in these cases.
At the end one node is destroyed and built again. It is the second of the
reliability phases from the review of 2026-12-25.

The databases that are broken are again those of the temporary cluster `drill`
(D67). The node is a real one, `k8s-1`: of the live data it holds only a
replica of `postgres`. The drills do not change the settings of
`postgres` and `keycloak-db`; what they decide does, in pull requests of its own.

**Needs from the owner**
- Permission to stop VM 201 (`k8s-1`) hard, nine times: given 2026-12-27.
- A second permission before the node is destroyed (gate 5), after the plan of
  OpenTofu was shown.
- Not to restart the Proxmox host or another lab node while `k8s-1` is down.
  The login through Keycloak can stop for some minutes in each run, and
  alerts arrive.

**Read first** (done 2026-12-27)
- CloudNativePG 1.31.0, "Automated failover" and "Instance manager": the
  operator promotes when the primary's pod is no longer Ready, about 40 to
  55 s after its node is unreachable, and the new primary waits for the lease
  of the old one (15 s).
- The same pages, primary isolation: on by default. A primary shuts itself
  down 10 to 13 s after its last lease renewal, but only if it reaches
  neither the API server nor the other instances. A cut of the replication
  alone does not trigger it.
- "Replication": with `dataDurability: required` writes pause while too few
  standbys are there; with `preferred` they go on. `failoverQuorum` promotes
  only if no acknowledged commit can be missing.
- CloudNativePG issue 12286, open: after a primary's node froze, a replica can
  follow the old timeline and be fenced as `ReplicaDiverged`. To compare with
  the fence of phase 21.
- Kubernetes 1.36: a silent node is `NotReady` after 50 s; its pods are evicted
  300 s later. The operator of CloudNativePG runs once, now on `k8s-1`. If it
  dies with the primary, nothing should fail over until it is evicted:
  an inference, to be measured.
- Talos 1.14: a failed control plane node is removed from etcd first, by member
  ID, then replaced. In the source a joining node also removes an old member
  of the same name. Kubernetes asks for the old Node object to be deleted.
- Cilium 1.20: the address of the gateway moves in 10 to 20 s. Whether a deny
  policy also stops the probes of the kubelet was not found.
- bpg/proxmox: what a plan says about a VM that was stopped outside OpenTofu
  was not confirmed, so nothing is applied while the node is down.

**Build**
- `drills/run.py` gets the network cuts and the node stop. The VM number is
  fixed in it, and it refuses to stop the node unless etcd has three
  members, all nodes are Ready, the live databases are healthy and
  neither of their primaries is on `k8s-1`.
- A second writer that talks to the old primary directly, so that the time in
  which two primaries accept writes can be measured.
- The variants of `drill` with synchronous replication.

**Decide here**, from the measurements
- Whether the operator of CloudNativePG runs with two replicas.
- Whether `postgres` replicates synchronously, and with which durability.
  `keycloak-db` has two instances, so `required` would stop its writes whenever
  the replica is away.
- The service level for the loss of a node, which D68 left open.

Each change to a live component is a pull request of its own.

**Prove here**
- That a cut really cuts: open connections included, and what it does to the
  probes. Tested before the first measured run.
- That every run ends as it began, or what was needed by hand.

**Gate**
1. Network cuts on the primary of `drill`, three runs each: from everything but
   the direct writer, and from the other instances only. A third cut, in
   which the primary still reaches the API server, twice. Seconds without an
   acknowledged write, acknowledged commits lost, and seconds in which both
   primaries acknowledged writes.
2. `pgbench`, three runs each without synchronous replication, with `preferred`
   and with `required`, in a quiet hour, with the CPU steal of the
   primary's node beside each number. The deleted pod (`force`) and the full cut are repeated with
   `required`, three runs each: no acknowledged commit is lost. With both
   replicas gone, `required` stops the writes and `preferred` does not.
3. `k8s-1` is stopped hard while it holds the primary of `drill`: three runs with
   the operator on another node, three with it on `k8s-1`. Outage, lost commits,
   time until the node and all three instances are back.
4. The same three times with `required` and the operator on another node: no
   acknowledged commit is lost.
5. `k8s-1` is destroyed and built again under its name, after a snapshot of etcd
   and a fresh backup of both live databases. The plan names one VM only.
   Afterwards etcd has three healthy members, the node runs the Talos version
   of the others, and `postgres` has three instances again.
6. `drill` and its volumes are gone. Three nodes are Ready, every Flux
   Kustomization is Ready, both live databases are healthy and archive a WAL
   file, and only `Watchdog` fires.

Every run is shown, not only the mean.

**Guide**: `docs/guide/23-node-loss.md`, and a task page "Replace a node" in
`docs/operate/`.
