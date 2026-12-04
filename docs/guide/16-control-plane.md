# 16 Control plane metrics

## What this adds

etcd, the scheduler and the controller manager of all three nodes are
scraped, their default alerts are loaded and their Grafana dashboards
(etcd, Scheduler, Controller Manager) show data. Until now the
monitoring of phase 10 saw the API server and the kubelets but not the
database the cluster keeps its state in, so a member that fell behind
or lost its leader went unnoticed.

```
every node (Talos 1.14.6, all control plane)
  etcd                     http://0.0.0.0:2381   /metrics, /health   (plain HTTP)
  kube-scheduler           https://0.0.0.0:10259 /metrics            (token checked)
  kube-controller-manager  https://0.0.0.0:10257 /metrics            (token checked)
    ^ talos/patches/controlplane.yaml
  <- vmagent, through Endpoints in kube-system with the three node
     addresses (chart victoria-metrics-k8s-stack 0.98.1)
       jobs kube-etcd, kube-scheduler, kube-controller-manager
  -> rule groups etcd, kubernetes-system-scheduler,
     kubernetes-system-controller-manager; three dashboards
```

The choices, including why the etcd port is left open, are D53.

## Before you start

- Phase 10 (monitoring) and phase 12 (alert delivery) are running.
- `mise` has put `talosctl`, `kubectl` and the talosconfig in place
  (Cluster guide), and `talos/talos.sh` can read the Talos secrets from
  1Password (Nodes guide).
- The owner approves the rolling change: each node is rebooted once.

## Steps

### 1. The Talos patch

Three documents at the end of `talos/patches/controlplane.yaml`:

```yaml
cluster:
  etcd:
    extraArgs:
      listen-metrics-urls: http://0.0.0.0:2381
---
apiVersion: v1alpha1
kind: KubeSchedulerConfig
extraArgs:
  bind-address: 0.0.0.0
---
apiVersion: v1alpha1
kind: KubeControllerManagerConfig
extraArgs:
  bind-address: 0.0.0.0
```

- etcd has no document of its own in Talos 1.14, so its arguments are
  still under the old `cluster.etcd`; the other two use the new
  documents that `talosctl gen config` already writes. Do not also set
  `cluster.scheduler` or `cluster.controllerManager`: a deprecated field
  and its replacement document are refused together.
- Talos 1.14 also serves etcd metrics on port 2383, but only to a client
  certificate of the etcd CA, which would open all of etcd to the
  scraper. Port 2381 serves metrics and health only.
- Talos starts the scheduler and the controller manager with
  `--bind-address=127.0.0.1`; `extraArgs` overrides it.

Check what changes before applying, for each node:

```
$ ./talos/talos.sh apply k8s-1 --dry-run
Dry run summary:
Applied configuration without a reboot (skipped in dry-run).
Config diff:
@@ -16,6 +16,8 @@
         ca:
+        extraArgs:
+            listen-metrics-urls: http://0.0.0.0:2381
@@ -256,11 +258,15 @@
 kind: KubeControllerManagerConfig
 image: registry.k8s.io/kube-controller-manager:v1.36.6
+extraArgs:
+    bind-address: 0.0.0.0
 ...
 kind: KubeSchedulerConfig
 image: registry.k8s.io/kube-scheduler:v1.36.6
 config: {}
+extraArgs:
+    bind-address: 0.0.0.0
```

The diff was the same on all three nodes and held nothing else.

### 2. The rollout, one node at a time

Talos applies the change without a reboot and restarts the scheduler and
the controller manager at once, but it does not restart etcd on a
configuration change; the node is rebooted for that. etcd keeps quorum
with two of three members, so only one node is down at any time.

For `k8s-1` (10.0.6.11), then `k8s-2`, then `k8s-3`:

```
$ ./talos/talos.sh apply k8s-1
Applied configuration without a reboot
$ talosctl -n 10.0.6.11 reboot --wait --timeout 10m
"10.0.6.11": post check passed
$ kubectl wait --for=condition=Ready node/k8s-1 --timeout=300s
node/k8s-1 condition met
$ talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 service etcd | grep HEALTH
HEALTH   OK
HEALTH   OK
HEALTH   OK
$ talosctl -n 10.0.6.11 netstat -l -t | grep -E ':2381 |:1025[79] '
10.0.6.11   tcp6    0   0   :::10257   :::*   LISTEN
10.0.6.11   tcp6    0   0   :::10259   :::*   LISTEN
10.0.6.11   tcp6    0   0   :::2381    :::*   LISTEN
```

Go on to the next node only when all three hold and every Deployment
and StatefulSet is available again. On 2026-12-04 each node took two to
three minutes; PostgreSQL failed over from the rebooted node and both
clusters came back with all instances ready. The reboots left pods in
`Error` or `ContainerStatusUnknown` behind, finished pods whose
replacements were running; they were removed with
`kubectl delete pods -A --field-selector=status.phase=Failed`.

### 3. The scrape

The chart's defaults look for etcd, scheduler and controller manager
pods by a `component` label that Talos does not set, so the monitoring
HelmRelease gives the node addresses instead. The chart then writes an
Endpoints object and a Service without selector for each component, in
`kube-system`, and a VMServiceScrape in `observability`:

```yaml
kubeEtcd:
  endpoints: [10.0.6.11, 10.0.6.12, 10.0.6.13]
  service:
    port: 2381
    targetPort: 2381
  vmScrape:
    spec:
      endpoints:
        - port: http-metrics
          scheme: http
kubeScheduler:
  endpoints: [10.0.6.11, 10.0.6.12, 10.0.6.13]
  vmScrape:
    spec:
      endpoints:
        - bearerTokenFile: /var/run/secrets/kubernetes.io/serviceaccount/token
          port: http-metrics
          scheme: https
          tlsConfig:
            insecureSkipVerify: true
```

`kubeControllerManager` is the same as `kubeScheduler`. The scheduler
and the controller manager check the token: without one they answer
403, and vmagent's ClusterRole already allows `get` on `/metrics`. Their
certificates are self-signed by the components, so the scrape does not
verify them.

Switching the components on also switches on their rule groups and
dashboards, which the chart's sync job downloads (D47). One group is
turned off again:

```yaml
defaultRules:
  groups:
    kube-scheduler.rules:
      enabled: false
```

Its recordings are latency quantiles over a five-minute window; the lab
often schedules no pod for an hour, the recordings return nothing and
`RecordingRulesNoData` fired. Nothing reads them (D53). The `etcd`
dashboard was switched off in phase 10 and is now on.

Flux applies all of this after the merge.

## Check

The gate of phase 16, run on 2026-12-04 at 19:10 UTC, after the rollout
and the two merges (#80, #83). Queries go to VMSingle through the API
server's service proxy:

```
$ P=/api/v1/namespaces/observability/services/vmsingle-vm:8428/proxy
$ q(){ kubectl get --raw "$P/api/v1/query?query=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1")" | jq -r '.data.result[] | "\(.metric.job // "") \(.metric.instance // "") \(.value[1])"'; }
```

1. etcd and the nodes are healthy after each node (shown in step 2) and
   at the end:

   ```
   $ talosctl -n 10.0.6.11 etcd members
   HOSTNAME   PEER                     LEARNER
   k8s-1      https://10.0.6.11:2380   false
   k8s-2      https://10.0.6.12:2380   false
   k8s-3      https://10.0.6.13:2380   false
   $ kubectl get nodes
   k8s-1   Ready   control-plane   17d   v1.36.6
   k8s-2   Ready   control-plane   17d   v1.36.6
   k8s-3   Ready   control-plane   17d   v1.36.6
   ```

2. The targets are up, three of each:

   ```
   $ q 'up{job=~"kube-etcd|kube-scheduler|kube-controller-manager"}' | sort
   kube-controller-manager 10.0.6.11:10257 1
   kube-controller-manager 10.0.6.12:10257 1
   kube-controller-manager 10.0.6.13:10257 1
   kube-etcd 10.0.6.11:2381 1
   kube-etcd 10.0.6.12:2381 1
   kube-etcd 10.0.6.13:2381 1
   kube-scheduler 10.0.6.11:10259 1
   kube-scheduler 10.0.6.12:10259 1
   kube-scheduler 10.0.6.13:10259 1
   ```

3. The etcd dashboard shows three members and a leader. Its "Up" panel
   is `sum(etcd_server_has_leader{job="$cluster"})`, where the variable
   `cluster` resolves to `kube-etcd`:

   ```
   $ q 'sum(etcd_server_has_leader{job="kube-etcd"})'
     3
   $ q 'etcd_server_is_leader{job="kube-etcd"}'
   kube-etcd 10.0.6.11:2381 1
   kube-etcd 10.0.6.12:2381 0
   kube-etcd 10.0.6.13:2381 0
   ```

4. The default alerts are loaded and none fires:

   ```
   $ V=/api/v1/namespaces/observability/services/vmalert-vm:8080/proxy
   $ kubectl get --raw "$V/api/v1/rules" | jq -r '.data.groups[] | select(.name|test("etcd|scheduler|controller-manager")) | "\(.name) rules=\(.rules|length) states=\([.rules[].state // "inactive"]|unique|join(","))"'
   etcd rules=15 states=inactive
   kubernetes-system-controller-manager rules=2 states=inactive
   kubernetes-system-scheduler rules=2 states=inactive
   $ kubectl get --raw "$V/api/v1/alerts" | jq -r '.data.alerts[] | "\(.state) \(.labels.alertname)"' | sort | uniq -c
         1 firing Watchdog
         2 pending NodeSystemSaturation
   ```

   `Watchdog` is the dead man's switch (phase 12). `NodeSystemSaturation`
   is node-exporter's and older than this phase (see "When it goes
   wrong").

5. Memory of `observability` stays under 2560 MiB (D51), with the
   command of phase 10, gate 5:

   ```
   $ for n in k8s-1 k8s-2 k8s-3; do kubectl get --raw /api/v1/nodes/$n/proxy/stats/summary; done | jq -s '[.[].pods[] | select(.podRef.namespace == "observability") | .memory.workingSetBytes] | add / 1048576'
   1714.62109375
   ```

## Day-two tasks

- **Look at etcd.** Grafana, dashboard "etcd": members, leader changes,
  database size, commit and fsync latency. The same series by hand:
  `q 'etcd_mvcc_db_total_size_in_bytes'`.
- **A Talos upgrade.** The patch is part of the rendered configuration,
  so `talos.sh upgrade` keeps it. Afterwards, step 2's `netstat` should
  still show the three ports, and gate 2 should show nine targets up.
- **A new node.** Add its address to the three `endpoints` lists in the
  monitoring HelmRelease; the patch applies to every control-plane node
  by itself.

## When it goes wrong

- **etcd alerts pending right after the rollout.** On 2026-12-04,
  `etcdHighNumberOfLeaderChanges` (value 4, from the three reboots) and
  `etcdHighCommitDurations` (p99 0.254 s on k8s-1, threshold 0.25) went
  pending within minutes of the first scrape and cleared on their own
  within half an hour. Wait for them to clear before judging gate 4.
- **`RecordingRulesNoData` for `kube-scheduler.rules`.** See step 3; the
  group is disabled for that reason.
- **`NodeSystemSaturation` pending or firing.** The load per core of the
  nodes reaches 3 to 4 every day for the last week; on 2026-12-04, 33%
  of k8s-1's CPU time was steal, time the Proxmox host gave to other
  guests. It fired for 75 minutes in the three days before this phase.
  Not caused by the control plane scrape and not investigated further
  here; the host is phase 14.

## Sources

- Sidero, etcd metrics on Talos (the `listen-metrics-urls` patch):
  <https://docs.siderolabs.com/kubernetes-guides/monitoring-and-observability/etcd-metrics>
- Talos 1.14 what's new (port 2383; deprecated fields next to their
  documents): <https://docs.siderolabs.com/talos/v1.14/getting-started/what's-new-in-talos>
- Talos 1.14 document map and `KubeSchedulerConfig` /
  `KubeControllerManagerConfig`:
  <https://docs.siderolabs.com/talos/v1.14/reference/configuration/document-map>
- Talos, editing the machine configuration (etcd is not restarted on a
  change):
  <https://docs.siderolabs.com/talos/v1.14/configure-your-talos-cluster/system-configuration/editing-machine-configuration>
- Talos ingress firewall (why the port is not restricted, D53):
  <https://docs.siderolabs.com/talos/v1.14/networking/ingress-firewall>
- victoria-metrics-k8s-stack 0.98.1 values and
  `templates/servicemonitors.yaml`, read with `helm show values` and
  `helm pull`.
- Decisions D42, D47, D51, D53.
