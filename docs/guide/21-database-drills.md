# 21 Database drills

## What this adds

A way to break a PostgreSQL cluster on purpose and to measure what a client
loses. It runs in a temporary cluster `drill`; `postgres` and `keycloak-db` are
not touched. Phase 21 used it to change the primary fifteen times and to follow the
page [Restore a database](../operate/restore-database.md) on a running cluster.

The files are in `drills/`, which Flux does not read (D67):

| File | What it is |
|---|---|
| `cluster.yaml` | three instances like cluster `postgres`, with query statistics on |
| `object-storage.yaml` | the bucket for its archive, folder `drill-1` |
| `writer.pl`, `writer.yaml` | two clients that write numbered rows and record what they were told |
| `run.py` | causes a failure while the clients write, and compares their record with the table |

What the measurements decided is in D68 in [Decisions](../decisions.md).

## Before you start

- [07 Database](07-database.md) and [13 Backup alerts](13-backup-alerts.md).
- The administrator credentials. An agent writes `LAB_ADMIN=1` before the
  commands that change something ([20 Agent limits](20-agent-limits.md)).
- Alerts with namespace `drill` reach Telegram while a drill runs.

## Steps

1. Look at `serverName` in `drills/cluster.yaml`. It has to name an empty folder
   of the bucket; count it up if the folder of the last drill is still there.

2. Create the cluster and wait until three instances are ready (about three
   minutes):

    ```sh
    mise exec -- kubectl apply -k drills
    mise exec -- kubectl get cluster.postgresql.cnpg.io -n drill -w
    ```

3. Take a base backup, which a restore needs:

    ```sh
    mise exec -- kubectl cnpg backup -n drill drill --method plugin \
      --plugin-name barman-cloud.cloudnative-pg.io --backup-name drill-first
    ```

4. Check the clients. With no failure nothing is lost, and a row deleted by
   hand is found:

    ```sh
    mise exec -- python3 drills/run.py control
    ```

5. Cause a failure. `switchover`, `delete`, `force` and `kill` do one each and
   wait until the cluster is whole again:

    ```sh
    mise exec -- python3 drills/run.py kill
    ```

    ```
      "primary": "drill-2 -> drill-1",
      "whole again s": 41.0,
      "session": {
        "outage s": 16.707,
        ...
        "lost": 0,
        "unknown": 1,
        ...
        "longest gap before s": 0.109
    ...
      "fresh": {
        "outage s": 16.841,
    ```

    `session` keeps its connection, `fresh` opens one for every row. `lost`
    counts commits that were acknowledged and are not in the table; `unknown`
    those whose answer never came. `longest gap before s` is the noise: an
    outage has to stand out from it.

6. `python3 drills/run.py bench` runs `pgbench` for 60 s. For a fair comparison
   the primary has to be on the same node each time; `kubectl cnpg promote`
   moves it.

7. Clean up, the clusters first and the namespace when their pods are gone (on
   2026-12-26 the namespace went first, see "When it goes wrong"; this order
   worked on 2026-12-28). This deletes the volumes; the folder in the bucket
   stays, and is deleted only with the owner's approval:

    ```sh
    mise exec -- kubectl delete cluster.postgresql.cnpg.io --all -n drill
    mise exec -- kubectl delete namespace drill
    mise exec -- kubectl get pv | grep drill/
    ```

    The last command prints nothing when the volumes are gone.

## Check

The gate of phase 21, on 2026-12-26 (UTC), CloudNativePG 1.31.0 and
PostgreSQL 19.0.

**1. Control.** 967 and 64 acknowledged rows, none lost, longest gap 0.67 s. The
one row that was deleted by hand was reported.

**2. Baseline**, `pgbench` with four clients for 60 s, primary and client on the
same node:

| Query statistics | Transactions per second | 95th percentile, ms |
|---|---|---|
| on | 83, 94, 91 | 100, 92, 94 |
| off | 95, 78, 55 | 89, 115, 175 |

The box of the agent, on the same host, was busy with other work, so this is no
capacity figure. It shows only that the cost of the statistics is smaller than
the noise; the memory they use was not measured. `pg_stat_statements` listed
the statements of `pgbench` (17,881 calls of each, read after an earlier
baseline that was discarded because the primary had moved to another node).

**3. Losing the primary.** Seconds without an acknowledged write, for the open
session and for new connections:

| Failure | Run 1 | Run 2 | Run 3 | Acknowledged commits lost |
|---|---|---|---|---|
| planned switchover | 20.8 / 21.4 | 23.4 / 23.7 | 15.5 / 15.7 | 0 |
| `kill -9` of the postmaster | 19.5 / 19.6 | 30.7 / 31.0 | 16.7 / 16.8 | 1 in run 1 |
| pod deleted by force | 30.2 / 32.0 | 27.4 / 29.3 | 27.6 / 29.4 | 0 |
| pod deleted | 17.3 / 200.3 | 16.0 / 197.6 | 18.5 / 200.4 | 0 |
| pod deleted, `smartShutdownTimeout` 0 | 16.6 / 17.1 | 19.4 / 19.5 | 21.7 / 22.0 | 0 |

The open session had one commit with an unknown result in every run, not
committed in any that `run.py` reported; the new connections had none. The primary changed
every time, also after `kill -9`. Every run ended with three ready instances
and two streaming replicas, **except the third `force`**: one replica was
fenced and had to be rebuilt by hand ("When it goes wrong").

Where the time goes, from the logs of three runs: after a forced deletion nobody
gives back the lease of the old primary, and the new one waited 14 s for it
(it lasts 15 s in CloudNativePG 1.31). After `kill -9` and in a switchover it is
given back. The promotion itself took 8 to 9 s.

**4. Deleted rows.** 685 rows were deleted while the clients went on writing, and
the page [Restore a database](../operate/restore-database.md) was followed from
step 1 to 5:

| Since the `DELETE` | |
|---|---|
| 10 s | the WAL segment is archived |
| 6 min 28 s | the temporary cluster is ready (an hour of WAL, 23 timelines) |
| 8 min 4 s | the backup before the copy is complete |
| 8 min 12 s | the rows are back |

`INSERT 0 685`; afterwards no acknowledged row of the two clients was missing
(23,652 and 1,467), and the longest gap in their writes was 0.9 s. A second
restore from the new backup was ready after 87 s: the age of the base backup
decides the time.

The command of the page that shows where the replay stopped printed an empty
line, because PostgreSQL ends the file with one. The page is corrected.

**5. A dropped table and a whole database.** `pgbench_accounts` came back with a
million rows, the same sum, its owner and its primary key. After two tables were
emptied and one dropped, `pg_restore --clean` made the live database equal to
the copy (row counts and the hash of all ids), and the application could write.

**6. Afterwards**, at 06:26: namespace `drill` and its volumes are gone, every Flux
object is Ready, and only `Watchdog` fires, which always does.

```
postgres primary=postgres-2 ready=3 archive=postgres-g3 timeline=2
keycloak-db primary=keycloak-db-1 ready=2 archive=keycloak-db-g2 timeline=11
```

Both lines are the same as before the drills. While `drill-3` was fenced,
`CNPGInstancesNotReady` and `CNPGReplicasNotStreaming` fired for `drill`.

## Day-two tasks

- **After an upgrade of CloudNativePG or PostgreSQL**: run `control` and one of
  each failure again, and compare with the table above. For a deleted pod the
  row with `smartShutdownTimeout` 0 is the one to compare with (D68).
- **An instance is fenced as diverged** (alerts `CNPGInstancesNotReady` and
  `CNPGReplicasNotStreaming`, event `ReplicaDiverged`). The cluster works on with
  one replica less. Rebuild the instance; it took 48 s here:

    ```sh
    kubectl get events -n <namespace> --field-selector reason=ReplicaDiverged
    kubectl cnpg destroy <cluster> <instance> -n <namespace>
    ```

## When it goes wrong

- **A replica was fenced, probably by a false alarm.** In the third `force`, 40 s
  after the failover began and 105 s after the one before it, the operator
  reported that `drill-3` was on timeline 12 and could never follow timeline 14.
  Its log shows that it was streaming timeline 14 a second earlier, and with the
  fence lifted it received the newest segments of timeline 14 and became ready.
  The operator put the fence back at once; the instance was ready for under a
  minute before it was shut down again. Its rows were not compared, because it
  did not answer in that time. No report of such a false alarm was found upstream
  on 2026-12-26.
- **The namespace stayed `Terminating` with its clusters and volumes inside.** It
  was deleted before the clusters. The pods went first, then nothing happened
  for minutes; probably Kubernetes waits longer between its attempts because
  the pods have a grace period of 1800 s. Deleting the clusters by hand removed
  the volumes.
- **`run.py` seemed to hang after a long run.** The report compared every gap
  with every other one. Fixed; 50,000 rows take under a second.

## Sources

- CloudNativePG 1.31 documentation: "Automated failover", "Instance manager",
  "Failure modes", "Fencing", and the release notes of 1.31.0; its source for
  the detection of diverged replicas.
- PostgreSQL 19 documentation: `pgbench`, libpq connection parameters.
