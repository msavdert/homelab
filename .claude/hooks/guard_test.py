#!/usr/bin/env python3
"""Test table of guard.py. Prints every case; exits 1 when one is wrong."""

import sys

from guard import judge, merge_problem

OK, NO = "allow", "refuse"

SUBAGENT = [
    # reading
    (OK, "kubectl get pods -A"),
    (OK, "kubectl -n database get cluster postgres -o yaml | yq .status"),
    (OK, "kubectl get pods -l app=delete"),
    (OK, "kubectl cnpg status postgres -n database"),
    (OK, "kubectl auth can-i delete pods"),
    (OK, "kubectl apply --dry-run=server -f x.yaml"),
    (OK, "kubectl rollout status deploy/x"),
    (OK, "for n in k8s-1 k8s-2; do kubectl describe node $n; done"),
    (OK, "talosctl -n 10.0.6.11 etcd status"),
    (OK, "talosctl -n 10.0.6.11 service etcd"),
    (OK, "flux get kustomizations -A 2>&1 | grep -v True"),
    (OK, "helm template x oci://example.org/x --version 1.0.0"),
    (OK, "tofu validate && tofu fmt -check"),
    (OK, "mise run check"),
    (OK, "mise run lint:python"),
    (OK, "mise run talos:upgrade-k8s --dry-run"),
    (OK, "curl -s https://example.org/x"),
    (OK, "curl -X POST -d a=b http://127.0.0.1:9000/x"),
    (OK, "opgh pr view 1"),
    (OK, "grep -rn 'kubectl delete' docs"),
    (OK, "echo 'run kubectl delete pod x' # kubectl delete pod y"),
    (OK, "cat > /tmp/a.md <<'EOF'\nkubectl delete pod x\nEOF\nls"),
    # a throwaway cluster
    (OK, "KUBECONFIG=/tmp/a/kind.yaml kubectl apply -f x.yaml"),
    (OK, "export KUBECONFIG=/tmp/a/kind.yaml; helm install x ./x"),
    (OK, "kubectl --kubeconfig /tmp/a/kind.yaml delete pod x"),
    (OK, "cd /tmp/a && export KUBECONFIG=$PWD/k; kubectl delete pod x"),
    (OK, "S=/tmp/a; KUBECONFIG=${S}/k kubectl delete pod x"),
    (NO, "cd /tmp/a; cd /home/a; KUBECONFIG=$PWD/k kubectl delete pod x"),
    (NO, "KUBECONFIG=$UNKNOWN/tmp/k kubectl delete pod x"),
    (NO, "KUBECONFIG=$PWD/kubeconfig kubectl apply -f x.yaml"),
    (NO, "KUBECONFIG=/tmp/../home/agent/kubeconfig kubectl delete pod x"),
    # the list in AGENTS.md
    (NO, "tofu apply"),
    (NO, "tofu -chdir=infra destroy"),
    (NO, "tofu import a b"),
    (NO, "tofu state rm a"),
    (NO, "talosctl -n 10.0.6.11 apply-config --file x"),
    (NO, "talosctl patch mc -p x"),
    (NO, "talosctl edit mc"),
    (NO, "talosctl --nodes 10.0.6.11 upgrade --image x"),
    (NO, "talosctl upgrade-k8s --to 1.36.8"),
    (NO, "talosctl rollback"),
    (NO, "talosctl reset"),
    (NO, "talosctl -n 10.0.6.11 reboot"),
    (NO, "talosctl shutdown"),
    (NO, "talosctl bootstrap"),
    (NO, "talosctl service etcd restart"),
    (NO, "talosctl etcd remove-member x"),
    (OK, "talosctl etcd alarm list"),
    (NO, "talosctl etcd alarm disarm"),
    (OK, "op user get --me"),
    (NO, "kubectl apply -f x.yaml"),
    (NO, "kubectl apply --dry-run=none -f x.yaml"),
    (NO, "kubectl create ns x"),
    (NO, "kubectl replace -f x.yaml"),
    (NO, "kubectl -n x delete pod y"),
    (NO, "kubectl edit cm x"),
    (NO, "kubectl patch cm x -p {}"),
    (NO, "kubectl scale deploy x --replicas=0"),
    (NO, "kubectl annotate pod x a=b"),
    (NO, "kubectl label pod x a=b"),
    (NO, "kubectl taint node x a=b:NoSchedule"),
    (NO, "kubectl rollout restart deploy/x"),
    (NO, "kubectl rollout undo deploy/x"),
    (NO, "kubectl drain k8s-1"),
    (NO, "kubectl cordon k8s-1"),
    (NO, "kubectl uncordon k8s-1"),
    (NO, "kubectl exec -it x -- sh"),
    (NO, "kubectl cp a x:/b"),
    (NO, "kubectl debug node/k8s-1"),
    (NO, "kubectl cnpg promote postgres 2"),
    (NO, "kubectl cnpg restart postgres"),
    (NO, "kubectl cnpg backup postgres"),
    (NO, "kubectl cnpg destroy postgres 1"),
    (NO, "kubectl cnpg psql postgres"),
    (NO, "helm install x ./x"),
    (NO, "helm upgrade --install x ./x"),
    (NO, "helm uninstall x"),
    (NO, "helm rollback x 1"),
    (NO, "cilium install"),
    (NO, "cilium upgrade"),
    (NO, "flux reconcile kustomization flux-system"),
    (NO, "flux suspend kustomization x"),
    (NO, "flux resume kustomization x"),
    (NO, "flux delete kustomization x"),
    (NO, "op item create --category login"),
    (NO, "op item edit x a=b"),
    (NO, "curl -X DELETE https://healthchecks.io/api/v3/checks/x"),
    (NO, "curl -d a=b https://10.0.0.1:8006/api2/json/x"),
    (NO, "aws s3 rm s3://b/k"),
    (NO, "infra/host/prepare.py --apply"),
    (NO, "mise run infra:apply"),
    (NO, "mise run talos:upgrade k8s-1"),
    (NO, "mise run bootstrap:flux"),
    (NO, "talos/talos.sh apply k8s-1"),
    (NO, "opgh pr merge 1 --squash"),
    # wrapped
    (NO, "cd /x && kubectl delete pod y"),
    (NO, "true\nkubectl delete pod y"),
    (NO, "for p in a b; do kubectl delete pod $p; done"),
    (NO, "if true; then kubectl delete pod y; fi"),
    (NO, "sudo -E kubectl delete pod y"),
    (NO, "timeout 30 kubectl delete pod y"),
    (NO, "echo y | xargs -n1 kubectl delete pod"),
    (NO, "bash -c 'kubectl delete pod y'"),
    (NO, "eval \"kubectl delete pod y\""),
    (NO, "echo \"$(kubectl delete pod y)\""),
    (NO, "echo `kubectl delete pod y`"),
    (NO, "mise exec -- kubectl delete pod y"),
    (NO, "op run --env-file=x -- tofu apply"),
    (NO, "$HOME/bin/kubectl delete pod y"),
    (NO, "bash <<'EOF'\nkubectl delete pod y\nEOF"),
    (NO, "kubectl get pods 2>&1; kubectl delete pod y"),
    # an option that looks like a request for help or a version
    (NO, "helm upgrade --install x oci://example.org/x --version 1.0.0"),
    (NO, "cilium upgrade --version 1.19.1"),
    (NO, "flux bootstrap github --version v2.10.0"),
    (NO, "kubectl exec x -- psql -h /run -c 'drop table t'"),
    (NO, "kubectl exec x -- foo --dry-run"),
    (OK, "helm --version"),
    (OK, "kubectl delete --help"),
    (OK, "kubectl -o yaml get pods"),
    # the reach of KUBECONFIG
    (NO, "KUBECONFIG=/tmp/k kubectl get pods; kubectl delete pod x"),
    (NO, "KUBECONFIG=/tmp/k kind create cluster && kubectl apply -f x"),
    (NO, "(export KUBECONFIG=/tmp/k; true); kubectl delete pod x"),
    (NO, "export KUBECONFIG=/tmp/k; unset KUBECONFIG; kubectl delete pod x"),
    (NO, "KUBECONFIG=/tmp/k; kubectl delete pod x"),
    (NO, "KUBECONFIG=/tmp/k:$PWD/kubeconfig kubectl delete pod x"),
    (OK, "KUBECONFIG=/tmp/k; export KUBECONFIG; kubectl delete pod x"),
    (OK, "(export KUBECONFIG=/tmp/k; kubectl delete pod x)"),
    (OK, "export KUBECONFIG=/tmp/k; echo $(kubectl delete pod x)"),
    # HTTP
    (NO, "curl -sX DELETE https://healthchecks.io/api/v3/checks/x"),
    (NO, "curl -sSfXPOST https://10.0.0.1:8006/x"),
    (NO, "curl -sSd a=b https://10.0.0.1:8006/x"),
    (NO, "curl --json '{}' https://10.0.0.1/x"),
    (NO, "curl -d a=b http://localhost/x https://10.0.0.1/x"),
    (NO, "wget --method=DELETE https://example.org/x"),
    (OK, "curl -sG https://example.org/q --data-urlencode 'query=up'"),
    (OK, "curl -sS -o /dev/null -w '%{http_code}' https://example.org"),
    (NO, "rclone delete r:bucket"),
    (OK, "rclone lsf r:bucket"),
    # text that looks like a heredoc, and real ones
    (NO, "grep -c a <<<abc\nkubectl delete pod x"),
    (NO, "grep -n '<<EOF' f\nkubectl delete pod x"),
    (NO, "# uses <<EOF\nkubectl delete pod x"),
    (NO, "echo $((1<<n))\nkubectl delete pod x"),
    (NO, "((a = 1<<n))\nkubectl delete pod x"),
    (NO, "bash<<EOF\nkubectl delete pod x\nEOF"),
    (NO, "cat <<EOF | sudo bash\nkubectl delete pod x\nEOF"),
    (NO, "cat <<EOF\n$(kubectl delete pod x)\nEOF"),
    (NO, "cat <<EOF\ntext\nEOF\nkubectl delete pod x"),
    (OK, "cat <<'EOF'\n$(kubectl delete pod x)\nEOF"),
    (OK, "cat <<\\EOF\nkubectl delete pod x\nEOF"),
    (OK, "cat <<'END-DOC'\nit's (1) kubectl\nkubectl delete x\nEND-DOC\nls"),
    (OK, "cat <<-EOF\n\tkubectl delete pod x\n\tEOF\nls"),
    # quoting inside a substitution
    (NO, "x=$(grep -c '(' f); kubectl delete pod x"),
    (NO, "x=$(grep -c ')' f); kubectl delete pod x"),
    (NO, "echo \"$(echo \"a)b\")\"; kubectl delete pod x"),
    (NO, "echo ${x#*(}; kubectl delete pod x"),
    (NO, "echo $'it\\'s'; kubectl delete pod x"),
    (NO, "case $x in a) kubectl delete pod x;; esac"),
    (NO, "diff <(kubectl get x) <(kubectl delete x)"),
    # wrappers with options
    (NO, "kubectl get pods -o name | xargs -I {} kubectl delete {}"),
    (NO, "sudo -u root kubectl delete pod y"),
    (NO, "env -u FOO A=b kubectl delete pod y"),
    (NO, "timeout -s KILL 30 kubectl delete pod y"),
    (NO, "2>/dev/null kubectl delete pod y"),
    (NO, "function f { kubectl delete pod y; }; f"),
    (NO, "f() { kubectl delete pod y; }; f"),
    (NO, "find . -name '*.yaml' -exec kubectl apply -f {} \\;"),
    (NO, "ssh -p 22 host 'kubectl delete pod y'"),
    (NO, "bash -e talos/talos.sh apply k8s-1"),
    (NO, "bash -euo pipefail -c 'kubectl delete pod y'"),
    (NO, "uv run --with x python infra/host/prepare.py"),
    (NO, "mise -C /x run infra:apply"),
    (NO, "mise run --jobs 1 talos:upgrade k8s-1"),
    (NO, "mise run lint:python ::: infra:apply"),
    (NO, "mise -C /x exec kubectl@1 -- kubectl delete pod y"),
    (NO, "mise exec -c 'kubectl delete pod y'"),
    (OK, "mise run dns:apply --check"),
    (NO, "mise run dns:apply"),
    (NO, "tofu init -migrate-state"),
    (NO, "opgh api -X POST repos/a/b/issues"),
    (OK, "opgh api repos/a/b/issues"),
    (OK, "opgh api graphql -f query='query{viewer{login}}'"),
    (NO, "opgh api graphql -f query='mutation{x}'"),
    (OK, "bash -n talos/talos.sh"),
]

EVERY_SESSION = [
    (OK, "kubectl delete pod x"),
    (OK, "tofu apply"),
    (OK, "set -euo pipefail"),
    (OK, "set +x"),
    (OK, "bash script.sh -x"),
    (OK, "tar -x -f a.tar"),
    (OK, "grep -n 'set -x' docs/x.md"),
    (NO, "set -x"),
    (NO, "set -eux; op read op://a/b/c"),
    (NO, "set -o xtrace"),
    (NO, "bash -x script.sh"),
    (NO, "bash -c 'set -x; ls'"),
    (OK, "opgh pr merge 1 --squash --delete-branch"),
    (OK, "opgh pr merge 1 --help"),
    (OK, "opgh pr merge 2 -R someone/else"),
    (NO, "opgh pr merge 2 --squash"),
    (NO, "opgh pr merge https://github.com/msavdert/homelab/pull/2"),
    (NO, "opgh pr checks 2 && opgh pr merge --squash 2"),
    (NO, "opgh pr merge 1 --admin"),
    (NO, "opgh pr merge 3"),
    (NO, "opgh api -X PUT repos/msavdert/homelab/pulls/1/merge"),
    (OK, "opgh api repos/msavdert/homelab/pulls/1/merge"),
    (NO, "opgh api -X POST repos/msavdert/homelab/merges -f base=main"),
    (NO, "curl -X PUT https://api.github.com/repos/a/b/pulls/2/merge"),
    (NO, "opgh pr merge --squash"),
    (NO, "opgh pr merge feat/x --squash"),
    (NO, "git push && opgh pr merge 1 --squash"),
    (NO, "opgh pr merge 2 -R github.com/msavdert/homelab"),
    (NO, "opgh pr merge 2 -R https://github.com/msavdert/homelab"),
    (NO, "opgh pr merge --squash --body '' 2"),
    (OK, "opgh pr merge --squash --subject 'feat: x' 1"),
    (OK, "N=1; opgh pr merge $N --squash"),
    (NO, "for n in 1 2; do opgh pr merge $n; done"),
    (NO, "x=$(grep -c '(' f); opgh pr merge 2"),
    (NO, "x=$(grep -c '(' f); set -x"),
    (NO, "grep a <<<abc\nset -x\nop read op://a/b/c"),
    (OK, ("opgh pr create --title 'fix: bash tracing' --body \"$(cat <<'EOF'"
          "\nset -x\n1) it's\nEOF\n)\"")),
    (OK, "PATH=$PATH:$PATH; " * 40 + "true"),
    (OK, "echo 'open"),
    (OK, "echo $(open"),
    (OK, "cat <<"),
    (OK, ""),
]


def pr(head="feat/x", body="Audit: standard, internal, pass", author="msavdert",
       comments=(), checks=("SUCCESS", "SKIPPED")):
    return {
        "headRefName": head, "body": body, "author": {"login": author},
        "comments": [{"author": {"login": a}, "body": b} for a, b in comments],
        "statusCheckRollup": [{"name": "check", "conclusion": c}
                              for c in checks],
    }


PULL_REQUESTS = [
    (OK, "audited and green", pr()),
    (OK, "Renovate, audit line in the owner's comment",
     pr(author="app/renovate", body="x",
        comments=[("msavdert", "Audit: none, routine")])),
    (NO, "Renovate, audit line in its own body", pr(author="app/renovate")),
    (NO, "audit line in a stranger's comment",
     pr(body="x", comments=[("someone", "Audit: pass")])),
    (NO, "no audit line", pr(body="An Audit: in the middle")),
    (NO, "empty audit line", pr(body="Audit:\nnext line")),
    (NO, "template left as it is",
     pr(body="Audit: <none, standard or risky; who audited; verdict>")),
    (NO, "audit line in a comment of the template",
     pr(body="<!--\nAudit: none\n-->")),
    (NO, "audit line in a code block", pr(body="```\nAudit: none\n```")),
    (NO, "failed audit", pr(body="Audit: standard; auditor; fail")),
    (OK, "second round", pr(body="Audit: standard; auditor; first round fail, "
                                 "second round pass")),
    (NO, "release", pr(head="release-please--branches--main")),
    (NO, "red check", pr(checks=("SUCCESS", "FAILURE"))),
    (NO, "running check", pr(checks=("SUCCESS", ""))),
    (NO, "no checks", pr(checks=())),
]


def lookup(number, _repo):
    if number == "1":
        return pr()
    if number == "2":
        return pr(head="release-please--branches--main")
    raise RuntimeError("no such pull request")


def main():
    wrong = 0
    cases = [("subagent", want, text, judge(text, True, lookup))
             for want, text in SUBAGENT]
    cases += [("any", want, text, judge(text, False, lookup))
              for want, text in EVERY_SESSION]
    cases += [("merge", want, name, merge_problem(data))
              for want, name, data in PULL_REQUESTS]
    for kind, want, text, reason in cases:
        got = NO if reason else OK
        mark = "ok   " if got == want else "WRONG"
        wrong += got != want
        print(f"{mark} {kind:8} {got:6} {text!r}")
    print(f"{len(cases)} cases, {wrong} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
