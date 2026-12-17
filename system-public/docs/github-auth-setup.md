# GitHub Authentication Setup

**Required for:** Pushing to a GitHub organization repository that uses a different account than your personal one.

---

## Account Structure

If this repository (or your fork of it) lives under a shared GitHub organization, pushing to it may need a different GitHub account than your personal one.

| Repository | Org | GitHub Account Required |
|---|---|---|
| `<public-base-repo>` | `<your-org>` | the organization's account |

Your private repos use your own GitHub account, not the organization's.

---

## Setup (First Time)

```bash
# Add the organization account
gh auth login --hostname github.com

# Verify both accounts are active
gh auth status

# Switch to the organization account before pushing
gh auth switch --user <your-org>

# Ensure git uses gh credentials
gh auth setup-git
```

---

## Push Pattern (Every Time)

```bash
# 1. Switch to correct account
gh auth switch --user <your-org>

# 2. Push
git push

# 3. Switch back to your default immediately
gh auth switch --user YOUR_ACCOUNT
```

**Why step 3:** Account stays active for the entire session. If you forget to switch back, subsequent pushes to your own repos will fail with "Repository not found" — which means "wrong account" not "repo doesn't exist."

---

## Diagnosing "Repository not found" on push

This error has two causes:

1. **Repo genuinely doesn't exist** — verify with `gh api repos/OWNER/NAME` under the correct account
2. **Wrong account active** — run `gh auth status`, switch to correct account, retry

**Never** assume the repo doesn't exist based on a push error alone. Private repos are invisible to the wrong account.

---

## Contributing Back

If you've improved the public layer and want to contribute:
1. Fork the relevant repo under your account
2. Make changes on a feature branch
3. Open a PR against `<your-org>/<base>-{layer}`

Follow the contribution guidelines of the repository you are contributing to.
