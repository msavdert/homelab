# homelab

A Kubernetes lab on a single Proxmox host. It has two uses: running the
owner's own applications, and practising database reliability work on
PostgreSQL (operations, backup, point-in-time recovery).

Three Talos Linux virtual machines form the cluster. Flux deploys what is in
this repository. Services are reachable from the tailnet and from guests on the
Proxmox host's `vnet0`, not from the internet. The data in the lab is
disposable; the procedures are what matter.

## I want to

| Task | Where |
|---|---|
| check that everything is healthy | [Monthly maintenance](maintenance.md#1-health) |
| get a `kubeconfig` or `talosconfig` again | [Cluster](guide/02-cluster.md#day-two-tasks), "Lost `talosconfig` or `kubeconfig`" |
| expose a service under `lab.savdert.com` | [Ingress](guide/05-ingress.md#day-two-tasks), "Expose a service" |
| put an application on the start page | [Homepage](guide/09-homepage.md#3-put-an-application-on-the-page) |
| add a secret | [Secrets](guide/04-secrets.md#day-two-tasks), "Add a secret" |
| connect to a database, or take a backup now | [Database](guide/07-database.md#day-two-tasks) |
| restore a database to a point in time | [Database](guide/07-database.md#day-two-tasks), "Restore"; take the image and the archive name from the live cluster's `cluster.yaml`. For `keycloak-db`: [Monthly maintenance](maintenance.md#4-database-practice), not run yet |
| search the logs | [Logs](guide/15-logs.md#day-two-tasks) |
| silence an alert, or add a rule | [Alerting](guide/12-alerting.md#day-two-tasks) |
| upgrade Talos or Kubernetes | [Talos and Kubernetes](upgrades/kubernetes.md) |
| upgrade PostgreSQL | [minor version](upgrades/postgresql.md), [major version](upgrades/postgresql-major.md) |
| upgrade CloudNativePG | [CloudNativePG](upgrades/cloudnative-pg.md) |
| restart the nodes after a Proxmox update | [Nodes](guide/01-nodes.md#day-two-tasks) |
| rebuild the whole cluster | [Rebuild](guide/11-rebuild.md) |
| do the monthly round of checks and updates | [Monthly maintenance](maintenance.md) |

## I want to understand

| Question | Where |
|---|---|
| What does the lab consist of? | [Architecture](architecture.md) |
| Why is it built this way? | [Decisions](decisions.md) |
| What is built, and what comes next? | [Roadmap](roadmap.md) |
| What does the lab own on the Proxmox host? | [Host](host.md) |
| How was a layer built? | the guides in the navigation, one per finished phase |
| What are the rules of this repository? | [Standards](standards.md) |
