#!/usr/bin/env python3
"""For closed programs of an oracle0.py run: which atom's reading is lost or changed, and which atoms
the refused programs hold; one example (the smallest program) of each.

usage: blame0.py FILE.jsonl [--dangling]
"""
import json, sys
from collections import Counter

want_closed = "--dangling" not in sys.argv[2:]
def strip(s): return s.split(" ;; %effect:")[0].strip()
lost, value, refused_with, refused_n = Counter(), Counter(), Counter(), 0
ex = {}
recs = sorted((json.loads(l) for l in open(sys.argv[1])), key=lambda r: (len(r["p"]), r["p"]))
for r in recs:
    if bool(r.get("closed")) != want_closed: continue
    b = r["base"]; got_refused = False
    for d in r["diffs"]:
        o = d["obs"]; g = " | ".join(",".join(x) for x in d["groups"])
        if "refused" in d["which"]:
            got_refused = True
            ex.setdefault(("refused", tuple(r["p"])), f"{d['kind']}[{g}] {o['why'][:70]}")
            continue
        if "reads" not in d["which"]: continue
        for a, x, y in zip(r["p"], b["reads"], o["reads"]):
            if (strip(x) == "_") != (strip(y) == "_"):
                lost[a] += 1; ex.setdefault(("lost", a), f"P {' '.join(r['p'])}  {d['kind']}[{g}]  one {x[:30]} -> {y[:30]}")
            elif strip(x) != strip(y):
                value[a] += 1; ex.setdefault(("value", a), f"P {' '.join(r['p'])}  {d['kind']}[{g}]  one {x[:30]} -> {y[:30]}")
    if got_refused:
        refused_n += 1
        for a in r["p"]: refused_with[a] += 1
print(f"{'closed' if want_closed else 'dangling'} programs")
print("lost readings by atom (schedules):", dict(lost.most_common()))
for a, _ in lost.most_common(): print("   ", ex[("lost", a)])
print("changed values by atom (schedules):", dict(value.most_common()))
for a, _ in value.most_common(): print("   ", ex[("value", a)])
print(f"refused programs {refused_n}; atoms they hold:", dict(refused_with.most_common()))
for (k, p), s in list((k, v) for k, v in ex.items() if k[0] == "refused")[:6]: print(f"    P {' '.join(p[1])}  {s}")
