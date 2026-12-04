# 15 Logs

## What this adds

The logs of every pod, PostgreSQL's among them, are kept for seven days
and can be searched in Grafana, also after the pod that wrote them is
gone. A crash that restarts a pod, or a failover that replaces an
instance, no longer takes its last lines with it.

```
every node: /var/log/containers -> /var/log/pods (Talos)
  vlagent (DaemonSet victoria-logs-collector, chart 0.3.10)
    parses JSON lines into fields, adds kubernetes.* fields and pod labels
    _msg from record.message, message, msg or log, first one present
  -> VictoriaLogs (StatefulSet victoria-logs-single-server, chart 0.13.14)
       port 9428, volume server-volume-... on local-path, 10 GiB
       retention 7 days, at most 8 GiB on disk (D52)
  <- Grafana datasource "VictoriaLogs" (plugin victoriametrics-logs-datasource)
  <- vmagent scrapes VictoriaLogs and vlagent (memory, CPU, ingestion)
```

The budget, 512 MiB for the logs pods and 2560 MiB for the whole
`observability` namespace, is D51. Retention and the disk ceiling,
from one day of measured ingestion, are D52.

## Before you start

- Phase 10 (monitoring) is running: Grafana, vmagent and the
  `observability` namespace come from it.
- `mise` has put `kubectl` and `KUBECONFIG` in place in the repository
  (Cluster guide).
- Nothing new in 1Password and nothing from the owner.

## Steps

Everything is in `kubernetes/apps/observability/victoria-logs/` and one
block in the monitoring HelmRelease. Flux applies it after the merge;
there is no command to run by hand.

### 1. VictoriaLogs

`app/ocirepository.yaml` pins both charts from
`oci://ghcr.io/victoriametrics/helm-charts`; Renovate updates the tags.
`app/helmrelease.yaml`, first document, sets:

- `retentionPeriod: 7d` and `retentionDiskSpaceUsage: 8`. The chart
  turns the second into `--retention.maxDiskSpaceUsageBytes=8GiB`; above
  it the oldest days are dropped first.
- A 10 GiB volume of class `local-path`, on the node's data disk (D14).
  The claim template cannot change in place: a different size means
  deleting the StatefulSet and its claim, and the logs with them.
- Requests of 50m CPU and 128 MiB, limits of 1 CPU and 512 MiB. The CPU
  limit is not lower on purpose: a 200m limit throttled vmagent in
  phase 12.
- `vmServiceScrape.enabled`, so vmagent collects its metrics.

### 2. The collector

The second document installs vlagent on all three nodes. It reads
`/var/log/containers`, which on Talos links into `/var/log/pods`
(checked with `talosctl ls` before building). Two values are set:

- `remoteWrite` to `victoria-logs-single-server.observability.svc:9428`.
- `collector.msgField`, with `record.message` first. CloudNativePG
  writes each PostgreSQL line as JSON with `msg: "record"` and the text
  in `record.message`; without this the message of every PostgreSQL
  line would read `record` (#78). The rest of the list is the chart's
  default.

`podMonitor` is on so that vlagent's CPU can be read for D51.

### 3. The Grafana datasource

In `kubernetes/apps/observability/victoria-metrics/app/helmrelease.yaml`:

- `defaultDatasources.extra` adds the datasource `VictoriaLogs` (uid
  `VictoriaLogs`). Not through `external.vl.read.url`: that would also
  put a vmauth in front of vmalert's datasource.
- `grafana.plugins` installs `victoriametrics-logs-datasource`, pinned
  and kept current by Renovate. Grafana downloads it from grafana.com at
  every start; a grafana.com outage may keep Grafana from starting
  (assumption, not tested; D51).

## Check

The gate of phase 15, run on 2026-12-03 (steps 2, 3 and 5 the first
time) and again on 2026-12-04 with a new marker. The queries go through
the API server's service proxy, so no port-forward is needed. A helper
for the shell:

```
$ P=/api/v1/namespaces/observability/services/victoria-logs-single-server:9428/proxy
$ q(){ kubectl get --raw "$P/select/logsql/query?query=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1")"; }
```

1. Every pod ready, HelmReleases ready.

   ```
   $ kubectl get pods -A --no-headers | awk '{split($3,a,"/"); if (a[1]!=a[2] && $4!="Completed") print "NOT READY",$1,$2}'
   $ kubectl get hr -A -o jsonpath='{range .items[*]}{.status.conditions[?(@.type=="Ready")].status}{"\n"}{end}' | sort | uniq -c
        12 True
   ```

   The first command prints nothing: no pod is unready.

2. The PostgreSQL lines of one instance of cluster `postgres`, filtered
   by the pod labels CloudNativePG sets. `logger` is `postgres` on
   PostgreSQL's own lines and something else (`cluster-resource`, ...)
   on the instance manager's.

   ```
   $ q '_time:24h kubernetes.pod_labels.cnpg.io/cluster:=postgres | stats by (kubernetes.pod_labels.cnpg.io/instanceName, logger) count()'
   {"kubernetes.pod_labels.cnpg.io/instanceName":"postgres-1","logger":"postgres","count(*)":"5"}
   {"kubernetes.pod_labels.cnpg.io/instanceName":"postgres-1","logger":"cluster-resource","count(*)":"5"}
   {"kubernetes.pod_labels.cnpg.io/instanceName":"postgres-1","count(*)":"82"}
   ...
   $ q '_time:24h kubernetes.pod_labels.cnpg.io/instanceName:=postgres-1 logger:=postgres' | jq -r ._msg
   checkpoint starting: force wait
   checkpoint complete: wrote 0 buffers (0.0%), wrote 0 SLRU buffers; 0 WAL file(s) added, ...
   restore point "barman_20261204T030002" created at 0/49000090
   ...
   ```

   The second query prints the PostgreSQL messages of `postgres-1` as
   text (#78). Lines without `logger` are plain lines of the instance
   manager.

3. A pod logs a marker; once a query returns it, the pod is deleted and
   the line is still returned.

   ```
   $ M=phase15-marker-$(date -u +%Y%m%dT%H%M%SZ)
   $ kubectl -n default run logs-marker --image=busybox:1.37 --restart=Never -- sh -c "echo $M; sleep 3600"
   $ kubectl -n default wait --for=condition=Ready pod/logs-marker --timeout=90s
   $ q "_time:1h \"$M\"" | jq -c '{_time,_msg,pod:.["kubernetes.pod_name"]}'
   {"_time":"2026-12-04T16:00:08.988213251Z","_msg":"phase15-marker-20261204T160005Z","pod":"logs-marker"}
   $ kubectl -n default delete pod logs-marker --wait
   $ q "_time:1h \"$M\"" | jq -c '{_time,_msg,pod:.["kubernetes.pod_name"]}'
   {"_time":"2026-12-04T16:00:08.988213251Z","_msg":"phase15-marker-20261204T160005Z","pod":"logs-marker"}
   ```

   `kubectl run` warns that the pod would violate the `restricted`
   policy; namespace `default` only warns, and the pod is gone a minute
   later.

4. Memory under budget (D51): the logs pods under 512 MiB, and the
   memory command of phase 10, gate 5, under 2560.

   ```
   $ for n in k8s-1 k8s-2 k8s-3; do kubectl get --raw /api/v1/nodes/$n/proxy/stats/summary; done > summary.json
   $ jq -s '[.[].pods[] | select(.podRef.namespace == "observability") | .memory.workingSetBytes] | add / 1048576' summary.json
   1653.19140625
   $ jq -s '[.[].pods[] | select(.podRef.name|test("^victoria-logs-")) | .memory.workingSetBytes] | add / 1048576' summary.json
   41.3046875
   ```

   41 MiB is just after step 5 restarted VictoriaLogs; four minutes
   before, after 23 hours of running, the logs pods held 73 MiB. Over the
   day, from vmagent's data (`container_memory_working_set_bytes`,
   30-minute steps), they grew slowly from 45 to 82 MiB. Their CPU,
   `sum(rate(container_cpu_usage_seconds_total{namespace="observability",pod=~"victoria-logs-.*",container!=""}[24h]))`,
   was 0.019 on average, against 0.2 in D51.

5. The VictoriaLogs pod is deleted; the marker of step 3, whose pod no
   longer exists, is still returned.

   ```
   $ kubectl -n observability delete pod victoria-logs-single-server-0
   $ kubectl -n observability wait --for=condition=Ready pod/victoria-logs-single-server-0 --timeout=180s
   $ q "_time:1h \"$M\"" | jq -c '{_time,_msg,pod:.["kubernetes.pod_name"]}'
   {"_time":"2026-12-04T16:00:08.988213251Z","_msg":"phase15-marker-20261204T160005Z","pod":"logs-marker"}
   ```

Not part of the gate, but checked the same day: Grafana reaches the
datasource and returns the marker. Through a port-forward, with the
admin user and password of Secret `grafana` in shell variables `U` and
`PW` (never printed):

```
$ kubectl -n observability port-forward svc/vm-grafana 13000:80 &
$ curl -s -u "$U:$PW" http://localhost:13000/api/datasources/uid/VictoriaLogs/health
{"message":"Data source is working","status":"OK"}
$ curl -s -u "$U:$PW" -H 'Content-Type: application/json' \
    --data '{"from":"now-1h","to":"now","queries":[{"refId":"A","datasource":{"uid":"VictoriaLogs","type":"victoriametrics-logs-datasource"},"expr":"\"'$M'\"","queryType":"instant","maxLines":5}]}' \
    http://localhost:13000/api/ds/query
```

The answer has status 200 and the marker line in its frame.

## Day-two tasks

- **Search in Grafana.** Explore, datasource `VictoriaLogs`, a LogsQL
  query such as `kubernetes.pod_namespace:=database logger:=postgres`.
  Field names are those of step 2; `_msg` is the text.
- **How much is stored.** VictoriaLogs' own metrics, read through the
  proxy or in Grafana from vmagent's data:

  ```
  $ kubectl get --raw "$P/metrics" | grep -E '^vl_(rows|bytes)_ingested_total|^vl_data_size_bytes'
  ```

  The `_ingested_total` counters start again at zero when the pod
  restarts; for a day's lines, count them with LogsQL instead:
  `q '_time:24h | stats count()'`. On 2026-12-04 a day was about 36,000
  lines and 3.9 MB on disk (D52).
- **Longer retention.** Change `retentionPeriod`; disk is not the limit
  at the measured rate. Record why in a decision.
- **A chatty namespace.** If vlagent's CPU passes the D51 budget, the
  next step is `collector.excludeFilter` for that namespace, not a CPU
  limit (D51).

## When it goes wrong

- **PostgreSQL messages read `record`.** `collector.msgField` lost
  `record.message` at its head (step 2).
- **No PostgreSQL lines for a quiet instance.** PostgreSQL writes little
  when nothing happens: about five lines a day per instance in the lab.
  Widen `_time`, or look at all lines of the pod without `logger`.
- **Grafana does not start after an update.** Check the plugin download
  in the Grafana pod's log; grafana.com may be unreachable (D51).
- **Memory reading near the limit.** On 2026-12-03 at 16:35 UTC, the
  minute VictoriaLogs was deleted for step 5, one scrape read 469 MiB for
  its container; the minute before it read 2 MiB and the next 8. The same
  deletion on 2026-12-04 showed no such value, and the pod was never
  killed for memory. Not explained; if it comes back, compare
  `container_memory_working_set_bytes` with VictoriaLogs'
  `process_resident_memory_bytes`.
- **CloudNativePG "API server connectivity issue".** The readiness
  probes of every instance log it (context deadline exceeded) one to
  five times an hour, since at least 2026-12-02. The instances stay
  ready; not investigated.

## Sources

- VictoriaLogs collector chart: <https://docs.victoriametrics.com/helm/victoria-logs-collector/>
- VictoriaLogs single chart and flags, read with `helm template` at
  0.13.14 and 0.3.10, and the running container's `/flags`.
- The VictoriaLogs Grafana plugin, pinned in the monitoring HelmRelease:
  <https://github.com/VictoriaMetrics/victorialogs-datasource>
- Decisions D14, D51, D52.
