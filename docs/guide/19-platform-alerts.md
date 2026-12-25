# 19 Platform alerts

## What this adds

The lab reports it when Flux stops applying Git, when a secret stops syncing
and when a certificate is not renewed. Until now all three were silent: the
pods kept running on the last good state.

```
Flux, External Secrets, cert-manager objects   condition Ready, renewalTime
  <- kube-state-metrics (custom resource state)
       lab_platform_object_info, lab_platform_certificate_renewal_time
  <- vmagent -> VMSingle <- vmalert, group platform.rules
  -> Alertmanager -> Telegram
```

| Alert | Meaning | First look |
|---|---|---|
| `PlatformObjectNotReady` | an object has not been Ready for 20 minutes | `kubectl describe` on the object the message names; for Flux, `flux get all -A --status-selector ready=false` |
| `CertificateRenewalOverdue` | cert-manager should have renewed more than a day ago | `kubectl describe certificate`, then its `CertificateRequest`, `Order` and `Challenge` |
| `PlatformStateMissing` | kube-state-metrics no longer reports one kind | the log of `deploy/vm-kube-state-metrics` (permission, or an API version that is gone) |

Why it is built this way, and what it does not see: D61 in
[Decisions](../decisions.md).

## Before you start

- [10 Monitoring](10-monitoring.md) and [12 Alerting](12-alerting.md).

## Steps

`kubernetes/apps/observability/victoria-metrics/`:

- `app/helmrelease.yaml`, `kube-state-metrics`: `rbac.extraRules` lets it
  list and watch the eight kinds, `customResourceState` turns them into
  series. An `Info` series has the value 1 and carries the condition in the
  label `ready`; `suspended` exists only on Flux objects that set it.
- `rules/vmrule.yaml`, group `platform.rules`, with unit tests in
  `rules/vmrule.test.yaml`.
- `app/externalsecret-alertmanager.yaml`: the Telegram message. It is a
  template inside a template; the backquotes keep External Secrets from
  evaluating it.

A changed metric configuration can be tried before a merge. The same
kube-state-metrics image runs on the box, only reads, and listens on
free local ports:

```sh
docker run --rm --network host --user "$(id -u)" -v <dir>:/c:ro \
  registry.k8s.io/kube-state-metrics/kube-state-metrics:v2.20.0 \
  --kubeconfig=/c/kubeconfig --custom-resource-state-only=true \
  --custom-resource-state-config-file=/c/crs.yaml \
  --host=127.0.0.1 --port=39181 --telemetry-host=127.0.0.1 --telemetry-port=39182
```

`crs.yaml` is `.spec.values.kube-state-metrics.customResourceState.config`
of the HelmRelease. Delete the copy of the kubeconfig afterwards.

## Check

@@CHECK@@

## Day-two tasks

- **Watch another kind.** Add it in three places: the RBAC rule, the
  resource with the prefix `lab_platform`, and an `absent()` line with its
  unit test.
- **Quiet during planned work.** `flux suspend kustomization <name>` also
  silences the alert for it. Resume it afterwards; nothing reminds you.

## When it goes wrong

- **The message names an object that is fine.** Its condition was not Ready
  for 20 minutes and has recovered since; the resolved message follows. After
  a rebuild this is expected for the last objects of the chain.

## Sources

- kube-state-metrics 2.20.0, custom resource state:
  <https://github.com/kubernetes/kube-state-metrics/blob/v2.20.0/docs/metrics/extend/customresourcestate-metrics.md>
- Flux monitoring example, for the shape of the condition label:
  <https://github.com/fluxcd/flux2-monitoring-example>
- Alertmanager 0.35.0, `notify/telegram/telegram.go` (length limit, HTML).
