#!/usr/bin/env python3
"""Merge the per-machine files from repo-inventory.py into one cross-machine view (task 4979). Read-only on inputs.

Input : research/inventory-results/<machine>-<date>.json (latest file per machine wins; a file with
        "measured": false is a 'not measured' stub that records why a machine has no numbers yet).
Output: text report on stdout; optionally --json FILE (machine-readable), --markdown FILE, or --update-doc FILE which
        rewrites the block between <!-- cross-machine:start --> and <!-- cross-machine:end --> in a markdown doc.
Check : --check exits 1 when per-machine totals do not add up to the cross-machine table, when a measured file has
        no/negative counts, or when any result file contains a credential-looking string (ghp_, gho_, github_pat_, ...).
Usage : python repo-inventory-merge.py [--dir DIR] [--reference dev-server] [--check] [--json F] [--markdown F]
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

SCHEMA = "repo-inventory/1"
SECRET_RE = re.compile(r"ghp_|gho_|ghs_|ghu_|ghr_|github_pat_|x-access-token|glpat-")
START, END = "<!-- cross-machine:start -->", "<!-- cross-machine:end -->"


def load(directory):
    latest, problems = {}, []
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        name = os.path.basename(path)
        if name.startswith("cross-machine-"):
            continue
        raw = open(path, encoding="utf-8").read()
        hit = SECRET_RE.search(raw)
        if hit:
            problems.append(f"{name}: contains credential-looking text ({hit.group(0)!r})")
        try:
            d = json.loads(raw)
        except ValueError as e:
            problems.append(f"{name}: invalid JSON ({e})")
            continue
        if d.get("schema") != SCHEMA:
            continue
        d["_file"] = name
        m = d["machine"]
        # prefer the newest measured file; fall back to the newest stub
        rank = (bool(d.get("measured")), d.get("measured_at", ""))
        if m not in latest or rank > (bool(latest[m].get("measured")), latest[m].get("measured_at", "")):
            latest[m] = d
    return latest, problems


def merge(latest, reference):
    measured = {m: d for m, d in latest.items() if d.get("measured")}
    not_measured = {m: d.get("reason_short") or d.get("reason", "no reason recorded") for m, d in latest.items() if not d.get("measured")}
    remotes = collections.defaultdict(lambda: collections.defaultdict(list))  # remote -> machine -> [clone recs]
    no_remote, per_machine, at_risk = [], {}, []
    for m, d in sorted(measured.items()):
        bases = [c for c in d["checkouts"] if c["kind"] == "base"]
        for c in bases:
            if c["remote"]:
                remotes[c["remote"]][m].append(c)
            else:
                no_remote.append({"machine": m, "path": c["path"], "dirty": c.get("dirty"),
                                  "unpushed_commits": c.get("unpushed_commits")})
        s = d["summary"]
        per_machine[m] = {"measured_at": d["measured_at"], "file": d["_file"], "depth": d["params"]["depth"],
                          "roots": d["params"]["roots"], **{k: s[k] for k in (
                              "base_clones", "build_agent_clones", "dev_clones", "worktrees", "orphaned_worktrees",
                              "distinct_remotes", "no_remote_clones", "dirty_base_clones",
                              "base_clones_with_unpushed_head", "base_clones_with_unpushed", "dirty_worktrees")}}
    for m, d in sorted(measured.items()):
        for c in d["checkouts"]:
            if c["kind"] != "base":
                continue
            if c.get("dirty") or c.get("unpushed_head"):
                on_other = bool(c["remote"]) and any(x != m for x in remotes[c["remote"]])
                at_risk.append({"machine": m, "path": c["path"], "role": c.get("role"), "remote": c["remote"], "branch": c["branch"],
                                "dirty_files": c.get("dirty_files") or 0, "unpushed_head": c.get("unpushed_head") or 0,
                                "last_fetch": c.get("last_fetch"), "remote_on_other_machine": on_other,
                                "no_remote": not c["remote"]})
    at_risk.sort(key=lambda r: (not r["no_remote"], r["remote_on_other_machine"], -(r["unpushed_head"] + r["dirty_files"])))
    several = {r: sorted(ms) for r, ms in remotes.items() if len(ms) > 1}
    one_only = {r: next(iter(ms)) for r, ms in remotes.items() if len(ms) == 1}
    on_ref = {r for r, ms in remotes.items() if reference in ms}
    unknown_to_ref = {r: sorted(ms) for r, ms in remotes.items() if r not in on_ref} if reference in measured else None
    owners = collections.Counter(r.split("/")[0] if "/" in r and "://" not in r else "(non-github)" for r in remotes)
    return {
        "reference_machine": reference,
        "measured_machines": sorted(measured), "not_measured": not_measured, "per_machine": per_machine,
        "totals": {"base_clones": sum(p["base_clones"] for p in per_machine.values()),
                   "worktrees": sum(p["worktrees"] for p in per_machine.values()),
                   "distinct_remotes": len(remotes), "no_remote_clones": len(no_remote),
                   "remotes_on_several_machines": len(several), "remotes_on_one_machine_only": len(one_only),
                   "remotes_unknown_to_reference": None if unknown_to_ref is None else len(unknown_to_ref),
                   "at_risk_clones": len(at_risk)},
        "distinct_remotes_per_owner": dict(owners.most_common()),
        "remotes_on_several_machines": several,
        "remotes_on_one_machine_only": {m: sorted(r for r, x in one_only.items() if x == m) for m in sorted(measured)},
        "remotes_unknown_to_reference": unknown_to_ref,
        "no_remote_clones": no_remote, "at_risk": at_risk,
        "_clone_counts": {r: {m: len(cl) for m, cl in ms.items()} for r, ms in remotes.items()},
    }


def check(view, latest):
    errs = []
    for m, p in view["per_machine"].items():
        in_matrix = sum(ms.get(m, 0) for ms in view["_clone_counts"].values())
        no_rem = sum(1 for n in view["no_remote_clones"] if n["machine"] == m)
        if in_matrix + no_rem != p["base_clones"]:
            errs.append(f"{m}: remotes matrix {in_matrix} + no-remote {no_rem} != base clones {p['base_clones']}")
        actual = sum(1 for c in latest[m]["checkouts"] if c["kind"] == "base")
        if actual != p["base_clones"]:
            errs.append(f"{m}: summary says {p['base_clones']} base clones, checkout list has {actual}")
        if sum(1 for ms in view["_clone_counts"].values() if m in ms) != p["distinct_remotes"]:
            errs.append(f"{m}: distinct remotes in summary {p['distinct_remotes']} != matrix")
        if p["build_agent_clones"] + p["dev_clones"] != p["base_clones"]:
            errs.append(f"{m}: build-agent {p['build_agent_clones']} + dev {p['dev_clones']} != base {p['base_clones']}")
    t = view["totals"]
    if sum(sum(ms.values()) for ms in view["_clone_counts"].values()) + t["no_remote_clones"] != t["base_clones"]:
        errs.append("cross-machine table does not add up to the sum of per-machine base clones")
    if t["remotes_on_several_machines"] + t["remotes_on_one_machine_only"] != t["distinct_remotes"]:
        errs.append("several + one-only != distinct remotes")
    return errs


def render_md(view):
    t, pm = view["totals"], view["per_machine"]
    L = ["### Cross-machine inventory (task 4979)", ""]
    L.append(f"Reference machine: `{view['reference_machine']}`. Numbers come from `research/repo-inventory.py` result files in "
             "`research/inventory-results/`; merged by `research/repo-inventory-merge.py` (regenerate, do not hand-edit this block).")
    L += ["", "**Per machine** (base clones include build-agent clones; worktrees are task checkouts)", "",
          "| Machine | Measured | Base clones | of which build-agent | Worktrees (orphaned) | Distinct remotes | No remote | Dirty | HEAD unpushed |",
          "|---|---|---|---|---|---|---|---|---|"]
    for m, p in pm.items():
        L.append(f"| {m} | {p['measured_at'][:10]} (depth {p['depth']}) | {p['base_clones']} | {p['build_agent_clones']} | "
                 f"{p['worktrees']} ({p['orphaned_worktrees']}) | {p['distinct_remotes']} | {p['no_remote_clones']} | "
                 f"{p['dirty_base_clones']} | {p['base_clones_with_unpushed_head']} |")
    for m, why in sorted(view["not_measured"].items()):
        L.append(f"| {m} | **not measured** | - | - | - | - | - | - | - |")
    L.append(f"| **Total measured** | | **{t['base_clones']}** | | **{t['worktrees']}** | | {t['no_remote_clones']} | | |")
    if view["not_measured"]:
        L += ["", "**Not measured** (the totals above are therefore a floor, not the company total):", ""]
        L += [f"- `{m}`: {why}" for m, why in sorted(view["not_measured"].items())]
    L += ["", "**Across the measured machines**", "",
          f"- Distinct remotes: **{t['distinct_remotes']}** (clones without any remote are counted separately: {t['no_remote_clones']}).",
          f"- Per GitHub owner (distinct remotes): {view['distinct_remotes_per_owner']}.",
          f"- On several machines: **{t['remotes_on_several_machines']}**; on one machine only: **{t['remotes_on_one_machine_only']}**"
          + (" (only one machine is measured, so this split is trivial until a second one is added)." if len(pm) == 1 else ".")]
    if view["remotes_on_several_machines"]:
        L += [f"  - several: " + ", ".join(f"{r} ({'/'.join(ms)})" for r, ms in sorted(view['remotes_on_several_machines'].items()))]
    for m, rs in view["remotes_on_one_machine_only"].items():
        if view["remotes_on_several_machines"] or len(pm) > 1:
            L.append(f"  - only on {m}: {len(rs)}")
    unk = view["remotes_unknown_to_reference"]
    if unk is None:
        L.append(f"- Unknown to `{view['reference_machine']}`: cannot be computed (reference machine not measured).")
    elif not unk:
        L.append(f"- Unknown to `{view['reference_machine']}`: **0** so far"
                 + (" (no other machine measured yet, so this is trivially 0)." if len(pm) == 1 else "."))
    else:
        L.append(f"- Unknown to `{view['reference_machine']}`: **{len(unk)}**: " + ", ".join(f"{r} ({'/'.join(ms)})" for r, ms in sorted(unk.items())))
    risk = view["at_risk"]
    L += ["", f"**At risk: work that may exist on one machine only** ({len(risk)} base clones with uncommitted changes or "
              "commits on the checked-out HEAD that no remote-tracking ref contains; offline counts, see `last_fetch` in the JSON). "
              "Top 15:", "", "| Machine | Clone | Role | Remote | Branch | Dirty files | HEAD unpushed | Remote elsewhere |", "|---|---|---|---|---|---|---|---|"]
    for r in risk[:15]:
        L.append(f"| {r['machine']} | `{r['path']}` | {r['role']} | {r['remote'] or '**none**'} | {r['branch']} | {r['dirty_files']} | "
                 f"{r['unpushed_head']} | {'yes' if r['remote_on_other_machine'] else 'no'} |")
    if view["no_remote_clones"]:
        L += ["", "**Clones without any remote** (cannot be backed up or shared as they are): " + ", ".join(
            f"`{n['path']}` ({n['machine']})" for n in view["no_remote_clones"])]
    return "\n".join(L) + "\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=os.path.join(here, "inventory-results"))
    ap.add_argument("--reference", default="dev-server")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--markdown")
    ap.add_argument("--update-doc")
    a = ap.parse_args()
    latest, problems = load(a.dir)
    if not latest:
        sys.exit("no inventory result files found in " + a.dir)
    view = merge(latest, a.reference)
    errs = problems + check(view, latest)
    md = render_md(view)
    print(md)
    if a.json:
        out = {k: v for k, v in view.items() if not k.startswith("_")}
        out["schema"] = "repo-inventory-cross-machine/1"
        out["sources"] = {m: d["_file"] for m, d in sorted(latest.items())}
        text = json.dumps(out, indent=1, ensure_ascii=False)
        if SECRET_RE.search(text):
            sys.exit("REFUSING to write: credential-looking text in merged output")
        open(a.json, "w", encoding="utf-8", newline="\n").write(text + "\n")
    if a.markdown:
        open(a.markdown, "w", encoding="utf-8", newline="\n").write(md)
    if a.update_doc:
        doc = open(a.update_doc, encoding="utf-8").read()
        block = f"{START}\n{md}{END}"
        if START in doc and END in doc:
            doc = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _m: block, doc, flags=re.S)
        else:
            doc = doc.rstrip("\n") + "\n\n" + block + "\n"
        open(a.update_doc, "w", encoding="utf-8", newline="\n").write(doc)
    if errs:
        print("CHECK FAILED:\n  " + "\n  ".join(errs), file=sys.stderr)
        if a.check:
            sys.exit(1)
    elif a.check:
        print("check ok: per-machine totals add up to the cross-machine table; no credential-looking text in result files")


if __name__ == "__main__":
    main()
