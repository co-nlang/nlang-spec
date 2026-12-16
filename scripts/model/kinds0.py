#!/usr/bin/env python3
"""For one label, count the differing schedules of an oracle0.py run by kind (ev: evolves then one commit;
com: a commit per group) and by whether a group writes two or more literals of the record; smallest examples.

usage: kinds0.py FILE.jsonl LABEL [--closed]
"""
import json, sys
from collections import Counter, defaultdict
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from classify0 import label
from oracle0 import ATOMS

want = sys.argv[2]; only_closed = "--closed" in sys.argv
count = Counter(); ex = defaultdict(list)
recs = sorted((json.loads(l) for l in open(sys.argv[1])), key=lambda r: (len(r["p"]), r["p"]))
for r in recs:
    if only_closed and not r.get("closed"): continue
    for d in r["diffs"]:
        if label(r["base"], d["obs"], d["which"]) != want: continue
        multi = any(sum(ATOMS[a][0] == "c" for a in g) >= 2 for g in d["groups"])
        key = (d["kind"], "multi" if multi else "single", len(d["groups"]))
        count[key] += 1
        if len(ex[key]) < 3:
            ex[key].append(f"P {' '.join(r['p'])}  [{' | '.join(','.join(g) for g in d['groups'])}]  {d['obs']['reads']}")
for k, v in count.most_common():
    print(f"{v:5}  {k}")
    for e in ex[k]: print(f"         {e[:200]}")
