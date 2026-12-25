#!/usr/bin/env python3
"""PreToolUse hook for Bash: refuses the plain mistakes AGENTS.md forbids.

In a subagent: commands that change a live system. For the cluster tools in
READS it allows the listed reading commands and refuses the rest, because
AGENTS.md treats an unlisted command that may write as a listed one. For mise,
gh, aws, curl, wget and rclone it refuses the forms that write.
In every session: shell tracing, and merging a pull request that is a release,
is not green or has no `Audit:` line with a passing verdict.

It reads the text of a command. A script file hides one, and tools it does not
know (psql, for one) pass. It is a seat belt against mistakes, not a security
boundary.

Exit 0 allows. Exit 2 refuses, and stderr goes back to the model.
"""

import json
import os
import re
import subprocess
import sys

REPO = "msavdert/homelab"
OWNER = "msavdert"

ANY = None  # every subcommand below this one only reads

# Reading commands. A nested table names the allowed second words.
READS = {
    "kubectl": {
        "get": ANY, "describe": ANY, "logs": ANY, "top": ANY, "explain": ANY,
        "version": ANY, "api-resources": ANY, "api-versions": ANY,
        "cluster-info": ANY, "diff": ANY, "wait": ANY, "kustomize": ANY,
        "events": ANY, "port-forward": ANY, "options": ANY, "help": ANY,
        "completion": ANY,
        "auth": {"can-i": ANY, "whoami": ANY},
        "config": {"view": ANY, "current-context": ANY, "get-contexts": ANY,
                   "get-clusters": ANY, "get-users": ANY},
        "rollout": {"status": ANY, "history": ANY},
        "cnpg": {"status": ANY, "version": ANY, "logs": ANY},
        "plugin": {"list": ANY},
    },
    "talosctl": {
        "version": ANY, "health": ANY, "get": ANY, "logs": ANY, "dmesg": ANY,
        "services": ANY, "list": ANY, "ls": ANY, "read": ANY,
        "containers": ANY, "processes": ANY, "memory": ANY, "stats": ANY,
        "mounts": ANY, "netstat": ANY, "time": ANY, "events": ANY,
        "usage": ANY, "inspect": ANY, "validate": ANY, "gen": ANY,
        "machineconfig": ANY, "help": ANY, "completion": ANY,
        "etcd": {"status": ANY, "members": ANY, "alarm": {"list": ANY}},
        "config": {"info": ANY, "contexts": ANY},
        "image": {"list": ANY},
    },
    "flux": {
        "get": ANY, "logs": ANY, "version": ANY, "check": ANY, "tree": ANY,
        "stats": ANY, "trace": ANY, "events": ANY, "diff": ANY, "build": ANY,
        "export": ANY, "envsubst": ANY, "help": ANY, "completion": ANY,
    },
    "helm": {
        "template": ANY, "show": ANY, "list": ANY, "ls": ANY, "status": ANY,
        "get": ANY, "history": ANY, "version": ANY, "search": ANY,
        "lint": ANY, "pull": ANY, "repo": ANY, "env": ANY, "verify": ANY,
        "dependency": ANY, "help": ANY, "completion": ANY,
    },
    "cilium": {
        "status": ANY, "version": ANY, "sysdump": ANY, "help": ANY,
        "config": {"view": ANY}, "bgp": {"peers": ANY, "routes": ANY},
    },
    "tofu": {
        "fmt": ANY, "validate": ANY, "version": ANY, "init": ANY, "plan": ANY,
        "show": ANY, "output": ANY, "providers": ANY, "graph": ANY,
        "state": {"list": ANY, "show": ANY},
        "workspace": {"list": ANY, "show": ANY},
    },
    "op": {
        "read": ANY, "inject": ANY, "whoami": ANY,
        "item": {"get": ANY, "list": ANY}, "vault": {"get": ANY, "list": ANY},
        "user": {"get": ANY, "list": ANY},
    },
}

# Options that take their value as the next word, so it is not a subcommand.
VALUE_OPTIONS = {
    "kubectl": {"-n", "--namespace", "--context", "--cluster", "--user",
                "--kubeconfig", "-s", "--server", "--as", "--as-group",
                "--token", "--request-timeout", "-v", "--v", "-o",
                "--output", "-l", "--selector"},
    "talosctl": {"-n", "--nodes", "-e", "--endpoints", "--talosconfig",
                 "--context", "--cluster"},
    "flux": {"-n", "--namespace", "--context", "--kubeconfig", "--timeout",
             "--version"},
    "helm": {"-n", "--namespace", "--kube-context", "--kubeconfig",
             "--version"},
    "cilium": {"-n", "--namespace", "--context", "--kubeconfig",
               "--version"},
    "op": {"--account", "--vault", "--format", "--env-file"},
    "gh": {"-R", "--repo", "-b", "--body", "-F", "--body-file", "-t",
           "--subject", "-A", "--author-email", "--match-head-commit"},
    "mise": {"-C", "--cd", "-E", "--env", "-j", "--jobs", "-P", "--profile",
             "-c", "--command", "-o", "--output", "-t", "--tool"},
    "ssh": {"-p", "-i", "-o", "-l", "-F", "-J", "-L", "-R", "-D"},
}

# mise tasks that only read or only work on local files.
READ_TASKS = re.compile(
    r"^(check|docs:.*|lint:.*|infra:plan|infra:pool|talos:render"
    r"|talos:schematic)$")
TALOS_SH_READS = {"render", "check", "schematic"}

KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{",
            "}", "eval", "command", "builtin", "nohup", "coproc"}
# Programs that run another command, with their options that take a value.
WRAPPERS = {
    "sudo": {"-u", "-g", "-h", "-p", "-C", "-T", "-U", "-D", "-R"},
    "env": {"-u", "--unset", "-C", "--chdir"},
    "exec": {"-a"},
    "nice": {"-n"},
    "stdbuf": {"-i", "-o", "-e"},
    "time": {"-f", "-o"},
    "timeout": {"-s", "--signal", "-k", "--kill-after"},
    "watch": {"-n", "--interval"},
    "xargs": {"-I", "-n", "-P", "-L", "-d", "-s", "-E", "-a"},
    "opwith": set(),
}
SHELLS = {"bash", "sh", "zsh", "dash"}
ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.DOTALL)
REDIRECTION = re.compile(r"&>>|&>|<<<|>>|>\||>&|<&|<>|>|<")
HEREDOC = re.compile(r"<<(-?)[ \t]*('[^'\n]*'|\"[^\"\n]*\"|[^\s;|&<>()]+)")


class Env:
    """What the command itself shows about its variables."""

    def __init__(self, values=None, exported=None):
        self.values = dict(values or {})
        self.exported = dict(exported or {})

    def copy(self):
        return Env(self.values, self.exported)

    def expand(self, text):
        out = re.sub(r"\$(?:\{(\w+)\}|(\w+))",
                     lambda m: self.values.get(m[1] or m[2], m[0]), text)
        return out if len(out) < 10000 else text

    def assign(self, name, value, export=False):
        self.values[name] = self.expand(value)
        if export or name in self.exported:
            self.exported[name] = self.values[name]


class Parser:
    """Splits shell text into simple commands, each a list of words.

    `(` and `)` are returned as commands of their own, so that the caller can
    end the scope of a subshell. A command substitution or a heredoc body that
    a shell runs is returned the same way, before the command that holds it.
    Redirections are dropped.
    """

    def __init__(self, text):
        self.text, self.i = text, 0

    def parse(self, nested=False, arithmetic=False):
        text, n = self.text, len(self.text)
        commands, words, word = [], [], None
        drop = quoted = False
        depth, heredocs = 0, []

        def end_word():
            nonlocal word, drop
            if word is not None:
                if not drop:
                    words.append(word)
                word, drop = None, False

        def end_command():
            nonlocal words, drop
            end_word()
            if words:
                commands.append(words)
            words, drop = [], False

        while self.i < n:
            i = self.i
            c = text[i]
            if c == "\\" and i + 1 < n:
                following = text[i + 1]
                if following != "\n":
                    if quoted and following not in '\\"$`':
                        following = c + following
                    word = (word or "") + following
                self.i += 2
            elif text.startswith("$(", i):
                self.i += 2
                inner = self.parse(True, text.startswith("$((", i))
                commands += [["("], *inner, [")"]]
                word = (word or "") + text[i:self.i]
            elif text.startswith("${", i):
                j = text.find("}", i)
                self.i = n if j < 0 else j + 1
                word = (word or "") + text[i:self.i]
            elif c == "`":
                j = i + 1
                while j < n and text[j] != "`":
                    j += 2 if text[j] == "\\" else 1
                commands += [["("], *Parser(text[i + 1:j]).parse(), [")"]]
                word = (word or "") + text[i:j + 1]
                self.i = j + 1
            elif c == '"':
                quoted = not quoted
                word = word or ""
                self.i += 1
            elif quoted:
                word = (word or "") + c
                self.i += 1
            elif text.startswith("$'", i):
                j = i + 2
                while j < n and text[j] != "'":
                    j += 2 if text[j] == "\\" else 1
                word = (word or "") + text[i + 2:j]
                self.i = j + 1
            elif c == "'":
                j = text.find("'", i + 1)
                j = n if j < 0 else j
                word = (word or "") + text[i + 1:j]
                self.i = j + 1
            elif c == "#" and word is None:
                j = text.find("\n", i)
                self.i = n if j < 0 else j
            elif text.startswith("((", i) and word is None \
                    and not arithmetic and "))" in text[i:]:
                self.i = text.index("))", i) + 2
            elif (c in "<>" or text.startswith("&>", i)) and not arithmetic:
                if word is not None and not word.isdigit():
                    end_word()
                word = None
                here = HEREDOC.match(text, i)
                if here and not text.startswith("<<<", i):
                    heredocs.append((here[2], len(commands)))
                    self.i = here.end()
                else:
                    self.i = REDIRECTION.match(text, i).end()
                    drop = True
            elif c == ")" and nested and depth == 0:
                end_command()
                self.i += 1
                return commands
            elif c in "()":
                end_command()
                commands.append([c])
                depth += 1 if c == "(" else -1 if depth else 0
                self.i += 1
            elif c in ";|&\n":
                end_command()
                self.i += 1
                if c == "\n" and heredocs:
                    for end, first in heredocs:
                        commands += self.heredoc(end, commands[first:])
                    heredocs = []
            elif c in " \t":
                end_word()
                self.i += 1
            else:
                word = (word or "") + c
                self.i += 1
        end_command()
        return commands

    def heredoc(self, delimiter, receivers):
        """Skip a heredoc body; return the commands in it that will run."""
        end = re.sub(r"['\"\\]", "", delimiter)
        body = []
        while self.i < len(self.text):
            j = self.text.find("\n", self.i)
            j = len(self.text) if j < 0 else j
            line = self.text[self.i:j]
            self.i = j + 1
            if line.strip() == end:
                break
            body.append(line)
        body = "\n".join(body)
        names = {os.path.basename(w[0])
                 for w in (unwrap(r, Env()) for r in receivers) if w}
        if names & (SHELLS | {"ssh"}):
            inner = Parser(body).parse()
        elif end == delimiter:  # unquoted: substitutions in the body run
            quoted = Parser('"' + body.replace('"', " ") + '"').parse()
            inner = quoted[:-1]  # the last one is the text itself
        else:
            inner = []
        return [["("], *inner, [")"]] if inner else []


def strip_heredocs(text):
    """Drop heredoc bodies, except those that a shell will run."""
    out, end = [], None
    for line in text.split("\n"):
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        out.append(line)
        found = HEREDOC.search(line)
        if found and not re.search(r"(^|[\s;|&/])(bash|sh|zsh)(\s|$)", line):
            end = found.group(2)
    return "\n".join(out)


def split(text):
    """Return the simple commands in a shell text, as lists of words.

    Command substitutions, also those inside double quotes, are returned as
    commands of their own.
    """
    commands, words, word = [], [], None
    nested = []
    i, n = 0, len(text)

    def end_word():
        nonlocal word
        if word is not None:
            words.append(word)
            word = None

    def end_command():
        nonlocal words
        end_word()
        if words:
            commands.append(words)
        words = []

    def substitution(start):
        """Index after the `)` that closes the `$(` at start."""
        depth, j = 0, start + 1
        while j < n:
            if text[j] == "(":
                depth += 1
            elif text[j] == ")":
                depth -= 1
                if depth == 0:
                    return j + 1
            j += 1
        return n

    quoted = False  # inside double quotes
    while i < n:
        c = text[i]
        if c == "\\" and i + 1 < n:
            if text[i + 1] != "\n":
                word = (word or "") + text[i + 1]
            i += 2
        elif text.startswith("$(", i):
            j = substitution(i)
            nested.append(text[i + 2:j - 1])
            word = (word or "") + text[i:j]
            i = j
        elif c == "`":
            j = text.find("`", i + 1)
            j = n if j < 0 else j
            nested.append(text[i + 1:j])
            word = (word or "") + text[i:j + 1]
            i = j + 1
        elif c == '"':
            quoted = not quoted
            word = word or ""
            i += 1
        elif quoted:
            word = (word or "") + c
            i += 1
        elif c == "'":
            j = text.find("'", i + 1)
            j = n if j < 0 else j
            word = (word or "") + text[i + 1:j]
            i = j + 1
        elif c == "#" and word is None:
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif c == "&" and (text[i - 1:i] == ">" or text[i + 1:i + 2] == ">"):
            word = (word or "") + c  # a redirection such as 2>&1 or &>
            i += 1
        elif c in ";|&\n()":
            end_command()
            i += 1
        elif c in " \t":
            end_word()
            i += 1
        else:
            word = (word or "") + c
            i += 1
    end_command()
    for inner in nested:
        commands.extend(split(inner))
    return commands


def before_dashes(args):
    return args[:args.index("--")] if "--" in args else args


def subcommands(tool, args):
    """The words before `--` that are neither options nor their values."""
    values = VALUE_OPTIONS.get(tool, set())
    out, skip = [], False
    for arg in before_dashes(args):
        if skip:
            skip = False
        elif arg in values:
            skip = True
        elif not arg.startswith("-"):
            out.append(arg)
    return out


def option(args, *names):
    """The value of an option given as `--name value` or `--name=value`."""
    for i, arg in enumerate(args):
        if arg in names and i + 1 < len(args):
            return args[i + 1]
        for name in names:
            if name.startswith("--") and arg.startswith(name + "="):
                return arg[len(name) + 1:]
    return None


def unwrap(words, env):
    """Drop keywords, assignments and wrappers; return the real command.

    A plain assignment changes env; one in front of a command is for that
    command only, so the caller passes a copy and keeps it apart.
    """
    words = list(words)
    while words:
        name = os.path.basename(words[0])
        assigned = ASSIGNMENT.match(words[0])
        if assigned:
            env.assign(assigned[1], assigned[2], export=True)
            words.pop(0)
        elif name == "function":
            words = words[2:]
        elif name in KEYWORDS:
            words.pop(0)
        elif name in WRAPPERS:
            words.pop(0)
            while words and words[0].startswith("-"):
                words = words[2 if words[0] in WRAPPERS[name] else 1:]
            if name in ("timeout", "opwith"):  # the duration, the file
                words = words[1:]
        else:
            break
    return words


def allowed(table, path):
    for word in path:
        if table is ANY:
            return True
        if word not in table:
            return False
        table = table[word]
    # `kubectl` or `kubectl auth` alone prints its help
    return True


def dry_run(args):
    return any(a == "--dry-run" or (a.startswith("--dry-run=")
                                    and a != "--dry-run=none"
                                    and a != "--dry-run=false")
               for a in args)


def scratch_cluster(args, env):
    """A kubeconfig whose path is known and under /tmp: a kind cluster."""
    path = env.expand(option(args, "--kubeconfig")
                      or env.exported.get("KUBECONFIG", ""))
    return bool(path) and all(os.path.normpath(part).startswith("/tmp/")
                              for part in path.split(":"))


def http_writes(args):
    """Whether a curl call sends something to another machine."""
    method, sends, get, urls = None, False, False, []
    long_values = {"--request", "--header", "--output", "--user", "--config",
                   "--max-time", "--connect-timeout", "--retry", "--cacert",
                   "--write-out", "--user-agent", "--resolve", "--url"}
    i = 0
    while i < len(args):
        arg = args[i]
        i += 1
        name, _, value = arg.partition("=")
        if arg.startswith("--"):
            data = name.startswith(("--data", "--form", "--json",
                                    "--upload-file"))
            sends = sends or data
            get = get or name == "--get"
            if (data or name in long_values) and not value:
                value = args[i] if i < len(args) else ""
                i += 1
            if name == "--request":
                method = value
            if name == "--url":
                urls.append(value)
        elif arg.startswith("-"):
            for k, letter in enumerate(arg[1:], 2):
                if letter == "G":
                    get = True
                if letter in "AbcCdDeEFhHKmoPQrtTuUwxXyYz":
                    value = arg[k:]
                    if not value:
                        value = args[i] if i < len(args) else ""
                        i += 1
                    if letter == "X":
                        method = value
                    sends = sends or letter in "dFT"
                    break
        else:
            urls.append(arg)
    if urls and all(re.match(r"^(https?://)?(localhost|127\.0\.0\.1)([:/]|$)",
                             u) for u in urls):
        return False
    if method:
        return method.upper() not in ("GET", "HEAD")
    return sends and not get


def api_writes(args):
    """Whether `gh api` sends anything but a GET."""
    method = option(args, "-X", "--method") or next(
        (a[2:] for a in args if re.match(r"^-X[A-Z]", a)), None)
    if method:
        return method.upper() != "GET"
    return any(re.match(r"^(-f|-F|--field|--raw-field|--input)", a)
               for a in args)


def mise_tasks(args):
    path = subcommands("mise", args)
    if path[:1] in (["run"], ["r"]):
        path = path[1:]
    tasks, first = [], True
    for word in path:
        if first:
            tasks.append(word)
        first = word == ":::"
    return tasks


def live_change(words, env):
    """Why this command may change a live system, or None."""
    tool, args = os.path.basename(words[0]), words[1:]
    if tool == "kubectl-cnpg":
        tool, args = "kubectl", ["cnpg", *args]
    own = before_dashes(args)
    path = subcommands(tool, args)

    if tool in READS:
        if "--help" in own or "-h" in own or not path:
            return None
        if tool in ("kubectl", "helm", "flux", "cilium") \
                and scratch_cluster(own, env):
            return None
        if tool in ("kubectl", "helm", "talosctl") and dry_run(own):
            return None
        if tool == "talosctl" and path[:1] in (["service"], ["services"]):
            # `service NAME [status]` reads; start, stop and restart do not
            return None if path[2:] in ([], ["status"]) \
                else "talosctl service " + " ".join(path[2:])
        if tool == "tofu" and any(a.startswith("-migrate-state")
                                  for a in own):
            return "tofu init -migrate-state"
        if allowed(READS[tool], path):
            return None
        return f"{tool} {' '.join(path[:2])}"

    if tool == "mise":
        for task in mise_tasks(args):
            # every task of this repository except `check` has a colon
            if ":" not in task or READ_TASKS.match(task) \
                    or (task == "talos:upgrade-k8s" and dry_run(args)) \
                    or (task == "dns:apply" and "--check" in args):
                continue
            return f"mise task {task}"
    if tool == "talos.sh":
        return None if path[:1] and path[0] in TALOS_SH_READS \
            else "talos/talos.sh " + " ".join(path[:1])
    if tool.startswith(("prepare.py", "python", "uv")) and any(
            os.path.basename(w) == "prepare.py" for w in words):
        return "infra/host/prepare.py"
    if tool in ("gh", "opgh"):
        path = subcommands("gh", args)
        if path[:2] == ["pr", "merge"] or path[:1] == ["release"] \
                and path[1:2] not in (["list"], ["view"], ["download"]):
            return "gh " + " ".join(path[:2])
        if path[:1] == ["api"] and (
                "mutation" in " ".join(args) if path[1:2] == ["graphql"]
                else api_writes(args)):
            return "gh api that writes"
    if tool == "aws" and not any(
            re.match(r"^(ls|get-|list-|head-|help)", p) for p in path):
        return "aws " + " ".join(path[:2])
    if tool == "rclone" and path and not re.match(
            r"^(ls|cat$|size$|about$|check$|version$|help$)", path[0]):
        return "rclone " + path[0]
    if tool == "curl" and http_writes(args):
        return "curl that writes"
    if tool == "wget" and any(
            re.match(r"^--(method|post|body)", a) for a in args):
        return "wget that writes"
    return None


def tracing(words):
    tool, args = os.path.basename(words[0]), words[1:]
    if tool != "set" and tool not in SHELLS:
        return False
    for i, arg in enumerate(args):
        if arg == "-o" and args[i + 1:i + 2] == ["xtrace"]:
            return True
        if re.match(r"^-[a-zA-Z]*x[a-zA-Z]*$", arg):
            return True
        if not arg.startswith("-") and tool in SHELLS:
            return False  # the script; what follows are its arguments
    return False


def pull_request(number, repo):
    fields = "number,headRefName,body,author,comments,statusCheckRollup"
    result = subprocess.run(
        ["opgh", "pr", "view", number, "--repo", repo, "--json", fields],
        capture_output=True, text=True, timeout=30, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[:200])
    return json.loads(result.stdout)


def audited(text):
    """A line `Audit: <tier> ...`; every tier but none and light must pass."""
    text = re.sub(r"<!--.*?-->|```.*?```", "", text, flags=re.DOTALL)
    lines = re.findall(r"^Audit: *((?:none|light|standard|risky|internal)\b"
                       r".*)$", text, re.MULTILINE)
    return any(re.match(r"none|light", line) or re.search(r"\bpass", line)
               for line in lines)


def merge_problem(pr):
    """Why this pull request may not be merged by an agent, or None."""
    if pr["headRefName"].startswith("release-please--"):
        return "it is a release; the owner merges it (AGENTS.md)"
    checks = pr.get("statusCheckRollup") or []
    if not checks:
        return "it has no checks yet"
    bad = [c.get("name") or c.get("context") for c in checks
           if (c.get("conclusion") or c.get("state") or "PENDING")
           not in ("SUCCESS", "SKIPPED", "NEUTRAL")]
    if bad:
        return "these checks are not green: " + ", ".join(bad)
    # The repository is public: only the owner's own text counts.
    texts = [c["body"] for c in pr.get("comments") or []
             if c["author"]["login"] == OWNER]
    if pr["author"]["login"] == OWNER:
        texts.append(pr["body"])
    if not any(audited(text) for text in texts):
        return ("no line `Audit: <tier>; <who>; <verdict>` with a passing "
                "verdict (docs/standards.md, Commits)")
    return None


def merge_refusal(words, env, lookup):
    tool, args = os.path.basename(words[0]), words[1:]
    text = " ".join(args)
    api = re.search(r"pulls/[^/ ]+/merge\b|repos/[^/ ]+/[^/ ]+/merges\b|"
                    r"mergePullRequest|enablePullRequestAutoMerge", text)
    if tool in ("curl", "wget"):
        return "merge with `opgh pr merge`" if api else None
    if tool not in ("gh", "opgh"):
        return None
    path = subcommands("gh", args)
    if path[:1] == ["api"]:
        return "merge with `opgh pr merge`, not through the API" \
            if api and api_writes(args) else None
    if path[:2] != ["pr", "merge"] or "--help" in args:
        return None
    if "--admin" in args:
        return "--admin skips the branch rules"
    repo = env.expand(option(args, "-R", "--repo") or REPO)
    target = env.expand(path[2]) if len(path) > 2 else ""
    # A URL names its own repository.
    url = re.match(r"^(?:https://)?github\.com/([^/]+/[^/]+)/pull/(\d+)",
                   target)
    if url:
        repo, target = url[1], url[2]
    repo = re.sub(r"^(https://)?github\.com/|\.git$", "", repo)
    if repo.lower() != REPO:
        return None
    if not target.isdigit():
        return "name it by its number, so that the right one is checked"
    if "pushed" in env.values:
        return "it was pushed to in the same command; wait for its checks"
    try:
        return merge_problem(lookup(target, repo))
    except Exception as error:  # noqa: BLE001 - unknown state is a refusal
        return f"its state could not be read: {error}"


def hidden(words):
    """The shell text or the command that this command runs, or None."""
    name, args = os.path.basename(words[0]), words[1:]
    if name in SHELLS:
        i = 0
        while i < len(args) and args[i].startswith(("-", "+")):
            if re.match(r"^-[a-z]*c$", args[i]):
                return args[i + 1] if i + 1 < len(args) else None
            i += 2 if re.match(r"^[-+][a-z]*[oO]$", args[i]) else 1
        if args[i:] and os.path.basename(args[i]) == "talos.sh" \
                and "-n" not in args[:i]:
            return args[i:]
    elif name == "find":
        for i, arg in enumerate(args):
            if arg in ("-exec", "-execdir", "-ok", "-okdir"):
                return args[i + 1:]
    elif name == "ssh":
        return " ".join(subcommands("ssh", args)[1:]) or None
    elif name in ("mise", "op"):
        path = subcommands(name, args)
        if path[:1] in (["x"], ["exec"]) or (name, path[:1]) == ("op",
                                                                 ["run"]):
            return args[args.index("--") + 1:] if "--" in args \
                else option(args, "-c", "--command")
    elif not args and re.search(r"\s", words[0]):
        return words[0]  # eval "..." or watch "..."
    return None


def judge_words(raw, env, subagent, lookup, depth):
    """Return the reason to refuse one simple command, or None."""
    if all(ASSIGNMENT.match(word) for word in raw):
        for word in raw:
            env.assign(*ASSIGNMENT.match(word).groups())
        return None
    if raw[0] in ("export", "declare", "local", "readonly", "typeset"):
        for word in raw[1:]:
            found = ASSIGNMENT.match(word)
            if found:
                env.assign(found[1], found[2], export=True)
            elif word in env.values:
                env.exported[word] = env.values[word]
        return None
    if raw[0] == "unset":
        for word in raw[1:]:
            env.values.pop(word, None)
            env.exported.pop(word, None)
        return None
    outer, env = env, env.copy()
    words = unwrap(raw, env)
    if not words:
        return None
    name = os.path.basename(words[0])
    if name in ("cd", "pushd"):
        target = env.expand(words[1]) if len(words) > 1 else "~"
        outer.values["PWD"] = os.path.normpath(
            os.path.join(env.values.get("PWD", "/"), target))
    if name == "git" and "push" in words:
        outer.values["pushed"] = "yes"
    if tracing(words):
        return ("shell tracing prints secrets. Echo the commands you want to "
                "see instead.")
    inner = hidden(words)
    if inner and depth < 5:
        if isinstance(inner, str):
            return judge(inner, subagent, lookup, env, depth + 1)
        return judge_words(inner, env, subagent, lookup, depth + 1)
    if subagent:
        what = live_change(words, env)
        if what:
            return (f"`{what}` may change a live system, and only the "
                    "architect runs those (AGENTS.md, Who does what). Stop "
                    "and report it. A throwaway kind cluster passes with "
                    "KUBECONFIG set, in the same command, to a path under "
                    "/tmp.")
    reason = merge_refusal(words, env, lookup)
    return f"this pull request may not be merged: {reason}." if reason \
        else None


def judge(command, subagent, lookup=pull_request, env=None, depth=0):
    """Return the reason to refuse a shell text, or None."""
    env = env or Env()
    scopes = []
    for words in Parser(command).parse():
        if words == ["("]:
            scopes.append(env)
            env = env.copy()
        elif words == [")"]:
            env = scopes.pop() if scopes else env
        else:
            reason = judge_words(words, env, subagent, lookup, depth)
            if reason:
                return reason
    return None


def main():
    data = json.load(sys.stdin)
    command = data.get("tool_input", {}).get("command")
    if not command:
        return 0
    subagent = bool(data.get("agent_id") or data.get("agent_type"))
    reason = judge(command, subagent, env=Env({"PWD": data.get("cwd", "/")}))
    if reason:
        print(f"BLOCKED by .claude/hooks/guard.py: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
