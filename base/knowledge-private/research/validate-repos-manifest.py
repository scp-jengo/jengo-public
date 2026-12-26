#!/usr/bin/env python3
"""Validate research/repos.manifest.json (task 4980). Read-only.

Checks, in order:
  1. JSON Schema (repos.manifest.schema.json). Uses the `jsonschema` package when installed, otherwise a
     built-in checker for the keywords the schema uses.
  2. Cross-field rules: unique remotes, owner/remote agreement, role/kind/clone consistency, tier names
     derived from (agent, module, scope), target-name hygiene, action preconditions.
  3. Coverage against the clone inventory (--inventory FILE, the output of
     `python research/repo-inventory-4806.py --list`): every distinct remote appears exactly once, every
     inventory clone path is listed exactly once under the right remote, no stale clone entries.
  4. Coverage against the GitHub list (--github-csv): every repo appears exactly once, visibility and
     default branch agree.

    python research/validate-repos-manifest.py --inventory inv.txt --github-csv research/repo-hosting-inventory-4981.csv
    python research/validate-repos-manifest.py --inventory inv.txt --suggest            # skeletons for uncovered remotes
    python research/validate-repos-manifest.py --markdown research/repo-mapping-table-4980.md   # render the mapping table

Exit code 0 = no errors, 1 = errors (warnings never fail the run).
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_TYPES = ("base", "extra-base", "task-clone")
AGENT_TYPES = ("build-agent", "nested-build-agent")
TASK_SUFFIX = re.compile(r"-(\d{3,}|869[a-z0-9]+)$")
BAD_SUFFIX = re.compile(r"-(base|deploy|copy|old|new|v2|backup|tmp)$")


# ------------------------------------------------------------------ schema ---------------------------------
def _resolve(schema, root):
    while "$ref" in schema:
        node = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            node = node[part]
        schema = node
    return schema


def _type_ok(value, t):
    types = t if isinstance(t, list) else [t]
    for x in types:
        if x == "string" and isinstance(value, str):
            return True
        if x == "boolean" and isinstance(value, bool):
            return True
        if x == "object" and isinstance(value, dict):
            return True
        if x == "array" and isinstance(value, list):
            return True
        if x == "null" and value is None:
            return True
        if x == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if x == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return True
    return False


def builtin_validate(value, schema, root, path="$"):
    """Minimal draft-07 subset: $ref, type, const, enum, pattern, minLength, minItems, required, properties,
    additionalProperties (bool or schema), items."""
    errs = []
    schema = _resolve(schema, root)
    if "type" in schema and not _type_ok(value, schema["type"]):
        return [f"{path}: expected {schema['type']}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: must be {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than {schema['minLength']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errs += builtin_validate(item, schema["items"], root, f"{path}[{i}]")
    if isinstance(value, dict):
        for k in schema.get("required", []):
            if k not in value:
                errs.append(f"{path}: missing required '{k}'")
        props = schema.get("properties", {})
        addl = schema.get("additionalProperties", True)
        for k, v in value.items():
            if k in props:
                errs += builtin_validate(v, props[k], root, f"{path}.{k}")
            elif addl is False:
                errs.append(f"{path}: unexpected property '{k}'")
            elif isinstance(addl, dict):
                errs += builtin_validate(v, addl, root, f"{path}.{k}")
    return errs


def schema_errors(manifest, schema):
    try:
        import jsonschema  # type: ignore
        v = jsonschema.Draft7Validator(schema)
        out = []
        for e in sorted(v.iter_errors(manifest), key=lambda e: list(e.absolute_path)):
            loc = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in e.absolute_path)
            out.append(f"{loc}: {e.message[:200]}")
        return out, "jsonschema"
    except ImportError:
        return builtin_validate(manifest, schema, schema), "built-in"


# ------------------------------------------------------------------ helpers --------------------------------
def kebab(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")


def derive_stack_name(stack, registries):
    s = stack["scope"]
    tail = "public" if s["level"] == "public" else "-".join(
        [s.get("tenant", "?")] + ([s["person"]] if s.get("person") else []) + ([s["device"]] if s.get("device") else []))
    return f"{stack['agent']}-{stack['module']}-{tail}"


def legacy_stack_name(stack, registries):
    agent = registries["agents"].get(stack["agent"], {})
    prefix = agent.get("legacyPrefix", stack["agent"])
    return f"{prefix}-{stack['module']}-{stack['legacyTier']}"


def norm_path(p):
    return p.replace("/", "\\").rstrip("\\").lower()


def parse_inventory(path):
    """The `== all base clones ==` section of repo-inventory-4806.py --list: `remote<TAB>path` (remote 'None' = no remote)."""
    rows, in_list = [], False
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines:
        if line.startswith("== all base clones"):
            in_list = True
            continue
        if in_list and "\t" in line:
            remote, p = line.split("\t")[:2]  # task 4979's version appends dirty=/unpushed= fields; ignore them
            rows.append((None if remote.strip() == "None" else remote.strip().lower(), p.strip()))
    return rows


def compute_flags(e, repos):
    clones = e.get("localClones", [])
    base = [c for c in clones if c["type"] in BASE_TYPES]
    agents = [c for c in clones if c["type"] in AGENT_TYPES]
    f = []
    if e["remote"] is None:
        f.append("no-remote")
    if len(base) >= 2:
        f.append("duplicate-clone")
    if len(agents) >= 2:
        f.append("multi-agent-clone")
    if any(c["type"] == "task-clone" for c in clones):
        f.append("task-numbered-clone")
    if any(os.path.basename(c["path"]).lower() != e["name"].lower() for c in base):
        f.append("folder-differs")
    if any(c["path"].lower().startswith("c:\\buildagents\\") and c["path"].split("\\")[2].lower() != e["name"].lower() for c in agents):
        f.append("agent-folder-differs")
    if e["name"] != kebab(e["name"]) and e["name"].lower() != kebab(e["name"]):
        f.append("legacy-name")
    twins = [t for t in repos if t is not e and t["name"].lower() == e["name"].lower()]
    if twins:
        f.append("owner-twin")
    if e["targetName"] != e["name"].lower() and any(t["name"].lower() == e["targetName"] for t in repos if t is not e):
        f.append("target-taken")
    if e.get("deployBranch") and e.get("trunk") and e["deployBranch"] != e["trunk"]:
        f.append("trunk-review")
    st = e.get("stack")
    if st and e["visibility"] in ("public", "private"):
        if st["scope"]["level"] != "public" and e["visibility"] == "public":
            f.append("PUBLIC-REPO-IN-PRIVATE-SCOPE")
        if st["scope"]["level"] == "public" and e["visibility"] == "private":
            f.append("public-scope-repo-is-private")
    if e["remote"] and e["trunk"] is None and e["role"] != "reference" and e["kind"] != "alias":
        f.append("no-trunk")
    return f


# ------------------------------------------------------------------ rules ----------------------------------
def semantic_errors(m):
    errs, warns = [], []
    reg, repos = m["registries"], m["repos"]
    remotes = Counter(e["remote"] for e in repos if e["remote"])
    for r, n in remotes.items():
        if n > 1:
            errs.append(f"duplicate remote {r} appears {n} times")
    nr = Counter(e["name"].lower() for e in repos if e["remote"] is None)
    for n, c in nr.items():
        if c > 1:
            errs.append(f"duplicate no-remote entry {n}")
    paths = Counter()
    for e in repos:
        who = e["remote"] or f"(no remote) {e['name']}"
        tag = f"{who}"
        if e["remote"] is None:
            if e["owner"] is not None:
                errs.append(f"{tag}: remote is null so owner must be null")
            if not e.get("trunk"):
                errs.append(f"{tag}: no-remote clone needs its local branch in trunk")
        else:
            o, r = e["remote"].split("/", 1)
            if e["owner"] is None or e["owner"].lower() != o:
                errs.append(f"{tag}: owner {e['owner']!r} does not match remote owner {o!r}")
            if e["name"].lower() != r:
                errs.append(f"{tag}: name {e['name']!r} does not match remote repo {r!r}")
            if o not in reg["owners"]:
                errs.append(f"{tag}: owner {o!r} missing from registries.owners")
        if e.get("tenant") and e["tenant"] not in reg["tenants"]:
            errs.append(f"{tag}: tenant {e['tenant']!r} not in registries.tenants")
        clones = e.get("localClones", [])
        for c in clones:
            paths[norm_path(c["path"])] += 1
            if c["machine"] not in reg["devices"]:
                errs.append(f"{tag}: clone machine {c['machine']!r} not in registries.devices")
        base = [c for c in clones if c["type"] in BASE_TYPES]
        agents = [c for c in clones if c["type"] in AGENT_TYPES]
        # role / kind / clone consistency
        if e["role"] == "tier" and e["kind"] != "stack":
            errs.append(f"{tag}: role tier requires kind stack")
        if e["role"] == "tier" and not base:
            errs.append(f"{tag}: role tier needs a base clone")
        if e["role"] == "base" and not base:
            errs.append(f"{tag}: role base needs a base clone")
        if e["role"] == "build-agent" and (not clones or base):
            errs.append(f"{tag}: role build-agent means clones exist and all are build-agent clones")
        if e["role"] == "reference" and clones:
            errs.append(f"{tag}: role reference but has local clones")
        if (e["kind"] == "stack") != ("stack" in e):
            errs.append(f"{tag}: kind stack <=> stack object")
        if e["buildAgent"] != bool(e.get("buildAgents")):
            errs.append(f"{tag}: buildAgent flag disagrees with buildAgents list")
        if e["buildAgent"] and "build-agent" not in e["whoNeedsIt"]:
            errs.append(f"{tag}: buildAgent true but whoNeedsIt lacks build-agent")
        if (not e["buildAgent"]) and "build-agent" in e["whoNeedsIt"]:
            errs.append(f"{tag}: whoNeedsIt has build-agent but buildAgent is false")
        if e["buildAgent"] and not e.get("deployBranch"):
            errs.append(f"{tag}: buildAgent true needs deployBranch")
        for b in e.get("buildAgents", []):
            if norm_path("C:\\buildagents\\" + b["dir"]) not in {norm_path(c["path"]) for c in agents}:
                errs.append(f"{tag}: buildAgents dir {b['dir']!r} has no matching build-agent clone")
        # stack names
        if "stack" in e:
            st = e["stack"]
            s = st["scope"]
            lvl = s["level"]
            if st["agent"] not in reg["agents"]:
                errs.append(f"{tag}: agent {st['agent']!r} not in registries.agents")
            for key, regkey in (("tenant", "tenants"), ("person", "persons"), ("device", "devices")):
                if s.get(key) and s[key] not in reg[regkey]:
                    errs.append(f"{tag}: scope {key} {s[key]!r} not in registries.{regkey}")
            want = {"public": (False, False, False), "tenant": (True, False, False), "person": (True, True, False), "device": (True, None, True)}[lvl]
            have = (bool(s.get("tenant")), bool(s.get("person")), bool(s.get("device")))
            if (have[0], have[2]) != (want[0], want[2]) or (want[1] is not None and have[1] != want[1]):
                errs.append(f"{tag}: scope level {lvl} does not fit its fields {s}")
            if s.get("tenant") and reg["tenants"].get(s["tenant"], {}).get("type") == "person" and s.get("person"):
                errs.append(f"{tag}: tenant {s['tenant']} is a person-tenant, so person must be omitted")
            if e["targetName"] != derive_stack_name(st, reg):
                errs.append(f"{tag}: targetName {e['targetName']!r} != derived {derive_stack_name(st, reg)!r}")
            if st.get("legacyTier") is None and e["name"].lower() != e["targetName"]:
                errs.append(f"{tag}: no legacyTier, so name must already equal the derived name {e['targetName']!r}")
            if st.get("legacyTier") and e["name"] != legacy_stack_name(st, reg):
                errs.append(f"{tag}: legacyTier {st['legacyTier']} but name {e['name']!r} != {legacy_stack_name(st, reg)!r}")
        elif e["kind"] not in ("unclassified",):
            if TASK_SUFFIX.search(e["targetName"]):
                errs.append(f"{tag}: targetName {e['targetName']!r} ends in a task id")
            if BAD_SUFFIX.search(e["targetName"]):
                errs.append(f"{tag}: targetName {e['targetName']!r} has a forbidden suffix")
        # actions
        a = e["action"]
        same = e["targetName"] == e["name"].lower()
        if a == "keep" and not same:
            errs.append(f"{tag}: action keep but targetName {e['targetName']!r} differs from name")
        if a in ("rename", "keep-legacy") and same:
            errs.append(f"{tag}: action {a} but targetName equals the current name")
        if a == "dedupe" and not (len(base) >= 2 or any(c["type"] != "base" for c in base)):
            errs.append(f"{tag}: action dedupe but no duplicate base clone")
        if a == "fix-clone" and not (len(base) == 1 and os.path.basename(base[0]["path"]).lower() != e["name"].lower()):
            errs.append(f"{tag}: action fix-clone needs exactly one base clone whose folder differs from the repo name")
        if a == "repoint" and (e.get("aliasOf") not in remotes):
            errs.append(f"{tag}: action repoint needs aliasOf pointing at another manifest remote")
        if a == "adopt" and e["remote"] is not None:
            errs.append(f"{tag}: action adopt is for clones without a remote")
        if e.get("aliasOf") and e["kind"] != "alias":
            errs.append(f"{tag}: aliasOf only on kind alias")
        if e["kind"] == "alias" and not e.get("aliasOf"):
            errs.append(f"{tag}: kind alias needs aliasOf")
    for p, n in paths.items():
        if n > 1:
            errs.append(f"clone path {p} listed {n} times")
    return errs, warns


def inventory_errors(m, inv_rows, machine="devserver"):
    errs = []
    repos = m["repos"]
    by_remote = {e["remote"]: e for e in repos if e["remote"]}
    path_owner = {}
    for e in repos:
        for c in e.get("localClones", []):
            if c["machine"] == machine:
                path_owner[norm_path(c["path"])] = (e, c)
    inv_remotes = {r for r, _ in inv_rows if r}
    for r in sorted(inv_remotes):
        if r not in by_remote:
            errs.append(f"inventory remote {r} is not in the manifest")
    for r, p in inv_rows:
        hit = path_owner.get(norm_path(p))
        if not hit:
            errs.append(f"inventory clone {p} ({r or 'no remote'}) is not listed in any manifest entry")
        elif hit[0]["remote"] != r:
            errs.append(f"inventory clone {p} has remote {r} but the manifest lists it under {hit[0]['remote']}")
    inv_paths = {norm_path(p) for _, p in inv_rows}
    for p, (e, c) in path_owner.items():
        if c["type"] != "nested-build-agent" and p not in inv_paths:
            errs.append(f"manifest clone {c['path']} ({e['remote'] or e['name']}) is not in the inventory (stale or moved)")
    return errs, {"clones": len(inv_rows), "distinct_remotes": len(inv_remotes), "no_remote": sum(1 for r, _ in inv_rows if not r)}


def github_errors(m, csv_path):
    errs, warns = [], []
    by_remote = {e["remote"]: e for e in m["repos"] if e["remote"]}
    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = Counter()
    for r in rows:
        key = (r["owner"] + "/" + r["repo"]).lower()
        seen[key] += 1
        e = by_remote.get(key)
        if not e:
            errs.append(f"GitHub repo {key} is not in the manifest")
            continue
        if e["visibility"] != r["visibility"]:
            errs.append(f"{key}: visibility {e['visibility']} in manifest, {r['visibility']} on GitHub")
        if e.get("trunkSource") == "github-default" and e["trunk"] != (r["default_branch"] or None):
            errs.append(f"{key}: trunk {e['trunk']} but GitHub default branch is {r['default_branch']}")
    for k, n in seen.items():
        if n > 1:
            errs.append(f"GitHub list has {k} {n} times")
    extra = [k for k, e in by_remote.items() if k not in seen and e["role"] == "reference"]
    for k in extra:
        errs.append(f"{k}: role reference but not in the GitHub list")
    return errs, warns, len(rows)


def master_map_report(m, path):
    """Cross-check the prose index (PROJECT_MASTER_MAP.md): which GitHub URLs it names, how many are in the manifest,
    how many cloned remotes it does not mention. Informational, never an error."""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read()
    urls = set()
    for mt in re.finditer(r"github\.com/([A-Za-z0-9._-]+/[A-Za-z0-9._-]+)", text):
        u = mt.group(1).lower().rstrip(".")
        urls.add(u[:-4] if u.endswith(".git") else u)
    remotes = {e["remote"] for e in m["repos"] if e["remote"]}
    cloned = {e["remote"] for e in m["repos"] if e["remote"] and e.get("localClones")}
    return {"urls": len(urls), "not_in_manifest": sorted(u for u in urls if u not in remotes),
            "cloned": len(cloned), "cloned_not_in_map": len([c for c in cloned if c not in urls])}


def suggest(m, inv_rows):
    have = {e["remote"] for e in m["repos"] if e["remote"]}
    out = []
    for r in sorted({r for r, _ in inv_rows if r and r not in have}):
        owner, name = r.split("/")
        paths = [p for rr, p in inv_rows if rr == r]
        out.append({
            "name": name, "remote": r, "owner": owner, "visibility": "unknown", "trunk": None, "trunkSource": "unverified",
            "role": "base", "kind": "unclassified", "whoNeedsIt": ["jengo-agents"], "buildAgent": False,
            "localClones": [{"machine": "CHANGE-ME", "path": p, "type": "base"} for p in paths],
            "targetName": kebab(name), "action": "triage", "status": "unknown",
        })
    return out


# ------------------------------------------------------------------ markdown -------------------------------
def clone_label(c):
    p = c["path"].replace("\\", "/")
    for root in ("c:/buildagents/", "<jengo-root>/", "c:/projects/"):
        if p.lower().startswith(root):
            return p[len(root):].replace("/", "\\") + ":" + c["type"]
    return os.path.basename(p) + ":" + c["type"]


def cell(x):
    return str(x).replace("|", "/").replace("\n", " ")


def render_markdown(m, source_note):
    repos = m["repos"]
    flags = {id(e): compute_flags(e, repos) for e in repos}
    L = []
    L.append("# Repository mapping table (task 4980)")
    L.append("")
    L.append("GENERATED by `python research/validate-repos-manifest.py --markdown ...` from `research/repos.manifest.json` "
             f"(seeded {m['generated']}). Do not edit by hand: change the manifest and re-render. {source_note}")
    L.append("")
    L.append("Nothing in this table has been done. `target` is the name the standard would give; `action` says what a later, separately approved task would do. "
             "Owner moves are not proposed here (see [[jengo-repo-structure-standard-4980]] section 8 and the hosting decision of task 4981). "
             "The build-agent dependencies of each cloned repo are in [[jengo-build-agent-dependencies-and-rename-impact-4980]].")
    L.append("")
    c = Counter(e["action"] for e in repos)
    k = Counter(e["kind"] for e in repos)
    L.append(f"**{len(repos)} entries**: {sum(1 for e in repos if e['remote'])} distinct remotes + {sum(1 for e in repos if not e['remote'])} clones without a remote. "
             f"By action: " + ", ".join(f"{a} {n}" for a, n in sorted(c.items())) + ". By kind: " + ", ".join(f"{a} {n}" for a, n in sorted(k.items())) + ".")
    L.append("")
    L.append("Flags (computed, not stored): `duplicate-clone` more than one base clone of one remote; `multi-agent-clone` several build-agent folders on one remote (intended: one folder per deploy target); "
             "`task-numbered-clone` a clone folder named after a task; `folder-differs` / `agent-folder-differs` folder name is not the repo name; `legacy-name` the GitHub name is not lowercase kebab; "
             "`owner-twin` the same repo name exists under another owner; `target-taken` the target name is already used by another repo; `trunk-review` the build agent deploys a different branch than the GitHub default; "
             "`PUBLIC-REPO-IN-PRIVATE-SCOPE` a public GitHub repo holds a non-public scope; `public-scope-repo-is-private` the reverse (expected until the publication gate, task 4943).")
    L.append("")

    def row(e):
        who = e["remote"] or "(no remote) " + e["name"]
        clones = "; ".join(clone_label(x) for x in e.get("localClones", [])) or "-"
        ba = ", ".join(b["dir"].split("\\")[0] for b in e.get("buildAgents", [])) or "-"
        tr = e["trunk"] or "-"
        if e.get("deployBranch") and e["deployBranch"] != e["trunk"]:
            tr += f" (deploy {e['deployBranch']})"
        return f"| `{cell(who)}` | {cell(e['kind'])} | {cell(e['role'])} | {cell(tr)} | {cell(ba)} | {cell(clones)} | `{cell(e['targetName'])}` | {cell(e.get('ownerPolicy', '-'))} | {cell(e['action'])} | {cell(', '.join(flags[id(e)]) or '-')} |"

    head = "| current (owner/repo) | kind | role | trunk | build agent folder(s) | local clones (folder:type) | target | owner policy | action | flags |\n|---|---|---|---|---|---|---|---|---|---|"
    L.append("## 1. Cloned repositories (dev server) and clones without a remote")
    L.append("")
    cloned = [e for e in repos if e.get("localClones") and e["kind"] != "stack"]
    L.append(head)
    for e in cloned:
        L.append(row(e))
    L.append("")
    L.append("### 1a. Duplicates and no-remote clones, in one list")
    L.append("")
    for e in cloned:
        fl = flags[id(e)]
        if any(x in fl for x in ("duplicate-clone", "no-remote", "task-numbered-clone")) or e["action"] in ("dedupe", "fix-clone", "adopt", "repoint"):
            L.append(f"- `{e['remote'] or e['name']}`: {e['action']}. {e.get('notes', '')}".rstrip())
    L.append("")
    L.append("## 2. Tier (stack) repositories, all agents")
    L.append("")
    L.append("Name grammar: `<agent>-<module>-<scope>`; scope is `public`, `<tenant>`, `<tenant>-<person>` or a device suffix. The legacy tier words `-private`, `-machine`, `-public` are translated as described in the standard.")
    L.append("")
    L.append("| current (owner/repo) | agent | module | legacy tier | scope | cloned | vis | last push | target | owner policy | action | flags |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in [x for x in repos if x["kind"] == "stack"]:
        st = e["stack"]
        s = st["scope"]
        scope = s["level"] + (":" + "/".join(s[k] for k in ("tenant", "person", "device") if s.get(k)) if s["level"] != "public" else "")
        L.append(f"| `{e['remote']}` | {st['agent']} | {st['module']} | {st.get('legacyTier') or '-'} | {cell(scope)} | {'yes' if e.get('localClones') else 'no'} | {e['visibility']} | {e.get('lastPush', '-')} | `{e['targetName']}` | {e.get('ownerPolicy', '-')} | {e['action']} | {cell(', '.join(flags[id(e)]) or '-')} |")
    L.append("")
    L.append("## 3. Other GitHub repositories (not cloned on the dev server)")
    L.append("")
    others = [e for e in repos if e["kind"] != "stack" and not e.get("localClones")]
    L.append("Seeded as `reference`. Kind `unclassified` and action `triage` mean nobody has judged them yet; they are listed so the manifest is a complete index, not because a change is proposed.")
    L.append("")
    by_owner = defaultdict(list)
    for e in others:
        by_owner[e["owner"]].append(e)
    for owner in sorted(by_owner):
        items = sorted(by_owner[owner], key=lambda x: x["name"].lower())
        L.append(f"### {owner} ({len(items)})")
        L.append("")
        L.append("| current (owner/repo) | kind | role | vis | last push | target | owner policy | action | status | flags |\n|---|---|---|---|---|---|---|---|---|---|")
        for x in items:
            L.append(f"| `{x['remote']}` | {x['kind']} | {x['role']} | {x['visibility']} | {x.get('lastPush', '-')} | `{x['targetName']}` | {x.get('ownerPolicy', '-')} | {x['action']} | {x['status']} | {cell(', '.join(flags[id(x)]) or '-')} |")
        L.append("")
    L.append("## 4. Entries that need a person's attention")
    L.append("")
    for fl in ("PUBLIC-REPO-IN-PRIVATE-SCOPE", "target-taken", "owner-twin", "trunk-review"):
        hit = [e for e in repos if fl in flags[id(e)]]
        if hit:
            L.append(f"- `{fl}` ({len(hit)}): " + ", ".join(f"`{e['remote'] or e['name']}`" for e in hit))
    L.append("")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ main ----------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default=os.path.join(HERE, "repos.manifest.json"))
    ap.add_argument("--schema", default=os.path.join(HERE, "repos.manifest.schema.json"))
    ap.add_argument("--inventory", help="output of repo-inventory-4806.py --list")
    ap.add_argument("--machine", default="devserver", help="machine slug the inventory was taken on")
    ap.add_argument("--github-csv", help="research/repo-hosting-inventory-4981.csv")
    ap.add_argument("--suggest", action="store_true", help="print manifest skeletons for inventory remotes that are missing")
    ap.add_argument("--master-map", help="jengo-registry-machine/projects/PROJECT_MASTER_MAP.md: informational cross-check of the prose index")
    ap.add_argument("--markdown", help="write the mapping table to this file")
    a = ap.parse_args(argv)

    with open(a.manifest, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(a.schema, encoding="utf-8") as f:
        schema = json.load(f)
    errors = []
    s_errs, engine = schema_errors(manifest, schema)
    print(f"schema ({engine}): {'OK' if not s_errs else str(len(s_errs)) + ' error(s)'}")
    errors += [f"schema {e}" for e in s_errs]
    if s_errs:  # cross-field rules assume a well-formed file
        for e in errors[:50]:
            print("ERROR", e)
        return 1
    se, _ = semantic_errors(manifest)
    print(f"cross-field rules: {'OK' if not se else str(len(se)) + ' error(s)'}")
    errors += se
    print(f"entries: {len(manifest['repos'])} ({sum(1 for e in manifest['repos'] if e['remote'])} remotes, "
          f"{sum(1 for e in manifest['repos'] if not e['remote'])} without a remote)")

    inv_rows = None
    if a.inventory:
        inv_rows = parse_inventory(a.inventory)
        ie, stats = inventory_errors(manifest, inv_rows, a.machine)
        print(f"inventory: {stats['clones']} clones, {stats['distinct_remotes']} distinct remotes + {stats['no_remote']} without a remote "
              f"-> {'OK, every remote and clone covered exactly once' if not ie else str(len(ie)) + ' error(s)'}")
        errors += ie
    if a.github_csv:
        ge, _, n = github_errors(manifest, a.github_csv)
        print(f"github list: {n} repos -> {'OK, every repo covered exactly once' if not ge else str(len(ge)) + ' error(s)'}")
        errors += ge
    if a.master_map:
        r = master_map_report(manifest, a.master_map)
        print(f"master map (info): {r['urls']} GitHub URLs, {len(r['not_in_manifest'])} not in the manifest {r['not_in_manifest']}; "
              f"{r['cloned_not_in_map']} of {r['cloned']} cloned remotes are not mentioned in it")
    if a.suggest:
        if inv_rows is None:
            print("--suggest needs --inventory", file=sys.stderr)
            return 2
        sk = suggest(manifest, inv_rows)
        print(json.dumps(sk, indent=2) if sk else "nothing to suggest: every inventory remote is in the manifest")
    if a.markdown:
        note = f"Validated against inventory {os.path.basename(a.inventory)}." if a.inventory else ""
        with open(a.markdown, "w", encoding="utf-8", newline="\n") as f:
            f.write(render_markdown(manifest, note))
        print(f"wrote {a.markdown}")
    for e in errors[:100]:
        print("ERROR", e)
    if len(errors) > 100:
        print(f"... and {len(errors) - 100} more")
    print("RESULT:", "PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
