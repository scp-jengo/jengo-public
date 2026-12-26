"""Task 5692 - estimate time spent at effectiveMax=1 after each process start (startup gate), from log files.
Process start ~ seo_*.log stamp (written at service start). Gate lifts when the first task session ends with !IsRateLimited
(approximated: first agent log after start whose status != RATE_LIMITED; filename stamp == session end)."""
import os, re, datetime as dt

LOGDIR = r"C:\deployed\jengo-agi\logs"
seo = re.compile(r"^seo_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})-(\d{2})\.log$")
ag = re.compile(r"^agent-([0-9a-f]{6})_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})-(\d{2})\.log$")
status_re = re.compile(rb"Status: ([A-Z_]+) \|")
starts, ends = [], []
for f in os.listdir(LOGDIR):
    m = seo.match(f)
    if m:
        starts.append(dt.datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4)}", "%Y-%m-%d %H:%M:%S"))
    m = ag.match(f)
    if m:
        with open(os.path.join(LOGDIR, f), "rb") as fh:
            st = status_re.search(fh.read(300))
        ends.append((dt.datetime.strptime(f"{m.group(2)} {m.group(3)}:{m.group(4)}:{m.group(5)}", "%Y-%m-%d %H:%M:%S"), st.group(1).decode() if st else "?"))
starts.sort(); ends.sort()
print("process starts:", len(starts), starts[0], "->", starts[-1])
span_h = (ends[-1][0] - starts[0]).total_seconds() / 3600
tot = 0.0
gaps = []
for i, s in enumerate(starts):
    nxt = starts[i + 1] if i + 1 < len(starts) else None
    first = next((e for e, st in ends if e > s and st != "RATE_LIMITED"), None)
    if first is None or (nxt and first > nxt):
        gaps.append((s, None))   # next restart came before any session finished -> gate never lifted this run
        continue
    gaps.append((s, (first - s).total_seconds() / 60))
lifted = [g for _, g in gaps if g is not None]
never = sum(1 for _, g in gaps if g is None)
print(f"gate lifted in {len(lifted)} runs, never lifted before next restart in {never} runs")
if lifted:
    lifted.sort()
    print(f"minutes at effectiveMax=1: sum {sum(lifted):.0f}  median {lifted[len(lifted)//2]:.1f}  p90 {lifted[int(len(lifted)*0.9)]:.1f}  max {lifted[-1]:.1f}")
print(f"span {span_h:.0f} h -> exposure ~{100*sum(lifted)/60/span_h:.1f}% of wall time (lower bound: excludes runs where gate never lifted)")
for s, g in gaps[-12:]:
    print(" ", s, "never lifted before next restart" if g is None else f"{g:.1f} min")
