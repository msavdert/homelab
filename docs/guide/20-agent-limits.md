# 20 Agent limits

## What this adds

An agent that works in this repository can no longer change the cluster by a
plain mistake. Two things stand in the way:

```
command of an agent
  -> hook .claude/hooks/guard.py     refuses it before it runs
  -> kubeconfig.reader, talosconfig.reader     the servers deny what is not a read
```

| Who runs it | Credentials | What the hook refuses |
|---|---|---|
| the owner, in a shell | administrator | nothing; the hook runs only in Claude Code |
| the main session of an agent | read-only; `LAB_ADMIN=1` for one command | shell tracing (`set -x`); the merge of a release, of a pull request that is not green, or of one without a passing `Audit:` line |
| a subagent | read-only | the same, and every command that may change a live system |

It is a seat belt, not a security boundary. The agent has sudo on the box, the
administrator files stay there, and the hook reads only the text of a command.
Why it is built this way: D65 and D66 in [Decisions](../decisions.md).

## Before you start

- [02 Cluster](02-cluster.md): the administrator files `kubeconfig` and
  `talosconfig` exist in the clone.
- [03 Flux](03-flux.md): Flux applies `main`.

## Steps

1. `.claude/settings.json` holds the hook, the model of the architect, the
   files the Read tool may not open, and a `SessionStart` hook that exports the
   paths of the read-only files. `onFailure: "block"` stops the command when the
   guard itself crashes.
2. `mise.toml` chooses the same files for everything that runs through mise. It
   recognises an agent by `CLAUDECODE`, which Claude Code sets.
3. `kubernetes/apps/kube-system/lab-reader/` creates the service account
   `lab-reader` and what it may read. Flux applies it.
4. Write the two read-only files. They end after 90 days:

    ```sh
    mise run talos:reader
    ```

5. Start a new Claude Code session. A session that was already open keeps its
   old credentials for commands that run without mise.

## Check

The gate of phase 20, on 2026-12-26 (UTC) after pull request 151.

1. `mise run check` passed, with 289 cases in the table of the hook, 0 wrong.
2. In a session started through Remote Control:

    ```
    $ mise exec -- kubectl auth whoami
    Username   system:serviceaccount:kube-system:lab-reader
    ```

    A subagent was refused `kubectl exec`, and the main session was not
    refused `kubectl delete` (with `LAB_ADMIN=1`, on a name that does not exist):

    ```
    BLOCKED by .claude/hooks/guard.py: `kubectl exec guard-test-does-not-exist` may change a live system, and only the architect runs those
    Error from server (NotFound): pods "guard-test-does-not-exist" not found
    ```

    With an exception put into the guard, even `true` did not run:

    ```
    failed; blocking because onFailure is "block"
    RuntimeError: gate 20
    ```

3. Merging the release pull request 149 was refused, and so was
   the pull request of this page while it had no `Audit:` line. Both stayed
   open.
4. With the read-only files, the answer was `no` to every one of these:

    ```sh
    kubectl auth can-i get secrets -A
    kubectl auth can-i delete pods -A
    kubectl auth can-i create pods --subresource=exec -A
    kubectl auth can-i get nodes --subresource=proxy
    ```

    `talosctl get machineconfig` and `talosctl kubeconfig` ended with
    `PermissionDenied`.
5. Nodes, `flux get`, database clusters, routes, pod logs, `talosctl services`
   and `talosctl etcd status` answered.
6. `mise run talos:upgrade-k8s --dry-run` worked from an agent's session.
7. The Read tool refused `kubeconfig`, `talosconfig` and `kubeconfig.reader`.
   Issue #6 is locked; a Renovate run asked for through its checkbox updated it
   43 seconds later.

## Day-two tasks

- **A command needs more than reading.** `LAB_ADMIN=1 mise exec -- <command>`,
  for that one command and only in the main session. Among them are metrics
  through the proxy, `kubectl cnpg status` and `talosctl health`.
- **Renew or revoke the read-only files.** [02 Cluster](02-cluster.md#day-two-tasks),
  "The read-only files of the agents". The date is in
  [Monthly maintenance](../maintenance.md#3-calendar).
- **A new operator brings its own kinds.** An agent cannot read them until their
  API group is in `lab-reader/app/rbac.yaml`, unless the chart adds them to the
  role `view`.
- **Change a rule of the hook.** Add a case to `.claude/hooks/guard_test.py`
  first, then run `mise run lint:guard`.
- **A new model for the architect.** Change `model` in `.claude/settings.json`
  by pull request (D65).

## When it goes wrong

- **`kubectl auth can-i get nodes/proxy` says `yes`.** Seen in this gate. It asks
  for a node with the name `proxy`. Ask with `--subresource=proxy`.
- **Every command is blocked with `blocking because onFailure is "block"`.** The
  guard crashes. Repair `.claude/hooks/guard.py` with the Edit tool or from a
  shell outside Claude Code; the hook covers only the Bash tool.
- **A subagent stops before the hook does.** Its own rules forbid the same
  commands. In the first try of this gate `grunt` did not run `kubectl delete` at
  all, so the test used `kubectl exec ... -- true`, which changes nothing.
- **`talosctl health` waits at `etcd to be healthy: ... PermissionDenied`.** The
  role `os:reader` may not do that step. Use `LAB_ADMIN=1`.

## Sources

- Claude Code: [hooks](https://code.claude.com/docs/en/hooks) (`SessionStart`,
  `CLAUDE_ENV_FILE`, `onFailure`),
  [environment variables](https://code.claude.com/docs/en/env-vars) (`CLAUDECODE`).
- Talos 1.14.9, the roles in its source, and `talosctl config new`.
