# Upgrade Talos and Kubernetes

## What this covers

Moving the three nodes to a new Talos version and a new Kubernetes patch
version. It was done for real on 2026-12-22: Talos 1.14.6 to 1.14.8, then
Kubernetes 1.36.6 to 1.36.8. The times and output below are from that day
unless another date is given.

These are two upgrades with two commands:

| | Talos | Kubernetes |
|---|---|---|
| What it is | the operating system of the nodes | the API server, scheduler, controller manager and kubelet |
| Command | `mise run talos:upgrade k8s-N` | `mise run talos:upgrade-k8s` |
| Scope | one node per run | all nodes in one run |
| Reboot | yes | no |

## How it works

Talos has no shell and no package manager. The whole system is one image,
and an upgrade replaces it: the node installs the new image next to the old
one, moves its pods away, reboots into the new image and accepts pods again.
The old image stays on the disk, which is what `talosctl rollback` uses.

Kubernetes itself runs as containers on top. `upgrade-k8s` changes their
versions node by node, and then the kubelet, the agent that starts pods on
each node. The machines keep running.

Everything is done one node at a time because of **etcd**, the database that
holds the state of the cluster. It runs on all three nodes and accepts
writes only while a majority, two of three, agree. One node may be away; if
a second one goes, the API stops accepting changes. So before every next
node, the previous one has to be completely back.

Three more terms:

- **Cordon and drain**: cordon marks a node so that no new pod is placed on
  it; drain moves the existing pods away. Uncordon reverses the first.
- **Virtual IP**: 10.0.6.10, the address of the Kubernetes API. One node
  holds it, and another takes over when that node goes away. The holder is
  upgraded last so that it moves once and not several times.
- **Machine configuration**: the file that describes a Talos node. It is
  rendered from `talos/` and contains the versions of Talos and Kubernetes.

## Before you start

- The tools, `talosconfig` and `kubeconfig` from
  [Cluster](../guide/02-cluster.md). Run everything in the clone, so that
  mise provides the tools and the settings.
- About 45 minutes. The commands alone took 21 minutes on 2026-12-22; the
  checks between them come on top.
- Alerts such as `TooManyScrapeErrors` and `TooManyLogs` arrive on Telegram
  for some minutes, because the things being monitored restart.

## Steps

### 1. Decide the versions

A patch version (1.36.6 to 1.36.8) contains fixes. A minor version (1.36 to
1.37) removes and changes things and cannot be undone. Both Talos and Cilium
have to support a new minor version: at the time of writing 1.37 waits for a
Cilium release that lists it (D29). `.renovaterc.json5` holds back both the
kubelet image and `kubectl`; raise the two limits together when that day
comes.

Renovate proposes the versions in a pull request. They are in three places:

| File | Value |
|---|---|
| `talos/patches/cluster.yaml` | tag of the Talos installer image |
| `mise.toml`, `talosctl` | the command line tool, same version as Talos |
| `mise.toml`, `KUBERNETES_VERSION` | Kubernetes |

Merging it changes **nothing** on the nodes. Flux does not manage them; the
commands below do.

Do not run `talos:apply` at this point. It renders the machine configuration
with the new `KUBERNETES_VERSION` and would move that node's kubelet and
control plane at once, without the checks that `upgrade-k8s` makes. It is the
last step here.

### 2. Check the cluster

These checks come back after every node, so keep them at hand:

```sh
kubectl get nodes
talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 etcd status
kubectl get clusters.postgresql.cnpg.io -A
flux get kustomizations -A
```

What etcd looks like when it is healthy (2026-12-22, after the upgrade;
some columns cut):

```
NODE        MEMBER             DB SIZE   LEADER             RAFT INDEX   RAFT APPLIED INDEX   ERRORS
10.0.6.13   c6ebca68edfc01f2   61 MB     09d2a0e56d8161ec   26245245     26245245
10.0.6.12   09d2a0e56d8161ec   62 MB     09d2a0e56d8161ec   26245245     26245245
10.0.6.11   0125afe55a537ee0   60 MB     09d2a0e56d8161ec   26245245     26245245
```

Three lines, the same `LEADER` in each, an empty `ERRORS` column, and index
numbers that are equal or close: all three members agree. Continue only if
also every node is `Ready`, both databases are healthy and every
Kustomization is `True`.

### 3. Save what cannot be rebuilt

```sh
talosctl -n 10.0.6.11 etcd snapshot <file outside the repository>
chmod 600 <file>
```

The snapshot holds the whole state of the cluster **including every Secret
in readable form**. Never put it in the repository, and delete it when the
upgrade is finished.

Then take a backup of both databases, as in
[Upgrade PostgreSQL](postgresql.md), step 3.

### 4. Choose the order of the nodes

Find the holder of the virtual IP, and the nodes with the database
primaries:

```
$ talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 get addresses | grep 10.0.6.10/
10.0.6.12   network   AddressStatus   eth0/10.0.6.10/32   1   10.0.6.10/32   eth0
$ kubectl get pods -A -l cnpg.io/instanceRole=primary \
    -o custom-columns=NS:.metadata.namespace,POD:.metadata.name,NODE:.spec.nodeName
NS         POD             NODE
database   postgres-1      k8s-2
keycloak   keycloak-db-2   k8s-2
```

The holder goes last. This sample was taken after the upgrade; that day the
holder was k8s-1 and the order was k8s-3, k8s-2, k8s-1.

### 5. Upgrade Talos, node by node

If the node runs a database primary, move it away first. The upgrade would
force the change anyway; done by hand it happens while everything else is
quiet:

```sh
kubectl cnpg promote postgres <instance on another node> -n database
kubectl cnpg status postgres -n database    # wait for "healthy"
```

Then:

```sh
mise run talos:upgrade k8s-3
```

The command takes the image from `talos/patches/cluster.yaml`, installs it,
drains the node, reboots it and uncordons it. The lines to look for, from
the rehearsal of 2026-11-15:

```
10.0.6.11: 2026/11/15 07:42:27 installation of v1.14.6 complete
10.0.6.11: upgrade completed
k8s-1: node cordoned
k8s-1: node uncordoned
```

`error: reboot sequence completed` in the progress output is how `talosctl`
reports the end of a step, not a failure.

**Now repeat all checks of step 2**, and wait until the databases have all
their instances back. Only then the next node.

### 6. Upgrade Kubernetes

```sh
mise run talos:upgrade-k8s --dry-run
mise run talos:upgrade-k8s --with-docs=false --with-examples=false
```

The first shows the plan and changes nothing. The two options of the second
keep long comments out of the machine configuration. The control plane pods
and the kubelets restart one node at a time; applications keep running.

### 7. Bring the configuration in line

The nodes run the new versions now, but their stored configuration still
names the old installer. Compare first:

```
$ mise run talos:apply k8s-1 --dry-run
-    image: factory.talos.dev/nocloud-installer/ce4c9805...:v1.14.6
+    image: factory.talos.dev/nocloud-installer/ce4c9805...:v1.14.8
```

If this line is the only difference, run it again without `--dry-run`, on
each node. If anything else differs, stop and find out why: it would be
changed too.

## Check

```
$ kubectl get nodes
k8s-1   Ready   v1.36.8      # Talos (v1.14.8), kernel 6.18.67-talos
k8s-2   Ready   v1.36.8
k8s-3   Ready   v1.36.8
```

| Step on 2026-12-22 | Time |
|---|---|
| `talos:upgrade k8s-3` until the node was Ready and uncordoned | 4 min 50 s |
| `talos:upgrade k8s-2` | 5 min 14 s |
| `talos:upgrade k8s-1` | 4 min 36 s |
| `talos:upgrade-k8s`, all nodes, no reboot | 6 min 23 s |

The patch to Talos 1.14.9 on 2026-12-24 took 5 min 16 s (k8s-2), 4 min 35 s
(k8s-3) and 5 min 3 s (k8s-1), and one to two minutes more each time until
the databases were healthy again.

After each node there were three etcd members without errors, both database
clusters were healthy and archiving, and every Flux Kustomization was Ready.

Two things to do afterwards:

- **Spread the pods.** The node upgraded last comes back almost empty (k8s-1
  ran 9 pods, the others 26 and 27), because nothing moves pods back.
  Deleting pods that have no volume lets the scheduler place them again.
- **Look at the disks.** Old images stay on the nodes. A few hours after this
  upgrade and several application updates, k8s-1 ran out of disk space for
  images ([Upgrade PostgreSQL](postgresql.md), "When it goes wrong"). Since
  then the kubelet deletes unused images from 70 percent use (D58).

## Going back

None of this has been tried here.

- **Talos**: `talosctl -n <address> rollback` boots the previous image. It
  does not undo configuration or Kubernetes.
- **Kubernetes**: a minor version cannot be downgraded.
- **One broken node**: the other two keep the cluster running. Repair or
  rebuild it before touching another one.
- **etcd lost on all nodes**: the snapshot of step 3 is the way back. The lab
  can also be rebuilt from Git with the databases restored from object
  storage, which was done on 2026-11-17 ([Rebuild](../guide/11-rebuild.md)).

## When it goes wrong

- **The drain fails.** The node stays cordoned, with the new version
  installed and waiting for a reboot. Look for the pod that cannot be moved;
  a database cluster with a single instance blocks a drain by design.
- **Running `talos:apply` first.** An audit found this in an earlier version
  of the procedure, before it was used. Step 1 says what it would have done.

## Sources

- [Talos v1.14 documentation](https://docs.siderolabs.com/talos/v1.14): the
  [CLI reference](https://docs.siderolabs.com/talos/v1.14/reference/cli.md)
  for `upgrade`, `upgrade-k8s` and `rollback`, and the
  [support matrix](https://docs.siderolabs.com/talos/v1.14/getting-started/support-matrix).
- `talos/talos.sh` in this repository, for what each `mise` task runs.
- Decisions D17 (upgrade order) and D29 (Kubernetes version) in
  [Decisions](../decisions.md).
