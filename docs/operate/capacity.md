# Capacity

Use this before adding an application, or when a node looks full: how much
room the lab has, what limits it, and how to measure it again. What to do about
an alert on a full disk is in [When an alert arrives](alerts.md).

Measured on 2027-01-01 at 03:17 UTC. The commands at the end print the same
figures for today.

## Is there room for one more application?

Kubernetes places a pod by what it requests, not by what it uses. The lab
should still fit on two nodes when the third is down, so the room is what two
nodes offer minus what all pods request.

| | One node offers | All pods request | Left with three nodes | Left with one node down |
|---|---|---|---|---|
| CPU | 1.95 | 3.17 | 2.68 | **0.73** |
| Memory | 7.1 GiB | 9.9 GiB | 11.3 GiB | **4.3 GiB** |

- **CPU is the limit.** Applications that together request more than about 0.7
  CPU do not all start again when a node is lost.
- The last column is a sum, not a test: a large pod also needs its room on one
  single node, and the pods that run once per node are counted although they do
  not move.
- A pod with a volume cannot move at all: its data is on the disk of one node
  (D14). It waits until that node is back or is
  [replaced](replace-node.md).

## What limits the lab

| Resource | k8s-1 | k8s-2 | k8s-3 | Of |
|---|---|---|---|---|
| CPU requested | 0.48 | 1.24 | 1.45 | 1.95 |
| CPU not idle, average of 7 days | 36% | 50% | 52% | |
| CPU lost to other guests of the host, average of 7 days | 17% | 18% | 17% | |
| Memory requested | 1.5 GiB | 4.2 GiB | 4.2 GiB | 7.1 GiB |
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
| Metrics (`vmsingle-vm`) | 5.6 GiB | 20 GiB | 30 days of retention. It is older than that, so it grows only with the number of series (212,000) |
| Logs | 0.01 GiB | 10 GiB | 7 days and 8 GiB (D52) |
| Databases | each below 15 MiB | 10 GiB and 5 GiB | nothing; WAL that cannot be archived is the real risk ([alert](alerts.md#cnpgwalarchivingfailing)) |
| etcd | 66 to 70 MiB | system disk | its own compaction |

## Measure again

In a shell with mise's environment, from the clone. It needs the administrator
files; an agent puts `LAB_ADMIN=1 mise exec --` before `kubectl` (D66).

```sh
q() {
  kubectl get --raw "/api/v1/namespaces/observability/services/http:vmsingle-vm:8428/proxy/api/v1/query?query=$(jq -rn --arg q "$1" '$q | @uri')" |
    jq -r '.data.result[] | [(.metric.node // .metric.instance), .metric.mountpoint, (.value[1] | tonumber * 100 | round / 100)] | @tsv'
}
running='* on (namespace, pod) group_left () (kube_pod_status_phase{phase="Running"} == 1)'
echo "CPU requested";    q "sum by (node) (kube_pod_container_resource_requests{resource=\"cpu\"} $running)"
echo "memory requested, GiB"; q "sum by (node) (kube_pod_container_resource_requests{resource=\"memory\"} $running) / 2^30"
echo "memory used, GiB"; q 'max by (instance) (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / 2^30'
echo "CPU not idle, %";  q '100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[7d])))'
echo "CPU lost, %";      q '100 * avg by (instance) (rate(node_cpu_seconds_total{mode="steal"}[7d]))'
echo "disks used, GiB";  q 'max by (instance, mountpoint) (node_filesystem_size_bytes{mountpoint=~"/var|/var/mnt/.*"} - node_filesystem_avail_bytes) / 2^30'
echo "metrics, GiB";     q 'sum(vm_data_size_bytes) / 2^30'
```

What a node offers is in `kubectl describe node k8s-1`, "Allocatable".

Do not read a daily growth from `deriv()` over a week: a restart of
node-exporter starts a new series, and the mix gave 2.9 GiB a day for a disk
that was not growing. Look at the curve in Grafana instead.
