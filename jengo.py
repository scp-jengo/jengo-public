#!/usr/bin/env python3
"""Jengo: local installer and maintenance CLI. Python 3.10+, standard library only.

  python jengo.py install --tenant acme [--name "Acme"] [--type organization|individual]
                          [--agent claude|codex|both] [--root DIR] [--with-base]
  python jengo.py doctor  [--root DIR]     check an installation
  python jengo.py update  [--root DIR]     pull the public base, report conflicts with your overrides
  python jengo.py scan    [--staged] [PATH ...]   secret scan (also used as git pre-commit hook)

Layout it creates (root defaults to the folder that contains this clone):

  <root>/jengo-public/            this repository (read-only for you; update with `jengo.py update`)
  <root>/jengo-<tenant>-private/  YOUR repository: identity, state, knowledge, logs, rule overrides
  <root>/CLAUDE.md / AGENTS.md    short entry file your agent reads at session start
  <root>/.jengo/install.json      what was installed (used by doctor and update)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "1.0.0"
BASE = Path(__file__).resolve().parent
TENANT_RE = re.compile(r"^[a-z0-9]{2,32}$")

CORE_READ = [
    ("identity-public/protocols/STARTUP_PROTOCOL.md", "startup sequence"),
    ("identity-public/protocols/ANTI_SYCOPHANCY.md", "hold positions, do not just agree"),
    ("system-public/rules/seven-principles.md", "the Seven Principles: decision foundation"),
    ("system-public/rules/ZERO_TOLERANCE_PATTERN.md", "hard stops, never crossed"),
    ("system-public/rules/GIT_SAFETY.md", "git safety rules"),
    ("system-public/rules/verification-first.md", "verify with machine checks, not claims"),
]
BASE_READ = [
    ("base/system-private/rules", "extra rules from the private base"),
    ("base/system-private/skills", "skills (on demand)"),
    ("base/knowledge-private/knowledge", "lessons learned (search, do not read everything)"),
]

# ----------------------------------------------------------------------------------------- helpers


def run(cmd, cwd=None, check=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    if check and r.returncode:
        raise SystemExit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr.strip()}")
    return r


def info(msg):
    print(msg)


def write_new(path: Path, text: str, created: list, force=False):
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    created.append(path)
    return True


def fill(template: str, values: dict) -> str:
    out = template
    for k, v in values.items():
        out = out.replace("{" + k + "}", v)
    # anything still unresolved becomes an explicit TODO that `doctor` reports
    return re.sub(r"\{[A-Z][A-Z_]+\}", "TODO: fill in", out)


def default_root() -> Path:
    return BASE.parent


# ----------------------------------------------------------------------------------------- scan

SECRET_PATTERNS = [
    ("openai/anthropic style key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}")),
    ("github token", re.compile(r"\b(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("aws access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack token", re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}")),
    ("google api key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}")),
    ("password/secret assignment", re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']")),
]
SECRET_FILES = re.compile(r"(^|/)(\.env(\..+)?|.*\.(pem|pfx|p12|kdbx)|id_(rsa|ed25519)|.*credentials?[^/]*\.(json|ya?ml|txt)|.*secrets?[^/]*\.(json|ya?ml|txt))$", re.I)
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".mp4", ".mp3", ".woff", ".woff2", ".lock"}
ALLOW = "jengo-allow-secret"
PLACEHOLDER = re.compile(r"(?i)(your[_-]|<[^>]+>|example|changeme|placeholder|xxxx|\*{4}|todo|replace[_-]?me|\$\{)")


def scan_text(name: str, text: str):
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        if ALLOW in line:
            continue
        for label, rx in SECRET_PATTERNS:
            m = rx.search(line)
            if m and not PLACEHOLDER.search(m.group(0)):
                hits.append((name, n, label))
    return hits


def cmd_scan(args):
    hits = []
    if args.staged:
        names = run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACM", "-z"]).stdout.split("\0")
        for f in filter(None, names):
            if SECRET_FILES.search(f.replace("\\", "/")):
                hits.append((f, 0, "secret-looking file name"))
                continue
            if Path(f).suffix.lower() in SKIP_EXT:
                continue
            blob = run(["git", "show", f":{f}"]).stdout
            hits += scan_text(f, blob)
    else:
        paths = [Path(p) for p in (args.paths or ["."])]
        for p in paths:
            files = [p] if p.is_file() else [x for x in p.rglob("*") if x.is_file() and ".git" not in x.parts]
            for x in files:
                rel = x.as_posix()
                if SECRET_FILES.search(rel):
                    hits.append((rel, 0, "secret-looking file name"))
                    continue
                if x.suffix.lower() in SKIP_EXT or x.stat().st_size > 2_000_000:
                    continue
                try:
                    hits += scan_text(rel, x.read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    pass
    for f, n, label in hits:
        print(f"SECRET? {f}:{n}: {label}")
    if hits:
        print(f"\n{len(hits)} possible secret(s). Remove them (use environment variables or a password manager)."
              f"\nFalse positive? Add '# {ALLOW}' to that line.")
        return 1
    print("scan clean")
    return 0


# ----------------------------------------------------------------------------------------- install


def render_entry(tenant: str, with_base: bool, agent_label: str) -> str:
    lines = [
        f"# Jengo entry file ({agent_label})",
        "",
        "You work inside a Jengo installation. This file is only a pointer; keep it short.",
        "",
        "## Read at session start, in this order",
        "",
        f"1. `jengo-{tenant}-private/CORE_IDENTITY.md`: who you are working as (this installation's own identity)",
    ]
    n = 2
    for path, why in CORE_READ:
        lines.append(f"{n}. `jengo-public/{path}`: {why}")
        n += 1
    lines.append(f"{n}. `jengo-{tenant}-private/state/consciousness-startup.json`: where the last session stopped")
    lines += [
        "",
        "Files in `jengo-" + tenant + "-private/` override files with the same relative path in `jengo-public/`.",
        "",
    ]
    if with_base:
        lines += ["## Extra material (load on demand, do not read everything)", ""]
        for path, why in BASE_READ:
            lines.append(f"- `jengo-public/{path}`: {why}")
        lines.append("")
    lines += [
        "## Non-negotiable",
        "",
        "- Work in git worktrees or branches, never directly in `jengo-public/` (read-only; update with `python jengo-public/jengo.py update`).",
        "- Never commit credentials, tokens, personal data or client data. A pre-commit secret scan is installed.",
        "- Ask before any irreversible or outward-facing action (send, deploy, publish, delete).",
        "- Do not claim work is done or tested without a machine check (build, tests, curl) you actually ran.",
        f"- At session end: update `jengo-{tenant}-private/state/consciousness-startup.json` and append a short lesson to `jengo-{tenant}-private/logs/reflection.log.md`.",
        "",
        "Check the installation any time: `python jengo-public/jengo.py doctor`.",
        "",
    ]
    return "\n".join(lines)


def cmd_install(args):
    tenant = args.tenant.lower()
    if not TENANT_RE.match(tenant):
        raise SystemExit("--tenant must be 2-32 characters of a-z and 0-9 (no hyphens), e.g. acme")
    root = Path(args.root).expanduser().resolve() if args.root else default_root()
    root.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    # 1. the base clone lives at <root>/jengo-public
    target_base = root / "jengo-public"
    if target_base.resolve() != BASE:
        if target_base.exists():
            raise SystemExit(f"{target_base} already exists and is not this clone")
        upstream = run(["git", "remote", "get-url", "origin"], cwd=BASE).stdout.strip()
        run(["git", "clone", "-q", str(BASE), str(target_base)], check=True)
        if upstream:
            run(["git", "remote", "set-url", "origin", upstream], cwd=target_base)
        info(f"base cloned to {target_base}")

    # 2. tenant repository
    tdir = root / f"jengo-{tenant}-private"
    today = dt.date.today().isoformat()
    name = args.name or tenant
    is_org = args.type == "organization"
    values = {
        "IDENTITY_NAME": name,
        "IDENTITY_TYPE": args.type,
        "LAYER": "org" if is_org else "org-dept-user",
        "CREATED_DATE": today,
        "UPDATED_DATE": today,
        "VERSION": "0.1.0",
        "STATUS": "draft",
        "PARENT_LAYER": "jengo-public (foundation)",
        "PARENT_REPOS": "- repo: scp-jengo/jengo-public\n    priority: 1",
        "PARENT_LAYERS": "# add parent layers here (organisation, team) if you have them",
        "PARENT_LAYER_NAMES": "jengo-public",
        "CURRENT_REPO": f"./jengo-{tenant}-private",
    }
    tpl = BASE / "identity-public" / "templates"
    write_new(tdir / "CORE_IDENTITY.md", fill((tpl / "CORE_IDENTITY.template.md").read_text(encoding="utf-8"), values), created)
    write_new(tdir / "inheritance-chain.yaml", fill((tpl / "inheritance-chain.template.yaml").read_text(encoding="utf-8"), values), created)
    write_new(tdir / "CONTRIBUTION_POLICY.yaml", (tpl / "CONTRIBUTION_POLICY.template.yaml").read_text(encoding="utf-8"), created)
    ctx = json.loads((tpl / "consciousness-context.template.json").read_text(encoding="utf-8"))
    write_new(tdir / "state" / "consciousness-startup.json", json.dumps(ctx, indent=2) + "\n", created)
    write_new(tdir / "knowledge" / "README.md", "# Knowledge\n\nYour own lessons and notes. One topic per file; the agent searches here before solving a known type of problem.\n", created)
    write_new(tdir / "logs" / "reflection.log.md", "# Reflection log\n\nNewest entry on top. One real lesson per session, not a status report.\n", created)
    write_new(tdir / "rules" / "README.md", "# Rule overrides\n\nPut a file here with the same relative path as a file in `jengo-public/` to override it. Keep overrides small and explain why.\n", created)
    write_new(tdir / "registry" / "projects.md", "# Projects\n\n| project | repo | status | notes |\n|---|---|---|---|\n", created)
    write_new(tdir / ".gitignore", ".env\n.env.*\n*.pem\n*.key\n*.pfx\n*credentials*\n*secrets*\nstate/*.local.json\n__pycache__/\n", created)
    write_new(tdir / "README.md", f"# jengo-{tenant}-private\n\nPrivate Jengo layer of {name}. Keep this repository private; it holds your identity, state and knowledge.\n", created)

    if not (tdir / ".git").exists():
        run(["git", "init", "-q", "-b", "main"], cwd=tdir, check=True)
    hook = tdir / ".git" / "hooks" / "pre-commit"
    scanner = (target_base / "jengo.py").as_posix()
    hook.write_text(f'#!/bin/sh\nPY=$(command -v python3 || command -v python)\nexec "$PY" "{scanner}" scan --staged\n', encoding="utf-8", newline="\n")
    try:
        hook.chmod(0o755)
    except OSError:
        pass
    if created and run(["git", "config", "user.email"], cwd=tdir).stdout.strip():
        run(["git", "add", "-A"], cwd=tdir)
        run(["git", "commit", "-q", "-m", "Initial Jengo tenant layer"], cwd=tdir)

    # 3. entry files for the agent(s)
    entries = {"claude": ["CLAUDE.md"], "codex": ["AGENTS.md"], "both": ["CLAUDE.md", "AGENTS.md"]}[args.agent]
    for fn in entries:
        label = "Claude Code" if fn == "CLAUDE.md" else "Codex / generic agents"
        text = render_entry(tenant, args.with_base, label)
        dest = root / fn
        if dest.exists() and dest.read_text(encoding="utf-8") != text:
            alt = root / (fn + ".jengo-new")
            alt.write_text(text, encoding="utf-8", newline="\n")
            info(f"{fn} already exists; wrote {alt.name} for you to merge")
        else:
            write_new(dest, text, created)

    # 4. record the installation
    meta = {"version": VERSION, "tenant": tenant, "root": str(root), "agent": args.agent, "with_base": bool(args.with_base),
            "installed": dt.datetime.now().isoformat(timespec="seconds")}
    (root / ".jengo").mkdir(exist_ok=True)
    (root / ".jengo" / "install.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    info(f"\nJengo installed in {root}")
    info(f"  your layer : {tdir}")
    info(f"  entry file : {', '.join(entries)} in {root}")
    info("\nNext steps")
    info(f"  1. Edit {tdir / 'CORE_IDENTITY.md'}: replace every 'TODO: fill in' (purpose, values, style).")
    info(f"  2. Create a PRIVATE repository on your git host and push: git -C {tdir} remote add origin <url> && git -C {tdir} push -u origin main")
    info(f"  3. Start your agent in {root} (for example `claude` or `codex`); it reads the entry file by itself.")
    info("  4. Run `python jengo-public/jengo.py doctor` whenever something feels off.")
    return cmd_doctor(argparse.Namespace(root=str(root)), quiet_ok=True)


# ----------------------------------------------------------------------------------------- doctor


def load_meta(root: Path):
    f = root / ".jengo" / "install.json"
    if not f.exists():
        raise SystemExit(f"no Jengo installation found in {root} (run install first, or pass --root)")
    return json.loads(f.read_text(encoding="utf-8"))


def cmd_doctor(args, quiet_ok=False):
    root = Path(args.root).expanduser().resolve() if args.root else default_root()
    meta = load_meta(root)
    tenant = meta["tenant"]
    tdir = root / f"jengo-{tenant}-private"
    base = root / "jengo-public"
    results = []

    def ok(m): results.append(("ok  ", m))
    def warn(m): results.append(("warn", m))
    def bad(m): results.append(("FAIL", m))

    py = sys.version_info
    (ok if py >= (3, 10) else bad)(f"python {py.major}.{py.minor} (needs 3.10+)")
    ok("git found") if shutil.which("git") else bad("git not found on PATH")
    for exe, label in (("claude", "Claude Code"), ("codex", "Codex")):
        (ok if shutil.which(exe) else warn)(f"{label} CLI {'found' if shutil.which(exe) else 'not on PATH (fine if you use another agent)'}")
    ok(f"base present: {base}") if base.exists() else bad(f"base missing: {base}")
    ok(f"tenant layer present: {tdir}") if tdir.exists() else bad(f"tenant layer missing: {tdir}")

    # entry files: every backtick path must exist
    for fn in ("CLAUDE.md", "AGENTS.md"):
        f = root / fn
        if not f.exists():
            continue
        missing = [p for p in re.findall(r"`([^`\s]+/[^`\s]*)`", f.read_text(encoding="utf-8"))
                   if not p.startswith("python") and "<" not in p and not (root / p).exists() and not (root / p.rstrip("/")).exists()]
        (bad if missing else ok)(f"{fn}: " + (f"missing referenced files: {', '.join(missing[:5])}" if missing else "all referenced files exist"))

    ci = tdir / "CORE_IDENTITY.md"
    if ci.exists():
        todo = ci.read_text(encoding="utf-8").count("TODO: fill in")
        (warn if todo else ok)(f"CORE_IDENTITY.md: {todo} placeholder(s) still to fill in" if todo else "CORE_IDENTITY.md filled in")
    hook = tdir / ".git" / "hooks" / "pre-commit"
    (ok if hook.exists() else warn)("secret-scan pre-commit hook installed" if hook.exists() else "pre-commit hook missing (run install again)")
    if base.exists() and (base / ".git").exists():
        dirty = run(["git", "status", "--porcelain"], cwd=base).stdout.strip()
        (warn if dirty else ok)("base clone has local changes (keep it read-only; put changes in your tenant layer)" if dirty else "base clone is clean")
    if tdir.exists():
        rc = subprocess.run([sys.executable, str(BASE / "jengo.py"), "scan", str(tdir)], capture_output=True, text=True)
        (ok if rc.returncode == 0 else bad)("secret scan of your tenant layer clean" if rc.returncode == 0 else "possible secrets in your tenant layer (run: jengo.py scan <dir>)")

    for lvl, msg in results:
        print(f"[{lvl}] {msg}")
    fails = sum(1 for l, _ in results if l == "FAIL")
    print(f"\n{'healthy' if not fails else str(fails) + ' problem(s)'}; {sum(1 for l, _ in results if l == 'warn')} warning(s)")
    return 1 if fails else 0


# ----------------------------------------------------------------------------------------- update


def cmd_update(args):
    root = Path(args.root).expanduser().resolve() if args.root else default_root()
    meta = load_meta(root)
    base = root / "jengo-public"
    tdir = root / f"jengo-{meta['tenant']}-private"
    before = run(["git", "rev-parse", "HEAD"], cwd=base).stdout.strip()
    r = run(["git", "pull", "--ff-only", "-q"], cwd=base)
    if r.returncode:
        print("update failed (local changes or diverged history in jengo-public?):\n" + r.stderr.strip())
        return 1
    after = run(["git", "rev-parse", "HEAD"], cwd=base).stdout.strip()
    if before == after:
        print("already up to date")
    else:
        changed = [f for f in run(["git", "diff", "--name-only", before, after], cwd=base).stdout.splitlines() if f]
        print(f"updated: {len(changed)} file(s) changed in the base")
        overridden = [f for f in changed if (tdir / f).exists()]
        if overridden:
            print("these base files changed AND you override them; review your overrides:")
            for f in overridden:
                print(f"  - {f}")
    return cmd_doctor(argparse.Namespace(root=str(root)))


# ----------------------------------------------------------------------------------------- main


def main(argv=None):
    ap = argparse.ArgumentParser(prog="jengo.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"jengo {VERSION}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("install", help="create your tenant layer and agent entry file")
    i.add_argument("--tenant", required=True, help="short name, a-z0-9 only (person or organisation)")
    i.add_argument("--name", help="display name for the identity (default: tenant)")
    i.add_argument("--type", choices=["individual", "organization"], default="individual")
    i.add_argument("--agent", choices=["claude", "codex", "both"], default="both")
    i.add_argument("--root", help="Jengo root folder (default: folder containing this clone)")
    i.add_argument("--with-base", action="store_true", help="also point the agent at the extra material in base/")
    i.set_defaults(fn=cmd_install)
    d = sub.add_parser("doctor", help="check the installation")
    d.add_argument("--root")
    d.set_defaults(fn=cmd_doctor)
    u = sub.add_parser("update", help="pull the public base and check your overrides")
    u.add_argument("--root")
    u.set_defaults(fn=cmd_update)
    s = sub.add_parser("scan", help="scan for secrets")
    s.add_argument("--staged", action="store_true", help="scan staged git changes (pre-commit mode)")
    s.add_argument("paths", nargs="*")
    s.set_defaults(fn=cmd_scan)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
