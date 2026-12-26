# Rebuild the cluster

Use this when all three nodes are lost or have to be thrown away. The nodes
are created again from Git, and both PostgreSQL clusters recover from their
archives in the bucket. It takes about 20 minutes.

This is not the page when:

- one node is broken: the other two carry the cluster ([Nodes](../guide/01-nodes.md#day-two-tasks),
  "Recreate a node", which was not tried yet);
- one database cluster is gone: [Replace a lost database cluster](replace-database.md);
- data in a database is damaged: [Restore a database](restore-database.md);
- the Proxmox host itself was reinstalled: first bring back what the lab needs
  there ([Host](../host.md)), then come back here.

| Last verified | How |
|---|---|
| the order of the steps and the tasks of `mise.toml` | live, 2026-11-17: 20 minutes, both databases back ([the drill](../guide/11-rebuild.md)) |
| the folder check of step 2 | live, 2026-12-25 |
| what is new since the drill | not run: moving only one of the two archive names, the marker and the backup loop, the plan file outside the clone, PostgreSQL 19, an installer image newer than the disk image, the applications added since |

**What does not come back:**

- metrics and logs, which are only on the nodes' disks;
- what a database had not archived yet, normally at most the last five minutes;
- the Collector of obenhub in namespace `obenhub`. The obenhub repository
  installs it (`targets/homelab/scripts/collector.sh`), and the new database
  clusters have new certificate authorities.

## Before you start

- The owner's go-ahead. Step 3 destroys VMs 201 to 203.
- A clone on `main`, with the tools of `mise.toml`.
- The 1Password login works. Every task below needs it. This prints only `ok`:

    ```sh
    op read op://dotfiles/homelab-op-service-account/credential >/dev/null && echo ok
    ```

- `KUBECONFIG` and `TALOSCONFIG` point at the files in the clone. mise does
  that in an interactive shell. An agent that does the rebuild gets the
  read-only files instead (D66), which do not work on a new cluster: it puts
  `LAB_ADMIN=1 mise exec --` before each command that is not a mise task.
- Proxmox (`mise run infra:pool`) and GitHub are reachable.

## 1. Check where the databases come back from

```sh
grep -nE 'imageName:|externalClusters:|plugins:|serverName:' \
  kubernetes/apps/database/postgres/app/cluster.yaml \
  kubernetes/apps/keycloak/keycloak/app/cluster.yaml
```

In each file there are two archive names:

| Field | Meaning | Has to be |
|---|---|---|
| `serverName` under `externalClusters` | the rebuilt cluster recovers from here | the archive the cluster wrote last |
| `serverName` under `plugins` | the rebuilt cluster archives to here | an empty folder |

Between rebuilds both have the same value. `imageName` has to have the major
version that wrote the archive.

## 2. Prepare the next archive names

Open a pull request that changes only the `serverName` under `plugins`, in
both files, to the next number. On 2026-12-25 that is `postgres-g3` to
`postgres-g4` and `keycloak-db-g2` to `keycloak-db-g3`.

The new folders have to be empty, and the old ones must not be. This works
without the cluster; put the four names in the last line:

```sh
(
  export OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)"
  op run --env-file infra/op.env -- bash -c '
    for name in "$@"; do
      printf "%s: " "$name"
      printf "user = \"%s:%s\"\n" "$AWS_ACCESS_KEY_ID" "$AWS_SECRET_ACCESS_KEY" |
        curl -sSf -K - --aws-sigv4 "aws:amz:$AWS_REGION:s3" \
          "$AWS_ENDPOINT_URL_S3/homelab?list-type=2&max-keys=1&prefix=cnpg%2F$name%2F" |
        grep -oE "<KeyCount>[0-9]+" || echo failed
    done' _ postgres-g3 postgres-g4 keycloak-db-g2 keycloak-db-g3
)
```

`<KeyCount>0` is an empty folder, `<KeyCount>1` one with objects. Do not list
`cnpg/` as a whole this way: the store answers in pages, and the first page
showed one folder of five.

**Do not merge it yet.** Merged now, the running clusters would start to write
into the new folders.

If the clusters still run, make sure that the archive is complete. Both have to
print `True`:

```sh
for c in database/postgres keycloak/keycloak-db; do
  kubectl get cluster -n "${c%/*}" "${c#*/}" \
    -o jsonpath='{.metadata.name}{" "}{.status.conditions[?(@.type=="ContinuousArchiving")].status}{"\n"}'
done
```

Then write a marker into both and take a last backup (this loop was not run
yet). The marker is what shows
in step 7 that the right data came back; note the two times it prints.

```sh
s=$(date -u +%Y%m%d%H%M%S)
for c in database/postgres keycloak/keycloak-db; do
  ns="${c%/*}" name="${c#*/}"
  primary="$(kubectl get cluster -n "$ns" "$name" -o jsonpath='{.status.currentPrimary}')"
  kubectl exec -n "$ns" "$primary" -c postgres -- psql -X -d postgres \
    -c 'create table if not exists rebuild_marker (at timestamptz default now())' \
    -c 'insert into rebuild_marker default values returning at' &&
  kubectl cnpg backup -n "$ns" "$name" --method plugin \
    --plugin-name barman-cloud.cloudnative-pg.io --backup-name "$name-rebuild-$s" &&
  kubectl wait -n "$ns" "backup/$name-rebuild-$s" \
    --for=jsonpath='{.status.phase}'=completed --timeout=600s || echo "FAILED: $name"
done
kubectl get backup -A | grep "rebuild-$s"
```

Go on only if the last command shows two lines with `completed`.

## 3. Destroy the old nodes

The commands are those of the drill; the plan file outside the clone and the
parentheses are new and were not run.

Skip the destroy if the VMs are gone already; the merge is needed either way.

```sh
(
  cd infra
  export OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)"
  op run --env-file op.env -- tofu init -input=false
  op run --env-file op.env -- tofu plan -destroy -out="$XDG_RUNTIME_DIR/destroy.plan"
)
```

Read the plan. It has to end with `0 to add, 0 to change, 3 to destroy`, and
name only `k8s-1`, `k8s-2` and `k8s-3`. Then:

```sh
(
  cd infra
  export OP_SERVICE_ACCOUNT_TOKEN="$(op read op://dotfiles/homelab-op-service-account/credential)"
  op run --env-file op.env -- tofu apply "$XDG_RUNTIME_DIR/destroy.plan"
)
rm "$XDG_RUNTIME_DIR/destroy.plan"
```

Keep the parentheses. They limit the other 1Password login to this step; the
tasks below need the normal one.

Pause check `homelab-watchdog` in healthchecks.io, or expect its alarm. Do it
now and not earlier: the next ping of a running cluster ends the pause. The
first ping of the rebuilt cluster does that too.

Now merge the pull request of step 2, and update the clone with `git pull`.

## 4. Create the nodes

```sh
mise run infra:apply
```

It shows the plan, three VMs to add, and asks. The nodes start in maintenance
mode. Give each its configuration:

```sh
mise run talos:apply k8s-1 --insecure
mise run talos:apply k8s-2 --insecure
mise run talos:apply k8s-3 --insecure
mise run talos:config
```

Wait until all three show the stage `booting`:

```sh
talosctl -n 10.0.6.11,10.0.6.12,10.0.6.13 get machinestatus
```

## 5. Start Kubernetes

Once, and only on a new cluster:

```sh
mise run talos:bootstrap
```

After about half a minute the API answers on 10.0.6.10. Then:

```sh
mise run talos:kubeconfig
kubectl get nodes
```

Three nodes with `NotReady` are right: there is no network yet.

## 6. Hand over to Flux

In this order:

```sh
mise run bootstrap:cilium
mise run bootstrap:secrets
mise run bootstrap:flux
```

| Task | What it does | Took in the drill |
|---|---|---|
| `bootstrap:cilium` | the network; the nodes become `Ready` | 60 s |
| `bootstrap:secrets` | the token that External Secrets reads 1Password with | 4 s |
| `bootstrap:flux` | installs Flux, which then takes over Cilium and itself | 1 min 39 s |

Flux builds everything else. In the drill this took 14 minutes, most of it the
database recoveries:

```sh
flux get kustomizations -A --watch
```

Many show `dependency ... is not ready` meanwhile. Expect alerts about the
databases on Telegram until they have recovered (assumed, not seen yet).

## 7. Check

```sh
kubectl get nodes
kubectl get kustomizations.kustomize.toolkit.fluxcd.io,helmreleases -A
kubectl get clusters.postgresql.cnpg.io,backups.postgresql.cnpg.io -A
```

- Three nodes `Ready`; every Kustomization and HelmRelease `True`.
- Both database clusters `Cluster in healthy state`, each with a completed
  backup newer than the rebuild.
- The markers of step 2 are there, with the times you noted:

    ```sh
    for c in database/postgres keycloak/keycloak-db; do
      kubectl exec -n "${c%/*}" "$(kubectl get cluster -n "${c%/*}" "${c#*/}" \
        -o jsonpath='{.status.currentPrimary}')" -c postgres -- \
        psql -XAt -d postgres -c 'select max(at) from rebuild_marker'
    done
    ```

    An older time, or no such table, means that the wrong archive was read.
    Stop and compare the names of step 1. If there was no time for a marker,
    compare the newest data you know of.
- Logging in to Grafana goes through Keycloak and works.

## 8. Afterwards

1. (Not run yet.) Once both clusters have a completed backup in the new folder, open a pull
   request that moves the `serverName` under `externalClusters` to it. Without
   it the next rebuild would recover from the old archive. The running
   clusters do not read this field.
2. Compare the Talos version (`kubectl get nodes -o wide`) with the installer
   tag in `talos/patches/cluster.yaml`. The nodes are expected to run the
   version of the disk image. If they do, move them one at a time with
   `mise run talos:upgrade k8s-N` ([Talos and Kubernetes](../upgrades/kubernetes.md)).
3. Let obenhub install its Collector again.
4. Write the read-only files of the agents again with `mise run talos:reader`
   (not run in a rebuild yet). The old token belongs to the old cluster.
5. Leave the previous archive as a restore point. Delete older ones only with
   the owner's approval.

## When it goes wrong

- **A database stays in `Setting up primary`, with `Expected empty archive`.**
  The folder under `plugins` is not empty. Do not switch the check off. See
  [Rebuild drill](../guide/11-rebuild.md#when-it-goes-wrong) before changing a
  name: the wrong choice recovers old data without an error.
- **Everything that needs a Secret stays not Ready.** `bootstrap:secrets` was
  not run, or its token is not valid.
- **A new cluster identity is needed** (the secrets in item `talos` leaked).
  Not tried: between steps 3 and 4 delete the item and run
  `mise run talos:secrets`. Old `talosconfig` and `kubeconfig` files stop
  working.

## Sources

- The drill of 2026-11-17 with its output: [Rebuild drill](../guide/11-rebuild.md).
- What each step does: [Nodes](../guide/01-nodes.md), [Cluster](../guide/02-cluster.md),
  [Flux](../guide/03-flux.md), [Secrets](../guide/04-secrets.md).
- Why the archive names move: D45 in [Decisions](../decisions.md).
