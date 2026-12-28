#!/usr/bin/env python3
"""Break the temporary cluster `drill` and measure what a client loses.

    LAB_ADMIN=1 mise exec -- python3 drills/run.py <command>

    control      no failure; then one recorded row is deleted, to see that the
                 check finds it
    switchover   planned: kubectl cnpg promote
    delete       kubectl delete pod <primary>
    force        the same with --grace-period=0 --force
    kill         kill -9 of the postmaster
    cut          the network of the primary, except to client `direct`, until
                 another primary works or 3 minutes pass
    inbound      the same, but the primary still reaches out: to the API server
                 and the bucket
    split        the network between the primary and the other instances, 60 s
    alone        both replicas fenced, 60 s
    node         stop VM 201 (k8s-1) hard, start it when another primary works.
                 Needs the Proxmox token, see below
    sync-off, sync-preferred, sync-required
                 change the synchronous replication of `drill`
    bench        pgbench for 60 s: transactions per second, 95th percentile
    start        start the writers and return
    check        stop the writers and compare their records with the table

Two writers run at once (writer.pl): `session` keeps its connection, `fresh`
opens one for every row. For the network cuts a third, `direct`, talks to the
old primary past the Service. Every kubectl call that writes goes to namespace
`drill`, and the only VM is 201; both are fixed on purpose.

`node` gets the Proxmox token from its task: mise run drill:node
"""

import contextlib
import http.client
import itertools
import json
import os
import signal
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request

NAMESPACE = "drill"
CLUSTER = "drill"
MODES = ("session", "fresh")
POD = {"session": "writer", "fresh": "writer", "direct": "direct"}
STOP = "/work/stop"
NODE, VM = "k8s-1", 201
PVE = f"https://10.0.0.1:8006/api2/json/nodes/pve/qemu/{VM}/status"
NODES = ("10.0.6.11", "10.0.6.12", "10.0.6.13")
LIVE = (("database", "postgres"), ("keycloak", "keycloak-db"))
CUTS = ("cut", "inbound", "split")
SYNC = {
    "sync-off": None,
    "sync-preferred": {"method": "any", "number": 1, "dataDurability": "preferred", "failoverQuorum": None},
    "sync-required": {"method": "any", "number": 1, "dataDurability": "required", "failoverQuorum": True},
}
# Leaves room for a smartShutdownTimeout of 180 s, which keeps the sessions of a
# deleted pod open that long (cluster.yaml sets 0).
RECOVERY_LIMIT = 900


class Failed(Exception):
    """A command or a call failed, or something did not happen in time."""


# Taken out of the environment, so that no child process inherits them.
TOKEN = "{PROXMOX_TOKEN_ID}={PROXMOX_TOKEN_SECRET}".format_map(
    {name: os.environ.pop(name, "").strip() for name in ("PROXMOX_TOKEN_ID", "PROXMOX_TOKEN_SECRET")})
os.environ.pop("OP_SERVICE_ACCOUNT_TOKEN", None)

SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


def interrupted(number, _frame):
    """Any of the signals ends the run through every `finally`. mise and op
    pass one signal on several times: the next must not end the `finally`."""
    for each in SIGNALS:
        signal.signal(each, signal.SIG_IGN)
    raise SystemExit(f"run.py: stopped by signal {number}")


@contextlib.contextmanager
def undisturbed():
    """For what has to be put back: signals are ignored until it is done."""
    before = {number: signal.signal(number, signal.SIG_IGN) for number in SIGNALS}
    try:
        yield
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)


def run(*args, stdin=None):
    try:
        done = subprocess.run(args, input=stdin, check=True, capture_output=True, text=True, timeout=180,
                              start_new_session=True)  # Ctrl-C reaches this script only
    except subprocess.TimeoutExpired as error:
        raise Failed(f"{' '.join(args)}: no answer in 180 s") from error
    except subprocess.CalledProcessError as error:
        raise Failed(f"{' '.join(args)}: {error.stderr.strip()}") from error
    return done.stdout.strip()


def kubectl(*args, stdin=None):
    return run("kubectl", *args, stdin=stdin)


def in_writer(command, pod="writer"):
    return kubectl("exec", "-n", NAMESPACE, pod, "--", "bash", "-c", f"set -o pipefail; {command}")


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


def start(host=None):
    """Start the writers, `direct` too when a host is given; return their modes."""
    modes = [*MODES, "direct"] if host else [*MODES]
    # A finished perl stays as a zombie under `sleep`, hence the run states.
    for pod in sorted(set(POD.values())):
        in_writer("if pgrep -x -r D,R,S perl >/dev/null; then echo 'a writer is running' >&2; exit 1; fi; "
                  f"rm -f {STOP} /work/session /work/fresh /work/direct", pod)
    try:
        for mode in modes:
            target = f" {host}" if mode == "direct" else ""
            in_writer(f"nohup perl /drill/writer.pl {mode} /work/{mode} {STOP}{target} "
                      f"</dev/null >/work/{mode}.err 2>&1 &", POD[mode])
        wait("the writers to get acknowledgements", lambda: acknowledging(modes=modes), 20)
    except Failed:
        halt()
        raise
    return modes


def halt():
    """Tell every writer to stop, also one that an earlier run left behind."""
    for pod in sorted(set(POD.values())):
        eventually(lambda pod=pod: in_writer(f"touch {STOP}", pod))


def acknowledging(since=0.0, modes=MODES):
    """The writers got an acknowledgement in the last 2 s, and after `since`."""
    for mode in modes:
        # The time, then the last line of the record: empty or half written
        # when the writer is at it.
        words = in_writer(f"date +%s.%N; tail -n 1 /work/{mode}", POD[mode]).split()
        if len(words) != 5 or words[2] != "ack":
            return False
        now, at = float(words[0]), float(words[1])
        if now - at > 2 or at <= since:
            return False
    return True


def stop(modes=MODES):
    """Stop the writers; return per mode the record as (time, event, id, server)."""
    halt()
    wait("the writers to stop", lambda: all(
        " end " in in_writer(f"tail -n 1 /work/{mode}", POD[mode]) for mode in modes), 60)
    records = {}
    for mode in modes:
        lines = eventually(lambda mode=mode: in_writer(f"cat /work/{mode}", POD[mode])).splitlines()
        records[mode] = [(float(t), event, int(i), server) for t, event, i, server in map(str.split, lines)]
    return records


def compare(records, began=None):
    """What the clients were told against what the table holds."""
    first = min((i for record in records.values() for _, _, i, _ in record if i), default=0)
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
    ids = {event: [i for _, e, i, _ in record if e == event] for event in ("ack", "unknown", "rejected")}
    # The end of the record closes the last gap, so that an outage that was
    # still going on is not left out.
    times = [t for t, event, _, _ in record if event in ("ack", "end")]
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
        "refused connections": len([1 for _, event, _, _ in record if event == "noconn"]),
    }
    if began is not None:
        result["outage began s"] = round(at - began, 3)
        result["longest gap before s"] = round(max(before, default=0), 3)
    return result


def both(records, old):
    """Seconds between the first commit another server acknowledged and the last
    one of the old primary: how long two primaries accepted writes. None without
    `direct`: then nobody talks to the old primary past the Service."""
    if "direct" not in records:
        return None
    acks = [(t, server) for record in records.values() for t, event, _, server in record if event == "ack"]
    others = [t for t, server in acks if server != old]
    if not others:
        return 0
    return round(max(0, max((t for t, server in acks if server == old), default=0) - min(others)), 3)


def report(name, result):
    print(json.dumps({"run": name, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **result}, indent=2))


def control():
    start()
    time.sleep(20)
    records = stop()
    report("control", compare(records))
    acks = [i for _, event, i, _ in records["session"] if event == "ack"]
    eventually(lambda: sql(primary(), f"delete from writes where id = {acks[len(acks) // 2]}"))
    report("control, one row of `session` deleted by hand", compare(records))


def policy(name, old):
    """The network cut, as a policy on the primary. It never selects another
    namespace: a CiliumNetworkPolicy has effect in its own only."""
    others = [{"matchLabels": {"cnpg.io/cluster": CLUSTER}}]
    if name != "split":
        # Default deny: whatever is not listed is cut, the API server included.
        rules = {"enableDefaultDeny": {"ingress": True, "egress": name == "cut"},
                 "ingress": [{"fromEndpoints": [{"matchLabels": {"drill": "direct"}}]}]}
        if name == "cut":
            # Without this empty rule Cilium 1.20.6 left egress open.
            rules["egress"] = [{}]
    else:
        rules = {"enableDefaultDeny": {"ingress": False, "egress": False},
                 "ingressDeny": [{"fromEndpoints": others}], "egressDeny": [{"toEndpoints": others}]}
    return json.dumps({
        "apiVersion": "cilium.io/v2", "kind": "CiliumNetworkPolicy",
        "metadata": {"name": "drill-cut", "namespace": NAMESPACE},
        "spec": {"endpointSelector": {"matchLabels": {"cnpg.io/instanceName": old}}, **rules}})


def moved(old, since):
    """Another primary answers the clients."""
    return primary() != old and acknowledging(since)


def network(name, old):
    began = clock()
    try:
        kubectl("apply", "-f", "-", stdin=policy(name, old))
        if name == "split":
            time.sleep(60)
        else:
            try:
                wait("another primary", lambda: moved(old, began), 180)
                time.sleep(20)
            except Failed as error:
                print(f"{name}: {error}", file=sys.stderr)
    finally:
        with undisturbed():
            wait("the cut to be removed", lambda: kubectl(
                "delete", "ciliumnetworkpolicy", "drill-cut", "-n", NAMESPACE, "--ignore-not-found") or True, 300)


def fence(old):
    replicas = [p for p in status()["instanceNames"] if p != old]
    try:
        for pod in replicas:
            kubectl("cnpg", "fencing", "on", CLUSTER, pod, "-n", NAMESPACE)
        time.sleep(60)
    finally:
        with undisturbed():
            wait("the fence to be lifted", lambda: kubectl(
                "cnpg", "fencing", "off", CLUSTER, "*", "-n", NAMESPACE) or True, 300)


def proxmox(method, action):
    request = urllib.request.Request(f"{PVE}/{action}", method=method, data=b"" if method == "POST" else None,
                                     headers={"Authorization": f"PVEAPIToken={TOKEN}"})
    context = ssl.create_default_context()
    context.check_hostname = False  # self-signed, as in infra/main.tf
    context.verify_mode = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(request, context=context, timeout=30) as response:
            return json.load(response)["data"]
    except (OSError, http.client.HTTPException, ValueError, KeyError) as error:
        # The type only: the text of a ValueError may hold the header.
        code = getattr(error, "code", "")
        raise Failed(f"Proxmox, {method} {action}: {type(error).__name__} {code}") from None


def vm_is(state):
    return proxmox("GET", "current")["status"] == state


def lab_healthy():
    """Raise unless the lab can lose k8s-1, or has it back."""
    rows = run("talosctl", "-n", ",".join(NODES), "etcd", "status").splitlines()[1:]
    if len(rows) != 3 or any(" false " not in row or not row.split()[-1][0].isdigit() for row in rows):
        raise Failed("etcd does not have three healthy members")
    members = run("talosctl", "-n", NODES[1], "etcd", "members").splitlines()[1:]
    if len(members) != 3:
        raise Failed(f"etcd lists {len(members)} members, not three")
    nodes = json.loads(kubectl("get", "nodes", "-o", "json"))["items"]
    ready = [n for n in nodes for c in n["status"]["conditions"] if c["type"] == "Ready" and c["status"] == "True"]
    if len(ready) != 3:
        raise Failed("not all three nodes are Ready")
    for namespace, name in LIVE:
        live = json.loads(kubectl("get", "cluster.postgresql.cnpg.io", name, "-n", namespace, "-o", "json"))
        now = live["status"]
        if now.get("phase") != "Cluster in healthy state" or now.get("readyInstances") != live["spec"]["instances"]:
            raise Failed(f"{name} is not healthy")
        if node_of(now["currentPrimary"], namespace) == NODE:
            raise Failed(f"the primary of {name} is on {NODE}")
    return True


def node_of(pod, namespace=NAMESPACE):
    return kubectl("get", "pod", pod, "-n", namespace, "-o", "jsonpath={.spec.nodeName}")


def operator_node():
    """The node of the operator pod that works; the other one waits."""
    holder = kubectl("get", "lease", "db9c8771.cnpg.io", "-n", "cnpg-system", "-o", "jsonpath={.spec.holderIdentity}")
    return node_of(holder.split("_")[0], "cnpg-system")


def may_stop_node(old):
    lab_healthy()
    if node_of(old) != NODE:
        raise Failed(f"the primary {old} is not on {NODE}; move it there first")
    now = proxmox("GET", "current")
    if (now["name"], now["status"]) != (NODE, "running"):
        raise Failed(f"VM {VM} is not a running {NODE}")


def stop_node(old):
    began = clock()
    try:
        proxmox("POST", "stop")
        wait("the VM to stop", lambda: vm_is("stopped"), 60)
        wait("another primary", lambda: moved(old, began))
        time.sleep(10)
    finally:
        # Whatever happened, the node comes back. A stop that was asked for may
        # still be under way, and the VM `running` until it is done.
        with undisturbed():
            with contextlib.suppress(Failed):
                wait("the stop to finish", lambda: vm_is("stopped"), 240)
            wait("the VM to run", lambda: vm_is("running") or (proxmox("POST", "start") and False), 900)
    wait("etcd, the nodes and the live databases", lab_healthy)


def act(name, old):
    """Cause the failure and wait until it is visible."""
    if name in CUTS:
        return network(name, old)
    if name == "alone":
        return fence(old)
    if name == "node":
        return stop_node(old)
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


def standby_names():
    return sql(primary(), "show synchronous_standby_names")


def durability():
    """What the manifest asks for, and what the primary does. PostgreSQL shows
    the same for `preferred` and `required`."""
    asked = json.loads(kubectl("get", "cluster.postgresql.cnpg.io", CLUSTER, "-n", NAMESPACE, "-o", "json"))
    asked = asked["spec"]["postgresql"].get("synchronous") or {}
    return f"{asked.get('dataDurability', 'asynchronous')}: {standby_names() or '-'}"


def failure(name):
    if not healthy():
        raise Failed("the cluster is not healthy with two streaming replicas; not breaking it")
    old = primary()
    if name == "node":
        may_stop_node(old)
    address = kubectl("get", "pod", old, "-n", NAMESPACE, "-o", "jsonpath={.status.podIP}")
    before = {"synchronous": durability(), "operator": operator_node(), "primary was on": node_of(old)}
    modes = start(address if name in CUTS else None)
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
        records = stop(modes)
    try:
        new = eventually(primary)
    except Failed:
        new = "unknown"
    report(name, {"primary": f"{old} -> {new}", **before, "whole again s": whole,
                  "two primaries s": both(records, address), **compare(records, began)})
    if problem:
        raise problem


def synchronous(name):
    # Through `off`: from one variant to the other PostgreSQL shows no change,
    # so nothing would tell when the new one works.
    for step in dict.fromkeys(("sync-off", name)):
        kubectl("patch", "cluster.postgresql.cnpg.io", CLUSTER, "-n", NAMESPACE, "--type", "merge",
                "-p", json.dumps({"spec": {"postgresql": {"synchronous": SYNC[step]}}}))
        wait(step, lambda step=step: healthy() and bool(standby_names()) == bool(SYNC[step]), 180)
    print(durability())


def processor(pod):
    """Ticks of the pod's node: busy or wanting to be, and those of them that the
    host gave to another guest."""
    fields = in_postgres(pod, "head", "-n", "1", "/proc/stat").split()[1:9]
    user, nice, system, _idle, _iowait, irq, softirq, steal = map(int, fields)
    return user + nice + system + irq + softirq + steal, steal


def bench():
    if in_writer("psql -XAt -c \"select to_regclass('pgbench_accounts') is null\"") == "t":
        in_writer("pgbench -i -s 10 -q")
    server = primary()
    busy, stolen = processor(server)
    out = in_writer("rm -f /work/bench.*; pgbench -n -c 4 -j 2 -T 60 -l --log-prefix=/work/bench")
    tps = next(line.split()[2] for line in out.splitlines() if line.startswith("tps"))
    # The root filesystem is read-only: sort needs /work for its files.
    times = in_writer("cut -d ' ' -f 3 /work/bench.* | sort -n -T /work | "
                      "awk '{ t[NR] = $1 } END { if (!NR) exit 1; print t[int(NR * 0.95)] / 1000 }'")
    loaded = sql(primary(), "show shared_preload_libraries")
    # Shows how busy the host was; the token of the lab cannot read its load.
    after, taken = processor(server)
    steal = round(100 * (taken - stolen) / max(1, after - busy), 1)
    report("bench", {"synchronous": durability(), "steal %": steal, "tps": float(tps), "p95 ms": float(times), "libraries": loaded})


def main():
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    for number in SIGNALS:
        signal.signal(number, interrupted)
    try:
        if name in ("switchover", "delete", "force", "kill", "cut", "inbound", "split", "alone", "node"):
            failure(name)
        elif name in SYNC:
            synchronous(name)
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
