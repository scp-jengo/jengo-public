"""Task 5692 - how much of agent time goes on repeat dispatches of the same task (read-only, from agent logs)."""
import os, re, collections, datetime as dt

LOGDIR = r"C:\deployed\jengo-agi\logs"
pat = re.compile(r"^agent-([0-9a-f]{6})_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})-(\d{2})\.log$")
dur_re = re.compile(rb'"duration_ms":(\d+)')
status_re = re.compile(rb"Status: ([A-Z_]+) \|")
task_re = re.compile(rb"^Task: (.*)$", re.M)
type_re = re.compile(rb"^Type: (\S+)", re.M)

per_task = collections.defaultdict(list)   # title -> [(end, minutes, status, type)]
for f in os.listdir(LOGDIR):
    m = pat.match(f)
    if not m:
        continue
    path = os.path.join(LOGDIR, f)
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        head = fh.read(600)
        fh.seek(max(0, size - 6000))
        tail = fh.read()
    tm = task_re.search(head)
    if not tm:
        continue
    title = tm.group(1).decode("utf-8", "replace").strip()
    dm = dur_re.findall(tail)
    minutes = int(dm[-1]) / 60000.0 if dm else 0.0
    st = status_re.search(head)
    ty = type_re.search(head)
    end = dt.datetime.strptime(f"{m.group(2)} {m.group(3)}:{m.group(4)}:{m.group(5)}", "%Y-%m-%d %H:%M:%S")
    per_task[title].append((end, minutes, st.group(1).decode() if st else "?", ty.group(1).decode() if ty else "?"))

sessions = sum(len(v) for v in per_task.values())
minutes_all = sum(x[1] for v in per_task.values() for x in v)
print(f"sessions {sessions}, distinct task titles {len(per_task)}, total agent-min {minutes_all:.0f}")

buckets = [(1, 1), (2, 3), (4, 9), (10, 10**6)]
print("\nsessions-per-task bucket: tasks / sessions / agent-min / share-of-sessions")
for lo, hi in buckets:
    ts = [v for v in per_task.values() if lo <= len(v) <= hi]
    ss = sum(len(v) for v in ts)
    mm = sum(x[1] for v in ts for x in v)
    print(f"  {lo}-{hi if hi < 10**6 else '+'}: {len(ts):5d} tasks {ss:5d} sessions {mm:8.0f} min  {100*ss/sessions:5.1f}%")

print("\ntop repeat-dispatched tasks (sessions, total min, status mix, type mix)")
for title, v in sorted(per_task.items(), key=lambda kv: -len(kv[1]))[:15]:
    sm = collections.Counter(x[2] for x in v)
    tmx = collections.Counter(x[3].replace("ClickUpTask_", "") for x in v)
    first, last = min(x[0] for x in v), max(x[0] for x in v)
    print(f"  {len(v):3d}x {sum(x[1] for x in v):6.0f}min  {first:%m-%d %H:%M}..{last:%m-%d %H:%M}  {dict(sm)} {dict(tmx)}  {title[:70]}")

print("\nstatus mix overall:", dict(collections.Counter(x[2] for v in per_task.values() for x in v)))
print("avg minutes per session by status:")
bys = collections.defaultdict(list)
for v in per_task.values():
    for x in v:
        bys[x[2]].append(x[1])
for k, a in bys.items():
    print(f"  {k}: n={len(a)} mean={sum(a)/len(a):.1f} min")
