#!/usr/bin/env python3
"""Break the temporary cluster `drill` and measure what a client loses.

    LAB_ADMIN=1 mise exec -- python3 drills/run.py <command>

    control      no failure; then one recorded row is deleted, to see that the
                 check finds it
    switchover   planned: kubectl cnpg promote
    delete       kubectl delete pod <primary>
    force        the same with --grace-period=0 --force
    kill         kill -9 of the postmaster
    bench        pgbench for 60 s: transactions per second, 95th percentile
    start        start the writers and return
    check        stop the writers and compare their records with the table

Two writers run at once (writer.pl): `session` keeps its connection, `fresh`
opens one for every row. Every kubectl call goes to namespace `drill`; the
name is fixed on purpose.
"""

import itertools
import json
import subprocess
import sys
import time

NAMESPACE = "drill"
CLUSTER = "drill"
MODES = ("session", "fresh")
STOP = "/work/stop"
# Leaves room for a smartShutdownTimeout of 180 s, which keeps the sessions of a
# deleted pod open that long (cluster.yaml sets 0).
RECOVERY_LIMIT = 900


class Failed(Exception):
    """A kubectl call failed, or something did not happen in time."""


def kubectl(*args):
    try:
        done = subprocess.run(["kubectl", *args], check=True, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired as error:
        raise Failed(f"kubectl {' '.join(args)}: no answer in 180 s") from error
    except subprocess.CalledProcessError as error:
        raise Failed(f"kubectl {' '.join(args)}: {error.stderr.strip()}") from error
    return done.stdout.strip()


def in_writer(command):
    return kubectl("exec", "-n", NAMESPACE, "writer", "--", "bash", "-c", f"set -o pipefail; {command}")


def in_postgres(pod, *command):
    return kubectl("exec", "-n", NAMESPACE, pod, "-c", "postgres", "--", *command)


def sql(pod, statement):
    return in_postgres(pod, "psql", "-XAt", "-d", "app", "-c", statement)


def status():
    return json.loads(kubectl("get", "cluster.postgresql.cnpg.io", CLUSTER, "-n", NAMESPACE, "-o", "json"))["status"]


def primary():
    return status()["currentPrimary"]


def pod_state(pod):
    """The pod's uid and the restarts of its postgres container."""
    data = json.loads(kubectl("get", "pod", pod, "-n", NAMESPACE, "-o", "json"))
    restarts = [c["restartCount"] for c in data["status"].get("containerStatuses", [])
                if c["name"] == "postgres"]
    return data["metadata"]["uid"], sum(restarts)


def healthy():
    now = status()
    if (now.get("readyInstances") != 3 or now["currentPrimary"] != now["targetPrimary"]
            or now.get("phase") != "Cluster in healthy state"):
        return False
    count = "select count(*) from pg_stat_replication where state = 'streaming'"
    return sql(now["currentPrimary"], count) == "2"


def wait(what, condition, limit=RECOVERY_LIMIT):
    """Wait for the condition. A failed call in between counts as not yet."""
    end = time.monotonic() + limit
    last = ""
    while time.monotonic() < end:
        try:
            if condition():
                return
        except Failed as error:
            last = f"; last error: {error}"
        time.sleep(2)
    raise Failed(f"gave up after {limit} s waiting for: {what}{last}")


def eventually(function):
    """The function's value; a failed call is repeated for up to a minute."""
    values = []
    wait("an answer from the cluster", lambda: values.append(function()) or True, 60)
    return values[0]


def clock():
    return float(in_writer("date +%s.%N"))


def start():
    # A finished perl stays as a zombie under `sleep`, hence the run states.
    in_writer("if pgrep -x -r D,R,S perl >/dev/null; then echo 'a writer is running' >&2; exit 1; fi; "
              f"rm -f {STOP} /work/session /work/fresh")
    try:
        for mode in MODES:
            in_writer(f"nohup perl /drill/writer.pl {mode} /work/{mode} {STOP} </dev/null >/work/{mode}.err 2>&1 &")
        wait("the writers to get acknowledgements", acknowledging, 20)
    except Failed:
        eventually(lambda: in_writer(f"touch {STOP}"))
        raise


def acknowledging(since=0.0):
    """Both writers got an acknowledgement in the last 2 s, and after `since`."""
    for mode in MODES:
        # The time, then the last line of the record: empty or half written
        # when the writer is at it.
        words = in_writer(f"date +%s.%N; tail -n 1 /work/{mode}").split()
        if len(words) != 4 or words[2] != "ack":
            return False
        now, at = float(words[0]), float(words[1])
        if now - at > 2 or at <= since:
            return False
    return True


def stop():
    """Stop the writers; return per mode the record as (time, event, id)."""
    eventually(lambda: in_writer(f"touch {STOP}"))
    wait("the writers to stop", lambda: all(
        " end " in in_writer(f"tail -n 1 /work/{mode}") for mode in MODES), 60)
    records = {}
    for mode in MODES:
        lines = eventually(lambda mode=mode: in_writer(f"cat /work/{mode}")).splitlines()
        records[mode] = [(float(t), event, int(i)) for t, event, i in map(str.split, lines)]
    return records


def compare(records, began=None):
    """What the clients were told against what the table holds."""
    first = min((i for record in records.values() for _, _, i in record if i), default=0)
    if not first:
        raise Failed("the writers never sent a row")
    try:
        rows = eventually(lambda: sql(primary(), f"select id from writes where id >= {first}"))
        found = {int(i) for i in rows.split()}
    except Failed as error:
        # The outage is known without the table; what was lost is not.
        print(f"the table cannot be read: {error}", file=sys.stderr)
        found = None
    return {mode: compare_one(record, found, began) for mode, record in records.items()}


def compare_one(record, found, began):
    ids = {event: [i for _, e, i in record if e == event] for event in ("ack", "unknown", "rejected")}
    # The end of the record closes the last gap, so that an outage that was
    # still going on is not left out.
    times = [t for t, event, _ in record if event in ("ack", "end")]
    if not ids["ack"]:
        raise Failed("no acknowledged commit in the record")
    gaps = [(b - a, a) for a, b in itertools.pairwise(times)]
    before = [length for length, at in gaps if began is not None and at + length <= began]
    since = [(length, at) for length, at in gaps if began is None or at + length > began]
    since.sort(reverse=True)
    outage, at = since[0]
    result = {
        "outage s": round(outage, 3),
        "next longest gap s": round(since[1][0], 3) if len(since) > 1 else 0,
        "acknowledged": len(ids["ack"]),
        "lost": None if found is None else len([i for i in ids["ack"] if i not in found]),
        "unknown": len(ids["unknown"]),
        "unknown but committed": None if found is None else len([i for i in ids["unknown"] if i in found]),
        "rejected": len(ids["rejected"]),
        "refused connections": len([1 for _, event, _ in record if event == "noconn"]),
    }
    if began is not None:
        result["outage began s"] = round(at - began, 3)
        result["longest gap before s"] = round(max(before, default=0), 3)
    return result


def report(name, result):
    print(json.dumps({"run": name, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **result}, indent=2))


def control():
    start()
    time.sleep(20)
    records = stop()
    report("control", compare(records))
    acks = [i for _, event, i in records["session"] if event == "ack"]
    eventually(lambda: sql(primary(), f"delete from writes where id = {acks[len(acks) // 2]}"))
    report("control, one row of `session` deleted by hand", compare(records))


def act(name, old):
    """Cause the failure and wait until it is visible."""
    uid, restarts = pod_state(old)
    if name == "switchover":
        target = next(p for p in status()["instanceNames"] if p != old)
        kubectl("cnpg", "promote", CLUSTER, target, "-n", NAMESPACE)
        wait("the switchover", lambda: primary() == target)
    elif name == "kill":
        try:
            in_postgres(old, "bash", "-c", 'kill -9 "$(head -n 1 "$PGDATA/postmaster.pid")"')
        except Failed as error:
            # The container may end before the command returns.
            print(f"kill: {error}", file=sys.stderr)
        wait("the container to restart", lambda: pod_state(old)[1] > restarts)
    else:
        extra = ["--grace-period=0", "--force"] if name == "force" else []
        kubectl("delete", "pod", old, "-n", NAMESPACE, "--wait=false", *extra)
        wait("a new pod", lambda: pod_state(old)[0] != uid)


def failure(name):
    if not healthy():
        raise Failed("the cluster is not healthy with two streaming replicas; not breaking it")
    old = primary()
    start()
    began, whole, problem = None, None, None
    try:
        time.sleep(10)
        began = eventually(clock)
        act(name, old)
        visible = eventually(clock)
        wait("three ready instances, two replicas and writing clients",
             lambda: healthy() and acknowledging(visible))
        whole = round(eventually(clock) - began, 1)
        time.sleep(5)
    except Failed as error:
        # A cluster that does not recover is a result too: report it first.
        problem = error
    finally:
        records = stop()
    try:
        new = eventually(primary)
    except Failed:
        new = "unknown"
    report(name, {"primary": f"{old} -> {new}", "whole again s": whole,
                  **compare(records, began)})
    if problem:
        raise problem


def bench():
    if in_writer("psql -XAt -c \"select to_regclass('pgbench_accounts') is null\"") == "t":
        in_writer("pgbench -i -s 10 -q")
    out = in_writer("rm -f /work/bench.*; pgbench -n -c 4 -j 2 -T 60 -l --log-prefix=/work/bench")
    tps = next(line.split()[2] for line in out.splitlines() if line.startswith("tps"))
    # The root filesystem is read-only: sort needs /work for its files.
    times = in_writer("cut -d ' ' -f 3 /work/bench.* | sort -n -T /work | "
                      "awk '{ t[NR] = $1 } END { if (!NR) exit 1; print t[int(NR * 0.95)] / 1000 }'")
    loaded = sql(primary(), "show shared_preload_libraries")
    report("bench", {"tps": float(tps), "p95 ms": float(times), "libraries": loaded})


def main():
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    try:
        if name in ("switchover", "delete", "force", "kill"):
            failure(name)
        elif name == "check":
            records = stop()
            report("check", compare(records))
        elif name in ("control", "bench", "start"):
            {"control": control, "bench": bench, "start": start}[name]()
        else:
            sys.exit(__doc__)
    except Failed as error:
        sys.exit(f"run.py: {error}")


main()
