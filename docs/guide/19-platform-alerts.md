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

The gate of phase 19, on 2026-12-25 after pull request 131 (times UTC).

1. One series for each object, and healthy rules. With the test objects of
   step 2 there were 70 objects of the eight kinds and 70 series.

   ```
   PlatformObjectNotReady      ok   pending
   CertificateRenewalOverdue   ok   inactive
   PlatformStateMissing        ok   inactive
   ```

2. At 06:58, in the temporary namespace `platform-gate`: a Kustomization
   with a path that does not exist, an ExternalSecret with a store that does
   not exist, and a Certificate with an issuer that does not exist. At 07:19
   all three fired:

   ```
   firing  Certificate    platform-gate/gate-cert
   firing  ExternalSecret platform-gate/gate-secret
   firing  Kustomization  platform-gate/gate-broken
   ```

   They arrive as one message: the group is the alert name and the label
   `namespace`, which these series do not have. A second broken
   Kustomization, suspended, did not fire. A temporary rule with forty alerts
   and long descriptions was sent without a failure. Alertmanager's Telegram
   counter rose from 2 to 7 by then, its failure counters stayed at 0. The
   owner had not yet confirmed the look of the messages when this was
   written.
3. The objects were deleted at 07:20; the alerts were gone at 07:21, and the
   resolved message brought the counter to 8. Apart from the test rule
   nothing else fired since 06:58.
4. `lab_platform_certificate_renewal_time` equals `status.renewalTime` of all
   three certificates. `CertificateRenewalOverdue` itself is proven by unit
   test only; the first real renewal is due on 2027-01-16.
5. Not done: a report outside Telegram when Telegram delivery fails. The
   owner decided that it is not needed for now.
6. Memory of `observability`: 1890 MiB, under the 2560 of D51.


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
