#!/usr/bin/env python3
"""Print the differences an oracle0.py run recorded, one line per schedule.

usage: show0.py FILE.jsonl [--which reads] [--kind com] [--atoms b,f,g]
"""
import argparse, json

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--which", default=""); ap.add_argument("--kind", default="")
ap.add_argument("--atoms", default="")
ap.add_argument("--closed", action="store_true", help="closed programs only")
ap.add_argument("--first", type=int, default=0, help="the first N matching programs, smallest first")
a = ap.parse_args()
recs = sorted((json.loads(l) for l in open(a.file)), key=lambda r: (len(r["p"]), r["p"]))
shown = 0
for rec in recs:
    if a.atoms and sorted(rec["p"]) != sorted(a.atoms.split(",")): continue
    if a.closed and not rec.get("closed"): continue
    if a.which and not any(a.which in d["which"] and (not a.kind or d["kind"] == a.kind) for d in rec["diffs"]): continue
    if a.first and shown >= a.first: break
    shown += 1
    b = rec["base"]
    print(f"P {' '.join(rec['p'])}  one: {'REFUSED ' + b['why'] if b['refused'] else ''} {b['root']} {b['reads']} bytes {b['bytes']}"
          + ("" if rec["base_stable"] else "  (one file unstable)"))
    m = rec.get("merged")
    if m and m["which"]:
        o = m["obs"]; print(f"    merged {'+'.join(m['which']):12} {'REFUSED ' + o['why'] if o['refused'] else ''} {o['reads']} bytes {o['bytes']}")
    for dd in rec["diffs"]:
        if a.which and a.which not in dd["which"]: continue
        if a.kind and dd["kind"] != a.kind: continue
        o = dd["obs"]; g = " | ".join(",".join(x) for x in dd["groups"])
        tags = ("" if dd["stable"] else " unstable") + (" order" if dd["order_only"] else "")
        print(f"    {dd['kind']:3} [{g:14}] {'+'.join(dd['which']):12} {'REFUSED ' + o['why'] if o['refused'] else ''} {o['root']} {o['reads']} bytes {o['bytes']}{tags}")
