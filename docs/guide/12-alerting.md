# 12 Alerting

## What this adds

An alert reaches the owner's phone on Telegram, and silence from the lab
raises an alarm outside it, by email and Bark, through healthchecks.io.

```
namespace observability
  vmalert-vm   evaluates the rules, notifier -> vmalertmanager-vm-0:9093
  vmalertmanager-vm-0   Alertmanager v0.35.0, one replica, state in emptyDir
    config: Secret alertmanager, key alertmanager.yaml
      <- ExternalSecret alertmanager <- 1Password homelab-cluster/alertmanager
    route alertname=Watchdog        -> webhook: healthchecks.io check homelab-watchdog
    route severity=info|none        -> receiver none (nothing is sent)
    everything else, by alertname and namespace -> Telegram, bot @homelab_846_bot
  VMRule lab-rules   NoFreshSamples: no up sample for 5 minutes (for: 2m)

healthchecks.io (the owner's account, outside the host)
  check homelab-watchdog   period 300 s, grace 300 s, tag homelab
    no ping for 10 minutes -> email and Bark (the channels of perp-live-loop)
```

`Watchdog` (`vector(1)`, from the chart's default rules) fires all the
time. Alertmanager sends it every one to two minutes to the check's ping
URL; if vmalert, Alertmanager, the network or the whole host stops,
the pings stop and healthchecks.io alarms. `Watchdog` does not show that
samples still arrive, so `NoFreshSamples` covers vmagent.

Why it is built this way, and what was left out: D47 in
[Decisions](../decisions.md). The monitoring is the lab's own and does
not depend on the owner's `obenhub` (D46).

## Before you start

- [10 Monitoring](10-monitoring.md): the stack this extends.
- [04 Secrets](04-secrets.md): ClusterSecretStore `onepassword`.
- A Telegram bot of the lab's own, created by the owner with @BotFather;
  its token is item `telegram-bot-homelab` in vault `homelab`. The owner
  sends the bot one message, so that it may write to them.
- The owner's healthchecks.io account. Its API key is item
  `Healtchecks API` (spelled so) in vault `dotfiles`, read only with the
  workstation's own account and never given to the cluster.

## Steps

### 1. The dead man's check and the item

One check and one 1Password item were created on 2026-11-19 by a
one-off Python script (standard library only; the plan, with the exact
API call, is in pull request 63). It refused to write unless the
account held exactly the five known checks and no `homelab-watchdog`,
copied the integrations of `perp-live-loop`, and passed every value in
memory: the API key in an HTTP header, the ping URL to `op item create`
as JSON on stdin.

```
POST https://healthchecks.io/api/v3/checks/
{"name": "homelab-watchdog", "slug": "homelab-watchdog", "tags": "homelab",
 "timeout": 300, "grace": 300, "channels": "<the channels of perp-live-loop>"}
```

No `unique` field: with it the API updates a matching check instead of
failing, and no existing check may change. Output of the run:

```
checks before: 5
channels copied from perp-live-loop: 2
check created: homelab-watchdog status new
item fields: ['notesPlain', 'watchdog-url']
```

A new check is `new` and never alarms until its first ping, so it can
exist before Alertmanager does.

The Telegram fields were added the same way once the bot existed (pull
request 66): the token from `op://homelab/telegram-bot-homelab/credential`,
the chat id from the bot's `getUpdates` (exactly one private chat, the
owner's), both into item `alertmanager` with `op item edit` and the item
JSON on stdin:

```
bot: homelab_846_bot chat of: <owner's first name>
item fields: ['notesPlain', 'watchdog-url', 'telegram-bot-token', 'telegram-chat-id']
read back: {'watchdog-url kept': True, 'token written': True, 'chat id written': True}
```

### 2. Alertmanager and vmalert

`kubernetes/apps/observability/victoria-metrics/app/`:

- `helmrelease.yaml`: `alertmanager.enabled: true`,
  `monzoTemplate.enabled: false` (own message template since D61),
  `alertmanager.spec.configSecret: alertmanager`. With `configSecret`
  set the chart ignores `alertmanager.config` and creates no Secret. The
  `notifier.blackhole` flag of D42 is gone: vmalert refuses it together
  with a notifier, and the chart adds the notifier when Alertmanager is
  enabled. `vmalert.spec.extraArgs."external.url"` is Grafana, so the
  `Source:` link of an alert opens the query in Grafana Explore.
- `externalsecret-alertmanager.yaml`: the whole Alertmanager
  configuration as a template (`engineVersion: v2`) with three values
  from item `alertmanager`.
- `../rules/vmrule.yaml`: `NoFreshSamples`. In its own Flux Kustomization,
  `victoria-metrics-rules`, because the `VMRule` CRD comes with the
  HelmRelease (moved on 2026-12-25; until then an empty cluster could not
  have applied both together).

The configuration can be checked before a merge with the image's own
`amtool`, with fake values in place of the template fields:

```
$ docker run --rm -v $PWD/am.yaml:/am.yaml:ro --entrypoint amtool \
    quay.io/prometheus/alertmanager:v0.35.0 check-config /am.yaml
Checking '/am.yaml'  SUCCESS
$ ... config routes test --config.file=/am.yaml alertname=Watchdog severity=none
watchdog
$ ... config routes test --config.file=/am.yaml alertname=X severity=warning
telegram
$ ... config routes test --config.file=/am.yaml alertname=Y severity=info
none
```

Enabling Alertmanager also makes the chart's sync job add the upstream
`alertmanager.rules` and gives Grafana an Alertmanager datasource.

## Check

The gate of phase 12, run on 2026-11-19 after the merges of pull
requests 64 and 66, step 5 on 2026-12-02 (all times UTC).
Alertmanager's counters are read through
`kubectl -n observability port-forward svc/vmalertmanager-vm 9093`;
the healthchecks.io API with the key from `dotfiles`, in a header from
memory.

1. Every pod ready, no blackhole, vmalert's notifier is Alertmanager:

   ```
   $ kubectl -n observability get pods | grep -E 'vmalert|vmalertmanager'
   vmalert-vm-6dffdb4cc4-fmwrh                    2/2   Running   0   47s
   vmalertmanager-vm-0                            2/2   Running   0   46s
   $ flux get hr -n observability
   cnpg-grafana-dashboards  0.0.5   False  True  Helm install succeeded ...
   victoria-metrics         0.98.1  False  True  Helm upgrade succeeded ... vm.v2 ...
   $ kubectl -n observability get pods -o yaml | grep -c blackhole
   0
   $ kubectl -n observability get pods -l app.kubernetes.io/name=vmalert \
       -o jsonpath='{.items[*].spec.containers[0].args}' | tr ',' '\n' | grep notifier
   "-notifier.url=http://vmalertmanager-vm-0.vmalertmanager-vm.observability.svc.cluster.local.:9093"
   ```

   The first Watchdog ping arrived at 03:05:57 UTC (check `up`,
   `n_pings` 1, `alertmanager_notifications_total{integration="webhook"} 1`):
   healthchecks.io takes Alertmanager's JSON POST as a success ping.

2. A synthetic alert, delivered and resolved. A temporary `VMRule`
   `phase12-synthetic` (`expr: vector(1)`, `severity: warning`) was
   applied at 03:47:06 and deleted at 03:47:35:

   ```
   03:47:33 alertmanager_notifications_total{integration="telegram"} 1
   03:53:02 alertmanager_notifications_total{integration="telegram"} 2
   ```

   No `alertmanager_notifications_failed_total` for `telegram` above
   zero. The owner received both messages, `Alerts Firing` and
   `Alerts Resolved` for `Phase12SyntheticTest`.

3. A default alert from a real fault, delivered and resolved. Namespace
   `phase12-fault` with a Deployment whose image cannot be pulled
   (`registry.invalid/none:0`), created at 03:47:45:

   ```
   04:01:21 KubePodNotReady pending phase12-fault 2026-11-19T03:48:00Z
   04:03:47 fault-alerts: KubePodNotReady | ...{integration="telegram"} 3
   $ kubectl delete namespace phase12-fault        # 04:04:11
   04:08:47 fault alerts gone | ...{integration="telegram"} 4
   ```

4. Dead man. vmalert was stopped at 03:06:42; the owner was told
   beforehand that one alarm would come:

   ```
   $ flux suspend hr victoria-metrics -n observability
   $ kubectl -n observability patch vmalert vm --type merge -p '{"spec":{"paused":true}}'
   $ kubectl -n observability scale deploy vmalert-vm --replicas=0
   # 60 s later: replicas 0, pods 0 (the paused operator leaves it alone)
   ```

   Flips of `homelab-watchdog` from the API:

   ```
   2026-11-19T03:05:57 up 1
   2026-11-19T03:17:57 up 0
   2026-11-19T03:18:17 up 1
   ```

   The last ping was 03:07:57: Alertmanager repeats a firing alert until
   its end time passes, about a minute after vmalert stopped. Down came
   ten minutes later (period plus grace), and the owner received the
   alarm. Undo, in reverse order:

   ```
   $ kubectl -n observability patch vmalert vm --type merge -p '{"spec":{"paused":false}}'
   $ flux resume hr victoria-metrics -n observability
   ```

   The operator scales vmalert back by itself.

5. One hour after the last test, the firing alerts are `Watchdog` only
   and no rule group has an evaluation error. Run on 2026-12-02, through
   `kubectl -n observability port-forward svc/vmalert-vm 8080`. The first
   run at 03:43 failed: `CPUThrottlingHigh` (severity `info`, container
   `vmagent`, a third of all CPU periods throttled at the operator's
   default limit of 200m) and with it `InfoInhibitor`. Pull request 71
   raised vmagent's CPU limit to 1; the alert resolved at 03:53, and the
   run at 04:51:

   ```
   $ curl -s localhost:8080/api/v1/alerts | jq -r '.data.alerts[] |
       select(.state=="firing") | "\(.name) \(.labels.severity) \(.activeAt)"'
   Watchdog none 2026-11-19T04:27:20Z
   $ curl -s localhost:8080/api/v1/rules | jq '.data.groups | length'
   35
   $ curl -s localhost:8080/api/v1/rules | jq '[.data.groups[].rules[] |
       select((.lastError // "") != "")] | length'
   0
   ```

   Nothing pending either; the `TooManyScrapeErrors` that went pending
   when vmagent restarted (its config-reloader was not yet listening)
   cleared before its 15 minutes.

6. vmagent stopped, `NoFreshSamples` delivered and resolved. The same
   pause as in step 4, on `vmagent vm` and `deploy/vmagent-vm`, at
   04:08:53:

   ```
   04:17:02 alerts: NoFreshSamples | ...{integration="telegram"} 7
   # vmagent back at 04:17:22 (paused false, flux resume)
   04:18:00 NoFreshSamples gone
   04:21:54 ...{integration="telegram"} 8
   ```

   Five plus two minutes, as the rule says, then 30 s of `group_wait`.
   Between 4 and 7, two more messages went out (alerts that the
   missing samples set off and resolved; not recorded by name).

7. Memory of the tool:

   ```
   $ for n in k8s-1 k8s-2 k8s-3; do kubectl get --raw \
       /api/v1/nodes/$n/proxy/stats/summary; done | jq -s '[.[].pods[] |
       select(.podRef.namespace == "observability") |
       .memory.workingSetBytes] | add / 1048576'
   1214.50390625
   ```

   Alertmanager alone: 25 MiB. Not measured again after pull request 71,
   which changed a CPU limit and no memory value.

## Day-two tasks

- **Silence an alert**, or find out what one means: [When an alert
  arrives](../operate/alerts.md). Alertmanager also has a web page for it, on
  port 9093 of the pod, through a port-forward to a free local port.
- **Add a lab rule.** A rule in
  `victoria-metrics/rules/vmrule.yaml` (or a new `VMRule` in any
  namespace: vmalert selects all). `severity: info` or `none` is never
  sent. Describe the rule under its name in [When an alert
  arrives](../operate/alerts.md), and set `runbook_url` to that heading; the
  Telegram message ends with the link.
- **Pause the dead man for maintenance.** Pause the check in the
  healthchecks.io web page, not through the API key, which can change
  every check of the account.
- **Change the bot or the chat.** Edit fields `telegram-bot-token` or
  `telegram-chat-id` of item `alertmanager`; External Secrets refreshes
  once a day (D49), or at once with `kubectl -n observability annotate
  externalsecret alertmanager external-secrets.io/force-sync=$(date +%s)
  --overwrite`; Alertmanager reloads
  the Secret by itself.

## When it goes wrong

- **vmalert crash-loops with "only one of -notifier.blackhole,
  -notifier.url and -notifier.config flags must be specified".** The
  blackhole flag came back in `vmalert.spec.extraArgs` while
  Alertmanager is enabled.
- **The ExternalSecret is not ready.** A field of item `alertmanager` is
  missing; the old Secret stays and Alertmanager keeps its last
  configuration, but the `victoria-metrics` Kustomization fails its health
  check after its timeout.
- **A Telegram message reads "message length exceeds Telegram limits".**
  Alertmanager sends HTML and replaces a message over 4096 characters
  with this text; a group of many alerts could reach it with the default message. The
  lab's own template (D61) stays below the limit.
- **healthchecks.io alarms but the cluster looks fine.** Look at
  `alertmanager_notifications_failed_total{integration="webhook"}` and
  the Alertmanager log; then whether `Watchdog` still fires in vmalert.
- **Alertmanager's own alerts** (for example failing notifications) go
  to Telegram like any other; if Telegram itself is the fault, only the
  dead man's check remains.

## Sources

- victoria-metrics-k8s-stack 0.98.1 `values.yaml` (`alertmanager.*`,
  `configSecret`), `templates/victoria-metrics-operator/vmalertmanager/vmalertmanager.yaml`,
  `_helpers.tpl` (vmalert notifiers).
  https://github.com/VictoriaMetrics/helm-charts/tree/victoria-metrics-k8s-stack-0.98.1/charts/victoria-metrics-k8s-stack
- vmalert v1.156.0, `app/vmalert/notifier/init.go` (blackhole and
  notifier are mutually exclusive).
  https://github.com/VictoriaMetrics/VictoriaMetrics/blob/v1.156.0/app/vmalert/notifier/init.go
- VictoriaMetrics operator v0.75.2, `paused` in `vmextra_types.go`;
  VMAlertmanager: https://docs.victoriametrics.com/operator/resources/vmalertmanager/
- Alertmanager configuration (`telegram_configs`, `webhook_configs`).
  https://prometheus.io/docs/alerting/latest/configuration/
- Alertmanager v0.34.2 `notify/metrics.go` (the counters used above).
- healthchecks.io ping API and management API.
  https://healthchecks.io/docs/http_api/ and https://healthchecks.io/docs/api/
- kube-prometheus rules (`Watchdog`, `InfoInhibitor`, `KubePodNotReady`).
  https://github.com/prometheus-operator/kube-prometheus
