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
| find an address, or an everyday command | [Quick reference](operate/reference.md) |
| check that everything is healthy | [Monthly maintenance](maintenance.md#1-health) |
| get a `kubeconfig` or `talosconfig` again | [Cluster](guide/02-cluster.md#day-two-tasks), "Lost `talosconfig` or `kubeconfig`" |
| know whether there is room for one more application | [Capacity](operate/capacity.md) |
| put an application of my own on the cluster | [Add an application](operate/add-application.md) |
| expose a service under `lab.savdert.com` | [Ingress](guide/05-ingress.md#day-two-tasks), "Expose a service" |
| put an application on the start page | [Homepage](guide/09-homepage.md#3-put-an-application-on-the-page) |
| let an application reach the Proxmox host, a guest or the tailnet | [Cluster limits](guide/22-cluster-limits.md#day-two-tasks) |
| add a secret | [Secrets](guide/04-secrets.md#day-two-tasks), "Add a secret" |
| connect to a database, or take a backup now | [Database](guide/07-database.md#day-two-tasks) |
| restore a database to a point in time | [Restore a database](operate/restore-database.md) |
| search the logs | [Logs](guide/15-logs.md#day-two-tasks) |
| find out what an alert means and what to do, or silence it | [When an alert arrives](operate/alerts.md) |
| add an alert rule | [Alerting](guide/12-alerting.md#day-two-tasks) |
| upgrade Talos or Kubernetes | [Talos and Kubernetes](upgrades/kubernetes.md) |
| upgrade PostgreSQL | [minor version](upgrades/postgresql.md), [major version](upgrades/postgresql-major.md) |
| upgrade CloudNativePG | [CloudNativePG](upgrades/cloudnative-pg.md) |
| restart the nodes after a Proxmox update | [Nodes](guide/01-nodes.md#day-two-tasks) |
| replace a node that is lost | [Replace a node](operate/replace-node.md) |
| bring back a database cluster that is gone | [Replace a lost database cluster](operate/replace-database.md), not tried yet |
| rebuild the whole cluster | [Rebuild the cluster](operate/rebuild.md) |
| do the monthly round of checks and updates | [Monthly maintenance](maintenance.md) |

## I want to understand

| Question | Where |
|---|---|
| What does the lab consist of? | [Architecture](architecture.md) |
| Why is it built this way? | [Decisions](decisions.md) |
| What is built, and what comes next? | [Roadmap](roadmap.md) |
| What runs where, and what does the lab depend on? | [Inventory](inventory.md) |
| What does a term mean? | [Glossary](glossary.md) |
| What does the lab own on the Proxmox host? | [Host](host.md) |
| How was a layer built? | the guides in the navigation, one per finished phase |
| What are the rules of this repository? | [Standards](standards.md) |
