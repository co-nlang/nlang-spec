#!/usr/bin/env python3
"""Programs whose worst label moved from one given label to another between two oracle0.py runs, with the
schedules of the later run that carry the later label.

usage: moved0.py BEFORE.jsonl AFTER.jsonl FROM TO
"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from classify0 import label
from compare0 import worst, load

a, b = load(sys.argv[1]), load(sys.argv[2]); frm, to = sys.argv[3], sys.argv[4]
for p in sorted(set(a) & set(b), key=lambda p: (len(p), p)):
    if worst(a[p]) != frm or worst(b[p]) != to: continue
    r = b[p]; base = r["base"]
    print(f"P {' '.join(r['p'])}   one: {base['root']} {base['reads']} bytes {base['bytes']}")
    for d in r["diffs"]:
        if label(base, d["obs"], d["which"]) != to: continue
        o = d["obs"]; g = " | ".join(",".join(x) for x in d["groups"])
        print(f"    {d['kind']:3} [{g}] {'+'.join(d['which'])} {o['root']} {o['reads']} bytes {o['bytes']}")
