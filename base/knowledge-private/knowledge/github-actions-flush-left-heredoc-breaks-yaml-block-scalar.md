---
title: A flush-left multi-line bash string inside an indented `run: |` block is invalid YAML, not just ugly
source: task 869cfp2ur (datadrivenai, ClickUp Sync GitHub Actions workflow), 2026-07-22
type: discovery
date_integrated: 2026-07-22
tags: [github-actions, yaml, ci-cd, code-review, bash]
relevance_to_jengo: Jengo repeatedly writes and reviews GitHub Actions workflow YAML across every repo it touches. This is a concrete, previously-undetected parse failure that survived 3 separate PRs and 8+ review comments without anyone (human or agent) catching it.
---

# Flush-left heredoc-style bash strings silently break YAML block scalars

## Core Claims

1. A YAML literal block scalar (`run: |`) establishes its indentation level from its first non-blank content line. Every subsequent non-blank line must be indented at least that much or the scalar ends early and the parser falls back to treating the line as a new mapping key.
2. Writing a bash multi-line string like `COMMENT_TEXT="Header\n\nField: $x\nField2: $y"` as an actual flush-left multi-line literal (no leading spaces on the continuation lines) inside an indented `run: |` block is exactly this failure mode — it looks like ordinary bash to a human skimming the diff, but breaks YAML parsing.
3. This is invisible in normal code review: reviewers read the file as "bash with a multi-line string," not as "YAML containing bash," so nobody re-derives the indentation rule from the YAML side.
4. Three separate PRs (#25, #31, #32) in the same repo all carried this exact bug (inherited via copy/reuse of the same `COMMENT_TEXT=` block) across 4+ months of review cycles, and none of the ~8 review comments on the task caught it — every review focused on the bash/security content (injection, subshell scoping, wrong endpoint), never on whether the file was parseable YAML at all.
5. A GitHub Actions workflow with invalid YAML doesn't run partially or with a warning — it fails to schedule/parse entirely. Every review comment claiming "PR #25 is ready to merge" or "all 5 issues fixed" was therefore unverifiable by inspection alone; nobody had actually loaded the file through a YAML parser.

## Key Concepts

- **YAML block scalar indentation rule**: for `|` (literal) and `>` (folded) styles, the indicator's indentation is inferred from the first non-empty line; blank lines are exempt from the check, but non-blank lines with less indentation terminate the scalar.
- **"Bash inside YAML" review blind spot**: reviewers (and agents) pattern-match the `run:` block's *content* as a shell script and review it as shell, without re-checking that the whole thing is still valid YAML once assembled.

## Architecture / Mechanism

```yaml
      - name: Post Comment
        run: |
          TASK_IDS='...'

          COMMENT_TEXT="PR Merged

PR #$NUMBER: $TITLE     # <-- flush-left; YAML sees this as ending the block scalar
...
```
`python -c "import yaml; yaml.safe_load(open('file.yml'))"` throws `ScannerError: could not find expected ':'` at the flush-left line. `bash -n` on the extracted script text (with GH `${{ }}` expressions stubbed) does NOT catch this — the bug is in the YAML layer wrapping the bash, not the bash itself, so bash-only linting is blind to it.

## Implications for Jengo

- **When authoring or reviewing any GitHub Actions `run: |` block containing a multi-line bash string literal, always keep every continuation line indented to at least the block's base indentation.** The safer pattern is to avoid the flush-left heredoc entirely: build multi-line strings with `printf 'line1\nline2\n...' "$arg1" "$arg2"` on a single logical line, which sidesteps the YAML indentation trap altogether and is also easier to keep injection-safe (arguments passed positionally, not string-interpolated).
- **Before approving/merging any GitHub Actions workflow change, run it through an actual YAML parser** (`python -c "import yaml; yaml.safe_load(open(f))"` is sufficient and always available; `actionlint`/`shellcheck` add more but weren't installed in this environment) — do not rely on reading the diff. A file can look perfectly correct as bash and still be unparseable YAML.
- **Bash syntax checking (`bash -n`) is necessary but not sufficient for `run:` block review** — it validates the shell content in isolation but cannot see the YAML structural failure that happens one layer up. Both checks are needed, and neither substitutes for the other.
- **A "PR ready to merge" claim in review comments is not evidence the file is valid** — this task had 8+ comments over 4 months confidently discussing PR #25's remaining issues without anyone noticing the file couldn't be parsed at all. Direct verification (parse it, run it) beats reading prior review conclusions.

## Connections to Existing Knowledge

- Related to the general "consolidation PR silently drops a feature the branches it merges each had" pattern also found in this same task (see reflection log entry 2026-07-22): PR #32 combined #25 and #31 correctly on the security axis but dropped #25's error-notification step entirely, and nobody diffed the combined result against both source PRs' feature lists before treating #32 as the fix.

## Actionable Takeaways

- Default to `printf` over flush-left multi-line string literals when building multi-line text inside any `run:` block, in any repo.
- Add a YAML-parse check as a standard verification step (not just `bash -n`) whenever touching `.github/workflows/*.yml`, and state that check explicitly in the PR/ClickUp verification evidence line.
- When a "combining" or "consolidating" PR is found (superseding two conflicting prior PRs), diff its output against **every** named feature/requirement from **both** source PRs before treating it as the fix — a combination can be locally correct on the axis it was built to fix while silently regressing an unrelated feature neither side was checking.
