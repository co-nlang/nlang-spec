#!/usr/bin/env python3
"""P1: the reference store (store1.py) against an oracle0.py run of the engine.

For every program in the run: (1) does the model itself hold G by construction (every schedule, and the merged
literal, gives the one-file refusal, readings, effect bytes and store digest)? (2) does the model's one file agree
with the engine's one file (readings with the marks stripped, bytes, refusal)? (3) how many of the engine's schedules
differ from the model.

usage: compare1.py RUN.jsonl [--rerun] [--show N]
"""
import json, sys
from collections import Counter, defaultdict
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from store1 import run_schedule
from oracle0 import groups_for

def strip(r): return r.split(" ;; %effect:")[0].split(" ;; %cause:")[0].strip()
def key(o): return (o["refused"], tuple(o["reads"]) if not o["refused"] else (), o["bytes"] if not o["refused"] else 0)

rerun = "--rerun" in sys.argv
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 4
recs = sorted((json.loads(l) for l in open(sys.argv[1])), key=lambda r: (len(r["p"]), r["p"]))
g_bad, one_bad, sched = [], defaultdict(list), Counter()
holes = 0
for r in recs:
    p = tuple(r["p"])
    one = run_schedule(p, (p,), "one", rerun); holes += one["holes"]
    outs = [("merged", None, run_schedule(p, (p,), "merged", rerun))]
    for groups in groups_for(p, 2):
        for kind in ("ev", "com"):
            o = run_schedule(p, groups, kind, rerun); holes += o["holes"]
            outs.append((kind, groups, o))
    bad = [(k, g, o) for k, g, o in outs if key(o) != key(one) or o["root"] != one["root"]]
    if bad: g_bad.append((p, one, bad[0]))
    b = r["base"]
    eng = (b["refused"], tuple(strip(x) for x in b["reads"]) if not b["refused"] else (), b["bytes"] if not b["refused"] else 0)
    mod = key(one)
    if eng != mod:
        what = "refused" if eng[0] != mod[0] else ("bytes" if eng[2] != mod[2] and eng[1] == mod[1] else "reads")
        one_bad[what].append((p, eng, mod))
    # engine schedules that differ from its own one file, and how many of those the model also has
    sched["engine schedules"] += r["n"]
    sched["engine differs from its one file"] += len(r["diffs"])
    for d in r["diffs"]:
        o = d["obs"]
        e = (o["refused"], tuple(strip(x) for x in o["reads"]) if not o["refused"] else (), o["bytes"] if not o["refused"] else 0)
        if e != mod: sched["… differs from the model (refusal, readings or bytes)"] += 1
        elif eng != mod: sched["… agrees with the model where its one file does not"] += 1
        else: sched["… only the root differs (the model: one root)"] += 1

print(f"programs {len(recs)}; rerun={rerun}; model holes (a stored effect no commit observed) {holes}")
print(f"(1) model G violations: {len(g_bad)}")
for p, one, (k, g, o) in g_bad[:show]:
    print(f"    P {' '.join(p)}  one {one['reads']} {one['bytes']} {one['root']}  {k} {g}: {o['reads']} {o['bytes']} {o['root']} {o['steps']}")
print(f"(2) model one file vs engine one file: " + ", ".join(f"{k} {len(v)}" for k, v in one_bad.items()) + f"; agree {len(recs) - sum(len(v) for v in one_bad.values())}")
for k, v in one_bad.items():
    for p, eng, mod in v[:show]:
        print(f"    {k:7} P {' '.join(p)}  engine {eng}  model {mod}")
print("(3) " + "; ".join(f"{k} {v}" for k, v in sched.items()))
