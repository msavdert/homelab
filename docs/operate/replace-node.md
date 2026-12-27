# Replace a node

Use this when one node is lost for good or its disk cannot be trusted, and the
other two nodes work. The node is destroyed and built again under the same
name and address.

A node that is only switched off needs none of this: start the VM, and it
comes back by itself. When two or three nodes are gone, etcd has no majority
and this page does not apply; see [Rebuild the cluster](rebuild.md).

| What | Verified |
|---|---|
| All steps on `k8s-1`, running and healthy until it was destroyed | 2026-12-27, 8 minutes from step 3 to the end of step 6 |
| The same on `k8s-2` or `k8s-3` | not run |
| A node that was already dead before step 3 | not run |
| A node that holds the only good copy of a database | not run; do not use this page for it |

**While the node is away, the loss of a second node stops the Kubernetes
API.** Do not restart the host or another node until the last check has passed.

The examples replace `k8s-1` and ask `k8s-2` (10.0.6.12). For another node,
change the name everywhere and ask a node that stays.

## Before you start

- The owner has agreed to the destruction of this one VM.
- A clone on an up-to-date `main`: `git switch main && git pull`.
- The tools of the repository (`mise install`), and a 1Password login that
  reads the vault `dotfiles`. This has to print `ok`:
  `op read op://dotfiles/homelab-op-service-account/credential >/dev/null && echo ok`.
- The administrator files `kubeconfig` and `talosconfig`. In a fresh clone,
  write them with `mise run talos:config` and `mise run talos:kubeconfig k8s-2`;
  name a node that stays, because the default is `k8s-1`. An agent's session
  has read-only ones, so an agent puts `LAB_ADMIN=1 mise exec --` before every
  `kubectl` and `talosctl` command here that writes, and before the snapshot.

## 1. Check that the rest can carry it

```sh
kubectl get nodes
talosctl -n 10.0.6.12 etcd members
kubectl get clusters.postgresql.cnpg.io -A
kubectl get pods -A -o wide -l cnpg.io/podRole=instance
kubectl get pv -o 'custom-columns=NAMESPACE:.spec.claimRef.namespace,CLAIM:.spec.claimRef.name,NODE:.spec.nodeAffinity.required.nodeSelectorTerms[0].matchExpressions[0].values[0]'
```

- The other two nodes are `Ready`.
- Write down the etcd ID of the node you replace. Step 4 needs it.
- `PRIMARY` of every database cluster is an instance that is ready and runs on
  another node. If it is on this node and the node still works, move it with
  `kubectl cnpg promote <cluster> <instance> -n <namespace>` (used on
  `postgres` on 2026-12-27, not as part of this replacement). **If a cluster
  has no ready primary on another node, stop:** this node may hold the only
  good copy.
- Write down which database instances are on the node. Step 6 needs them.
- The volumes listed for the node are lost with it. For an instance of a
  database cluster that is fine. The volumes `vmsingle-vm` (metrics) and
  `server-volume-victoria-logs-single-server-0` (logs) have no second copy:
  if one of them is on this node, its history is gone.

Do not cordon the other nodes to move something. CloudNativePG moves the
primary away from a cordoned node, also when nothing is wrong with it.

## 2. Take a snapshot and backups

The etcd snapshot contains every Secret of the cluster, so it goes to a
directory in memory and is deleted in step 7.

```sh
(umask 077; talosctl -n 10.0.6.12 etcd snapshot "$XDG_RUNTIME_DIR/etcd.snapshot")
name=before-replace-$(date -u +%Y%m%d%H%M%S)
kubectl cnpg backup postgres -n database --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io --backup-name "postgres-$name"
kubectl cnpg backup keycloak-db -n keycloak --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io --backup-name "keycloak-db-$name"
kubectl get backups.postgresql.cnpg.io -A | grep "$name"
```

Go on when both are `completed`; it took less than a minute.

## 3. Replace the VM

```sh
rm -f "$XDG_RUNTIME_DIR/replace.plan"
(
  cd infra
  export OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)"
  op run --env-file op.env -- tofu init -input=false
  op run --env-file op.env -- tofu plan -out="$XDG_RUNTIME_DIR/replace.plan" \
    -replace='proxmox_virtual_environment_vm.node["k8s-1"]'
)
```

The first line removes a plan left by an earlier attempt. Read the new plan. It
has to name this one VM and nothing else, and end with:

```text
Plan: 1 to add, 0 to change, 1 to destroy.
```

**The next command deletes the VM with its disks.**

```sh
(
  cd infra
  export OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)"
  op run --env-file op.env -- tofu apply "$XDG_RUNTIME_DIR/replace.plan"
)
```

It took one minute. The new VM waits in maintenance mode, without a
configuration.

## 4. Remove the old member, then let the new node join

The old member goes first, so that etcd never lists a dead member beside the
new one. The other order was not tried.

```sh
talosctl -n 10.0.6.12 etcd remove-member <ID from step 1>
kubectl delete node k8s-1
talosctl -n 10.0.6.12 etcd members
```

Two members are left. Then:

```sh
mise run talos:apply k8s-1 --insecure
kubectl get nodes -w
talosctl -n 10.0.6.12 etcd members
```

The node was `Ready` after 77 seconds, and etcd listed three members again, the
new one with a new ID.

## 5. Bring Talos to the version of the others

The VM starts from the disk image named in `infra/main.tf`; the version the
nodes should run is the installer image in `talos/patches/cluster.yaml`.
Compare the column `OS-IMAGE`:

```sh
kubectl get nodes -o wide
```

If the new node is older than the others, and the others run the version in
`cluster.yaml`:

```sh
mise run talos:upgrade k8s-1
```

If the others are older than `cluster.yaml`, an upgrade of the cluster was not
finished. Upgrade the new node all the same, finish this page, and then
upgrade the others one at a time ([Talos and
Kubernetes](../upgrades/kubernetes.md)). This case was not run.

The upgrade took two minutes. On 2026-12-27 it went from 1.14.6 to 1.14.9.

## 6. Create the lost database instances again

This does not happen by itself. The pods and the volume claims of the old node
still exist, and the kubelet creates the missing directories empty. The
instances then stay in `CrashLoopBackOff`, while the cluster shows
`Waiting for the instances to become active`.

List the instances and the primaries again:

```sh
kubectl get pods -A -o wide -l cnpg.io/podRole=instance
kubectl get clusters.postgresql.cnpg.io -A
```

Which instances were lost depends on the node. **The next command deletes the
instance and its volume**, so name only an instance that

- is on the replaced node, in the list above and in your notes from step 1;
- is not ready;
- is not the `PRIMARY` of its cluster.

For each of them, with the number at the end of the pod name:

```sh
kubectl cnpg destroy <cluster> <number> -n <namespace>
```

The operator then copies a new instance from the primary. On 2026-12-27 the
lost ones were `postgres-2` and one of a temporary drill cluster; both were
back in 99 seconds. A larger database takes longer.

## 7. Check and clean up

```sh
talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 etcd status
kubectl get nodes -o wide
kubectl get clusters.postgresql.cnpg.io -A
kubectl get kustomizations.kustomize.toolkit.fluxcd.io -A
mise run talos:apply k8s-1 --dry-run
mise run infra:plan
```

- etcd has three members without an entry under `ERRORS`, and every node runs
  the same Talos version.
- Every database cluster has all its instances and is `Cluster in healthy
  state`.
- Every Kustomization is `True`.
- The two last checks print `No changes`.

When all of this holds, delete the snapshot and the plan:

```sh
rm "$XDG_RUNTIME_DIR/etcd.snapshot" "$XDG_RUNTIME_DIR/replace.plan"
```

`KubeClientCertificateExpiration` can fire for some minutes after a node
started; see [When an alert arrives](alerts.md).
