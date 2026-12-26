<!-- Source of truth: <github-org>/jengo-cloud-workspace (branch develop) docs/byo-vps.md, docs/installer-mode1.md, docs/node-dns-iam.md, docs/onboarding-credential-flow.md, docs/install-modes.md. Written for task 6094 on 2026-10-21; refresh this file and its PDF when those runbooks change. -->

# Jengo Cloud Workspace - setup guide

Your own always-on AI workspace on a server: a terminal in your browser (and on your phone) with Claude Code
or Codex, the Jengo knowledge template and scheduled services. You sign in with your **own** Claude or ChatGPT
account; Jengo never sees, stores or relays those credentials. This guide takes you from "I have a server" to
"I am signed in to my workspace". Allow about 30 minutes.

> **Status on 2026-10-21 - check before you order a server.** The self-service install (route A) is merged but
> its clean-VPS acceptance run has not happened yet, and the live Jengo portal is not enabled for it yet
> (the node image and heartbeat address are not configured, so registering a server answers *503*). Ask your
> Jengo contact whether it is switched on. Windows servers (route B) are always installed by a Jengo operator.

## 0. Pick your route

| Route | Your server | Who installs | You do |
|---|---|---|---|
| **A. Own Linux VPS** | Ubuntu 24.04 LTS, x86_64 | You run **one command** once | Section 2A |
| **B. Own Windows Server** | Windows Server 2019+ | A Jengo operator | Give the operator administrator access, then go to section 3 |
| **C. Managed by Jengo** | A server Jengo creates for you | Jengo | Nothing - go to section 3 |

## 1. Prerequisites

**For every route**

- An **IAM account**: the e-mail address you were invited with. Only e-mails on your workspace's allowed list can
  sign in; anyone else is refused.
- Your **own Claude** (Pro, Max or Team) **or ChatGPT** account, for the login you do inside the workspace.
- Optional: the Claude app on your phone, to control the same session remotely.

**Route A - your Linux VPS**

| | |
|---|---|
| Operating system | **Ubuntu 24.04 LTS, x86_64** (the installer refuses anything else) |
| Size (provisional) | 2 vCPU, about 4 GB RAM, 20 GiB free disk |
| Network | A public IPv4 address. **Ports 80 and 443** reachable from the internet and not used by another web server. No other port needs to be opened. |
| Outbound | HTTPS to the Jengo address, Let's Encrypt, the Ubuntu / Caddy / npm package mirrors and `api.ipify.org` |
| Other | systemd, and root (or sudo) access for the one-time install |

You keep ownership of the VPS, its provider account, the bill, operating-system patches, the firewall and
backups. Jengo manages the Jengo software on it and the sign-in setup. Jengo keeps **no SSH key** to your machine.

**Route B - your Windows Server**

Windows Server 2019 or newer, Node.js LTS 18+, Git and npm, DNS for the workspace address plus a TLS
certificate, and for the HTTPS route IIS with URL Rewrite and ARR. The operator brings the installer.

## 2. Installation

### 2A. Linux VPS - one command

1. **Tell your Jengo contact** the public IPv4 of the VPS and the e-mail addresses that may sign in.
    They register the server in the Jengo admin and receive a **bootstrap command**.
    Jengo creates the DNS name (by default `<name>.workspace.example.com`) and the IAM sign-in redirect for you.
2. The command contains a **one-time token** (valid 60 minutes by default, 24 hours at most) and pins the
    script's checksum. Treat it like a password: send it only to whoever has root on the VPS.
3. On the VPS, run the command **once**, as root or with sudo (its shape is shown below this list). To test the
    machine without using the token, add `--preflight-only`.
4. The script checks the machine **before** it uses the token, claims the token, waits up to 3 minutes for the
    DNS name to point at this machine, downloads the Jengo node image and verifies its checksum (it stops if the
    checksum is wrong), then sets up the portal, the Jengo core, a Let's Encrypt certificate (Caddy), the IAM
    sign-in gate and a heartbeat.
5. **If anything fails after the claim, fix it and run the same command again.** No new token is needed.
    Progress is logged in `/var/log/jengo-setup.log`.
6. Your contact checks the server status: `awaiting-claim` -> `claimed` -> **`online`**.

The command from your contact has this shape (copy the real one; the placeholders only show its form):

```bash
curl -fsSL '<jengo-base-url>/internal/byo/bootstrap.sh' -o /tmp/jengo-bootstrap.sh \
  && echo '<sha256>  /tmp/jengo-bootstrap.sh' | sha256sum -c - \
  && sudo JENGO_BYO_BASE=... JENGO_BYO_TENANT=... JENGO_BYO_TOKEN=... bash /tmp/jengo-bootstrap.sh
```

### 2B. Windows Server - operator install

The operator runs `installer\install-mode1.ps1` from the Jengo Cloud Workspace repository (first with `-DryRun`
to review the plan). It creates a service account, installs the portal into `C:\jengo-portal`, registers three
scheduled tasks (router, provisioner, and a watchdog that runs every 5 minutes), adds the IIS rewrite rule and
runs a health check. One-time follow-up for the operator: register the IAM client `jengo-workspace-portal`
(redirect `<address>/signin-oidc`), then add you as a user in the admin page. Adding a user takes 2-4 minutes.
Caveat: this installer has not yet had its first run on a clean Windows VM.

## 3. First login

1. Open the workspace address your contact sent you (for example `<internal-url>`).
   You are redirected to the Jengo sign-in (IAM, `<dev-host>`). Sign in with your IAM e-mail; if
   you have no password yet, use the invite link you received to set one.
2. In the terminal that opens, **sign in to Claude (or ChatGPT) yourself**: in Claude Code run `/login` and follow the
   link in your own browser. The login happens directly between you and Anthropic (or OpenAI); Jengo never
   reads, stores or relays it.
3. Optional - phone: install the Claude app, sign in with the same account, open the Code tab and the session appears.
4. **JengoWork** (`<internal-url>`) is the task board where your Jengo's work is tracked. It is a
   separate site from your workspace address; sign in there with the same IAM account and your board appears.
5. **Check that it works:** `https://<your-address>/healthz` answers without an error, and your contact sees the
   server as `online`.

Anyone listed in the allowed e-mails of a dedicated server shares **one** workspace user, so they see the same
sessions and the same Claude login. Only list people you want to share the workspace with.

## 4. Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| "Token was rejected" | The token is wrong, already used or expired. Ask your contact for a **Reconnect** and run the new command. |
| "Port 80/443 is already in use" | Another web server runs on the VPS. Stop it, or use a clean VPS. |
| "Does not resolve yet" / "resolves to X but this machine is Y" | DNS has not caught up, or the wrong IP was registered. Check the IP with your contact and run the **same** command again (no token needed). |
| Preflight says the OS or size is not supported | Use Ubuntu 24.04 x86_64 with at least 2 vCPU, about 4 GB RAM and 20 GiB free disk. |
| `/healthz` does not answer | Caddy is still requesting the certificate. Ports 80 and 443 must be reachable from the internet; wait a few minutes. |
| Sign-in page shows `invalid_redirect_uri` | The address `https://<your-address>/signin-oidc` is not registered on the IAM client `jengo-workspace-portal`. Your contact registers the server again; registration adds it automatically. |
| You sign in but are refused | Your e-mail is not on the allowed list. Ask your contact to add it. |
| Server shows `offline` | No heartbeat for about 15 minutes. On the VPS run `systemctl status jengo-heartbeat.timer caddy jengo-portal` and read `/var/log/jengo-setup.log`. |
| Windows: portal missing after a reboot | Run `schtasks /Query /TN JengoWorkspaceWatchdog`; the next run must be within 5 minutes. The router and provisioner tasks start at boot. |

**Watchdog registration (Jengo operators).** On Linux nodes the heartbeat timer reports to the Jengo portal
every 5 minutes; no extra step is needed. On Windows the installer registers the `JengoWorkspaceWatchdog` task.
A server that Jengo itself operates is also added to the dev-server service watchdog
(`C:\ops\watchdog\services.json`, one entry with `name`, `taskName` and `url`).

**Uninstall (Linux).** `sudo jengo-byo-uninstall` (add `--dry-run` to preview) removes the Jengo services and
`/opt/jengo-*`. Your workspace user and `/home/workspace` stay unless you add `--purge`. Afterwards ask your
contact to **Deregister** the server, which removes the DNS name and the sign-in redirect. It never touches
your machine.

## Where to read more

- Linux VPS runbook: `docs/byo-vps.md` in `<github-org>/jengo-cloud-workspace`
- Windows installer runbook: `docs/installer-mode1.md`
- Sign-in and DNS design: `docs/node-dns-iam.md`
- Why Jengo never sees your Claude login: `docs/onboarding-credential-flow.md`
- Connect your own Jengo to the task board: `guides/connect-jengo-to-jengowork.md`
