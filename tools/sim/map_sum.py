#!/usr/bin/env python3
"""Adds up runs of tools/sim/map_check.gd: map_sum.py out.json run1.json run2.json ...
Prints what the map check asks, the pickups nobody takes and the spawns nobody gets."""
import json, sys

runs = [json.load(open(f)) for f in sys.argv[2:]]
out = dict(runs[0])
for r in runs[1:]:
    for k in ("went", "hits", "pops", "spawns", "taken", "trapped_at"):
        out[k] = {**out[k], **{c: out[k].get(c, 0) + v for c, v in r[k].items()}}
    for k in ("matches", "unsafe", "spawn_count", "trapped", "kills", "stuck", "unstick", "bad"):
        out[k] = out[k] + r[k]
    out["longest"] = max(out["longest"], r["longest"])
json.dump(out, open(sys.argv[1], "w"))
print(f"{out['map']}: {out['matches']} matches, {out['kills']} pops, {out['stuck']} stuck, longest still {out['longest']:.0f} s, {out['unstick']} nudges, "
      f"{sum('outside' in b for b in out['bad'])} samples outside the bounds, {out['unsafe']} of {out['spawn_count']} spawns beside an enemy with a safer point free, "
      f"{out['trapped']} popped within 3 s of a spawn")
print("  spawns:", dict(sorted(out["spawns"].items(), key=lambda t: t[1])))
print("  popped within 3 s, by spawn:", dict(sorted(out["trapped_at"].items(), key=lambda t: t[1])))
print("  pickups:", dict(sorted(out["taken"].items(), key=lambda t: t[1])))
for b in out["bad"][:12]:
    print("  ", b)
