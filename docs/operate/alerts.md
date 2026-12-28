# When an alert arrives

Use this when Telegram shows an alert of the lab, or healthchecks.io reports
that the lab is silent. Find the alert's name below. How the alerting is built
is in [Alerting](../guide/12-alerting.md).

To add or change a rule, this is not the page: see
[Alerting](../guide/12-alerting.md#day-two-tasks).

| Last verified | How |
|---|---|
| the commands under "First look", and every command that only reads | live, 2026-12-25; no alert was firing |
| setting a silence | not run in this form |
| the fixes | from the real cases where a date is given; the others are reasoned, not tried |

The commands need `KUBECONFIG` for the lab and the tools of `mise.toml`
([Cluster](../guide/02-cluster.md#day-two-tasks)).

## First look

What is firing now:

```sh
kubectl exec -n observability vmalertmanager-vm-0 -c alertmanager -- \
  amtool --alertmanager.url=http://localhost:9093 alert query
```

`Watchdog` is always there and is right: it proves that alerting works.

What is wrong in general:

```sh
kubectl get nodes
kubectl get pods -A
flux get all -A --status-selector ready=false
```

In the list of pods look at `STATUS`, and at `READY`: `1/2` is a pod that runs
but does not work.

| How soon | Which |
|---|---|
| now | `severity: critical`; a database without a primary or without any ready instance; any alert about etcd members or quorum |
| today | WAL archiving, a disk that fills up |
| the next day | every other `warning` |

`info` is never sent.

Planned work (a merge, an upgrade, a node restart) fires alerts by itself, and
for some minutes after a merge many Kustomizations show `dependency ... is not
ready`. For a `warning` that fits such work, wait twenty minutes before you
look for a cause. Do not wait with the first two rows.

## Silence an alert

For planned work, for two hours. The command was not run in this form yet:

```sh
kubectl exec -n observability vmalertmanager-vm-0 -c alertmanager -- \
  amtool --alertmanager.url=http://localhost:9093 silence add \
  alertname=<name> \
  --duration=2h --author=<you> --comment='<why>'
```

To silence less, add one more label after the name. A label the alert does not
have makes the silence match nothing:

- `namespace=<namespace>` for the alerts that start with `CNPG`;
- `object_namespace=<namespace>` for `PlatformObjectNotReady` and
  `CertificateRenewalOverdue`.

`silence query` instead
of `silence add ...` lists the silences with their IDs, and `silence expire
<id>` ends one. A silence is lost when the Alertmanager pod restarts (D47).

## The lab is silent (healthchecks.io)

An email or Bark message about `homelab-watchdog` means that no ping came for
ten minutes. Telegram stays quiet, because the part that sends is what failed.

1. `kubectl get nodes`. No answer: look at the Proxmox host and VMs 201 to 203
   first.
2. `kubectl get pods -n observability`. `vmsingle-vm`, `vmalert-vm` and
   `vmalertmanager-vm-0` have to be ready. All three are needed for a ping.
3. All are ready: does `Watchdog` fire (the first command of this page)? If
   not, vmalert is the problem:
   `kubectl logs -n observability deploy/vmalert-vm -c vmalert --tail=30`.
4. It fires: Alertmanager does not reach healthchecks.io. Its log says why:
   `kubectl logs -n observability vmalertmanager-vm-0 -c alertmanager --tail=30`.

## Databases

`<cluster>` is `postgres` in namespace `database`, or `keycloak-db` in
`keycloak`. The message names both. Start with:

```sh
kubectl cnpg status <cluster> -n <namespace>
kubectl logs -n <namespace> <primary> -c plugin-barman-cloud --since=1h | grep -i error
```

### CNPGWALArchivingFailing

The newest attempt to archive WAL failed, for five minutes. **Look today.**
Until it works, a restore cannot go past the last archived segment, and the
WAL collects on the disk of the node. The size of the volume does not limit it,
so in the end the disk of the node is full.

- The plugin's log names the reason: the network, the bucket key, or the
  bucket.
- Is it only one cluster? If both fail, the cause is the bucket or its key
  (Secret `object-storage` in each namespace).
- **Never delete files in `pg_wal`.** That destroys the database or the way
  back.
- It retries by itself. Check that `Last Archived WAL` in the status moves.

### CNPGWALArchiveBacklog

More than ten WAL files have waited for 15 minutes. Usually
`CNPGWALArchivingFailing` fires too; start there. Alone, archiving works but
is slower than the writes: see whether the number falls.

### CNPGBackupMissing

No completed backup in 26 hours. The daily ones run at 03:00 (`postgres`) and
03:30 UTC (`keycloak-db`).

- **A temporary copy made by a restore** (`...-restore`): expected. Do not take
  a backup of it and do not change it. The alert ends when the copy is deleted
  ([Restore a database](restore-database.md#5-clean-up)).
- **A new cluster:** expected ten minutes after its start. Take a backup.
- Otherwise look at the newest `Backup`:
  `kubectl get backup -n <namespace> --sort-by=.metadata.creationTimestamp`. If
  there is a recent completed one, it is the measurement that is missing, not
  the backup: look at the plugin's log.

If the last completed one is older than a day, [take one
now](#take-a-backup-now).

### CNPGBackupFailed

The newest backup failed. The reason is in column `ERROR` of `kubectl get
backup -n <namespace>` and in the plugin's log. The alert ends with the next
backup that succeeds, so [take one now](#take-a-backup-now).

### CNPGInstancesNotReady

Fewer instances are ready than declared, for five minutes. The message is the
same for one missing replica and for a database that is down. Look at once:

```sh
kubectl get pods -n <namespace> -l cnpg.io/cluster=<cluster> -L cnpg.io/instanceRole
```

- **The name ends in `-restore`:** a temporary copy that is still starting, not
  an outage.
- **`postgres` has its primary but no replica: writes hang on purpose** (D74).
  They go on by themselves when one replica is back, so look at the replicas now.
- **No pod is ready, or none has the role `primary`: the database is down. Act
  now.** Look at `kubectl describe pod` and the log (`-c postgres`) of each
  instance, and at the nodes. Do not delete an instance, a volume or the
  `Cluster`. To see that the data is safe, restore it into a temporary cluster
  ([Restore a database](restore-database.md)), then ask the owner. [Replace a
  lost database cluster](replace-database.md) is only for a `Cluster` object
  that no longer exists.
- **One replica of `postgres` is ready, and the primary and the other replica are
  gone:** nothing is promoted by itself, because the last commits could be
  missing on that replica (D74). Bring one of the two back, usually by bringing
  back its node. If neither can come back, ask the owner: a promotion by force can lose
  commits, was not tried here, and writes would still wait for a second instance.
- **The primary and one replica of `postgres` are ready:** the database works, but
  if the primary fails now, nothing is promoted by itself (D74). Repair the
  other replica the same day, and touch no other node before.
- The primary of `keycloak-db` is ready: the database works, and this can wait.
- During an upgrade or a node restart it is expected (2026-12-21 and
  2026-12-25).
- After a temporary cluster was deleted it stays for a few minutes.
- Otherwise `kubectl describe pod` on the instance that is not ready. Its
  volume is on one node: if that node is down, the instance waits for it.

### CNPGReplicasNotStreaming

A replica does not follow the primary. If `CNPGInstancesNotReady` fires too,
solve that first. If neither replica of `postgres` streams, its writes hang even
with all pods ready (D74): look at once. Alone, the replica runs but is not connected: its log
(`-c postgres`) says why. Do not delete an instance or its volume without
asking the owner.

### Take a backup now

```sh
kubectl cnpg backup -n <namespace> <cluster> --method plugin \
  --plugin-name barman-cloud.cloudnative-pg.io
```

## Platform

### PlatformObjectNotReady

An object of Flux, External Secrets or cert-manager has not been Ready for 20
minutes. The message names it.

```sh
kubectl describe <kind> <name> -n <namespace>
```

- **Kustomization or HelmRelease:** the last change did not go through. It may
  be applied in part, and a failed Helm upgrade is retried, not rolled back:
  check whether the application itself still works. `dependency ... is not
  ready` points to another object: follow it to the first one that has an
  error of its own.
- **It started with a merge:** a revert is right for a changed setting. It is
  not for a version, an operator, a database or something that was added:
  some upgrades cannot go back, and Flux deletes what a revert removes from
  Git. Read "Going back" on the page of that upgrade first, and ask the owner.
- **ExternalSecret or ClusterSecretStore:** the old Secret stays in use. The
  usual suspects are the 1Password item or the token
  ([Secrets](../guide/04-secrets.md#when-it-goes-wrong)).
- **Certificate or ClusterIssuer:** see the next alert.

### CertificateRenewalOverdue

cert-manager should have renewed a day ago. The old certificate is still valid
for a while.

| Certificate | Who needs it |
|---|---|
| `network/lab-savdert-com` | every address under `lab.savdert.com` |
| `cnpg-system/barman-cloud-client`, `barman-cloud-server` | the backup plugin; backups and WAL archiving are expected to stop when it expires (assumption) |

```sh
kubectl describe certificate <name> -n <namespace>
kubectl get certificaterequest,order,challenge -A
```

For `lab-savdert-com`, a pending `Challenge` is about the DNS record at
Cloudflare.

### PlatformStateMissing

kube-state-metrics no longer reports one kind of object, so the two alerts
above are blind for it.

```sh
kubectl logs -n observability deploy/vm-kube-state-metrics --tail=30
```

After an upgrade the likely reason is an API version that is gone, or a
missing permission.

### NoFreshSamples

**Critical.** No measurement has arrived for seven minutes, so no other alert
can be trusted.

```sh
kubectl get pods -n observability
kubectl logs -n observability deploy/vmagent-vm -c vmagent --tail=30
```

## Alerts of the monitoring chart

About 180 more rules come with the chart. Many messages end with a link to a
runbook. These have not fired here in the 30 days before 2026-12-25, but matter
most:

| Alert | Why | What to do |
|---|---|---|
| `NodeFilesystem...` (several) | the disk of a node fills up; the databases, metrics and logs are on it | find what grows; if it is WAL, see [CNPGWALArchivingFailing](#cnpgwalarchivingfailing). Delete nothing by hand |
| `etcdMembersDown`, `etcdInsufficientMembers` | with two of three members gone, the API stops | look at the nodes now; restart nothing that still works |

These have fired:

| Alert | What it was here | What to do |
|---|---|---|
| `NodeSystemSaturation` | the Proxmox host gave CPU time to other guests; most days until 2026-12-25. Whether the change of that day (D60) ended it is not known yet | nothing, if the services answer |
| `etcdHighCommitDurations` | slow writes to the disk for some minutes; a busy host is the assumed cause | nothing, if it ends by itself; for an hour or more, look at the host |
| `etcdHighNumberOfLeaderChanges` | node restarts | nothing after planned work; otherwise look for a node that restarts |
| `KubeClientCertificateExpiration`, `warning` and `critical` | some minutes after a node started: the cold restart of 2026-12-25, and the hard stops and the replacement of `k8s-1` on 2026-12-27. On 2026-12-27 a few requests came with a client certificate valid for less than 30 minutes at each start; which client sends them is not known | nothing if a node started in the last 10 minutes. If it stays, some client's certificate is about to expire: find out which one, starting with the administrator files, whose date is in [Monthly maintenance](../maintenance.md) |
| `ServiceDown` (`critical`), `TooManyScrapeErrors`, `TooManyLogs` | the monitoring itself during an upgrade or a restart | nothing if it ends with the work; otherwise look now, at the log of the pod it names |

## Sources

- The rules: `kubernetes/apps/observability/victoria-metrics/rules/vmrule.yaml`
  and `kubernetes/apps/observability/cnpg-monitoring/app/vmrule.yaml`.
- Why these alerts and thresholds: D47, D50 and D61 in
  [Decisions](../decisions.md).
- The history of 30 days before 2026-12-25, from the series `ALERTS`.
