"""Contact sheets for the art lab: cast, weapons, map kit, effects.

Run: python3 art/tools/sheets.py [out_dir]   (default art/previews)
Each sheet is built from the assets and their json, the way the game will read them.
"""

import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compose as c  # noqa: E402
import frame  # noqa: E402

BG = "#2b2d31"
PANEL = "#34373d"
TEXT = "#ece8dc"
DIM = "#9a9da5"
TEAM = {"blue": "#1f63d6", "orange": "#ff8c1a", "pink": "#ff8fcb", "yellow": "#f2d02b"}


def title(x, y, text, sub=None, size=44):
    out = [c.label(x, y, text, size, TEXT, "start", 800)]
    if sub:
        out.append(c.label(x, y + size * 0.9, sub, size * 0.5, DIM, "start", 500))
    return c.raw("".join(out))


def panel(x, y, w, h, colour=PANEL):
    return c.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{colour}"/>')


def tag(x, y, text, size=22, colour=TEXT, anchor="middle"):
    return c.raw(c.label(x, y, text, size, colour, anchor, 600))


def dot(x, y, colour="#ff2d55", r=5):
    return c.raw(f'<circle cx="{c.f(x)}" cy="{c.f(y)}" r="{r}" fill="{colour}" stroke="#000" stroke-width="1.5"/>')


# ---------------------------------------------------------------- cast

def cast_sheet(out):
    W, H = 2400, 2050
    parts, glow = [], []
    parts.append(title(60, 90, "Toy 01: the plastic army soldier",
                       "Cutout parts in SVG, assembled by rig.json and poses.json. Light from the upper left."))
    # 1. exploded parts with pivots
    parts.append(panel(40, 160, 1100, 820))
    parts.append(tag(70, 205, "Parts and pivots (red), author scale x0.9", 24, TEXT, "start"))
    r = c.rig()
    seen = set()
    layout = {"head.svg": (190, 480), "helmet.svg": (190, 270), "face_determined.svg": None,
              "torso.svg": (420, 430), "upper_arm.svg": (610, 380), "forearm.svg": (720, 380),
              "thigh.svg": (840, 380), "shin.svg": (960, 380),
              "jetpack_back.svg": (300, 760), "jetpack_team_blue.svg": (520, 760), "jetpack_front.svg": (740, 760)}
    for f_, pos in layout.items():
        if pos is None or f_ in seen:
            continue
        seen.add(f_)
        x, y = pos
        path = os.path.join(c.SOLDIER, f_)
        parts.append(c.place(path, x, y, scale=0.9))
        parts.append(dot(x, y))
        dy = 150 if "jetpack" in f_ else (70 if f_ == "helmet.svg" else 120)
        parts.append(tag(x, y + dy, f_.replace(".svg", "").replace("_", " "), 18, DIM))
    # jetpack assembled
    jx, jy = 960, 760
    for f_ in ("jetpack_back.svg", "jetpack_team_blue.svg", "jetpack_front.svg"):
        parts.append(c.place(os.path.join(c.SOLDIER, f_), jx, jy, scale=0.9))
    for s in r["sockets"]["thrust"]:
        parts.append(dot(jx + s["pos"][0] * 0.9, jy + s["pos"][1] * 0.9, "#ffd23a"))
    parts.append(tag(jx, jy + 150, "jetpack: 3 layers, nozzles (yellow)", 18, DIM))

    # 2. faces
    parts.append(panel(1180, 160, 1180, 820))
    parts.append(tag(1210, 205, "Faces: swap one sprite. Big, and at game size below", 24, TEXT, "start"))
    hp = [p for p in r["parts"] if p["name"] == "helmet"][0]["pos"]
    for i, face in enumerate(("determined", "cocky", "hurt", "shocked")):
        x = 1330 + i * 280
        for f_ in ("head.svg", f"face_{face}.svg"):
            parts.append(c.place(os.path.join(c.SOLDIER, f_), x, 560, scale=1.7))
        parts.append(c.place(os.path.join(c.SOLDIER, "helmet.svg"), x + hp[0] * 1.7, 560 + hp[1] * 1.7, scale=1.7))
        for f_ in ("head.svg", f"face_{face}.svg"):
            parts.append(c.place(os.path.join(c.SOLDIER, f_), x, 830, scale=0.25))
        parts.append(c.place(os.path.join(c.SOLDIER, "helmet.svg"), x + hp[0] * 0.25, 830 + hp[1] * 0.25, scale=0.25))
        for f_ in ("head.svg", f"face_{face}.svg"):
            parts.append(c.place(os.path.join(c.SOLDIER, f_), x, 940, scale=0.5))
        parts.append(c.place(os.path.join(c.SOLDIER, "helmet.svg"), x + hp[0] * 0.5, 940 + hp[1] * 0.5, scale=0.5))
        parts.append(tag(x, 690, face, 26))
    parts.append(tag(1210, 845, "1x", 18, DIM, "start"))
    parts.append(tag(1210, 945, "2x", 18, DIM, "start"))

    # 3. poses
    parts.append(panel(40, 1020, 2320, 990))
    parts.append(tag(70, 1065, "Four poses, author scale x1.1, then at game scale (1x) and 2x with the team outline",
                     24, TEXT, "start"))
    poses = [("stand", None), ("run", None), ("fly", "fly with thrust"), ("aim", None)]
    for i, (pn, lab) in enumerate(poses):
        x = 300 + i * 560
        info = {}
        g = c.toy(pn, root=(x, 1560), team="blue", scale=1.1, info=info)
        parts.append(g)
        if c.poses()[pn].get("thrust"):
            for m in info["nozzles"]:
                glow.append(c.place_m(os.path.join(c.ASSETS, "fx", "thrust_glow.svg"), m))
        if "muzzle" in info and pn == "aim":
            parts.append(c.place_m(os.path.join(c.ASSETS, "fx", "muzzle_flash.svg"), info["muzzle"]))
            glow.append(c.place_m(os.path.join(c.ASSETS, "fx", "muzzle_flash_glow.svg"), info["muzzle"]))
        parts.append(tag(x, 1630, lab or pn, 28))
        # game scale and 2x, two teams
        parts.append(c.toy(pn, root=(x - 140, 1900), team="orange", scale=0.25, outline=TEAM["orange"],
                           facing=-1))
        parts.append(c.toy(pn, root=(x - 60, 1900), team="blue", scale=0.25, outline=TEAM["blue"]))
        parts.append(c.toy(pn, root=(x + 110, 1960), team="pink", scale=0.5, outline=TEAM["pink"]))
    parts.append(tag(70, 1990, "1x = 90 px tall on a 720 px screen", 18, DIM, "start"))
    c.render_add(parts, glow, W, H, out, bg=BG)


def team_sheet(out):
    W, H = 2400, 760
    parts = [title(60, 90, "Team marks: battery wraps and wires, plus a thin outline",
                   "Same toy, every team. Greyscale layer for a runtime tint; baked colours ship too. "
                   "Colour-blind check by lightness: see the grey row.")]
    teams = [("grey", "tint source", None), ("blue", "blue", "blue"), ("orange", "orange", "orange"),
             ("pink", "pink", "pink"), ("yellow", "yellow", "yellow"), ("neutral", "free-for-all", None)]
    for i, (t, lab, oc) in enumerate(teams):
        x = 230 + i * 370
        parts.append(c.toy("stand", root=(x, 560), team=t, scale=0.9, outline=TEAM.get(oc)))
        parts.append(c.toy("stand", root=(x + 120, 690), team=t, scale=0.25, outline=TEAM.get(oc)))
        parts.append(tag(x, 620, lab, 26))
    tmp = out[:-4] + "_rgb.png"
    c.render_add(parts, [], W, H, tmp, bg=BG)
    # add a greyscale strip of the same image to show lightness separation
    from PIL import Image, ImageOps
    im = Image.open(tmp).convert("RGB")
    grey = ImageOps.grayscale(im.crop((0, 160, W, 720))).convert("RGB")
    sheet = Image.new("RGB", (W, H + 560), BG)
    sheet.paste(im, (0, 0))
    sheet.paste(grey, (0, H))
    sheet.save(out)
    os.remove(tmp)


# ---------------------------------------------------------------- weapons

def kit_sheet(out, collision=False):
    W, H = 2400, 1560
    k = frame.kit
    sub = ("Solid shapes red, platforms cyan. Polygons in kit.json." if collision else
           "Playable props: saturated, shaded, inked like the toys. Backdrop: pale, soft, no ink. Scale x0.18.")
    parts = [title(60, 90, "Bedroom kit" + (": collision" if collision else ""), sub)]
    parts.append(c.raw(f'<rect x="40" y="160" width="{W - 80}" height="{H - 200}" rx="18" fill="#d9e4ea"/>'))
    s = 0.18
    layout = [("bed", 80, 250), ("bookshelf", 820, 190), ("desk", 1260, 190), ("wall_tile", 1950, 250),
              ("toy_chest", 80, 860), ("wall_shelf", 470, 880), ("ceiling_fan", 760, 900), ("window", 1420, 840),
              ("poster", 1960, 880), ("book_stack", 120, 1330), ("block_star", 330, 1352),
              ("block_moon", 380, 1352), ("block_heart", 355, 1314), ("floor", 520, 1370), ("skirting", 840, 1380)]
    labels = {"block_star": None, "block_moon": None, "block_heart": None}
    parts.append(tag(380, 1440, "blocks", 22, "#3a4652"))
    for name, x, y in layout:
        e = k(name)
        path = os.path.join(frame.KIT, e["file"])
        parts.append(c.place(path, x, y, scale=s, topleft=True))
        if collision:
            for sh in e["collision"]:
                pts = " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in sh["poly"])
                col = "#ff2d55" if sh["type"] == "solid" else "#00b8ff"
                parts.append(c.raw(f'<polygon points="{pts}" fill="{col}" fill-opacity="0.22" stroke="{col}" '
                                   f'stroke-width="2"/>'))
        lab = labels.get(name, name.replace("_", " "))
        if lab:
            parts.append(tag(x + e["size"][0] * s / 2, y + e["size"][1] * s + 30, lab, 22, "#3a4652"))
    # a toy for scale
    parts.append(c.toy("stand", root=(1160, 1440), team="blue", scale=s, outline=TEAM["blue"]))
    parts.append(tag(1160, 1480, "toy, same scale", 20, "#3a4652"))
    c.render_add(parts, [], W, H, out, bg=BG)


# ---------------------------------------------------------------- effects

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(c.ROOT, "art", "previews")
    os.makedirs(out, exist_ok=True)
    for fn, name in ((cast_sheet, "cast_sheet.png"), (team_sheet, "team_sheet.png"),
                     (kit_sheet, "kit_sheet.png"),
                     (lambda p: kit_sheet(p, collision=True), "kit_collision.png")):
        print(fn(os.path.join(out, name)) or os.path.join(out, name))


if __name__ == "__main__":
    main()
