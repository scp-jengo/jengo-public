"""Request temporary (24h) SSH access to the production server.

Generates a fresh ed25519 keypair locally (private key never leaves this
machine), submits the public key for approval, waits for the owner's phone
approval, then prints the ready-to-use ssh command.

Usage:
    python request_prod_access.py --reason "deploy taskmanager fix"
    python request_prod_access.py --reason "..." --user jengo
Token resolution: --token > PROD_ACCESS_TOKEN env > token.txt next to script.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime

import requests

BASE_URL = os.environ.get("PROD_ACCESS_URL", "https://prod-access.example.com/prod-access")


def get_token(args):
    if args.token:
        return args.token
    if os.environ.get("PROD_ACCESS_TOKEN"):
        return os.environ["PROD_ACCESS_TOKEN"]
    tf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.txt")
    if os.path.exists(tf):
        return open(tf).read().strip()
    sys.exit("No request token: pass --token, set PROD_ACCESS_TOKEN, or create token.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", required=True, help="why you need prod access")
    ap.add_argument("--user", default=os.environ.get("USERNAME", "unknown"))
    ap.add_argument("--token", default=None)
    ap.add_argument("--base", default=BASE_URL)
    ap.add_argument("--timeout", type=int, default=600, help="seconds to wait for approval")
    args = ap.parse_args()

    token = get_token(args)

    ssh_dir = os.path.join(os.path.expanduser("~"), ".ssh")
    os.makedirs(ssh_dir, exist_ok=True)
    key_path = os.path.join(ssh_dir, f"jit-prod-{datetime.now():%Y%m%d-%H%M%S}")
    subprocess.run(
        ["ssh-keygen", "-t", "ed25519", "-f", key_path, "-N", "", "-C", "jit"],
        check=True, capture_output=True,
    )
    pubkey = open(key_path + ".pub").read().strip()
    print(f"Keypair generated: {key_path}")

    r = requests.post(
        f"{args.base}/api/request",
        json={"token": token, "user": args.user, "reason": args.reason, "pubkey": pubkey},
        timeout=15,
    )
    if r.status_code != 200:
        sys.exit(f"Request failed: {r.status_code} {r.text[:300]}")
    req_id = r.json()["id"]
    print(f"Request {req_id} sent — waiting for approval on the owner's phone...")

    deadline = time.time() + args.timeout
    while time.time() < deadline:
        time.sleep(5)
        s = requests.get(f"{args.base}/api/status/{req_id}", timeout=15).json()
        st = s.get("status")
        if st == "approved":
            print(f"\n✅ APPROVED — valid until {s['expires']}")
            print(f"\n    ssh -i {key_path} {s['user']}@{s['host']}\n")
            return
        if st in ("denied", "timeout"):
            os.remove(key_path)
            os.remove(key_path + ".pub")
            sys.exit(f"\n❌ Request {st}")
        print(f"  ... {st} ({datetime.now():%H:%M:%S})")
    sys.exit("\n⏱ Gave up waiting (request may still be pending)")


if __name__ == "__main__":
    main()
