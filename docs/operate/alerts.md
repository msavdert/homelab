# When an alert arrives

Use this when Telegram shows an alert of the lab, or healthchecks.io reports
that the lab is silent. Find the alert's name below. How the alerting is built
is in [Alerting](../guide/12-alerting.md).

| Last verified | How |
|---|---|
| the commands under "First look", and every command that only reads | live, 2026-12-25; no alert was firing |
| setting a silence | not run in this form |
| the fixes | from the real cases where a date is given; the others are reasoned, not tried |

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
kubectl get pods -A | grep -vE 'Running|Completed'
flux get all -A --status-selector ready=false
```

Planned work (a merge, an upgrade, a node restart) fires alerts by itself. For
some minutes after a merge many Kustomizations show `dependency ... is not
ready`. Wait twenty minutes before you look for a cause.

`severity: critical` needs you now. `warning` can wait until the next day,
except for WAL archiving. `info` is never sent.

## Silence an alert

For work that takes longer, for two hours:

```sh
kubectl exec -n observability vmalertmanager-vm-0 -c alertmanager -- \
  amtool --alertmanager.url=http://localhost:9093 silence add \
  alertname=<name> --duration=2h --author=<you> --comment='<why>'
```

A silence is lost when the Alertmanager pod restarts.

## The lab is silent (healthchecks.io)

An email or Bark message about `homelab-watchdog` means that no ping came for
ten minutes. Telegram stays quiet, because the part that sends is what failed.

1. `kubectl get nodes`. No answer: look at the Proxmox host and VMs 201 to 203
   first.
2. `kubectl get pods -n observability`. `vmalert-vm` and `vmalertmanager-vm-0`
   have to run.
3. Both run: Alertmanager cannot reach the internet. Its log says why:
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
WAL collects on the database's volume.

- The plugin's log names the reason: the network, the bucket key, or the
  bucket.
- Is it only one cluster? If both fail, the cause is the bucket or its key
  (Secret `object-storage` in each namespace).
- It retries by itself. Check that `Last Archived WAL` in the status moves.

### CNPGWALArchiveBacklog

More than ten WAL files have waited for 15 minutes. Usually
`CNPGWALArchivingFailing` fires too; start there. Alone, archiving works but
is slower than the writes: see whether the number falls.

### CNPGBackupMissing

No completed backup in 26 hours. The daily ones run at 03:00 (`postgres`) and
03:30 UTC (`keycloak-db`).

- **A cluster that is new, or a copy made by a restore:** expected. It fires
  ten minutes after the start. Take a backup, or delete the copy.
- Otherwise look at the newest `Backup`:
  `kubectl get backup -n <namespace> --sort-by=.metadata.creationTimestamp`.

Then [take one now](#take-a-backup-now).

### CNPGBackupFailed

The newest backup failed. The reason is in column `ERROR` of `kubectl get
backup -n <namespace>` and in the plugin's log. The alert ends with the next
backup that succeeds, so [take one now](#take-a-backup-now).

### CNPGInstancesNotReady

Fewer instances are ready than declared, for five minutes. The cluster keeps
working as long as the primary runs.

- During an upgrade or a node restart it is expected (2026-12-21 and
  2026-12-25).
- After a temporary cluster was deleted it stays for a few minutes.
- Otherwise `kubectl describe pod` on the instance that is not ready. Its
  volume is on one node: if that node is down, the instance waits for it.

### CNPGReplicasNotStreaming

A replica does not follow the primary. If `CNPGInstancesNotReady` fires too,
solve that first. Alone, the replica runs but is not connected: its log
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

- **Kustomization or HelmRelease:** the running version stays; the change was
  not applied. `dependency ... is not ready` points to another object: follow
  it to the first one that has an error of its own. If a merge caused it,
  revert the merge.
- **ExternalSecret or ClusterSecretStore:** the old Secret stays in use. The
  usual suspects are the 1Password item or the token
  ([Secrets](../guide/04-secrets.md#when-it-goes-wrong)).
- **Certificate or ClusterIssuer:** see the next alert.

### CertificateRenewalOverdue

cert-manager should have renewed a day ago. There are weeks left, but every
address under `lab.savdert.com` depends on `lab-savdert-com`.

```sh
kubectl describe certificate <name> -n <namespace>
kubectl get certificaterequest,order,challenge -A
```

A pending `Challenge` is about the DNS record at Cloudflare.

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
runbook. These have fired here:

| Alert | What it was here | What to do |
|---|---|---|
| `NodeSystemSaturation` | the Proxmox host gave CPU time to other guests; most days until 2026-12-25 | nothing, if the services answer; none since the change of D60 so far |
| `etcdHighCommitDurations` | the disk of the host was busy, for minutes | nothing, if it ends by itself; for an hour or more, look at the host |
| `etcdHighNumberOfLeaderChanges` | node restarts | nothing after planned work; otherwise look for a node that restarts |
| `KubeClientCertificateExpiration` | once, for minutes, right after the cold restart of 2026-12-25 | if it stays: the administrator files are the usual long-lived ones ([Cluster](../guide/02-cluster.md#day-two-tasks)) |
| `ServiceDown`, `TooManyScrapeErrors`, `TooManyLogs` | the monitoring itself during an upgrade | nothing during one; otherwise the log of the pod it names |

## Sources

- The rules: `kubernetes/apps/observability/victoria-metrics/rules/vmrule.yaml`
  and `kubernetes/apps/observability/cnpg-monitoring/app/vmrule.yaml`.
- Why these alerts and thresholds: D47, D50 and D61 in
  [Decisions](../decisions.md).
- The history of 30 days before 2026-12-25, from the series `ALERTS`.
