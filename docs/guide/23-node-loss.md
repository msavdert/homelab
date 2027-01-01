# 23 Losing a node

## What this adds

Measurements of what [21 Database drills](21-database-drills.md) left out: the node
under a primary dies, or the network cuts the primary off. Two settings came
out of them:

| Setting | Before | File | Why |
|---|---|---|---|
| The operator of CloudNativePG and its backup plugin run twice, on different nodes | once | their Helm values | D73 |
| `postgres` acknowledges a commit when one replica has it too | asynchronous | `kubernetes/apps/database/postgres/app/cluster.yaml` | D74 |

`keycloak-db` stays asynchronous. The service level for a lost node is in D74 in
[Decisions](../decisions.md). `k8s-1` was also destroyed and built again; the steps
are on the page [Replace a node](../operate/replace-node.md).

## Before you start

- [21 Database drills](21-database-drills.md): the cluster `drill`, its clients and
  `drills/run.py`. Create the cluster as described there.
- The administrator credentials ([20 Agent limits](20-agent-limits.md)).
- **For the node stop, the owner's permission for that number of stops.** It
  switches off VM 201 (`k8s-1`), a node that also carries live pods. The login
  through Keycloak can stop for some minutes, and alerts arrive.

## Steps

1. Choose the replication of `drill`. `sync-off`, `sync-preferred` and
   `sync-required` change it without a restart of PostgreSQL:

    ```sh
    LAB_ADMIN=1 mise exec -- python3 drills/run.py sync-required
    ```

2. Cut the network of the primary. A third client, `direct`, talks to the old
   primary past the Service, so its record shows what a cut-off primary still
   accepts:

    | Command | What is cut |
    |---|---|
    | `cut` | everything, except from `direct` |
    | `inbound` | everything that comes in, except from `direct`; the primary still reaches the API server |
    | `split` | only the traffic between the instances, for 60 s |
    | `alone` | nothing; both replicas are fenced for 60 s |

3. Stop the node. The script refuses unless etcd has three members, every node is
   Ready, the live databases are healthy and neither of their primaries is on
   `k8s-1`. It starts the VM again when another primary works:

    ```sh
    LAB_ADMIN=1 mise run drill:node
    ```

    The primary of `drill` has to be on `k8s-1`; move it with
    `kubectl cnpg promote`. **Do not cordon `k8s-2` or `k8s-3` to place a pod.**
    CloudNativePG then moves the live `postgres` away too.

4. Compare the throughput with `run.py bench`, in a quiet hour and with the
   primary on the same node each time.

5. Clean up as in [21 Database drills](21-database-drills.md), step 7.

## Check

The gate of phase 23, 2026-12-27 and 2026-12-28 (UTC), CloudNativePG 1.31.0. Seconds
are those of the client that keeps its connection; the client that opens a new one
for every row differed by less than one second.

**1. Network cuts, asynchronous.**

| Cut | Seconds without a write | Commits lost | Both primaries wrote |
|---|---|---|---|
| `cut` | 69.7, 70.2, 64.1 | 731, 562, 508 | 0 s |
| `split` | 0.4, 0.3, 0.4 | 0, 0, 0 | 0 s |
| `inbound` | 182.0, 184.4 | 0, 0 | 0 s |

The lost commits are all from `direct`: the old primary went on acknowledging for
about 11 s, until it shut itself down. With `inbound` nothing was promoted: the
writes came back only when the script lifted the cut after three minutes.

**2. Synchronous replication.** No acknowledged commit was lost in any of these
runs:

| Failure | `required`: seconds without a write | `preferred` |
|---|---|---|
| `cut` | 63.5, 77.8, 90.2 | not run |
| pod deleted by force | 50.0, 46.9, 45.7 | not run |
| `alone`, 60 s | 65.2: writes stop | 25.9: writes go on |
| `split`, 60 s | 61.0: writes stop | 61.1: writes stop too |

`pgbench`, 60 s each, with the CPU steal of the primary's node:

| Replication | Transactions per second | 95th percentile, ms | Steal, % |
|---|---|---|---|
| none | 177, 191, 170 | 45, 42, 47 | 8.0, 7.0, 7.1 |
| `preferred` | 136, 146, 149 | 57, 50, 50 | 8.0, 7.6, 9.8 |
| `required` | 134, 114, 129 | 54, 81, 59 | 9.4, 8.2, 6.6 |

The load of the box was between 7 and 16 at the start of these runs. They compare
the three settings; they are not a capacity figure.

**3 and 4. The node of the primary dies.** "Whole" is the time until the node and all
three instances were back. No acknowledged commit was lost in any run.

| Replication, and where the operator and the plugin ran | Seconds without a write | Whole, s |
|---|---|---|
| asynchronous, one of each, on another node | 106.0, 84.4, 88.0 | 321, 293, 295 |
| asynchronous, one of each, on the dead node | 460.3, 407.5, 400.5 | 625, 546, 545 |
| `required`, one of each, on another node | 103.4, 104.6, 100.2 | 239, 249, 241 |
| asynchronous, two of each | 90.1, 83.2, 90.0 | 230, 197, 203 |

`required` with two of each, which is what `postgres` has now, was not measured.

**5. The node is replaced.** `k8s-1` was destroyed and built again on 2026-12-27 in 8
minutes. The checks are in [Replace a node](../operate/replace-node.md).

**6. Afterwards**, 2026-12-28. The cluster `drill`, its namespace, its volumes and its
folder in the bucket are gone. Three nodes are Ready, and so is every Flux
Kustomization. `postgres` has 3 of 3 instances, both replicas `quorum`;
`keycloak-db` has 2 of 2. Both archived a WAL file at 17:14:55, after the cluster
`drill` was deleted. Only `Watchdog` fires.

## Day-two tasks

- **One replica of `postgres` is missing.** Repair it soon. Writes go on, but if the
  primary fails too, nothing is promoted by itself (D74).
- **Work on a node.** One node at a time, and only when `postgres` has three ready
  instances.
- **Upgrade of the backup plugin.** Not while a node is down (D73).
- **A new version of CloudNativePG changes the failover.** Run `cut` and `force` again
  with `sync-required` and compare with the tables above.

## When it goes wrong

- **The first network cut did not cut.** The primary still reached the API server.
  With Cilium 1.20.6, `enableDefaultDeny.egress: true` without an egress rule left
  the way out open. An empty rule closes it; the policy in `run.py` has one. The run
  counts as the first of the two `inbound` runs.
- **A primary that nobody reaches, but that reaches the API server, stays primary.**
  This is the `inbound` case. Nothing repairs it by itself; it ends when the
  network is back.
- **Writes stopped for seven minutes after a node stop.** The only operator had been on
  the same node. Until Kubernetes moved it, nobody promoted a replica (D73).
- **The old files are still in the bucket after the folder was deleted.** The bucket
  keeps previous versions, and a rule of the store deletes them after 30 days
  (D54). A file deleted by mistake can be brought back until then.

## Sources

- CloudNativePG 1.31 documentation: "Automated failover", "Instance manager",
  "Replication"; its source for the order of plugins and failover.
- Cilium 1.20: "Policy enforcement modes".
- What was read before the drills, with the open upstream issues: phase 23 in the
  [Closed phases](https://github.com/msavdert/homelab/blob/main/notes/phases.md).
