---
name: powershell-file-mode-argument-injection-is-corruption-not-rce-4561
description: powershell.exe -File invocations with hand-interpolated quoted args are exploitable as argument corruption, not full RCE via semicolon injection like -Command mode
metadata:
  type: project
---

Confirmed live (a desktop-app scaffolding service): when a .NET process
launches `powershell.exe -NoProfile -NonInteractive -File <script.ps1> -Type "<val>" -Name "<val>"`
via a hand-interpolated `ProcessStartInfo.Arguments` string (not `ArgumentList`), and an
attacker-controlled value breaks out of its quoted boundary with a payload like
`foo" ; New-Item -Path "...\marker.txt" -ItemType File | Out-Null #`, the result is NOT
arbitrary code execution — reproduced live, the marker file was never created. What actually
happens: Windows' CommandLineToArgvW-style splitting (used by `Process.Start` when
`UseShellExecute=false`, no shell involved) re-tokenizes the whole string by whitespace/quote
rules and hands the resulting argv straight to the new powershell.exe process; that process's
own `-File` argument-forwarding then binds whatever came after the broken quote as literal,
unbound extra positional arguments to the script (silently ignored by a script with no
`$args`/strict-mode binding) — not as new PowerShell statements. The `;` is never interpreted
as a statement separator because no shell or `-Command`-mode parser ever sees the raw string as
script text. Empirically: `-Name` ended up truncated to `foo` (the corrupted/wrong value), which
is real, security-relevant argument corruption (a different starter type or output path could be
substituted), but it is a narrower vulnerability class than the "RCE via injected shell command"
framing that a first read of "argument injection" suggests. `-Command` mode (where the whole
string IS parsed as PowerShell script) would behave completely differently and likely allow true
RCE with the same payload shape — this distinction matters when triaging a security finding: check
which invocation mode (`-File` vs `-Command`) the vulnerable code actually uses before assuming
the worst-case impact.

**Why:** Confirmed by live reproduction (a throwaway PowerShell script writing a marker file) of
both the pre-fix vulnerable interpolation pattern and the post-fix `ProcessStartInfo.ArgumentList`
fix, using the exact real invocation shape of the scaffolding call. Both cases: exit 0,
no marker created — but the OLD code showed `$Name` truncated/corrupted (`foo` instead of the full
value), while the NEW code correctly preserved the full malicious string as one literal argument
value inside `$Name`. This matches the task's own conservative framing ("inject or corrupt adjacent
... arguments," not "achieve code execution") and is a different vulnerability shape from the
[[windows-cmdexe-argv-injection-via-node-pty-2990]] finding, which is real RCE — that one is
specifically about spawning `cmd.exe` (or a `.bat`/`.cmd` target Windows routes through cmd.exe),
where cmd.exe's OWN separate re-parsing grammar for `&`, `|`, `<`, `>`, `^`, `%` genuinely does
support command chaining. `powershell.exe -File` is not cmd.exe and does not have that grammar.

**How to apply:** When reviewing or triaging a "PowerShell/process argument injection" finding,
check the actual invocation mode before writing the impact statement: `-Command`/`-EncodedCommand`
(string is parsed as script — real RCE risk) vs `-File` with typed script parameters (string is
just forwarded as extra argv tokens — corruption/mis-binding risk, not RCE) vs spawning `cmd.exe`
directly or a `.bat`/`.cmd` target (real RCE via cmd.exe's own grammar, see
[[windows-cmdexe-argv-injection-via-node-pty-2990]]). `ProcessStartInfo.ArgumentList` is the
correct fix for all three shapes regardless of which one applies — the point here is only about
correctly scoping the severity/exploitability language in a finding or fix description, and about
using a live throwaway repro (a script writing a marker file) rather than assuming the exploit
mechanics from the vulnerability class name alone.
