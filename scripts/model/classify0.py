#!/usr/bin/env python3
"""Sort an oracle0.py run's differences by how bad they are, closed and dangling programs apart.

Each differing schedule gets the worst label that applies:
  refused  - one file is taken, the schedule is refused (or the other way round)
  bytes    - a different number of bytes written by effects
  lost     - a query that reads a value in one file reads _ (or the reverse)
  value    - a query reads another value
  mark     - readings differ only in the `;; %effect:` mark
  root     - only the root differs
usage: classify0.py FILE.jsonl
"""
import json, sys
from collections import Counter, defaultdict

ORDER = ["refused", "bytes", "lost", "value", "mark", "root"]
def strip(s): return s.split(" ;; %effect:")[0].strip()
def label(base, o, which):
    if "refused" in which: return "refused"
    if "bytes" in which: return "bytes"
    if "reads" in which:
        pairs = list(zip(base["reads"], o["reads"]))
        if any((strip(a) == "_") != (strip(b) == "_") for a, b in pairs): return "lost"
        if any(strip(a) != strip(b) for a, b in pairs): return "value"
        return "mark"
    return "root"

def main():
    progs = {"closed": Counter(), "dangling": Counter()}; scheds = {"closed": Counter(), "dangling": Counter()}
    total = Counter(); nsched = Counter()
    for line in open(sys.argv[1]):
        r = json.loads(line); c = "closed" if r.get("closed") else "dangling"
        total[c] += 1; nsched[c] += r["n"]
        labels = set()
        for d in r["diffs"]:
            l = label(r["base"], d["obs"], d["which"]); labels.add(l); scheds[c][l] += 1
        m = r.get("merged")
        if m and m["which"]: labels.add("G'-" + label(r["base"], m["obs"], m["which"]))
        worst = min((l for l in labels if not l.startswith("G'")), key=ORDER.index, default=None)
        if worst: progs[c]["worst " + worst] += 1
        for l in labels: progs[c][l] += 1
    for c in ("closed", "dangling"):
        print(f"{c}: programs {total[c]}, schedules {nsched[c]}")
        print("  programs by worst label: " + ", ".join(f"{l} {progs[c]['worst ' + l]}" for l in ORDER))
        print("  programs with the label: " + ", ".join(f"{l} {progs[c][l]}" for l in ORDER))
        print("  schedules with the label: " + ", ".join(f"{l} {scheds[c][l]}" for l in ORDER))
        print("  G' (merged): " + ", ".join(f"{l} {progs[c]['G' + chr(39) + '-' + l]}" for l in ORDER if progs[c]['G' + chr(39) + '-' + l]))

if __name__ == "__main__":
    main()
