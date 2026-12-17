---
title: powershell.exe -File with hand-interpolated quoted args: argument corruption, not RCE
type: pattern
---

# powershell.exe -File with hand-interpolated quoted args: argument corruption, not RCE

When a .NET process launches `powershell.exe -NoProfile -NonInteractive -File script.ps1 -Name "<val>"` through a hand-interpolated `ProcessStartInfo.Arguments` string and an attacker-controlled value breaks out of its quotes with something like `foo" ; New-Item ... #`, the result was reproduced live as NOT code execution: the marker file was never created. The OS-level argument splitting (no shell involved with `UseShellExecute=false`) re-tokenises the string, and powershell's `-File` forwarding binds the leftovers as extra positional arguments to the script. The `;` is never parsed as a statement separator. What does happen is real argument corruption (the `-Name` value was truncated), which could substitute a different type or output path.

Triage rule: check the invocation mode before writing the impact statement.
- `-Command` / `-EncodedCommand`: the string is parsed as script, so real RCE risk.
- `-File` with typed script parameters: corruption or mis-binding, not RCE.
- Spawning `cmd.exe` or a `.bat`/`.cmd` target: real RCE through cmd.exe's own grammar (`&`, `|`, `^`, `%`).

`ProcessStartInfo.ArgumentList` is the correct fix in every case. Confirm severity with a throwaway repro that writes a marker file rather than assuming the exploit mechanics from the vulnerability class name.
