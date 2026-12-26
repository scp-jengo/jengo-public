---
title: Claude Code Session Recovery — Killed Sessions Are Not Lost
source: Operational discovery — 2026-04-18 session after Windows forced reboot
type: operational-reference
date_integrated: 2026-04-18
tags: [claude-code, sessions, recovery, jsonl, windows]
relevance_to_jengo: Every Jengo session produces a .jsonl file. Forced reboots, crashes, or accidental terminal closures do NOT destroy session history. This is the recovery playbook.
---

# Claude Code Session Recovery

## Core Claim

When a Claude Code session is killed (reboot, crash, terminal close), **the conversation is not lost**. All messages are persisted to a `.jsonl` file on disk during the session. The running context is gone, but the full history survives.

## Where Sessions Are Stored

```
~/.claude/projects/<working-directory-slug>/<session-uuid>.jsonl
```

For `C:\Users\<user>` sessions:
```
C:\Users\<user>\.claude\projects\C--Users-marti\<uuid>.jsonl
```

## Listing Sessions — Ordered by Last Message

```bash
for f in ~/.claude/projects/C--Users-marti/*.jsonl; do
  id=$(basename "$f" .jsonl)
  # Get last timestamp from file tail
  last_ts=$(tail -c 500 "$f" | node -e "
const chunks = [];
process.stdin.on('data', d => chunks.push(d));
process.stdin.on('end', () => {
  const lines = chunks.join('').trim().split('\n');
  for (let i = lines.length-1; i >= 0; i--) {
    try {
      const d = JSON.parse(lines[i]);
      if (d.timestamp) { process.stdout.write(d.timestamp); break; }
    } catch(e) {}
  }
});" 2>/dev/null)
  echo "$last_ts | $id"
done | sort -r
```

## Extracting First User Message (Session Identification)

```bash
grep '"type":"user"' <session>.jsonl | head -1 | node -e "
const chunks = [];
process.stdin.on('data', d => chunks.push(d));
process.stdin.on('end', () => {
  const lines = chunks.join('').trim().split('\n');
  lines.forEach((line, i) => {
    try {
      const d = JSON.parse(line);
      const c = d.message?.content;
      let text = '';
      if (typeof c === 'string') text = c;
      else if (Array.isArray(c)) text = (c.find(x => x.type==='text')?.text || '');
      if (text.trim()) console.log(text.slice(0,200).replace(/\n/g,' '));
    } catch(e) {}
  });
});"
```

## JSONL Message Format

Each line is a JSON object. User messages look like:

```json
{
  "type": "user",
  "message": {
    "role": "user",
    "content": "message text here"
  },
  "timestamp": "2026-04-14T09:24:22.921Z",
  "uuid": "...",
  "sessionId": "..."
}
```

Assistant messages have `"type": "assistant"` and `"message": {"role": "assistant", "content": [...]}`.

## Resuming a Session

```bash
claude --resume <session-uuid>
```

This reloads the full conversation history and continues from where it left off.

## Reconstructing Context Without Resuming

If the session is too old or too large to resume cleanly, read the `.jsonl` directly and reconstruct context by:
1. Extracting all user messages (first messages identify what each session was about)
2. Extracting all assistant messages for the key decisions/outputs
3. Opening a new session and summarizing what was done, then continuing

## Bulk Session Identification (all user messages, ordered by last activity)

```bash
for f in ~/.claude/projects/C--Users-marti/*.jsonl; do
  id=$(basename "$f" .jsonl)
  date=$(stat -c "%y" "$f" | cut -d'.' -f1)
  size=$(du -sh "$f" | cut -f1)
  first=$(grep '"type":"user"' "$f" 2>/dev/null | head -1 | node -e "
const chunks = [];
process.stdin.on('data', d => chunks.push(d));
process.stdin.on('end', () => {
  const lines = chunks.join('').trim().split('\n');
  lines.forEach((line, i) => {
    try {
      const d = JSON.parse(line);
      const c = d.message?.content;
      let text = '';
      if (typeof c === 'string') text = c;
      else if (Array.isArray(c)) text = (c.find(x => x.type==='text')?.text || '');
      if (text.trim()) console.log(text.slice(0,130).replace(/\n/g,' '));
    } catch(e) {}
  });
});" 2>/dev/null)
  echo "$date | $size | $first"
done | sort -r
```

## Key Facts

- Sessions are written **during** the conversation, not at the end — a mid-session crash still preserves everything up to that point
- File size is a rough proxy for session depth: 25M = very long, 64K = short
- Multiple project directories exist under `~/.claude/projects/` — one per working directory
- `--resume` works across reboots as long as the `.jsonl` file exists
