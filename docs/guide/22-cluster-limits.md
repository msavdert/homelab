# 22 Cluster limits

## What this adds

Four limits, each against one way in which a mistake or a stolen password could
spread:

| Limit | Before | File | Why this way |
|---|---|---|---|
| Pods do not reach the Proxmox host, its other guests or the tailnet | every pod could open Proxmox and SSH | `kubernetes/apps/kube-system/cilium/config/deny-host-egress.yaml` | D69 |
| A chart is fixed to its content, not only to its tag | a moved tag could bring other content | `ocirepository.yaml` of every chart | D70 |
| Only listed namespaces read 1Password | every namespace could | `kubernetes/apps/external-secrets/external-secrets/stores/onepassword.yaml` | D71 |
| Keycloak locks a user after ten wrong passwords | any number was accepted | the realms, and `kubernetes/apps/keycloak/realm-lab/app/realmimport.yaml` | D72 |

What stays open on purpose: host-network pods, the traffic between namespaces
(a database is protected by its password only), and the tag of the Keycloak
Operator. The reasons are in the same [Decisions](../decisions.md).

## Before you start

- [02 Cluster](02-cluster.md), [04 Secrets](04-secrets.md) and
  [08 Keycloak](08-keycloak.md).
- The administrator credentials for the tests. An agent writes `LAB_ADMIN=1`
  before a command that changes something ([20 Agent limits](20-agent-limits.md)).

## Steps

1. **Find out who uses the ranges you are going to deny.** The connection tables
   of the nodes show it. They hold recent connections only, not a weekly job:

    ```sh
    for p in $(kubectl -n kube-system get pods -l k8s-app=cilium -o name); do
      kubectl -n kube-system exec "$p" -c cilium-agent -- \
        cilium-dbg bpf ct list global | grep -E 'OUT .*-> (10\.0\.0\.|10\.0\.6\.1:|100\.)'
    done
    ```

    Here it was only the four collectors of `obenhub`, to `10.0.0.11:64318`.

2. **The network policy.** `deny-host-egress.yaml` has three rules: the ranges for
   every namespace except `obenhub`, the same for `obenhub` without its one port,
   and the ports of a Proxmox host on every address. `enableDefaultDeny: false`
   keeps everything else open. Without it, a policy with only deny rules closes
   the rest too.

3. **The digests.** Next to `tag` in each `ocirepository.yaml` stands the digest
   that the cluster already ran:

    ```sh
    kubectl get ocirepository -A -o custom-columns=NAME:.metadata.name,REVISION:.status.artifact.revision
    ```

    Renovate moves both together.

4. **The list of the secret store.** `conditions.namespaces` holds the namespaces
   that have an ExternalSecret, and `drill`.

5. **Keycloak.** An existing realm is changed with `kcadm.sh`, not by Git. After
   the login lines of [08 Keycloak](08-keycloak.md), check step 3:

    ```sh
    for r in lab master; do
      $K update realms/$r -s bruteForceProtected=true -s permanentLockout=false \
        -s failureFactor=10 -s waitIncrementSeconds=60 \
        -s maxFailureWaitSeconds=900 -s maxDeltaTimeSeconds=43200
    done
    ```

## Check

The gate of phase 22, on 2026-12-27 (UTC).

**1. The host is closed.** TCP from a temporary pod in `default`, before and after
the policy:

| Target | Before | After |
|---|---|---|
| `10.0.0.1:8006` and `:22` | open | no connection |
| `10.0.0.11:22` | open | no connection |
| `10.0.6.1:22` | open | no connection |
| the other address of the host, TCP 22, 111, 3128, 8006 and UDP 111 | open | no connection |

The range of the tailnet was not tried on a real address.

**2. The rest is open.** The same pod still reached DNS, a public HTTPS address,
the Kubernetes API and `10.0.6.20:443`. From `obenhub`, `10.0.0.11:64318` answered
and `10.0.0.11:22` did not. The four collectors logged no export error from 01:36
to 03:23, and at 03:26 the bytes received on their eight connections were still
growing.

**3. The digests.** All twelve sources report the digest from Git, no Helm revision
changed and no pod was restarted. A local dry run of Renovate against an older
chart proposed tag and digest in one update.

**4. Keycloak.** `kcadm.sh get` shows the detection on in both realms. A temporary
user in `lab`, wrong passwords more than a second apart:

```
right password first: accepted
03:21:59 after 9 wrong: {"numFailures":9,"disabled":false}
03:22:15 after 10 wrong: {"numFailures":10,"disabled":true}
03:22:22 right password while locked: refused: Invalid user credentials [invalid_grant]
03:23:30 state after wait: {"numFailures":10,"disabled":false}
03:23:37 right password after wait: accepted
```

The user was deleted. The owner then logged in to Homepage
and Grafana.

**5. The secret store.** An ExternalSecret in `default` was refused and no Secret was
created. The reason is only in the log of the operator:

```
using cluster store "onepassword" is not allowed from namespace "default": denied by spec.condition
```

All eleven existing ones were refreshed by force and are `SecretSynced`.

**6. Afterwards.** Every Flux object is Ready. Both databases are healthy, their
replicas stream, and WAL written after the policy is archived (01:38, and again at
03:05 and 03:23). A test alert went out to Telegram:

```
03:24:20 alertmanager_notifications_total{integration="telegram"} 73
03:24:43 in alertmanager
03:25:23 alertmanager_notifications_total{integration="telegram"} 74
```

No delivery failed, and the owner received the message. Before the test only `Watchdog` was firing, which always does.

A rebuild with these limits was not run. By the order of the files it should not
be affected: the policy denies nothing that the cluster itself needs.

## Day-two tasks

- **An application has to reach the host, a guest or the tailnet.** Give its
  namespace a rule of its own, like the one of `obenhub`: take it out of the first
  rule and deny it everything except the port it needs. An allow rule does not
  help, because a deny always wins.
- **A new namespace needs a secret.** Add it to the list of the store
  ([Add an application](../operate/add-application.md)).
- **Renovate opens a pull request with the label `moved-tag`.** The publisher
  changed the content of a version that was already out. Find out why before
  merging it (D70).
- **A user is locked out of Keycloak.** [08 Keycloak](08-keycloak.md#day-two-tasks).

## When it goes wrong

- **A test pod with the labels of `obenhub` was not limited.** It was asked a moment
  after it got its labels, before Cilium had given it the new identity. After ten
  seconds the result was right.
- **The Keycloak Operator could not be pinned to a commit.** Flux looks for a commit
  on the branches, and the release commits are on none, only on their tags. The
  source would have failed (D70).
- **After the forced refresh one ExternalSecret had not moved.** One of the parallel
  `kubectl annotate` calls had failed with its output hidden. Compare the refresh
  times of all of them.

## Sources

- Cilium 1.20: "Deny policies", "Policy enforcement modes".
- Flux: `OCIRepository` and `GitRepository`, and the source of source-controller
  1.10.3.
- External Secrets 3.0.0: `ClusterSecretStore`, and its source for a refused
  ExternalSecret.
- Keycloak 26.8: Server Administration Guide, "Brute force attacks".
