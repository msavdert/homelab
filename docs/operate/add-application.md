# Add an application

Use this to put an application of your own on the cluster: from an empty
directory to an address under `lab.savdert.com`. Steps 1 to 3 are always
needed; steps 4 to 8 only if the application needs what they add.

**If it needs PostgreSQL, or has no login of its own, read step 7 or step 5
first.** Both need a decision before you build.

For a new part of the platform itself (an operator, a network component) this
is not the page: that is a phase of its own, with a decision first.

| Last verified | How |
|---|---|
| files, route and secret in this form | live, in use by Homepage |
| login with Keycloak | live for Homepage and Grafana, but their clients were made another way |
| the manifests on this page | built and checked against their schemas with a made-up name, 2026-12-25; not deployed |
| this page from start to finish | not run; the first application of the owner's own will do it |

## Before you start

- `KUBECONFIG` for the lab and the tools of `mise.toml`
  ([Cluster](../guide/02-cluster.md#day-two-tasks)), a device in the
  tailnet, and 1Password if there is a secret.
- An image for `linux/amd64` with a fixed version tag, not `latest`.
- Room on the nodes. Compare the requests with what is free:

    ```sh
    kubectl describe nodes | grep -A 8 'Allocated resources' | grep -E 'cpu|memory'
    ```

    On 2026-12-25 one node had 80 percent of its CPU requested. If a node is
    down, the other two have to carry its pods.

- A name. It is used for the namespace, the directory and the address:
  lowercase, with hyphens. `<app>` stands for it below. It must be new in all
  of these, or it takes over something that runs:

    ```sh
    kubectl get namespaces
    kubectl get kustomizations.kustomize.toolkit.fluxcd.io,httproutes -A
    ```

## 1. The namespace and the Flux entry

Everything lives in `kubernetes/apps/<app>/`:

```
kubernetes/apps/<app>/
  namespace.yaml
  kustomization.yaml       lists the namespace and ks.yaml
  <app>/
    ks.yaml                tells Flux what to apply, and after what
    app/
      kustomization.yaml   lists the files below
      deployment.yaml
      service.yaml
      httproute.yaml
```

`namespace.yaml`. `restricted` refuses pods that run as root or ask for extra
rights:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: <app>
  labels:
    pod-security.kubernetes.io/enforce: restricted
```

`kustomization.yaml`:

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ./namespace.yaml
  - ./<app>/ks.yaml
```

`<app>/ks.yaml`:

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: <app>
  namespace: flux-system
spec:
  dependsOn:
    - name: envoy-gateway-gateway
  interval: 1h
  retryInterval: 2m
  timeout: 10m
  path: ./kubernetes/apps/<app>/<app>/app
  prune: true
  wait: true
  sourceRef:
    kind: GitRepository
    name: flux-system
```

Then add `- ./<app>` to `kubernetes/apps/kustomization.yaml`. Without that
line Flux does not see the directory, and nothing reports it.

## 2. The application

`<app>/app/deployment.yaml`. Change the port, the probe path, the user ID and
the resources to what the image needs:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
  labels:
    app.kubernetes.io/name: <app>
spec:
  replicas: 1
  revisionHistoryLimit: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        runAsGroup: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: <app>
          image: <image>:<tag>
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop:
                - ALL
          ports:
            - name: http
              containerPort: 8080
          readinessProbe:
            httpGet:
              path: /
              port: http
          resources:
            requests:
              cpu: 50m
              memory: 128Mi
            limits:
              memory: 256Mi
```

- With `readOnlyRootFilesystem` the application can write only to volumes. Give
  it an `emptyDir` for each directory it writes to. Homepage once restarted on
  every page load because one was missing.
- Over the memory limit the container is killed. Set it from a measurement
  after a day, not from a guess.

`<app>/app/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: <app>
  labels:
    app.kubernetes.io/name: <app>
spec:
  selector:
    app.kubernetes.io/name: <app>
  ports:
    - name: http
      port: 80
      targetPort: http
```

If the application has a Helm chart, use `ocirepository.yaml` and
`helmrelease.yaml` in place of these two files ([Flux](../guide/03-flux.md#day-two-tasks),
"Add an application"). If the chart stores files, read step 6 first.

## 3. The address

`<app>/app/httproute.yaml`. The annotations put it on the start page:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: <app>
  annotations:
    gethomepage.dev/enabled: "true"
    gethomepage.dev/name: <Name on the page>
    gethomepage.dev/group: Applications
    gethomepage.dev/description: <one line>
    gethomepage.dev/href: https://<app>.lab.savdert.com
    gethomepage.dev/pod-selector: app.kubernetes.io/name=<app>
spec:
  parentRefs:
    - name: lab
      namespace: network
      sectionName: https
  hostnames:
    - <app>.lab.savdert.com
  rules:
    - backendRefs:
        - name: <app>
          port: 80
```

DNS and the certificate are there already: both cover every
`<name>.lab.savdert.com`. The address answers in the tailnet, not on the
internet. **The route does not ask for a login**: everyone in the tailnet can
open the application, unless it asks for one itself (step 5).

`<app>/app/kustomization.yaml` lists the files. Add each file of the steps
below here too:

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: <app>
resources:
  - ./deployment.yaml
  - ./service.yaml
  - ./httproute.yaml
```

If this is all the application needs, go on with [step 9](#9-check-and-merge).

## 4. If it needs a secret

1. Put an item named `<app>` into vault `homelab-cluster`. Never put the value
   into a file. Add the item to the table in
   [Architecture](../architecture.md), "Secrets". If the namespace is new, add it
   under `conditions` in
   `kubernetes/apps/external-secrets/external-secrets/stores/onepassword.yaml`;
   without it the store refuses the namespace (D71).
2. `<app>/app/externalsecret.yaml`:

    ```yaml
    apiVersion: external-secrets.io/v1
    kind: ExternalSecret
    metadata:
      name: <app>
    spec:
      refreshInterval: 24h
      secretStoreRef:
        kind: ClusterSecretStore
        name: onepassword
      target:
        name: <app>
      data:
        - secretKey: <key in the Secret>
          remoteRef:
            key: <app>/<field>
    ```

3. In `ks.yaml` add `- name: external-secrets-stores` under `dependsOn`, and
   this under `spec`, so that Flux waits for the Secret:

    ```yaml
      healthCheckExprs:
        - apiVersion: external-secrets.io/v1
          kind: ExternalSecret
          current: status.conditions.exists(e, e.type == 'Ready' && e.status == 'True')
    ```

Keep the 24 hours: 1Password allows 1,000 requests a day for everything
together (D49).

## 5. The login

**An application without a login of its own:** stop here. Putting one in front
of it has not been decided yet (D41), and without it everyone in the tailnet
is in.

**An application with OpenID Connect** signs in with Keycloak, realm `lab`.
Its documentation names the redirect URI it needs. These steps are written
from the two clients that exist; done by hand like this they were not tried:

1. In the [administration console](https://keycloak.lab.savdert.com/admin/)
   (login: item `keycloak`, vault `homelab-cluster`), realm `lab`, create a client: type OpenID Connect, ID `<app>`, client
   authentication on, only the standard flow, the redirect URI from the
   application's documentation, web origin `https://<app>.lab.savdert.com`.
2. Copy the client secret from its tab "Credentials" straight into item
   `<app>` in 1Password, field `oidc-client-secret`. Deliver it to the
   application as in step 4.
3. Configure the application: issuer
   `https://keycloak.lab.savdert.com/realms/lab`, client ID `<app>`, the secret
   from its Secret.
4. Write the client down for a new realm. This changes nothing now, because
   the import only creates a realm that does not exist. **The secret itself
   never goes into these files**, only the name of a placeholder. In
   `kubernetes/apps/keycloak/realm-lab/app/externalsecrets.yaml`, under `data`:

    ```yaml
        - secretKey: <app>-client-secret
          remoteRef:
            key: <app>/oidc-client-secret
    ```

    In `realmimport.yaml` next to it, under `placeholders`, and under `clients`
    a copy of the entry `homepage` with the new ID and addresses. `<APP>` is the
    name in capitals, with `_` for `-`:

    ```yaml
        <APP>_CLIENT_SECRET:
          secret:
            name: realm-lab
            key: <app>-client-secret
    ```

    ```yaml
          - clientId: <app>
            secret: "${<APP>_CLIENT_SECRET}"
    ```

5. If the application does not start without Keycloak, add
   `- name: keycloak-realm-lab` under `dependsOn` in `ks.yaml`.

Everyone with a user in realm `lab` can then sign in; on 2026-12-25 that is
the owner.

## 6. If it stores files

Add a `PersistentVolumeClaim` with `accessModes: [ReadWriteOnce]` and no
storage class, mount it, and set `strategy: {type: Recreate}` in the
Deployment. In `ks.yaml` add `- name: local-path-provisioner` under
`dependsOn`. No application here does this yet, so the step was not tried.
Know what you get:

- The data is on **one node's disk and is not backed up** (D16). If that node
  is lost, so is the data. Data that matters belongs in PostgreSQL.
- The pod can only run on that node. Set `priorityClassName: local-volume`, so
  that others make room for it (D56).
- The size is not enforced; a volume can fill the disk of the node.
- Deleting the claim deletes the data. Add the annotation
  `kustomize.toolkit.fluxcd.io/prune: disabled` to the claim and to the
  namespace, so that a wrong merge does not (D62).
- That annotation does nothing for a claim that a Helm chart creates: removing
  the release removes it. Write the claim yourself, and give the chart its name
  (most call it `existingClaim`).

## 7. If it needs PostgreSQL

**Stop here: this is a phase of its own, not a step.** Every application gets a
database cluster of its own, `<app>-db`, in its own namespace (D39), and that
is what `keycloak-db` is. A second one needs answers that do not exist yet:

- **How it is rebuilt.** A cluster that starts empty (`initdb`) cannot be
  switched to `recovery` while it runs: the operator refuses it (D45). Until
  that is solved, a rebuild of the lab could bring the database up empty,
  without an error.
- **Shared files or a copy.** D39 wants a shared Flux component when the second
  application needs a database.
- **Which version.** `keycloak-db` is held on PostgreSQL 18 for Keycloak only
  (D59). Whether a new cluster starts on 18 or 19 is open.
- **The pages** for restoring, replacing and rebuilding name two clusters. A
  third has to be in them.

Do not use cluster `postgres` for it: that one is for drills. A database costs
two pods with 100m CPU and 512 MiB each, on two nodes.

## 8. If it has metrics

No application here has one yet, so this step was not tried. Name the port in
the Service, and add `<app>/app/vmservicescrape.yaml`:

```yaml
apiVersion: operator.victoriametrics.com/v1beta1
kind: VMServiceScrape
metadata:
  name: <app>
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  endpoints:
    - port: http
      path: /metrics
```

In `ks.yaml` add `- name: victoria-metrics` under `dependsOn`. A
`ServiceMonitor` from a chart does not work here (D42). Restarting pods and
the like are alerted on already; for a rule of its own see
[Alerting](../guide/12-alerting.md#day-two-tasks).

## 9. Check and merge

```sh
mise run check
kubectl kustomize kubernetes/apps/<app>/<app>/app
```

Open a pull request with a title like `feat(<app>): add <app>`. After the merge:

```sh
flux get kustomizations -A | grep -E 'NAME|<app>'
kubectl get pods,httproute -n <app>
curl -sSI https://<app>.lab.savdert.com/
```

- The Kustomization shows the merged commit and `True`.
- The pod is `Running` and `1/1`.
- `curl`, from a device in the tailnet, shows an answer of the application.

## 10. Afterwards

- Renovate proposes new versions of the image by itself. Read the release notes
  before a major one.
- Write down what the owner has to know: a line in the task table of the
  [start page](../index.md), if there is a task that comes back.
- After a day, compare the memory with the limit in Grafana.

## Remove an application

Not tried yet.

1. If it stores files, copy what you still need: after this nothing uses the
   volume any more.
2. Remove its line from `kubernetes/apps/kustomization.yaml` and its directory,
   in one pull request. Flux deletes what it created.
3. What carries `prune: disabled` stays, on purpose. Look at the data once
   more, then delete the claim and the namespace by hand.
4. Delete the client in Keycloak, and remove its entries in `realm-lab/app/`
   with a pull request. Only after that is applied, delete the item in
   1Password: the Secret of realm `lab` fails as a whole if one item is missing.

This is not for an application with a database: with its directory Flux would
also remove the key and the settings of its archive while the database still
runs, and WAL would fill the disk.

## When it goes wrong

- **The pod is refused with `violates PodSecurity "restricted"`.** A
  `securityContext` from step 2 is missing: `kubectl describe replicaset -n
  <app>` names it.
- **`CrashLoopBackOff` with `EROFS` or `read-only file system`.** A directory
  the application writes to needs an `emptyDir`.
- **The address answers with 503 or `no healthy upstream`.** The pod is not
  ready, or the Service selects nothing:
  `kubectl get endpointslices -n <app>`.
- **The ExternalSecret shows `SecretSyncedError`.** The name of the item or the
  field is wrong, or the namespace is not in the list of the store (step 4);
  the log of the operator says which ([Secrets](../guide/04-secrets.md#when-it-goes-wrong)).

## Sources

- The files in use: `kubernetes/apps/homepage/` and `kubernetes/apps/keycloak/`.
- [Flux](../guide/03-flux.md), [Secrets](../guide/04-secrets.md),
  [Ingress](../guide/05-ingress.md), [Homepage](../guide/09-homepage.md).
- D16, D39, D41, D42, D45, D49, D56, D59 and D62 in [Decisions](../decisions.md).
