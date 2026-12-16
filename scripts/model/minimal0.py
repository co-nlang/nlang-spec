#!/usr/bin/env python3
"""From an oracle0.py run, list the minimal programs with a difference: programs none of whose
proper sub-programs (in the same run) has one. Each with its schedules, grouped by what differs.

usage: minimal0.py FILE.jsonl
"""
import itertools, json, sys
from collections import defaultdict

recs = {tuple(sorted(json.loads(l)["p"])): json.loads(l) for l in open(sys.argv[1])}
def bad(r): return bool(r["diffs"]) or bool(r.get("merged", {}).get("which"))
minimal = []
for p, r in recs.items():
    if not bad(r): continue
    subs = [q for n in range(2, len(p)) for q in itertools.combinations(p, n)]
    if any(q in recs and bad(recs[q]) for q in subs): continue
    minimal.append(p)
cl = lambda p: recs[p].get("closed", False)
print(f"programs {len(recs)}, with a difference {sum(bad(r) for r in recs.values())}, minimal {len(minimal)} "
      f"(closed {sum(cl(p) for p in minimal)}, dangling {sum(not cl(p) for p in minimal)})")
for p in sorted(minimal, key=lambda p: (not cl(p), len(p), p)):
    r = recs[p]; b = r["base"]
    print(f"\nP {' '.join(r['p'])}   [{'closed' if cl(p) else 'dangling'}]   one: {'REFUSED ' + b['why'] if b['refused'] else ''}{b['reads']} bytes {b['bytes']}")
    m = r.get("merged")
    if m and m["which"]:
        o = m["obs"]; print(f"    G' merged: {'+'.join(m['which'])}  {'REFUSED ' + o['why'] if o['refused'] else ''}{o['reads']} bytes {o['bytes']}")
    by = defaultdict(list)
    for d in r["diffs"]:
        o = d["obs"]
        key = ("+".join(d["which"]), "REFUSED " + o["why"] if o["refused"] else str(o["reads"]) + f" bytes {o['bytes']}")
        by[key].append(f"{d['kind']}[{' | '.join(','.join(g) for g in d['groups'])}]" + ("~" if not d["stable"] else "") + ("o" if d["order_only"] else ""))
    for (w, what), ss in sorted(by.items()):
        print(f"    {w:18} {what[:110]}")
        print(f"        {'  '.join(ss)}")
