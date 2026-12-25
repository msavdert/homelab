# Add an application

Use this to put an application of your own on the cluster: from an empty
directory to an address under `lab.savdert.com`. Steps 1 to 3 are always
needed; steps 4 to 8 only if the application needs what they add.

For a new part of the platform itself (an operator, a network component) this
is not the page: that is a phase of its own, with a decision first.

| Last verified | How |
|---|---|
| the pattern: files, route, secret, login, database | live, in use by Homepage, Grafana and Keycloak |
| the manifests on this page | built and checked against their schemas with a made-up name, 2026-12-25; not deployed |
| this page from start to finish | not run; the first application of the owner's own will do it |

## Before you start

- An image for `linux/amd64` with a fixed version tag, not `latest`.
- Room on the nodes. Compare the requests with what is free:

    ```sh
    kubectl describe nodes | grep -A 8 'Allocated resources' | grep -E 'cpu|memory'
    ```

    On 2026-12-25 one node had 80 percent of its CPU requested. If a node is
    down, the other two have to carry its pods.

- A name. It is used for the namespace, the directory and the address:
  lowercase, with hyphens. `<app>` stands for it below.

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
"Add an application").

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
internet. **It has no login of its own**: everyone in the tailnet can open it
unless the application asks for one (step 5).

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
   into a file.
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

## 5. If people log in with Keycloak

The application needs OpenID Connect support. The issuer is
`https://keycloak.lab.savdert.com/realms/lab`.

1. Create the client in the running realm. How it was done for Grafana, with
   the secret kept out of the shell, is in
   [Monitoring](../guide/10-monitoring.md#before-you-start).
2. Put the client secret into item `<app>`, and deliver it as in step 4.
3. Write the same client into
   `kubernetes/apps/keycloak/realm-lab/app/realmimport.yaml`. This changes
   nothing now: the import only creates a realm that does not exist. It is
   there so that a new realm would have the client.
4. In `ks.yaml` add `- name: keycloak-realm-lab` under `dependsOn` if the
   application does not start without Keycloak.

## 6. If it stores files

Add a `PersistentVolumeClaim` with `accessModes: [ReadWriteOnce]` and no
storage class, mount it, and set `strategy: {type: Recreate}` in the
Deployment. In `ks.yaml` add `- name: local-path-provisioner` under
`dependsOn`. Know what you get:

- The data is on **one node's disk and is not backed up** (D16). If that node
  is lost, so is the data. Data that matters belongs in PostgreSQL.
- The pod can only run on that node. Set `priorityClassName: local-volume`, so
  that others make room for it (D56).
- The size is not enforced; a volume can fill the disk of the node.
- Deleting the claim deletes the data. Add the annotation
  `kustomize.toolkit.fluxcd.io/prune: disabled` to the claim and to the
  namespace, so that a wrong merge does not (D62).

## 7. If it needs PostgreSQL

Every application gets a cluster of its own, `<app>-db`, in its own namespace
(D39). Copy these from `kubernetes/apps/keycloak/keycloak/app/`, and change
`keycloak-db` to `<app>-db` everywhere:

| File | What else to change |
|---|---|
| `cluster.yaml` | the two points below; leave out `managed`, which is obenhub's login |
| `objectstore.yaml` | only the comments |
| `scheduledbackup.yaml` | a time that no other cluster uses |
| `externalsecrets.yaml` | keep only `object-storage` |

In `cluster.yaml`:

- **Start empty.** Replace the whole `bootstrap` and `externalClusters` with:

    ```yaml
      bootstrap:
        initdb:
          database: app
          owner: app
    ```

- **An archive name of its own.** `serverName` under `plugins` has to be
  `<app>-db`. If it still says `keycloak-db-...`, the new cluster is pointed at
  Keycloak's archive.

In `ks.yaml` add `external-secrets-stores`, `local-path-provisioner` and
`plugin-barman-cloud` under `dependsOn`, raise `timeout` to `15m`, and add a
`healthCheckExprs` entry for `postgresql.cnpg.io/v1`, `Cluster`, as in
`kubernetes/apps/keycloak/keycloak/ks.yaml`. Add the annotation
`kustomize.toolkit.fluxcd.io/prune: disabled` to the namespace.

The application reads user, password and address from Secret `<app>-db-app`
(keys `username`, `password`, `uri`), which the operator creates. Backups,
metrics and alerts work without a further step.

Once the first backup is completed, prepare the rebuild with a second pull
request: replace `bootstrap` with the `recovery` form and add
`externalClusters`, as in Keycloak's file, both with the archive name
`<app>-db`. The running cluster is expected to ignore it; for a cluster that
was created with `initdb`, the operator once refused the change
([Rebuild drill](../guide/11-rebuild.md#when-it-goes-wrong)). If it does,
revert, and write into the handoff that a rebuild needs this first.

## 8. If it has metrics

Name the port in the Service, and add `<app>/app/vmservicescrape.yaml`:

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

Open a pull request. After the merge:

```sh
flux get kustomizations -A | grep -E 'NAME|<app>'
kubectl get pods,httproute -n <app>
curl -sSI https://<app>.lab.savdert.com/
```

- The Kustomization shows the merged commit and `True`.
- The pod is `Running` and `1/1`.
- `curl`, from a device in the tailnet, shows an answer of the application.

## 10. Afterwards

- Renovate proposes new versions of the image by itself.
- Write down what the owner has to know: a line in the task table of the
  [start page](../index.md), if there is a task that comes back.
- After a day, compare the memory with the limit in Grafana.

## Remove an application

Remove its line from `kubernetes/apps/kustomization.yaml` and its directory, in
one pull request. Flux deletes what it created. What carries
`prune: disabled` stays, on purpose: look at the data once more, then delete it
by hand. The archive in the bucket and the items in 1Password stay as well.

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
  field is wrong ([Secrets](../guide/04-secrets.md#when-it-goes-wrong)).

## Sources

- The files in use: `kubernetes/apps/homepage/` and `kubernetes/apps/keycloak/`.
- [Flux](../guide/03-flux.md), [Secrets](../guide/04-secrets.md),
  [Ingress](../guide/05-ingress.md), [Homepage](../guide/09-homepage.md).
- D16, D39, D42, D49, D56 and D62 in [Decisions](../decisions.md).
