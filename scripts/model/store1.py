#!/usr/bin/env python3
"""P1 of meta/oo/store_form.md: a reference implementation of the one stored form, for the one-page model's atoms.

A node maps a coordinate to a set of conjuncts. A conjunct is a value (a closed literal), a node marker (a record
literal was written there; its fields are the child node), or code (the written syntax, read in the node it was
written in, D118) with effects answered from one answer table. A spread `...e` written in a record literal is a
conjunct of the node itself: reading a coordinate of the node also reads that coordinate of the spread's source, where
the source's names resolve (D118: "展開進記錄的字面仍讀來源").

What a call or a pipe makes is not stored: the code that makes it is (store_form.md §1.1). At a read it is a made
record: its fields are evaluated where the function was written, with the call's bindings (and `$` for a pipe into a
record literal); a field reads its sibling fields first. `%closure` lives only on values being evaluated.

Keys of the answer table:
    (node path, coordinate, the conjunct's text, the application chain, the syntax position, the builtin, its input)
and, with --rerun, also the texts of the definitions the evaluation read on the way (store_form.md §6, ruling 1).
The chain is one (application text, argument, position) per application entered; the position is the path from the
conjunct's (or the body's) root to the node of the syntax tree, so two alike applications written in two places are
two keys (Q-126 clauses 3 and 5).

A commit is an observation: the conjuncts this write wrote do their effects (written twice, done twice); every other
code conjunct is forced too, reading answers it has and doing effects it newly reaches. An effect whose input is not
yet whole (`_`) waits. Evolves do no effects. `oo eval` of a read does the effects of its own expression only.
A coordinate whose conjuncts meet to ⊥ refuses the commit (ruling 2 "evolve"), or is read as ⊥ (--bottom-at-read).

The marks (`;; %effect: …`) are not modelled. Atom syntax is given as trees (the model checks the store, not a parser).

usage (library): from store1 import Model, run_schedule;  (cli) store1.py ATOM,ATOM,... [--rerun] [--bottom-at-read]
"""
import hashlib, itertools, sys
sys.dont_write_bytecode = True

# ---------------- syntax ----------------
def I(n): return ("int", n)
def S(s): return ("str", s)
def N(n): return ("name", n)
def ROOT(*segs): return ("root", segs)
def GET(e, k): return ("get", e, k)
def ADD(a, b): return ("add", a, b)
def LAM(p, b): return ("lam", p, b)
def APP(f, a): return ("app", f, a)
def REC(*kv): return ("rec", kv)
def LIST(*xs): return ("list", xs)
def ENV(e): return ("env", e)
def APPEND(f, s): return ("append", f if isinstance(f, tuple) else S(f), s if isinstance(s, tuple) else S(s))
def PIPE(a, b): return ("pipe", a, b)
DOLLAR = ("name", "$")
SPREAD = "..."

def show(e):
    t = e[0]
    if t == "int": return str(e[1])
    if t == "str": return '"' + e[1] + '"'
    if t == "name": return e[1]
    if t == "root": return "_." + ".".join(str(s) for s in e[1])
    if t == "get": return show(e[1]) + "." + str(e[2])
    if t == "add": return f"{show(e[1])} + {show(e[2])}"
    if t == "lam": return f"({e[1]} -> {show(e[2])})"
    if t == "app": return f"{show(e[1])} {show(e[2])}"
    if t == "rec": return "{ " + ", ".join((f"...{show(v)}" if k == SPREAD else f"{k}: {show(v)}") for k, v in e[1]) + " }"
    if t == "list": return "[" + ", ".join(show(x) for x in e[1]) + "]"
    if t == "env": return f"~%Env.get {show(e[1])}"
    if t == "append": return f"~%Io./append_file ({show(e[1])}, {show(e[2])})"
    if t == "pipe": return f"{show(e[1])} |> {show(e[2])}"
    raise ValueError(e)

def free(e, bound=frozenset()):
    t = e[0]
    if t == "name": return set() if e[1] in bound or e[1] == "$" else {e[1]}
    if t in ("int", "str", "root"): return set()
    if t == "get": return free(e[1], bound)
    if t in ("add", "app", "append", "pipe"): return free(e[1], bound) | free(e[2], bound)
    if t == "lam": return free(e[2], bound | {e[1]})
    if t == "rec":
        own = {k for k, _ in e[1] if k != SPREAD}
        return set().union(set(), *(free(v, bound | own) for _, v in e[1]))
    if t == "list": return set().union(set(), *(free(x, bound) for x in e[1]))
    if t == "env": return free(e[1], bound)
    raise ValueError(e)

# ---------------- the atoms of oracle0.py ----------------
W_ = APPEND("a.log", "x")
ATOMS = {  # atom: (record "c" or root "", key, definition, read)
    "b":  ("c", "b", I(2), ROOT("c", "b")),
    "d":  ("c", "d", ADD(N("b"), I(1)), ROOT("c", "d")),
    "g":  ("c", "g", LAM("s", N("s")), APP(ROOT("c", "g"), S("NLM"))),
    "ge": ("c", "g", LAM("s", ENV(N("s"))), APP(ROOT("c", "g"), S("NLM"))),
    "f":  ("c", "f", LAM("y", APP(N("g"), N("y"))), APP(ROOT("c", "f"), S("NLM"))),
    "h":  ("c", "h", LAM("y", ADD(N("y"), N("b"))), APP(ROOT("c", "h"), I(1))),
    "e":  ("c", "e", APP(N("f"), S("NLM")), ROOT("c", "e")),
    "v":  ("c", "v", ENV(S("NLM")), ROOT("c", "v")),
    "w":  ("c", "w", W_, ROOT("c", "w")),
    "n":  ("c", "n", REC(("k", N("b"))), ROOT("c", "n", "k")),
    "t":  ("c", "t", LAM("y", N("k")), APP(ROOT("c", "t"), I(1))),
    "k":  ("", "k", I(5), ROOT("k")),
    "rg": ("", "g", LAM("s", S("root")), APP(ROOT("g"), S("NLM"))),
    "r":  ("", "r", GET(N("c"), "b"), ROOT("r")),
    "x":  ("", "x", GET(N("c"), "v"), ROOT("x")),
    "y":  ("c", "y", I(4), ROOT("c", "y")),
    "p":  ("c", "p", LAM("y", ADD(N("y"), N("b"))), APP(ROOT("c", "p"), I(1))),
    "l":  ("c", "l", LIST(N("b")), ROOT("c", "l", 0)),
    "ra": ("", "ra", LAM("y", ADD(GET(N("c"), "b"), N("y"))), APP(ROOT("ra"), I(1))),
    # round 3
    "mk": ("", "mk", LAM("x", REC(("a", N("x")), ("m", LAM("y", ADD(N("y"), N("x")))))), GET(APP(ROOT("mk"), I(7)), "a")),
    "q":  ("c", "q", APP(N("mk"), N("b")), APP(ROOT("c", "q", "m"), I(1))),
    "pp": ("c", "pp", PIPE(N("b"), REC(("a", ADD(DOLLAR, I(1))))), ROOT("c", "pp", "a")),
    "src": ("", "src", REC(("sp", I(1)), ("sg", LAM("y", ADD(N("y"), N("sp"))))), APP(ROOT("src", "sg"), I(1))),
    "sr": ("c", SPREAD, N("src"), APP(ROOT("c", "sg"), I(1))),
    "sp": ("c", "sp", I(9), ROOT("c", "sp")),
    "lw": ("c", "lw", LIST(W_, W_), ROOT("c", "lw", 1)),
    "ap": ("", "ap", LAM("s", APPEND(S("a.log"), N("s"))), APP(ROOT("ap"), S("z"))),
    "u1": ("c", "u1", APP(N("ap"), S("x")), ROOT("c", "u1")),
    "u2": ("c", "u2", APP(N("ap"), S("x")), ROOT("c", "u2")),
}
ENVIRON = {"NLM": "nlm-value"}

# ---------------- values ----------------
TOP = ("top",)
def BOT(why): return ("bot", why)
TRUE = ("true",)
def is_bot(v): return isinstance(v, tuple) and v[0] == "bot"
class Fn:
    def __init__(self, p, body, home, env): self.p, self.body, self.home, self.env = p, body, home, env
class Rec:
    """A stored node, by path."""
    def __init__(self, path): self.path = path
class Made:
    """A record a call or a pipe made: fields evaluated where it was written, with the call's bindings."""
    def __init__(self, fields, home, env, prefix, chain, pos):
        self.fields, self.home, self.env, self.prefix, self.chain, self.pos = dict(fields), home, env, prefix, chain, pos
        self.memo = {}
class Lst:
    def __init__(self, items): self.items = items
class Lazy:
    def __init__(self, fn): self.fn, self.done, self.v = fn, False, None
    def force(self):
        if not self.done: self.v, self.done = BOT("cycle"), True; self.v = self.fn()
        return self.v

def fmt(v):
    if isinstance(v, bool): return "#true" if v else "#false"
    if isinstance(v, int): return str(v)
    if isinstance(v, str): return '"' + v + '"'
    if v == TOP: return "_"
    if v == TRUE: return "#true"
    if is_bot(v): return "_|_"
    if isinstance(v, Fn): return "<fn>"
    if isinstance(v, (Rec, Made)): return "{...}"
    if isinstance(v, Lst): return "[" + ", ".join(fmt(x) for x in v.items) + "]"
    return repr(v)

def meet(a, b):
    if a == TOP: return b
    if b == TOP: return a
    if is_bot(a): return a
    if is_bot(b): return b
    if isinstance(a, Rec) and isinstance(b, Rec) and a.path == b.path: return a
    if a is b: return a
    if not isinstance(a, (Fn, Lst, Made, Rec)) and a == b: return a
    return BOT("conflict")

# ---------------- the store and its evaluation ----------------
class Model:
    def __init__(self, rerun=False, bottom_at_read=False):
        self.store = {(): {}}      # path -> {key: set of conjuncts}; key SPREAD holds the node's spreads
        self.answers = {}          # effect key -> answer
        self.rerun, self.bottom_at_read = rerun, bottom_at_read
        self.bytes = 0
        self.events = []
        self.fresh = set()         # conjunct ids written since the last commit
        self.pending = []

    # -- writing (an evolve lands its writes; no effects)
    def write(self, path, key, expr):
        node = self.store.setdefault(path, {})
        conj = node.setdefault(key, set())
        if expr[0] == "rec" and key != SPREAD:
            conj.add(("node",))
            self.store.setdefault(path + (key,), {})
            for k, v in expr[1]: self.write(path + (key,), k, v)
            return
        if expr[0] in ("int", "str"): c = ("val", expr[1])
        else: c = ("code", show(expr), expr)
        conj.add(c)
        self.fresh.add((path, key, c[1]))

    def evolve(self, writes):
        for path, key, expr in writes: self.write(path, key, expr)
        self.pending += writes

    # -- reading
    def session(self, mode):
        return {"mode": mode, "memo": {}, "done": {}, "unanswered": 0}

    def conj_value(self, s, path, key, c):
        if c[0] == "node": return Rec(path + (key,))
        if c[0] == "val": return c[1]
        return self.eval(s, c[2], path, {}, (path, key, c[1]), (), [], ())

    def spreads(self, s, path):
        memo = s.setdefault("spreads", {})
        if path in memo: return memo[path]
        memo[path] = []   # while a node's spreads are evaluated, names there do not consult them
        out = []
        for c in sorted(self.store.get(path, {}).get(SPREAD, ()), key=lambda c: str(c[1:2])):
            out.append(self.conj_value(s, path, SPREAD, c))
        memo[path] = out
        return out

    def read_coord(self, s, path, key):
        mk = (path, key)
        if mk in s["memo"]: return s["memo"][mk]
        s["memo"][mk] = BOT("cycle")
        v = TOP
        for c in sorted(self.store.get(path, {}).get(key, ()), key=lambda c: (c[0], str(c[1:2]))):
            v = meet(v, self.conj_value(s, path, key, c))
        for src in self.spreads(s, path):
            if isinstance(src, (Rec, Made)) and key in self.keys_of(s, src):
                v = meet(v, self.field(s, src, key))
        s["memo"][mk] = v
        return v

    def keys_of(self, s, v):
        if isinstance(v, Made): return set(v.fields)
        if isinstance(v, Rec):
            ks = {k for k in self.store.get(v.path, {}) if k != SPREAD}
            for src in self.spreads(s, v.path):
                if isinstance(src, (Rec, Made)): ks |= self.keys_of(s, src)
            return ks
        return set()

    def lookup(self, s, name, home, env, reads):
        if name in env:
            x = env[name]
            return x.force() if isinstance(x, Lazy) else x
        h = home
        while True:
            if name in self.keys_of(s, Rec(h)):
                reads.append(name + "@" + ".".join(h))
                return self.read_coord(s, h, name)
            if not h: return TOP
            h = h[:-1]

    def effect(self, s, prefix, chain, pos, what, arg, reads):
        if prefix is None:  # the eval's own expression: done, not kept
            return self.do(what, arg)
        key = (prefix, chain, pos, what, repr(arg)) + ((tuple(reads),) if self.rerun else ())
        if key in s["done"]: return s["done"][key]
        if s["mode"] == "observe" and prefix in self.fresh:
            v = self.do(what, arg)
            self.answers[key] = meet(self.answers[key], v) if key in self.answers else v
        elif key in self.answers:
            v = self.answers[key]
        elif s["mode"] == "observe":
            v = self.do(what, arg); self.answers[key] = v
        else:
            s["unanswered"] += 1   # a stored effect no commit observed: a hole in the model
            v = self.do(what, arg)
        s["done"][key] = v
        return v

    def do(self, what, arg):
        if what == "append": self.bytes += len(arg[1]); return TRUE
        if what == "env": return ENVIRON.get(arg, TOP)
        raise ValueError(what)

    def eval(self, s, e, home, env, prefix, chain, reads, pos):
        t = e[0]
        ev = lambda x, i, env_=None: self.eval(s, x, home, env if env_ is None else env_, prefix, chain, reads, pos + (i,))
        if t == "int": return e[1]
        if t == "str": return e[1]
        if t == "name":
            if e[1] == "$" and "$" not in env: return BOT("no_context")
            return self.lookup(s, e[1], home, env, reads)
        if t == "root":
            v = Rec(())
            for seg in e[1]: v = self.field(s, v, seg)
            return v
        if t == "get": return self.field(s, ev(e[1], 1), e[2])
        if t == "add":
            a = ev(e[1], 1); b = ev(e[2], 2)
            if isinstance(a, int) and isinstance(b, int): return a + b
            if is_bot(a): return a
            if is_bot(b): return b
            if a == TOP or b == TOP: return TOP
            return BOT("type")
        if t == "lam":
            return Fn(e[1], e[2], home, {k: v for k, v in env.items() if k != "$"} | ({"$": env["$"]} if "$" in env else {}))
        if t == "app":
            f = ev(e[1], 1); a = ev(e[2], 2)
            return self.apply(s, f, a, prefix, chain + ((show(e), fmt(a), pos),), reads)
        if t == "pipe":
            a = ev(e[1], 1)
            if e[2][0] == "rec":
                return Made(e[2][1], home, dict(env) | {"$": a}, prefix, chain, pos + (2,))
            return self.apply(s, ev(e[2], 2), a, prefix, chain + ((show(e), fmt(a), pos),), reads)
        if t == "rec": return Made(e[1], home, dict(env), prefix, chain, pos)
        if t == "list": return Lst([ev(x, i) for i, x in enumerate(e[1])])
        if t == "env":
            a = ev(e[1], 1)
            if not isinstance(a, str): return TOP if not is_bot(a) else a   # input not whole: waits
            return self.effect(s, prefix, chain, pos, "env", a, reads)
        if t == "append":
            a = ev(e[1], 1); b = ev(e[2], 2)
            if not (isinstance(a, str) and isinstance(b, str)): return TOP   # input not whole: waits
            return self.effect(s, prefix, chain, pos, "append", (a, b), reads)
        raise ValueError(e)

    def apply(self, s, f, a, prefix, chain, reads):
        if not isinstance(f, Fn): return TOP if f == TOP else (f if is_bot(f) else BOT("not_a_function"))
        env2 = dict(f.env); env2[f.p] = a
        return self.eval(s, f.body, f.home, env2, prefix, chain, reads, ())

    def field(self, s, v, k):
        if isinstance(v, Rec): return self.read_coord(s, v.path, k)
        if isinstance(v, Made):
            if k in v.memo: return v.memo[k]
            if k not in v.fields: return TOP
            env2 = dict(v.env)
            for k2 in v.fields:
                if k2 not in env2 or k2 != "$": env2[k2] = Lazy(lambda k2=k2: self.field(s, v, k2))
            v.memo[k] = BOT("cycle")
            r = self.eval(s, v.fields[k], v.home, env2, v.prefix, v.chain, [], v.pos + (k,))
            v.memo[k] = r
            return r
        if isinstance(v, Lst): return v.items[k] if isinstance(k, int) and k < len(v.items) else TOP
        if v == TOP: return TOP
        if is_bot(v): return v
        return BOT("no_field")

    # -- commit: one observation
    def commit(self):
        if not self.pending: return "nothing"
        s = self.session("observe")
        bad = None
        def walk(path):
            nonlocal bad
            for key in sorted(self.keys_of(s, Rec(path)), key=str):
                v = self.read_coord(s, path, key)
                if is_bot(v) and v[1] == "conflict": bad = bad or path + (key,)
                if isinstance(v, Rec) and v.path == path + (key,): walk(v.path)
                if isinstance(v, Lst):
                    for x in v.items: pass
        walk(())
        for path in sorted(self.store):       # spreads written in a node are forced too (their effects)
            if SPREAD in self.store[path]: self.spreads(s, path)
        self.fresh = set(); self.pending = []
        if bad and not self.bottom_at_read: return "refused at " + ".".join(str(x) for x in bad)
        return "ok"

    def read(self, expr):
        s = self.session("read")
        v = self.eval(s, expr, (), {}, None, (), [], ())
        return fmt(v), s["unanswered"]

    def digest(self):
        parts = []
        for path in sorted(self.store):
            for key in sorted(self.store[path], key=str):
                cs = sorted(str(c[:2]) for c in self.store[path][key])
                parts.append(f"{path}{key}={cs}")
        parts += sorted(f"{k}->{fmt(v)}" for k, v in self.answers.items())
        return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]

# ---------------- schedules ----------------
def writes_of(group):
    out = []
    for a in group:
        rec, key, expr, _ = ATOMS[a]
        out.append(((), "c", REC((key, expr))) if rec == "c" else ((), key, expr))
    return out

def run_schedule(p, groups, kind, rerun=False, bottom_at_read=False):
    """kind: one (one file), ev (each group evolved, one commit), com (each group evolved and committed), merged."""
    m = Model(rerun, bottom_at_read)
    steps = []
    if kind in ("one", "merged"):
        m.evolve(writes_of(p)); steps.append(m.commit())
    else:
        for i, g in enumerate(groups):
            m.evolve(writes_of(g))
            if kind == "com" or i == len(groups) - 1: steps.append(m.commit())
    refused = any(x.startswith("refused") for x in steps)
    reads, holes = [], 0
    for a in p:
        r, u = m.read(ATOMS[a][3]); reads.append(r); holes += u
    return {"refused": refused, "steps": steps, "reads": reads, "bytes": m.bytes, "root": m.digest(), "holes": holes}

if __name__ == "__main__":
    p = tuple(sys.argv[1].split(","))
    rr, br = "--rerun" in sys.argv, "--bottom-at-read" in sys.argv
    print("one", run_schedule(p, (p,), "one", rr, br))
    for k in range(2, len(p) + 1):
        for labels in itertools.product(range(k), repeat=len(p)):
            if set(labels) != set(range(k)): continue
            groups = tuple(tuple(a for a, l in zip(p, labels) if l == i) for i in range(k))
            for kind in ("ev", "com"):
                print(kind, [list(g) for g in groups], run_schedule(p, groups, kind, rr, br))
