#!/usr/bin/env python3
"""Compare two oracle0.py runs over the same programs: per program, the worst label in each run;
list the programs that got worse (a candidate change's regressions) and count the moves.

"Worse" ranks a silent wrong answer above a refusal: a program refused before and read wrong (or with an
effect not done) after is a regression, though classify0.py lists refusals first.
  lost, value, bytes  (silent)  >  refused  >  mark  >  root  >  same

usage: compare0.py BEFORE.jsonl AFTER.jsonl [--show N]
"""
import json, sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from classify0 import label

SEVERITY = ["lost", "value", "bytes", "refused", "mark", "root", "same"]
RANK = {l: i for i, l in enumerate(SEVERITY)}

def worst(r):
    ls = [label(r["base"], d["obs"], d["which"]) for d in r["diffs"]]
    m = r.get("merged")
    if m and m["which"]: ls.append(label(r["base"], m["obs"], m["which"]))
    return min(ls, key=RANK.get, default="same")

def load(f): return {tuple(sorted(json.loads(l)["p"])): json.loads(l) for l in open(f)}

def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 10
    moves = Counter(); worse = []
    for p in sorted(set(a) & set(b), key=lambda p: (len(p), p)):
        wa, wb = worst(a[p]), worst(b[p]); moves[(wa, wb)] += 1
        if RANK[wb] < RANK[wa]: worse.append((p, wa, wb))
    print(f"programs in both {len(set(a) & set(b))}; worse {len(worse)}")
    for (wa, wb), v in sorted(moves.items(), key=lambda kv: -kv[1]):
        print(f"  {v:4}  {wa:8} -> {wb}")
    for p, wa, wb in worse[:show]:
        r = b[p]; base = r["base"]
        print(f"\nP {' '.join(r['p'])}  {wa} -> {wb}   one: {base['root']} {base['reads']} bytes {base['bytes']}")
        for d in r["diffs"][:4]:
            o = d["obs"]; g = " | ".join(",".join(x) for x in d["groups"])
            print(f"    {d['kind']:3} [{g}] {'+'.join(d['which'])} {o['root']} {o['reads']} bytes {o['bytes']}")

if __name__ == "__main__":
    main()
