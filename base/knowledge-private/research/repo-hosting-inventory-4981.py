#!/usr/bin/env python3
"""Per-owner GitHub repo counts for the hosting decision (task 4981). Read-only.

Why this exists: research/repo-inventory-4806.py counts what is CLONED on the dev
server (87 base clones, 64 distinct remotes). This one counts what EXISTS on
GitHub per owner, so the two can be compared (the clone inventory sees 62 of the
270 repos below). It never writes to GitHub and never prints a token.

Usage (one --owner per account; the value is the NAME of an environment variable
that holds a token able to list that owner's repos - use the owner's own token,
other tokens only see the public part of a user account):

    set GH_SCP=...   (see vault)
    python research/repo-hosting-inventory-4981.py --owner <github-org>=GH_SCP [--csv out.csv]

Counts depend on the token's visibility: a token that is not the owner's (or a
collaborator) lists public repos only. Compare with research/repo-hosting-inventory-4981.csv.
"""
import argparse
import csv
import json
import os
import subprocess
import sys

FIELDS = "name,owner,visibility,isArchived,isFork,pushedAt,diskUsage,defaultBranchRef"


def list_owner(owner, env_name):
    env = dict(os.environ)
    token = os.environ.get(env_name)
    if not token:
        sys.exit(f"environment variable {env_name} is not set (needed for {owner})")
    env["GH_TOKEN"] = token
    out = subprocess.run(
        ["gh", "repo", "list", owner, "--limit", "1000", "--json", FIELDS],
        capture_output=True, text=True, env=env, timeout=300)
    if out.returncode != 0:
        sys.exit(f"gh repo list {owner} failed: {out.stderr.strip()[:200]}")
    return json.loads(out.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", action="append", required=True, metavar="OWNER=ENVVAR")
    ap.add_argument("--csv", help="write one row per repo")
    args = ap.parse_args()

    rows, total = [], 0
    for spec in args.owner:
        owner, _, env_name = spec.partition("=")
        repos = list_owner(owner, env_name)
        private = sum(r["visibility"] == "PRIVATE" for r in repos)
        archived = sum(r["isArchived"] for r in repos)
        forks = sum(r["isFork"] for r in repos)
        mb = sum(r["diskUsage"] for r in repos) / 1024
        total += len(repos)
        print(f"{owner}: {len(repos)} repos, private={private}, public={len(repos) - private}, "
              f"archived={archived}, forks={forks}, ~{mb:.0f} MB")
        for r in repos:
            rows.append([r["owner"]["login"], r["name"], r["visibility"].lower(),
                         str(r["isArchived"]).lower(), str(r["isFork"]).lower(),
                         (r.get("pushedAt") or "")[:10], round(r["diskUsage"] / 1024, 1),
                         (r.get("defaultBranchRef") or {}).get("name") or ""])
    print(f"total: {total} repos")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["owner", "repo", "visibility", "archived", "fork", "pushed_at", "size_mb", "default_branch"])
            w.writerows(rows)


if __name__ == "__main__":
    main()
