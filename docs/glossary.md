# Glossary

Terms the other pages use, as they are meant in this lab.

| Term | Meaning here |
|---|---|
| **Archive generation** | The folder a database cluster writes its backups to, such as `postgres-g3`. A rebuilt cluster gets a new one, because CloudNativePG refuses to write into an archive that is not its own (D45). |
| **Base backup** | A full copy of a database's files. With the WAL written after it, the database can be restored to any later moment. |
| **Claim** | A PersistentVolumeClaim: a pod's request for disk space. Here it becomes a directory on the data disk of one node. |
| **CNPG** | CloudNativePG, the operator that runs PostgreSQL. Its `Cluster` is a group of PostgreSQL instances, not a Kubernetes cluster. |
| **Control plane** | The part of Kubernetes that decides: API server, scheduler, controller manager and etcd. All three nodes run it. |
| **D07, D45, ...** | The number of a record in [Decisions](decisions.md). |
| **Dead man's switch** | An alarm that is raised when a regular signal stops. Here `Watchdog` and healthchecks.io. |
| **Digest** | The checksum of an image or a chart. A tag can be moved to other content, a digest cannot. |
| **Drift** | The cluster, or a document, no longer matches what Git says. |
| **Drill** | A failure or an upgrade done on purpose, with a written procedure and a measured result. |
| **etcd** | The database of Kubernetes itself. It needs two of the three nodes. |
| **Failover, switchover** | Another instance becomes the primary: after a failure, or on request. |
| **Gate** | The commands whose output decides whether a phase is done. |
| **HelmRelease** | An object that tells Flux to install a chart with given values. |
| **HTTPRoute** | An object that sends a host name to a service through the gateway. |
| **Instance** | One PostgreSQL server of a CNPG cluster: the primary or a replica. |
| **Kustomization** | In Flux, an object that applies one directory of the repository. The file `kustomization.yaml` inside that directory is something else: the list of its files. |
| **Machine config** | The one file that describes a Talos node. It is rendered from `talos/`. |
| **Phase** | A step in building the lab, closed by a gate. The list is in the [Roadmap](roadmap.md). |
| **PITR** | Point-in-time recovery: restoring a database as it was at a chosen moment. |
| **Primary, replica** | The instance that takes writes, and those that copy it. |
| **Quorum** | The majority that has to agree: two of three nodes for etcd. |
| **Realm** | A separate set of users and clients in Keycloak. The lab uses `lab`; `master` is for administration. |
| **Reconcile** | To compare the wanted state with the real one and correct the difference. Flux does it all the time. |
| **Request, limit** | What a container is promised, and the most it may use. Pods are placed by their requests. |
| **RPO, RTO** | How much data may be lost, and how long a recovery may take. |
| **SNAT** | The host replaces the sender address of outgoing traffic with its own. |
| **Steal** | CPU time a virtual machine wanted while the host ran another one. |
| **Tailnet** | The owner's private Tailscale network. |
| **Talos** | The operating system of the nodes. It has no shell and no SSH; `talosctl` talks to its API. |
| **VNet** | A virtual network on the Proxmox host. The lab's is `k8s`, 10.0.6.0/24. |
| **WAL** | Write-ahead log: PostgreSQL writes every change there first. Archived WAL is what makes PITR possible. |
