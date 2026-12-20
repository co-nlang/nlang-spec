#!/usr/bin/env python3
"""store_form.md §6 ruling 1 in the reference store: the cells of acc/q184/rule1.py (an effect's input or callee
written later), one file / two evolves / two commits, with and without --rerun. Prints bytes, reads, digest.
usage: rule1m.py"""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from store1 import Model, I, S, N, ROOT, LAM, APP, REC, ENV, APPEND

C = lambda *kv: ((), "c", REC(*kv))
CASES = {
    "A1 arg reads a later sibling": ([C(("w", APPEND(S("a.log"), N("s"))))], [C(("s", S("xy")))], [ROOT("c", "w"), ROOT("c", "s")]),
    "A2 arg reads a later root name": ([C(("w", APPEND(S("a.log"), N("s"))))], [((), "s", S("xy"))], [ROOT("c", "w"), ROOT("s")]),
    "A3 env arg reads a later sibling": ([C(("v", ENV(N("s"))))], [C(("s", S("NLM")))], [ROOT("c", "v"), ROOT("c", "s")]),
    "B1 callee written later (sibling)": ([C(("e", APP(N("f"), S("x"))))], [C(("f", LAM("y", APPEND(S("a.log"), N("y")))))], [ROOT("c", "e")]),
    "B2 callee shadows a pure root fn": ([((), "f", LAM("y", N("y"))), C(("e", APP(N("f"), S("x"))))],
                                         [C(("f", LAM("y", APPEND(S("a.log"), N("y")))))], [ROOT("c", "e"), APP(ROOT("f"), S("q"))]),
}

def sched(a, b, kind, reads, rerun):
    m = Model(rerun)
    if kind == "one": m.evolve(a + b); m.commit()
    elif kind == "ev": m.evolve(a); m.evolve(b); m.commit()
    else: m.evolve(a); m.commit(); m.evolve(b); m.commit()
    rs = [m.read(r)[0] for r in reads]
    return f"bytes {m.bytes} | {' ; '.join(rs)} | {m.digest()}"

for rerun in (False, True):
    print(f"-- rerun={rerun}")
    for name, (a, b, reads) in CASES.items():
        for kind in ("one", "ev", "com"):
            print(f"{name:34} {kind:3}: {sched(a, b, kind, reads, rerun)}")
