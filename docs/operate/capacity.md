# Capacity

Use this before adding an application, or when a node looks full: how much
room the lab has, what limits it, and how to measure it again. What to do about
an alert on a full disk is in [When an alert arrives](alerts.md).

| Last verified | How |
|---|---|
| requests and what a node offers | live, 2027-01-01, `kubectl describe node` |
| use of CPU, memory and disks, size of the metrics | live, 2027-01-01, with the commands at the end of this page |
| size of logs, databases and etcd, number of series | live, 2027-01-01, with queries that are not on this page |
| that everything fits on two nodes | not tried with the pods of today; a node was lost in the [drills](../guide/23-node-loss.md) of 2026-12-28 |

## Is there room for one more application?

Kubernetes places a pod by what it requests, not by what it uses. The lab
should still fit on two nodes when the third is down, so the room is what two
nodes offer minus what all pods request.

| | One node offers | All pods request | Left with three nodes | Left with one node down |
|---|---|---|---|---|
| CPU | 1.95 | 3.52 | 2.33 | **0.38** |
| Memory | 7.1 GiB | 10.4 GiB | 10.8 GiB | **3.8 GiB** |

- **CPU is the limit. Plan with 0.4 CPU** for everything that is added.
- That is the careful figure. Some pods run once on every node and do not
  move when a node is lost; without those of the lost node, 0.8 CPU and
  4.7 GiB are left.
- These are sums. A pod also needs its whole request free on one single node.
- A pod with a volume cannot move at all: its data is on the disk of one node
  (D14). It waits until that node is back or is
  [replaced](replace-node.md).

## What limits the lab

| Resource | k8s-1 | k8s-2 | k8s-3 | Of |
|---|---|---|---|---|
| CPU requested | 0.59 | 1.36 | 1.57 | 1.95 |
| CPU not idle, average of 7 days | 36% | 50% | 52% | |
| CPU lost to other guests of the host, average of 7 days | 17% | 18% | 17% | |
| Memory requested | 1.6 GiB | 4.4 GiB | 4.4 GiB | 7.1 GiB |
| Memory used | 2.9 GiB | 4.3 GiB | 4.7 GiB | 7.7 GiB |
| System disk used | 6.9 GiB | 8.7 GiB | 9.4 GiB | 15.9 GiB |
| Data disk used | 2.2 GiB | 3.3 GiB | 8.9 GiB | 99.9 GiB |

- **CPU of the host.** "Not idle" includes the time lost to other guests, so
  a third to a half of it is waiting, not work. More virtual CPUs for the nodes
  would not add time: the host has 12 threads for all its guests
  ([Host](../host.md#state-of-the-host-worth-knowing)).
- **The system disk is mostly images.** It stayed between 3.4 and 11.1 GiB in
  the two weeks before the measurement. The kubelet deletes unused images from
  70 percent (D58), which is about 11 GiB.
- **The size of a claim is not enforced.** local-path-provisioner gives a pod a
  directory, so a volume of 10 GiB can fill the whole data disk and take the
  other volumes of that node with it.

## What grows

| Data | Now | Claim | What stops it |
|---|---|---|---|
| Metrics (`vmsingle-vm`) | 5.6 GiB | 20 GiB | 30 days of retention. Old data goes a calendar month at a time, so the size moves between one and two months of data; it also follows the number of series (212,000) |
| Logs | 0.01 GiB | 10 GiB | 7 days and 8 GiB (D52) |
| Databases | each below 15 MiB | 10 GiB and 5 GiB | nothing; WAL that cannot be archived is the real risk ([alert](alerts.md#cnpgwalarchivingfailing)) |
| etcd | 66 to 70 MiB | system disk | its own compaction |

## Measure again

What the pods of each node request, and the percentage of what the node offers.
It counts init containers and sidecars, as the scheduler does:

```sh
for n in k8s-1 k8s-2 k8s-3; do
  echo "$n"
  kubectl describe node "$n" | grep -A7 '^Allocated resources' | grep -E '^ +(cpu|memory)'
done
```

What is used. This needs the function `q` from
[Monthly maintenance](../maintenance.md#1-health), step 1, in the same shell, and like it
the administrator files:

```sh
echo "memory used, GiB"
q 'max by (instance) (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / 2^30'
echo "CPU not idle, %"
q '100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[7d])))'
echo "system disk used, GiB"
q 'max by (instance) (node_filesystem_size_bytes{mountpoint="/var"} - node_filesystem_avail_bytes) / 2^30'
echo "data disk used, GiB"
q 'max by (instance) (node_filesystem_size_bytes{mountpoint="/var/mnt/local-path-provisioner"} - node_filesystem_avail_bytes) / 2^30'
echo "metrics, GiB"
q 'sum(vm_data_size_bytes) / 2^30'
```

The CPU time lost to other guests is one of the queries of the monthly round.
