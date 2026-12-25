# 13 Backup alerts

## What this adds

The lab is told on Telegram when a backup is missing or failed, when WAL
archiving fails or backs up, and when a CloudNativePG cluster has fewer
ready instances or streaming replicas than it declares. It covers both
clusters, `postgres` and `keycloak-db`, and any later one, without a
person reading `kubectl get backup -A`.

```
instance pods, port metrics (VMPodScrape cnpg-instances, + label cnpg_cluster)
  barman_cloud_cloudnative_pg_io_last_available_backup_timestamp   every instance
  barman_cloud_cloudnative_pg_io_last_failed_backup_timestamp      every instance
  cnpg_pg_stat_archiver_last_{archived,failed}_time                primary only
  cnpg_collector_pg_wal_archive_status{value="ready"}              every instance
  cnpg_pg_replication_streaming_replicas                           non-zero on the primary
kube-state-metrics (custom resource state, Cluster postgresql.cnpg.io/v1)
  cnpg_cluster_spec_instances, cnpg_cluster_status_ready_instances
VMRule cnpg-rules (group cnpg.rules), severity warning -> Telegram (D47)
  CNPGBackupMissing  CNPGBackupFailed  CNPGWALArchivingFailing
  CNPGWALArchiveBacklog  CNPGInstancesNotReady  CNPGReplicasNotStreaming
```

Which series, labels and thresholds, and why: D50 in
[Decisions](../decisions.md).

## Before you start

- [12 Alerting](12-alerting.md): Alertmanager and the Telegram receiver.
- [07 Database](07-database.md) and [08 Keycloak](08-keycloak.md): the two
  clusters and their daily `ScheduledBackup`s (03:00 and 03:30 UTC).
- [10 Monitoring](10-monitoring.md): the `cnpg-monitoring` scrape this
  extends.
- `mise install` in the clone: `yq` and `vmalert-tool` for the unit
  tests.

## Steps

### 1. The Cluster name on every series

Most instance series carry no cluster name. In
`kubernetes/apps/observability/cnpg-monitoring/app/vmpodscrape.yaml` the
instance endpoint copies the pod label `cnpg.io/cluster` into
`cnpg_cluster`:

```yaml
relabelConfigs:
  - sourceLabels: [__meta_kubernetes_pod_label_cnpg_io_cluster]
    targetLabel: cnpg_cluster
```

Not `cluster`: `cnpg_collector_up` exports that label itself, and the
relabel would rename it to `exported_cluster` there. The CloudNativePG
dashboard reads `cluster`, `namespace` and `pod`, so it is unaffected.

### 2. What a Cluster declares

No exporter reports `spec.instances`. The chart's kube-state-metrics reads
it from the Cluster objects (`helmrelease.yaml` of `victoria-metrics`,
key `kube-state-metrics`): `customResourceState` with one resource,
`metricNamePrefix: cnpg_cluster`, labels `namespace` and `cnpg_cluster`
from the object's metadata, and two gauges from `spec.instances` and
`status.readyInstances`; `rbac.extraRules` grants list and watch on
`clusters`. The chart's flag `--custom-resource-state-config-file` and
its ConfigMap follow from `enabled: true`. After the merge the pod log
says:

```
"Custom resource state added metrics" familyNames=["cnpg_cluster_spec_instances","cnpg_cluster_status_ready_instances"]
```

### 3. The rules and their tests

`cnpg-monitoring/app/vmrule.yaml` holds the six rules (table in D50).
Two details carry the edge cases:

- A cluster that never completed a backup reports 0, not an absent
  series, so `time() - ... > 93600` catches it; one whose backup series
  are missing entirely is caught by `count(cnpg_collector_up) unless
  count(barman_...)` in the same alert.
- With no instance ready the Cluster may drop `status.readyInstances`
  (assumption), so the ready side falls back to `spec * 0`.

`vmrule.test.yaml` beside it is a `vmalert-tool` unit test file.
`mise run lint:alerts` (part of `check`, so CI runs it) takes the groups
out of every `vmrule.yaml` that has a test file, with `yq`, and runs the
tests:

```
$ mise run lint:alerts
== kubernetes/apps/observability/cnpg-monitoring/app/vmrule.test.yaml
Unit Testing:  /tmp/tmp.wTFbZbe2hj/vmrule.test.yaml
SUCCESS
```

vmalert-tool evaluates from 2000-01-01T00:00:00Z, so a timestamp the rule
compares with `time()` is written from 946684800 in the tests. Series
at 10-minute intervals went stale between samples and the `for` never
completed; the tests use 1-minute series throughout. Each threshold was
changed once to see the tests fail.

## Check

The gate of phase 13, run on 2026-12-02 after pull request 73 (times
UTC), step 5 on 2026-12-03. vmalert through
`kubectl -n observability port-forward svc/vmalert-vm 8080`, Alertmanager
through `svc/vmalertmanager-vm 9093`, VMSingle through
`svc/vmsingle-vm 8428`. Do not repeat the last one on the agent box: local
port 8428 there belongs to obenhub. Use the service proxy ([Monthly
maintenance](../maintenance.md), step 1).

1. The group is loaded and healthy; `mise run check` passes with the
   tests (CI `check` on pull request 73 passed too):

   ```
   $ curl -s localhost:8080/api/v1/rules | jq -r '.data.groups[] |
       select(.name=="cnpg.rules") | .rules[] | "\(.name) \(.health) \(.state)"'
   CNPGBackupMissing ok inactive
   CNPGBackupFailed ok inactive
   CNPGWALArchivingFailing ok inactive
   CNPGWALArchiveBacklog ok inactive
   CNPGInstancesNotReady ok inactive
   CNPGReplicasNotStreaming ok inactive
   $ mise run check
   [lint:kubernetes] kustomize: built 31 directories, 0 failed
   [lint:alerts] SUCCESS
   ```

2. Live faults on a throwaway cluster. Namespace `alert-drill`
   (`restricted`), Cluster `drill` with two instances, `ObjectStore`
   `drill-store` on `s3://homelab/cnpg/` with server name `alert-drill`,
   and a Secret of its own: the endpoint and region copied in memory
   from `database/object-storage`, a made-up key. The cluster came up
   healthy in a minute with the refused key; only archiving failed.

   ```
   05:08:29 namespace, Secret drill-store, ObjectStore, Cluster created
   05:09:26 Cluster in healthy state ready=2
   05:09:31 kubectl cnpg backup -n alert-drill drill --method plugin \
              --plugin-name barman-cloud.cloudnative-pg.io --backup-name drill-fail-1
   05:09:39 backup drill-fail-1 failed
   05:11:31 CNPGBackupFailed firing            telegram 13
   05:15:15 CNPGWALArchivingFailing firing     telegram 14
   05:20:09 CNPGBackupMissing firing           telegram 15
   05:20:12 kubectl cnpg fencing on drill drill-2 -n alert-drill
   05:26:36 CNPGReplicasNotStreaming firing    telegram 16
   05:26:57 CNPGInstancesNotReady firing       telegram 17
   05:27:02 kubectl delete namespace alert-drill
   05:30:51 no alert of alert-drill left        telegram 19
   ```

   The instance's own metrics at 05:10, before the alerts fired:

   ```
   barman_cloud_cloudnative_pg_io_last_available_backup_timestamp 0
   barman_cloud_cloudnative_pg_io_last_failed_backup_timestamp 1.796188174e+09
   cnpg_collector_pg_wal_archive_status{value="ready"} 5
   cnpg_pg_stat_archiver_last_archived_time -1
   cnpg_pg_stat_archiver_last_failed_time 1.796188179447191e+09
   ```

   No `alertmanager_notifications_failed_total` for `telegram` above 0.
   These alerts resolved because their series ended, which proves nothing
   about recovery; recovery after a failed backup, backup age and the
   backlog are proven by the unit tests (step 3). The backlog stayed at 5
   files, below its threshold of 10, and was not provoked live.

3. The bucket has the same prefixes before the throwaway cluster and
   after its removal (the listing of [Rebuild](11-rebuild.md), "Look at
   the bucket", without `--recursive`):

   ```
   05:00:19 and 05:29:49, identical:
                              PRE keycloak-db-g2/
                              PRE keycloak-db/
                              PRE postgres-g2/
                              PRE postgres/
   ```

4. The last-backup metric agrees with the newest completed `Backup`:

   ```
   $ curl -s localhost:8428/api/v1/query --data-urlencode 'query=max by
       (namespace, cnpg_cluster) (barman_cloud_cloudnative_pg_io_last_available_backup_timestamp)' |
       jq -r '.data.result[] | "\(.metric.namespace)/\(.metric.cnpg_cluster) \(.value[1]|tonumber|todate)"'
   keycloak/keycloak-db 2026-12-02T03:30:12Z
   database/postgres 2026-12-02T03:00:07Z
   $ kubectl -n database get backup -o json | jq -r '[.items[] |
       select(.status.phase=="completed")] | sort_by(.status.stoppedAt) | last |
       "\(.metadata.name) \(.status.stoppedAt)"'
   postgres-daily-20261202030000 2026-12-02T03:00:07Z
   keycloak-db-daily-20261202033000 2026-12-02T03:30:12Z   (same, -n keycloak)
   ```

5. One day later, after the scheduled backups, nothing from this group
   fires. At 16:12 on 2026-12-03, after the backups of 03:00 and 03:30
   (`postgres-daily-20261203030000` and
   `keycloak-db-daily-20261203033000`, both `completed`), read from
   vmalert's `/api/v1/rules` and `/api/v1/alerts`:

   ```
   group cnpg.rules rules=6
   CNPGBackupMissing state=inactive health=ok
   CNPGBackupFailed state=inactive health=ok
   CNPGWALArchivingFailing state=inactive health=ok
   CNPGWALArchiveBacklog state=inactive health=ok
   CNPGInstancesNotReady state=inactive health=ok
   CNPGReplicasNotStreaming state=inactive health=ok
   ---
   Watchdog firing
   ```

   The only alert is the dead man's switch of [Alerting](12-alerting.md),
   which is meant to fire.

6. Memory of the tool, the command of [Monitoring](10-monitoring.md),
   gate 5, at 05:30:56:

   ```
   1634.265625
   ```

   kube-state-metrics alone: 60 MiB. The total was 1214 MiB on
   2026-11-19; the difference was not broken down.

## Day-two tasks

- A new CloudNativePG cluster is covered without a change: it is
  scraped in every namespace and kube-state-metrics reads every Cluster.
  It fires `CNPGBackupMissing` until its first backup completes, ten
  minutes after it starts; take an on-demand backup after creating it
  (`kubectl cnpg backup ... --method plugin`), as the rebuild does.
- A rule change: edit `vmrule.yaml` and its test file together and run
  `mise run lint:alerts`. To see a test catch a mistake, change a
  threshold and watch it fail.
- vmalert-tool is pinned in `mise.toml` to the vmalert version the chart
  runs (1.159.0). When Renovate moves one, move the other.

## When it goes wrong

- Unit tests fail at a time where the alert should fire, or fire from
  the start: the rule compares with `time()`, and the test's timestamps
  are not on vmalert-tool's base of 946684800 (2000-01-01).
- A `for` never completes in a test: the input series has gaps longer
  than the staleness window (10-minute samples); use 1-minute samples.
- After a throwaway cluster is deleted, `CNPGInstancesNotReady` stays
  firing for a few minutes: the namespace's finalizers keep the Cluster
  for about two minutes, and VMSingle returns the last sample until it is
  stale. It cleared by itself at 05:30:51, 4 minutes after the delete.

## Sources

- plugin-barman-cloud, "Observability", and its source at v0.16.0
  (`internal/cnpgi/instance/metrics.go`, commit `cd3b9fa`): the three
  gauges, unlabelled, 0 when there is no backup.
- CloudNativePG `config/manager/default-monitoring.yaml` and
  `docs/src/samples/monitoring/prometheusrule.yaml` (branch
  `release-1.30`): the archiver series, their -1 default and primary-only
  predicate; the shape of `LastFailedArchiveTime`, not copied.
- VictoriaMetrics, vmalert-tool page: the unit test file format.
- kube-state-metrics chart 8.6.0 in victoria-metrics-k8s-stack 0.98.1
  (`values.yaml`, `templates/role.yaml`): `customResourceState` and
  `rbac.extraRules`.
- D48 and D50.
