import json, sys

level = sys.argv[1] if len(sys.argv) > 1 else "2"
total_map = {"1": 53, "2": 86, "3": 26}
total = total_map.get(level, "?")

path = rf"<jengo-root>\gaia\results\run_L{level}.json"
try:
    with open(path, encoding="utf-8") as f:
        results = json.load(f)
except Exception as e:
    print("Not started yet or error:", e)
    sys.exit(0)

correct = sum(r["correct"] for r in results)
done = len(results)
pct = correct / done * 100 if done else 0
print(f"Progress: {done}/{total} done — {correct} correct ({pct:.0f}%)")
print()
for r in results[-5:]:
    status = "OK" if r["correct"] else "XX"
    q = r["question"][:65].replace("\n", " ")
    print(f"  [{status}] {q}...")
    print(f"        expected={r['expected']!r}  got={r['predicted']!r}")
