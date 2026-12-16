#!/usr/bin/env python3
"""Hypothesis check: are the bad differences (refused, bytes, lost, value) confined to schedules in which
one evolve writes two or more literals of the record? Counts, closed and dangling apart.

usage: split0.py FILE.jsonl
"""
import json, sys, itertools
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from oracle0 import ATOMS, groups_for
from classify0 import label

seen = {"closed": Counter(), "dangling": Counter()}
listing = Counter(); examples = {}
for line in open(sys.argv[1]):
    r = json.loads(line); c = "closed" if r.get("closed") else "dangling"
    bad = {}
    for d in r["diffs"]:
        bad[(tuple(tuple(g) for g in d["groups"]), d["kind"])] = label(r["base"], d["obs"], d["which"])
    for groups in groups_for(tuple(r["p"]), 2):
        multi = any(sum(ATOMS[a][0] == "c" for a in g) >= 2 for g in groups)
        side = "multi" if multi else "single"
        for kind in ("ev", "com"):
            l = bad.get((groups, kind), "same")
            sev = "bad" if l in ("refused", "bytes", "lost", "value") else l
            seen[c][(side, sev)] += 1
            if c == "closed" and side == "single" and sev == "bad":
                shape = (l, kind, " | ".join(",".join(g) for g in groups))
                key = (l, kind, len(groups)); listing[key] += 1
                examples.setdefault(key, []).append(f"P {' '.join(r['p'])}  {kind}[{shape[2]}]")
for c in ("closed", "dangling"):
    print(c)
    for side in ("single", "multi"):
        tot = sum(v for (s, _), v in seen[c].items() if s == side)
        parts = ", ".join(f"{sev} {seen[c][(side, sev)]}" for sev in ("same", "root", "mark", "bad"))
        print(f"  one record literal per evolve: {side == 'single'}  schedules {tot}: {parts}")
print("closed, one record literal per evolve, bad: by label / kind / number of groups")
for key, v in listing.most_common():
    print(f"  {v:4}  {key}")
    for e in sorted(examples[key], key=len)[:4]: print(f"          {e}")
