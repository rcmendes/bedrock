import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import sys


SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
STATUSES = {"Observed", "Inferred", "Unknown"}


def run(args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Command failed")
    return result.stdout


def git(path, *args):
    return run(["git", "-C", str(path), *args])


def revision(path, ref):
    return git(path, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def diff_omissions(diff):
    return [line for line in diff.splitlines() if line.startswith("Binary files ") or line == "GIT binary patch"]


def collect_git(path, identity, base, head):
    base, head = revision(path, base), revision(path, head)
    diff = git(path, "diff", "--no-ext-diff", "--no-textconv", base, head, "--")
    if not diff:
        raise ValueError("No committed changes in this comparison")
    return {
        "id": identity, "base": base, "head": head,
        "dirty": bool(git(path, "status", "--porcelain")),
        "diff": diff, "omissions": diff_omissions(diff), "comparison": "base-to-head",
    }


def check_pr_snapshot(before, after):
    for snapshot in (before, after):
        if not isinstance(snapshot, dict) or any(not isinstance(snapshot.get(key), str) or not SHA.fullmatch(snapshot[key]) for key in ("baseRefOid", "headRefOid")):
            raise ValueError("PR metadata is missing immutable comparison revisions")
    fields = ("baseRefOid", "headRefOid", "state", "isDraft", "mergeCommit", "title", "body")
    if any(before.get(k) != after.get(k) for k in fields):
        raise ValueError("PR changed during collection; discard this evidence and collect again")


def collect_github(url):
    match = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/([0-9]+)/?", url)
    if not match:
        raise ValueError("Use a canonical github.com pull request URL; other hosts use local Git evidence")
    owner, repo, number = match.groups()
    fields = "url,title,body,state,isDraft,baseRefOid,headRefOid,mergeCommit"
    before = json.loads(run(["gh", "pr", "view", url, "--json", fields]))
    diff = run(["gh", "pr", "diff", url, "--patch=false", "--color=never"])
    after = json.loads(run(["gh", "pr", "view", url, "--json", fields]))
    check_pr_snapshot(before, after)
    if not diff.strip():
        raise ValueError("PR has no usable committed diff")
    return {
        "id": f"github.com/{owner}/{repo}", "base": before["baseRefOid"],
        "head": before["headRefOid"], "diff": diff, "pr": before,
        "comparison": "pull-request", "omissions": diff_omissions(diff),
    }


def validate(model):
    errors = []
    if not isinstance(model, dict):
        return ["Model must be an object"]
    for key in ("repositories", "evidence", "flows", "scope", "gaps", "omissions"):
        if not isinstance(model.get(key), list):
            errors.append(f"{key} must be a list")
    if errors:
        return errors
    if not isinstance(model.get("title"), str) or not model["title"].strip():
        errors.append("title is required")
    if not model["scope"] or any(not isinstance(x, str) or not x for x in model["scope"]):
        errors.append("scope requires opaque ticket/spec references or explicit change references")
    for key in ("gaps", "omissions"):
        if any(not isinstance(x, str) or not x.strip() for x in model[key]):
            errors.append(f"{key} entries must be nonempty strings")

    def index(items, label):
        found = {}
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
                errors.append(f"{label} requires a nonempty id")
                continue
            if item["id"] in found:
                errors.append(f"Duplicate {label}: {item['id']}")
            found[item["id"]] = item
        return found

    repos = index(model["repositories"], "repository")
    if not repos:
        errors.append("At least one committed repository comparison is required")
    for rid, repo in repos.items():
        for key in ("base", "head"):
            if not isinstance(repo.get(key), str) or not SHA.fullmatch(repo[key]):
                errors.append(f"{rid}: {key} must be a full commit SHA")
        if not isinstance(repo.get("omissions"), list) or any(not isinstance(x, str) or not x.strip() for x in repo.get("omissions", [])):
            errors.append(f"{rid}: omissions must be a list of nonempty strings")
        if "pr" in repo and not isinstance(repo["pr"], dict):
            errors.append(f"{rid}: pr must be an object")
        elif repo.get("pr") and repo["pr"].get("mergeCommit") is not None:
            merge = repo["pr"]["mergeCommit"]
            if not isinstance(merge, dict) or not isinstance(merge.get("oid"), str) or not SHA.fullmatch(merge["oid"]):
                errors.append(f"{rid}: mergeCommit requires a full oid")
    if errors:
        return errors
    evidence = index(model["evidence"], "evidence")
    for eid, item in evidence.items():
        repo = repos.get(item.get("repository")) if isinstance(item.get("repository"), str) else None
        if not repo:
            errors.append(f"{eid}: unknown repository")
            continue
        allowed = {repo.get("base"), repo.get("head")}
        merge = (repo.get("pr") or {}).get("mergeCommit") or {}
        if isinstance(merge, dict):
            allowed.add(merge.get("oid"))
        if not isinstance(item.get("revision"), str) or item["revision"] not in allowed:
            errors.append(f"{eid}: revision is outside the recorded comparison")
        if item.get("kind") not in ("source", "diff", "context"):
            errors.append(f"{eid}: kind must be source, diff or context")
        if not isinstance(item.get("excerpt"), str) or not item["excerpt"].strip():
            errors.append(f"{eid}: exact excerpt is required")
        if item.get("kind") == "source":
            if not isinstance(item.get("path"), str) or not item["path"] or item["path"].startswith("/") or ".." in Path(item["path"]).parts:
                errors.append(f"{eid}: source requires a repository-relative path")
            if type(item.get("start")) is not int or type(item.get("end")) is not int or item["start"] < 1 or item["end"] < item["start"]:
                errors.append(f"{eid}: invalid source line range")
        elif item.get("kind") == "diff":
            if not isinstance(item.get("reference"), str) or not item["reference"].strip():
                errors.append(f"{eid}: diff requires a file/hunk reference")
            if not isinstance(repo.get("diff"), str) or not isinstance(item.get("excerpt"), str) or not item["excerpt"] or item["excerpt"] not in repo["diff"]:
                errors.append(f"{eid}: excerpt is absent from collected diff")
        elif not isinstance(item.get("reference"), str) or not item["reference"]:
            errors.append(f"{eid}: context requires a ticket, spec or PR reference")

    def claim(item, label):
        if not isinstance(item, dict):
            errors.append(f"{label}: claim must be an object")
            return
        if not isinstance(item.get("text"), str) or not item["text"].strip() or not isinstance(item.get("status"), str) or item["status"] not in STATUSES:
            errors.append(f"{label}: nonempty text and Observed/Inferred/Unknown status required")
            return
        if "title" in item and (not isinstance(item["title"], str) or not item["title"].strip()):
            errors.append(f"{label}: optional title must be a nonempty string")
        refs = item.get("evidence")
        if not isinstance(refs, list) or any(not isinstance(x, str) or x not in evidence for x in refs):
            errors.append(f"{label}: invalid evidence references")
        if item.get("status") in {"Observed", "Inferred"} and not refs:
            errors.append(f"{label}: supported claims require evidence")
        if item.get("status") in {"Inferred", "Unknown"} and (not isinstance(item.get("reason"), str) or not item["reason"].strip()):
            errors.append(f"{label}: inference basis or unknown reason required")

    claim(model.get("goal"), "goal")
    flows = index(model["flows"], "flow")
    if not flows:
        errors.append("At least one named flow is required")
    for fid, flow in flows.items():
        if not isinstance(flow.get("title"), str) or not flow["title"]:
            errors.append(f"{fid}: title required")
        if not isinstance(flow.get("steps"), list) or not isinstance(flow.get("connections"), list):
            errors.append(f"{fid}: steps and connections must be lists")
            continue
        steps = index(flow["steps"], f"{fid} step")
        if not steps:
            errors.append(f"{fid}: at least one step required")
        for sid, step in steps.items():
            claim(step, f"{fid}/{sid}")
        for connection in flow["connections"]:
            claim(connection, fid + " connection")
            if isinstance(connection, dict) and any(not isinstance(connection.get(key), str) or connection[key] not in steps for key in ("from", "to")):
                errors.append(f"{fid}: connection endpoints must exist in this flow")
    return errors


def verify_sources(model, paths):
    errors = validate(model)
    if errors:
        return errors
    for item in model["evidence"]:
        if item["kind"] != "source":
            continue
        path = paths.get(item["repository"])
        if not path:
            continue
        try:
            lines = git(path, "show", f"{item['revision']}:{item['path']}").splitlines()
            excerpt = "\n".join(lines[item["start"] - 1:item["end"]])
            if item["end"] > len(lines) or excerpt != item["excerpt"]:
                errors.append(f"{item['id']}: excerpt or line range differs from committed source")
        except ValueError as exc:
            errors.append(f"{item['id']}: {exc}")
    return errors


def claim_text(item):
    refs = ", ".join(item.get("evidence", []))
    result = f"**{item['status']}** — {item['text']}"
    if refs:
        result += f" [evidence: {refs}]"
    if item.get("reason"):
        result += f" ({item['reason']})"
    return result


def plain_markdown(value):
    if isinstance(value, str):
        value = " ".join(value.splitlines())
        value = html.escape(value, quote=False)
        return re.sub(r"([\\`*_{}\[\]()#!|])", r"\\\1", value)
    if isinstance(value, list):
        return [plain_markdown(item) for item in value]
    if isinstance(value, dict):
        return {key: plain_markdown(item) for key, item in value.items()}
    return value


def markdown(model):
    errors = validate(model)
    if errors:
        raise ValueError("\n".join(errors))
    model = plain_markdown(model)
    gaps = list(model["gaps"])
    omissions = list(model["omissions"])
    claims = [model["goal"]]
    for flow in model["flows"]:
        claims.extend(flow["steps"] + flow["connections"])
    gaps.extend(item["text"] + ": " + item["reason"] for item in claims if item["status"] == "Unknown")
    for repo in model["repositories"]:
        omissions.extend(repo["id"] + ": " + text for text in repo["omissions"])
    lines = [f"# {model['title']}", "", "Scope: " + ", ".join(model["scope"]), "",
             "This is a change explanation, not a deployment snapshot or review verdict.", ""]
    if gaps or omissions:
        lines.extend(["**PARTIAL — gaps or omitted evidence remain.**", ""])
    lines.extend([claim_text(model["goal"]), "", "## Revisions", ""])
    for repo in model["repositories"]:
        lines.append(f"- {repo['id']}: `{repo['base']}` → `{repo['head']}` ({repo.get('comparison', 'recorded comparison')})")
        if repo.get("dirty"):
            lines.append("  - Uncommitted changes were excluded.")
        if repo.get("pr"):
            pr = repo["pr"]
            lines.append(f"  - {pr.get('url', '')}: {pr.get('state', 'unknown')}" + (" (draft)" if pr.get("isDraft") else ""))
    for flow in model["flows"]:
        lines.extend(["", f"## {flow['title']}", "", "Steps belong to this flow only; no order between independent flows is implied.", ""])
        lines.extend(f"- {step['id']}: {claim_text(step)}" for step in flow["steps"])
        lines.extend(f"- {c['from']} → {c['to']}: {claim_text(c)}" for c in flow["connections"])
    for title, items in (("Gaps", gaps), ("Omissions", omissions)):
        lines.extend(["", "## " + title, ""] + (["- " + text for text in items] or ["None recorded."]))
    lines.extend(["", "## Evidence references", ""])
    for item in model["evidence"]:
        anchor = f"{item['path']}:{item['start']}-{item['end']}" if item["kind"] == "source" else item.get("reference", "collected diff")
        lines.append(f"- {item['id']}: {item['repository']} @ `{item['revision']}` — {anchor}")
    return "\n".join(lines) + "\n"


def html_page(model):
    errors = validate(model)
    if errors:
        raise ValueError("\n".join(errors))

    def fields(item, names):
        return {key: item[key] for key in names.split() if key in item}

    def claim(item):
        return fields(item, "id title text status evidence reason from to")

    data = fields(model, "title scope gaps omissions")
    data["goal"] = claim(model["goal"])
    data["repositories"] = []
    for repo in model["repositories"]:
        record = fields(repo, "id base head comparison dirty omissions")
        if repo.get("pr"):
            record["pr"] = fields(repo["pr"], "url state isDraft")
        data["repositories"].append(record)
    data["evidence"] = [fields(item, "id kind repository revision path start end reference") for item in model["evidence"]]
    data["flows"] = [dict(id=flow["id"], title=flow["title"], steps=[claim(s) for s in flow["steps"]],
                          connections=[claim(c) for c in flow["connections"]]) for flow in model["flows"]]
    payload = json.dumps(data, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = Path(__file__).with_name("walkthrough.html").read_text(encoding="utf-8")
    replacements = {"__TITLE__": html.escape(model["title"]), "__DATA__": payload}
    return re.sub(r"__TITLE__|__DATA__", lambda match: replacements[match.group()], template)


def export(model, destination, include_html=False):
    destination = Path(destination).expanduser()
    content = {"walkthrough.md": markdown(model)}
    if include_html:
        content["walkthrough.html"] = html_page(model)
    paths = [destination / name for name in content]
    for path in paths:
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"Refusing to overwrite {path}; choose a new destination")
    destination.mkdir(parents=True, exist_ok=True)
    for path in paths:
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content[path.name])
    return paths


def main():
    parser = argparse.ArgumentParser(description="Collect committed evidence, validate or render a change walkthrough")
    commands = parser.add_subparsers(dest="command", required=True)
    local = commands.add_parser("git")
    for arg in ("repo", "identity", "base", "head"):
        local.add_argument(arg)
    remote = commands.add_parser("github")
    remote.add_argument("url")
    for name in ("validate", "render"):
        command = commands.add_parser(name)
        command.add_argument("model")
        if name == "validate":
            command.add_argument("--repo", action="append", default=[], metavar="IDENTITY=PATH")
        else:
            command.add_argument("--export", metavar="DIRECTORY")
            command.add_argument("--html", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "git":
            print(json.dumps(collect_git(args.repo, args.identity, args.base, args.head), indent=2))
        elif args.command == "github":
            print(json.dumps(collect_github(args.url), indent=2))
        else:
            model = json.loads(Path(args.model).read_text(encoding="utf-8"))
            if args.command == "validate":
                paths = dict(entry.split("=", 1) for entry in args.repo)
                errors = validate(model)
                sources = [] if errors else [item for item in model["evidence"] if item["kind"] == "source"]
                checked = [item["id"] for item in sources if item["repository"] in paths]
                unchecked = [item["id"] for item in sources if item["repository"] not in paths]
                if not errors and paths:
                    errors = verify_sources(model, paths)
                print(json.dumps({"ok": not errors, "errors": errors, "source_check": bool(checked), "checked_sources": checked, "unchecked_sources": unchecked}))
                return int(bool(errors))
            if args.html and not args.export:
                raise ValueError("HTML requires an explicitly selected export directory")
            if args.export:
                print(json.dumps({"written": [str(p) for p in export(model, args.export, args.html)]}))
            else:
                print(markdown(model), end="")
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
