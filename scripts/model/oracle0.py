#!/usr/bin/env python3
"""Layer 0 of meta/oo/one_page_model.md: grouping invariance.

For every program P (a connected set of atoms, §6) and every schedule S (an ordered
split into groups; kinds: evolve each group then one commit / commit each group),
Obs(P, S) must equal Obs(P, one file): accepted or not, readings, root, bytes written.

usage: oracle0.py --engine OO --work DIR [--max-atoms 3] [--jobs 8] [--out FILE] [--only ID,ID]
Writes one JSON line per program to --out and a summary to stdout.
"""
import argparse, itertools, json, os, shutil, subprocess, sys, tempfile
from multiprocessing import Pool

# id: (coordinate: "c" or "" for the root, key, field text, query, names read)
ATOMS = {
    "b":  ("c", "b", "b: 2", "_.c.b", set()),
    "d":  ("c", "d", "d: b + 1", "_.c.d", {"b"}),
    "g":  ("c", "g", "g: (s -> s)", '_.c.g "NLM"', set()),
    "ge": ("c", "g", "g: (s -> ~%Env.get s)", '_.c.g "NLM"', set()),
    "f":  ("c", "f", "f: (y -> g y)", '_.c.f "NLM"', {"g"}),
    "h":  ("c", "h", "h: (y -> y + b)", "_.c.h 1", {"b"}),
    "e":  ("c", "e", 'e: f "NLM"', "_.c.e", {"f"}),
    "v":  ("c", "v", 'v: ~%Env.get "NLM"', "_.c.v", set()),
    "w":  ("c", "w", 'w: ~%Io./append_file ("a.log", "x")', "_.c.w", set()),
    "n":  ("c", "n", "n: { k: b }", "_.c.n.k", {"b"}),
    "t":  ("c", "t", "t: (y -> k)", "_.c.t 1", {"k"}),
    "k":  ("", "k", "k: 5", "_.k", set()),
    "rg": ("", "g", 'g: (s -> "root")', '_.g "NLM"', set()),
    "r":  ("", "r", "r: c.b", "_.r", {"b"}),
    "x":  ("", "x", "x: c.v", "_.x", {"v"}),
    # round 2
    "y":  ("c", "y", "y: 4", "_.c.y", set()),
    "p":  ("c", "p", "p: (y -> y + b)", "_.c.p 1", {"b"}),
    "l":  ("c", "l", "l: [b]", "_.c.l.0", {"b"}),
    "ra": ("", "ra", "ra: (y -> c.b + y)", "_.ra 1", {"b"}),
    # round 3 (store form evaluation, meta/oo/store_form.md §1.1): what a call made, the pipe `$`, spreads, two alike
    "mk": ("", "mk", "mk: (x -> { a: x, m: (y -> y + x) })", "(_.mk 7).a", set()),
    "q":  ("c", "q", "q: mk b", "_.c.q.m 1", {"mk", "b"}),
    "pp": ("c", "pp", "pp: b |> { a: $ + 1 }", "_.c.pp.a", {"b"}),
    "src": ("", "src", "src: { sp: 1, sg: (y -> y + sp) }", "_.src.sg 1", set()),
    "sr": ("c", "...src", "...src", "_.c.sg 1", {"src"}),
    "sp": ("c", "sp", "sp: 9", "_.c.sp", set()),
    "lw": ("c", "lw", 'lw: [~%Io./append_file ("a.log", "x"), ~%Io./append_file ("a.log", "x")]', "_.c.lw.1", set()),
    "ap": ("", "ap", 'ap: (s -> ~%Io./append_file ("a.log", s))', '_.ap "z"', set()),
    "u1": ("c", "u1", 'u1: ap "x"', "_.c.u1", {"ap"}),
    "u2": ("c", "u2", 'u2: ap "x"', "_.c.u2", {"ap"}),
}
DOTTED = {"y", "p"}   # written as `c.y: 4`, not `c: { y: 4 }`
QUIET = ("Nothing to commit", "already in HEAD")

def closed(p):
    """Every name an atom reads is written by an atom of p (§4: closed and dangling programs)."""
    keys = {ATOMS[a][1] for a in p}
    return all(ATOMS[a][4] <= keys for a in p)

def connected(ids):
    ids = list(ids)
    def edge(a, b):
        ca, ka, _, _, ra = ATOMS[a]; cb, kb, _, _, rb = ATOMS[b]
        return (ca == "c" and cb == "c") or ka in rb or kb in ra
    seen = {ids[0]}; todo = [ids[0]]
    while todo:
        a = todo.pop()
        for b in ids:
            if b not in seen and edge(a, b): seen.add(b); todo.append(b)
    return len(seen) == len(ids)

def programs(max_atoms, only):
    keys = sorted(ATOMS)
    if only: yield tuple(only); return
    for n in range(2, max_atoms + 1):
        for p in itertools.combinations(keys, n):
            slots = [(ATOMS[a][0], ATOMS[a][1]) for a in p]
            if len(set(slots)) == len(slots) and connected(p): yield p

def ordered_splits(p, max_groups=99):
    """Ordered partitions of p into 2..min(len(p), max_groups) groups."""
    out = []
    n = len(p)
    for labels in itertools.product(range(n), repeat=n):
        k = max(labels) + 1
        if k < 2 or k > max_groups or set(labels) != set(range(k)): continue
        out.append(tuple(tuple(a for a, l in zip(p, labels) if l == i) for i in range(k)))
    return out

def write(a):
    if ATOMS[a][0] == "": return ATOMS[a][2]
    return "c." + ATOMS[a][2] if a in DOTTED else "c: { " + ATOMS[a][2] + " }"

def text(group):
    """One write per atom, one line each (§1: a write is one literal)."""
    return "\n".join(write(a) for a in group) + "\n"

def merged(p):
    """§1 merge: the record's writes as one literal (G')."""
    rec = [ATOMS[a][2] for a in p if ATOMS[a][0] == "c"]
    lines = [ATOMS[a][2] for a in p if ATOMS[a][0] == ""]
    if rec: lines.append("c: { " + ", ".join(rec) + " }")
    return "\n".join(lines) + "\n"

class Engine:
    def __init__(self, engine, work):
        self.engine, self.work = engine, work
    def run(self, args, d, lim=60):
        env = dict(os.environ, OO_IDENTITY=d + "/id", OO_NODE_HOME=d + "/nh", NLM="nlm-value")
        p = subprocess.run(["sh", "-c", f'ulimit -v 3000000; exec timeout -s KILL {lim} "$0" "$@"', self.engine] + args,
                           cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL, env=env)
        return p.returncode, " ".join((p.stdout + p.stderr).split())
    def obs(self, p, groups, kind):
        d = tempfile.mkdtemp(dir=self.work)
        try:
            steps, refused, why = [], False, ""
            for i, g in enumerate(groups):
                open(f"{d}/f{i}.n", "w").write(merged(g) if kind == "merged" else text(g))
                e = self.run(["evolve", f"f{i}.n"], d); steps.append(e[0])
                if e[0]: refused = True; why = why or e[1][:90]
                if kind == "com" or i == len(groups) - 1:
                    c = self.run(["commit", "-m", f"w{i}"], d); steps.append(c[0])
                    if c[0] and not any(q in c[1] for q in QUIET): refused = True; why = why or c[1][:90]
            reads = [self.run(["eval", ATOMS[a][3]], d)[1][:60] for a in p]
            try:
                h = open(d + "/.oo/HEAD").read().strip()
                root = self.run(["inspect", h], d)[1].split("root:")[1].split()[0][-12:]
            except Exception:
                root = "-"
            nbytes = os.path.getsize(d + "/a.log") if os.path.exists(d + "/a.log") else 0
            return {"refused": refused, "why": why, "reads": reads, "root": root, "bytes": nbytes, "steps": steps}
        finally:
            shutil.rmtree(d, ignore_errors=True)

def differ(base, o, root=True):
    if base["refused"] or o["refused"]:
        return ["refused"] if base["refused"] != o["refused"] else []
    w = []
    if base["reads"] != o["reads"]: w.append("reads")
    if root and base["root"] != o["root"]: w.append("root")
    if base["bytes"] != o["bytes"]: w.append("bytes")
    return w

def groups_for(p, max_groups):
    """Programs of more than three atoms are split into at most max_groups groups (cost)."""
    return ordered_splits(p, max_groups if len(p) > 3 else 99)

def check(args):
    eng, p, max_groups = args
    one = (tuple(p),)
    b1 = eng.obs(p, one, "one"); b2 = eng.obs(p, one, "one")
    rec = {"p": list(p), "closed": closed(p), "base": b1, "base_stable": not differ(b1, b2), "n": 0, "diffs": []}
    if any(ATOMS[a][0] == "c" for a in p):
        m = eng.obs(p, one, "merged"); w = differ(b1, m, root=False)
        rec["merged"] = {"which": w, "obs": m}
    results = {}
    for groups in groups_for(p, max_groups):
        for kind in ("ev", "com"):
            o = eng.obs(p, groups, kind); rec["n"] += 1
            w = differ(b1, o)
            if w:
                o2 = eng.obs(p, groups, kind)
                stable = not differ(o, o2)
                results[(groups, kind)] = w
                rec["diffs"].append({"groups": [list(g) for g in groups], "kind": kind, "which": w, "stable": stable, "obs": o})
            else:
                results[(groups, kind)] = []
    for dd in rec["diffs"]:
        groups = tuple(tuple(g) for g in dd["groups"])
        perms = [q for q in itertools.permutations(groups) if q != groups]
        dd["order_only"] = any(results.get((q, dd["kind"])) == [] for q in perms)
    return rec

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--max-atoms", type=int, default=3); ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--out", default="oracle0.jsonl"); ap.add_argument("--only", default="")
    ap.add_argument("--with", dest="with_", default="", help="only programs holding at least one of these atoms")
    ap.add_argument("--max-groups", type=int, default=2, help="groups per schedule for programs of more than three atoms")
    ap.add_argument("--count", action="store_true", help="print the number of programs and schedules and stop")
    ap.add_argument("--closed-only", action="store_true", help="closed programs only")
    a = ap.parse_args()
    ps = list(programs(a.max_atoms, [x for x in a.only.split(",") if x]))
    if a.with_: ps = [p for p in ps if set(p) & set(a.with_.split(","))]
    if a.closed_only: ps = [p for p in ps if closed(p)]
    if a.count:
        for c in (True, False):
            q = [p for p in ps if closed(p) == c]
            print(f"{'closed' if c else 'dangling'}: programs {len(q)}, schedules {sum(2 * len(groups_for(p, a.max_groups)) for p in q)}")
        return
    os.makedirs(a.work, exist_ok=True)
    eng = Engine(os.path.abspath(a.engine), os.path.abspath(a.work))
    ver = subprocess.run([eng.engine, "--version"], capture_output=True, text=True).stdout.strip()
    print(f"engine {ver}; programs {len(ps)}", flush=True)
    tally = {c: {"sig": {}, "prog": 0, "sched": 0, "bad": 0, "unstable": 0} for c in ("closed", "dangling")}
    with open(a.out, "w") as out, Pool(a.jobs) as pool:
        for rec in pool.imap_unordered(check, [(eng, p, a.max_groups) for p in ps]):
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            t = tally["closed" if rec["closed"] else "dangling"]; sig = t["sig"]
            t["prog"] += 1; t["sched"] += rec["n"]
            if not rec["base_stable"]: t["unstable"] += 1
            if rec["diffs"] or rec.get("merged", {}).get("which"): t["bad"] += 1
            if rec.get("merged", {}).get("which"):
                k = ("G' merged: " + "+".join(rec["merged"]["which"]), "-", "-", "-"); sig[k] = sig.get(k, 0) + 1
            for dd in rec["diffs"]:
                k = ("+".join(dd["which"]), dd["kind"], "stable" if dd["stable"] else "unstable", "order" if dd["order_only"] else "any-order")
                sig[k] = sig.get(k, 0) + 1
    for c, t in tally.items():
        print(f"{c}: programs {t['prog']}, schedules {t['sched']}, programs with a difference {t['bad']}, unstable one-file {t['unstable']}")
        for k, v in sorted(t["sig"].items(), key=lambda kv: -kv[1]):
            print(f"  {v:5}  {' / '.join(k)}")

if __name__ == "__main__":
    main()
