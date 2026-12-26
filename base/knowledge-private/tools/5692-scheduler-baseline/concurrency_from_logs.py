"""Task 5692 - historical agent concurrency from per-agent log files (read-only).
Log header 'Time:' (== filename stamp, UTC) is the END of the session; result JSON in the tail carries duration_ms.
start = end - duration_ms. Sessions without duration_ms: 'Timed out' -> 30 min, otherwise skipped and counted.
"""
import os, re, sys, datetime as dt, collections

LOGDIR = r"C:\deployed\jengo-agi\logs"
pat = re.compile(r"^agent-([0-9a-f]{6})_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})-(\d{2})\.log$")
dur_re = re.compile(rb'"duration_ms":(\d+)')
status_re = re.compile(rb"Status: (\w[\w ]*?) \|")
type_re = re.compile(rb"^Type: (\S+)", re.M)

rows, skipped, timeouts = [], 0, 0
types = collections.Counter()
for f in os.listdir(LOGDIR):
    m = pat.match(f)
    if not m:
        continue
    end = dt.datetime.strptime(f"{m.group(2)} {m.group(3)}:{m.group(4)}:{m.group(5)}", "%Y-%m-%d %H:%M:%S")
    path = os.path.join(LOGDIR, f)
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        head = fh.read(400)
        fh.seek(max(0, size - 6000))
        tail = fh.read()
    sm = status_re.search(head)
    tm = type_re.search(head)
    status = sm.group(1).decode() if sm else "?"
    wtype = tm.group(1).decode() if tm else "?"
    dm = dur_re.findall(tail)
    if dm:
        minutes = int(dm[-1]) / 60000.0
    elif b"Timed out" in head or b"Timed out" in tail:
        minutes = 30.0
        timeouts += 1
    else:
        skipped += 1
        continue
    start = end - dt.timedelta(minutes=minutes)
    rows.append((start, end, m.group(1), status, wtype, minutes))
    types[wtype] += 1
rows.sort()
print("sessions:", len(rows), "skipped(no duration):", skipped, "timeouts(30m assumed):", timeouts)
print("range:", rows[0][0], "->", rows[-1][1])
print("work types:", dict(types))

by_day = collections.defaultdict(list)
for s, e, a, st, wt, mins in rows:
    by_day[e.date()].append(mins)
print("\nday(end)   sessions  agent-min  median-min  p90-min")
for d in sorted(by_day):
    durs = sorted(by_day[d])
    print(d, f"{len(durs):8d} {sum(durs):10.0f} {durs[len(durs)//2]:10.1f} {durs[int(len(durs)*0.9)]:8.1f}")

N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
end_all = max(e for _, e, *_ in rows).replace(second=0, microsecond=0)
t0 = (end_all - dt.timedelta(days=N)).replace(hour=0, minute=0)
events = []
for s, e, *_ in rows:
    if e < t0:
        continue
    events.append((max(s, t0), +1))
    events.append((e, -1))
events.sort()

def histogram(lo, hi):
    hist = collections.Counter()
    cur = 0
    i = 0
    # fast-forward state to lo
    while i < len(events) and events[i][0] < lo:
        cur += events[i][1]
        i += 1
    t = lo
    while t < hi:
        nxt = t + dt.timedelta(minutes=1)
        while i < len(events) and events[i][0] < nxt:
            cur += events[i][1]
            i += 1
        hist[cur] += 1
        t = nxt
    return hist

def report(title, hist):
    total = sum(hist.values())
    print(f"\n{title} ({total} min)")
    buckets = collections.Counter()
    for k, v in hist.items():
        buckets[min(k, 8)] += v
    for k in sorted(buckets):
        lab = f"{k}" if k < 8 else "8+"
        print(f"  {lab:>2} agents: {buckets[k]:6d} min  {100*buckets[k]/total:5.1f}%")
    mean = sum(k * v for k, v in hist.items()) / total
    le1 = sum(v for k, v in hist.items() if k <= 1)
    print(f"  mean {mean:.2f}  max {max(hist)}  <=1 agent: {100*le1/total:.1f}% of minutes")

report(f"last {N}d", histogram(t0, end_all))
# per-day mean
print("\nper-day mean concurrency / share of minutes at <=1 agent")
d = t0
while d < end_all:
    h = histogram(d, min(d + dt.timedelta(days=1), end_all))
    tot = sum(h.values())
    if tot:
        print(d.date(), f"mean {sum(k*v for k,v in h.items())/tot:5.2f}  <=1: {100*sum(v for k,v in h.items() if k<=1)/tot:5.1f}%  max {max(h)}")
    d += dt.timedelta(days=1)
