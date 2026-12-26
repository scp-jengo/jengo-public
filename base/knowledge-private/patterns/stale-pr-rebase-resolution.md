# Stale PR Rebase Resolution Pattern

**Date Created:** 2026-04-17
**Trigger:** `gh pr merge` returns "not mergeable" on a PR that was created weeks ago
**Severity:** MEDIUM — requires manual resolution before merge

## The Problem

When a PR branch hasn't been updated and develop has moved forward, `gh pr merge` fails with "merge commit cannot be cleanly created." The branch needs rebasing onto the latest develop.

## Standard Resolution

```bash
cd /path/to/agent-NNN/seo-god
git fetch origin develop
git rebase origin/develop
# resolve conflicts if any
git push --force-with-lease origin <branch>
gh pr merge <number> --repo <owner>/<repo> --squash --delete-branch
```

## Conflict Resolution Decision Tree

### Frontend conflict — develop has newer component-based approach

**Symptom:** The PR added inline handlers (e.g., `handlePurchaseTokens`, `handleSubscribe`) directly in a page file. Develop now has dedicated components (`TokenPackagesDisplay`, `StripeCheckoutButton`) handling the same flow.

**Decision:** `git rebase --skip` the conflicting frontend commit. The component-based approach supersedes inline handlers.

**Rule:** Before skipping, verify the develop components actually call the correct endpoints and handle the same flow. If they do → skip. If they don't → manually merge the handler logic into the component.

**Example (2026-04-17, PR #384):**
- PR had `handlePurchaseTokens` in `Pricing.tsx` pointing to `/api/subscription/` (wrong endpoint)
- Develop had `StripeCheckoutButton` calling `/api/payment/create-checkout-session` (correct)
- Resolution: skipped all Pricing.tsx commits, kept only `SubscriptionController.cs` backend commit

### Frontend conflict — both add state/sections to the same component

**Symptom:** Two PRs both add state variables or JSX sections to the same file (e.g., `SettingsPage.tsx`).

**Decision:** Keep both. Edit the conflict markers to include all changes from both sides.

**Example (2026-04-17, PR #393 vs develop's multilingual additions):**
```tsx
// WRONG — take only one side:
<<<<<<< HEAD
const [languages, setLanguages] = useState<LanguageInfo[]>([])
=======
const [alertConfigs, setAlertConfigs] = useState<SEOAlertConfig[]>([])
>>>>>>> ...

// CORRECT — keep both:
const [languages, setLanguages] = useState<LanguageInfo[]>([])
const [alertConfigs, setAlertConfigs] = useState<SEOAlertConfig[]>([])
```

### Import-only conflict — duplicate import

**Symptom:** PR adds `import { Link } from 'react-router-dom'` but develop already has `Link` imported on line 2.

**Decision:** Remove the duplicate import line. Keep whichever version has the more complete import set (usually the HEAD line since it was added later).

## Sequential Merge Order for Same-File PRs

When multiple open PRs touch the same file (`App.tsx`, `MainLayout.tsx`, `SettingsPage.tsx`):

1. Merge first PR → develop updates
2. Rebase second PR onto new develop → resolve conflict → push → merge
3. Repeat for each subsequent PR

**Never attempt parallel merges on PRs that touch the same file.**

## Workaround-vs-Root-Cause Pattern

When a PR comment says "fixed 404 by routing to X endpoint", this is a red flag. The correct diagnostic:

1. Find the original 404-returning endpoint
2. Read its implementation — is it actually broken, or is it a config/parameter mismatch?
3. If config → fix the config (do not reroute)
4. If genuinely missing → the reroute may be intentional, but document why

**Example (PR #384):** `handlePurchaseTokens` called `/api/subscription/` because `/api/payment/` returned 404. Root cause: `PaymentController` read wrong config key (`TokenPackages` vs `Stripe:TokenPackages`, fixed by PR #444). The reroute was a workaround that would have silently misbehaved (subscription endpoint ignores `tokenPackageId`, returns `checkoutUrl` not `sessionUrl`).
