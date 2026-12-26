"""Task 5692 - read-only snapshot of what the JengoWork poller sees per board, vs cooldown cache.
Mirrors JengoWorkMonitor.PollForNewTasksAsync (list/{id}/task?statuses[]=...) + PollForWorkAsync filters that are visible in the API payload.
"""
import json, subprocess, urllib.request, urllib.parse, datetime as dt, collections, sys

key = subprocess.check_output(
    [sys.executable, "-I", r"<jengo-root>\jengo-system-private\tools\vault-api.py", "get", "taskmanager"]
).decode().strip()

def api(path):
    req = urllib.request.Request("<internal-url>" + path, headers={"Authorization": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

cfg = json.load(open(r"C:\deployed\jengo-agi\project-configuration.json", encoding="utf-8"))
projects = [p for p in cfg["Projects"] if p.get("Enabled") and p.get("UsesJengoWork") and p.get("JengoWorkListId")]
print("enabled JengoWork boards:", len(projects))

try:
    cd = json.load(open(r"C:\deployed\jengo-agi\task-cooldowns.json", encoding="utf-8"))
except Exception as e:
    cd = {}
    print("cooldown file unreadable:", e)
now = dt.datetime.utcnow()
BACKOFF = [30, 60, 120, 240, 480]

def in_cooldown(tid, status):
    e = cd.get(tid)
    if not e:
        return False
    ts = e.get("Timestamp") or e.get("timestamp")
    st = (e.get("Status") or e.get("status") or "").lower()
    rc = e.get("RetryCount") if "RetryCount" in e else e.get("retryCount", 0)
    if st and status and st != status.lower():
        return False  # status changed -> cooldown resets
    try:
        t = dt.datetime.fromisoformat(ts.replace("Z", "")).replace(tzinfo=None)
    except Exception:
        return False
    return (now - t).total_seconds() / 60 < BACKOFF[min(rc or 0, 4)]

total = collections.Counter()
remain = collections.Counter()
silent = collections.Counter()
print(f"\n{'board':>5} {'name':34} {'prio':>4} " + " ".join(f"{s:>8}" for s in ("backlog", "todo", "review")) + "  assigned  cooldown  net-eligible")
rows = []
for p in sorted(projects, key=lambda p: int(p["JengoWorkListId"]) if str(p["JengoWorkListId"]).isdigit() else 0):
    lid = p["JengoWorkListId"]
    stat = [s for s in p.get("MonitoredStatuses", []) if s.lower() not in ("testing", "refined", "acceptance", "done")]
    cnt, assigned, cool, elig = {}, 0, 0, 0
    for s in stat:
        try:
            d = api(f"list/{lid}/task?statuses[]={urllib.parse.quote(s)}&order_by=updated&reverse=true")
        except Exception as e:
            cnt[s] = f"ERR"
            continue
        ts = d.get("tasks", [])
        cnt[s] = len(ts)
        for t in ts:
            a = bool(t.get("assignees"))
            c = in_cooldown(str(t["id"]), s)
            assigned += a
            cool += (c and not a)
            if c and not a:
                e = cd[str(t['id'])]
                t0 = dt.datetime.fromisoformat(e['Timestamp'].replace('Z','')).replace(tzinfo=None)
                rem = ((t0 - now).total_seconds()/60) + BACKOFF[min(e.get('RetryCount') or 0,4)]
                remain['<1h' if rem<60 else '1-8h' if rem<480 else '8h-2d' if rem<2880 else '>2d (future-dated)']+=1
                silent['silent-exit(OrderIndex set)' if e.get('OrderIndex') is not None else 'plain backoff']+=1
            elig += (not a and not c)
    rows.append((lid, p["Name"], p.get("PriorityScore"), cnt, assigned, cool, elig))
    for s, n in cnt.items():
        if isinstance(n, int):
            total[s] += n
    total["assigned"] += assigned
    total["cooldown"] += cool
    total["eligible"] += elig
    print(f"{lid:>5} {p['Name'][:34]:34} {str(p.get('PriorityScore')):>4} " + " ".join(f"{cnt.get(s,'-'):>8}" for s in ("backlog", "todo", "review")) + f"  {assigned:8d}  {cool:8d}  {elig:12d}")
print("\nTOTAL", dict(total))
print("remaining cooldown (unassigned):", dict(remain))
print("cooldown kind:", dict(silent))
print("boards with >=1 net-eligible task:", sum(1 for r in rows if r[6] > 0))
