"""Draws the pictures of the "What you get" carousel from our own real data, into img/:

    python src/make_show.py

  show-trailer.svg  the plan the trailer maker made for the Chicken Problem trailer: the song's energy arc with its hits,
                    and under it the 64 shots it cut to them (C:/Dev/song-trailer/out: the song map and the shot list)
  show-tools.svg    the Unity tools our games run on, one dot each, in their groups (the toolkit's unity-assets/README.md)
  ui-1..6.webp      in-game captures of Chicken Problem's UI, for the slideshow

The numbers the page quotes (shots, hits, tools) are printed at the end: keep the strings in i18n/ in step with them.
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "img")
SONG = "C:/Dev/song-trailer/out/country_rock_edit/country_rock_edit.songmap.json"
SHOTS = "C:/Dev/song-trailer/out/chicken_problem_sketch/shotlist.txt"
TOOLS = "C:/Dev/turf/tools/gamedev-tools/unity-assets/README.md"
B96 = "C:/Users/twolo/AppData/Local/Temp/claude/6cee06f0bd3ba68e/35226479-c768-437e-86d4-72725a6d2ea1/scratchpad/b96/page/"
UI = [B96 + "5_card_mountain_picked.png",
      "C:/Dev/chicken-stage/shopd4/show/1_shop.jpg",
      "C:/Dev/chicken-stage/d4hud/shots/page2/2_break_row.png",
      ("C:/Users/twolo/Downloads/MOGGED-Trailer-Xbox-CLEAN.mp4", 1.36),   # MOGGED's trailer: the last frames of its first shot (the mirror), before the cut at 1.40 s
      "C:/Dev/chicken-stage/menusd4b/page/3_accessibility_1C.jpg",
      "C:/Dev/chicken-stage/loadscreens/page7/3_game_single_bear.jpg"]
W, H = 1120, 630
ORANGE = "#d97757"


def trailer():
    song = json.load(open(SONG, encoding="utf-8"))
    dur = song["duration"]
    shots = []
    for line in open(SHOTS, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 8 or not p[0].strip().isdigit():
            continue
        shots.append({"a": float(p[1]), "b": float(p[2]), "kind": p[5].strip(), "why": p[7]})
    hits = song["hits"]
    x0, x1 = 64.0, W - 64.0
    top, base = 150.0, 322.0      # the arc's band
    row, rh = 404.0, 64.0         # the shots' row

    def X(t):
        return x0 + (x1 - x0) * t / dur

    # the energy arc: smoothed, a point every ~0.45 s
    ts, en = song["curves"]["times"], song["curves"]["energy"]
    step = max(1, int(len(ts) / (dur / 0.45)))
    pts = []
    for i in range(0, len(ts), step):
        lo, hi = max(0, i - step), min(len(ts), i + step + 1)
        pts.append((ts[i], sum(en[lo:hi]) / (hi - lo)))
    if pts[-1][0] < dur:
        pts.append((dur, pts[-1][1]))
    # drawn between the song's own quietest and loudest moments (its closing fade aside), so its shape shows
    body = sorted(e for t, e in pts if t < dur * 0.95)
    floor, peak = body[0] - 0.06, max(e for _, e in pts)

    def Y(e):
        return base - (base - top) * max(0.0, (e - floor) / (peak - floor))

    def arc_y(t):
        for (ta, ea), (tb, eb) in zip(pts, pts[1:]):
            if ta <= t <= tb:
                return Y(ea + (eb - ea) * ((t - ta) / (tb - ta) if tb > ta else 0))
        return Y(pts[-1][1])

    line = " ".join("%s%.1f,%.1f" % ("M" if i == 0 else "L", X(t), Y(e)) for i, (t, e) in enumerate(pts))
    area = line + " L%.1f,%.1f L%.1f,%.1f Z" % (x1, base + 8, x0, base + 8)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" fill="none">' % (W, H),
         "<style>",
         ".ph{animation:ph 12s linear infinite}",
         "@keyframes ph{from{transform:translateX(0)}to{transform:translateX(%.1fpx)}}" % (x1 - x0),
         "@media (prefers-reduced-motion:reduce){.ph{animation:none;opacity:0}}",
         "</style>",
         '<defs><linearGradient id="a" x1="0" y1="%d" x2="0" y2="%d" gradientUnits="userSpaceOnUse">' % (top, base + 8),
         '<stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         '<linearGradient id="p" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>',
         '<stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient></defs>',
         '<path d="%s" fill="url(#a)"/>' % area]
    # the shots, and a thread from each hit to the shot that lands on it
    on_hit = 0
    blocks, threads = [], []
    for s in shots:
        xa, xb = X(s["a"]) + 1.5, X(s["b"]) - 1.5
        near = min(hits, key=lambda h: abs(h["time"] - s["a"]))
        lands = abs(near["time"] - s["a"]) <= 0.2
        on_hit += lands
        kind = s["kind"]
        if kind == "title":
            blocks.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="#f4f4f5"/>' % (xa, row, xb - xa, rh))
        elif kind == "reveal":
            blocks.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="%s"/>' % (xa, row, xb - xa, rh, ORANGE))
        elif kind == "card":
            blocks.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" stroke="#fff" stroke-opacity=".34" stroke-width="1.5"/>'
                          % (xa + 0.75, row + 0.75, xb - xa - 1.5, rh - 1.5))
        else:
            blocks.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="#fff" fill-opacity="%s"/>'
                          % (xa, row, xb - xa, rh, ".2" if kind == "story" else ".11"))
        if lands:
            hx = X(near["time"])
            threads.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-opacity=".5" stroke-width="1.2"/>'
                           % (hx, arc_y(near["time"]) + 7, X(s["a"]) + 1.5, row - 6, ORANGE))
            blocks.append('<rect x="%.1f" y="%.1f" width="2.6" height="%.1f" rx="1.3" fill="%s"/>' % (X(s["a"]) + 1.5, row, rh, ORANGE))
    o += threads
    o.append('<path d="%s" stroke="#e7e7ea" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % line)
    for h in hits:
        r = 3.2 + 3.6 * float(h.get("strength", 0.5))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (X(h["time"]), arc_y(h["time"]), r, ORANGE))
    o += blocks
    # the playhead
    o.append('<g class="ph"><rect x="%.1f" y="%.1f" width="70" height="%.1f" fill="url(#p)"/>' % (x0 - 70, top - 30, row + rh + 20 - (top - 30)))
    o.append('<path d="M%.1f,%.1f V%.1f" stroke="#fff" stroke-opacity=".8" stroke-width="1.6"/></g>' % (x0, top - 30, row + rh + 20))
    o.append("</svg>")
    open(os.path.join(IMG, "show-trailer.svg"), "w", encoding="utf-8", newline="\n").write("\n".join(o))
    return len(shots), len(hits), on_hit


def tools():
    groups, cur = [], None
    for l in open(TOOLS, encoding="utf-8"):
        if l.startswith("## "):
            if l.startswith("## Tools we own"):
                break
            cur = [l[3:].strip(), 0]
            groups.append(cur)
        elif cur and re.match(r"\| .+ \| .+ \| \[find it\]", l):
            cur[1] += 1
    cx, cy = W / 2, H / 2
    radii = [148, 183, 218]
    cols = sum(math.ceil(n / len(radii)) for _, n in groups)
    gap = 0.55                                     # the space between two groups, in columns
    stepa = 360.0 / (cols + gap * len(groups))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" fill="none">' % (W, H),
         "<style>",
         ".ring{transform-origin:%.0fpx %.0fpx;animation:turn 150s linear infinite}" % (cx, cy),
         "@keyframes turn{to{transform:rotate(360deg)}}",
         ".tw{animation:tw 4.2s ease-in-out infinite}",
         "@keyframes tw{0%,100%{opacity:.34}50%{opacity:1}}",
         "@media (prefers-reduced-motion:reduce){.ring,.tw{animation:none}}",
         "</style>",
         '<defs><radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>',
         '<circle cx="%.0f" cy="%.0f" r="170" fill="url(#g)"/>' % (cx, cy),
         '<g class="ring">']
    ang, k, total = -90.0, 0, 0
    for name, n in groups:
        ncol = math.ceil(n / len(radii))
        a0, a1 = ang - stepa * 0.42, ang + stepa * (ncol - 1) + stepa * 0.42
        ra = radii[-1] + 34

        def pt(a, r):
            return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        (xa, ya), (xb, yb) = pt(a0, ra), pt(a1, ra)
        o.append('<path d="M%.1f,%.1f A%d,%d 0 %d 1 %.1f,%.1f" stroke="#fff" stroke-opacity=".22" stroke-width="1.5" stroke-linecap="round"/>'
                 % (xa, ya, ra, ra, 1 if a1 - a0 > 180 else 0, xb, yb))
        for i in range(n):
            c, r = divmod(i, len(radii))
            x, y = pt(ang + stepa * c, radii[r])
            tw = (k * 7 + 3) % 5 == 0
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f4f4f5"%s/>'
                     % (x, y, 5.6 + r * 0.9, ' class="tw" style="animation-delay:-%.1fs"' % ((k * 1.37) % 4.2) if tw else ' fill-opacity=".62"'))
            k += 1
        total += n
        ang += stepa * (ncol + gap)
    o.append("</g>")
    # the Unity mark in the middle
    mark = open(os.path.join(IMG, "icons", "si-unity.svg"), encoding="utf-8").read()
    d = re.search(r'<path d="([^"]+)"', mark).group(1)
    s = 3.4
    o.append('<path transform="translate(%.1f %.1f) scale(%.2f)" d="%s" fill="#f4f4f5"/>' % (cx - 12 * s, cy - 12 * s, s, d))
    o.append("</svg>")
    open(os.path.join(IMG, "show-tools.svg"), "w", encoding="utf-8", newline="\n").write("\n".join(o))
    return total, [(g, n) for g, n in groups]


def ui():
    from PIL import Image
    import subprocess
    import tempfile
    for i, p in enumerate(UI, 1):
        if isinstance(p, tuple):                      # a frame of a video: (file, seconds)
            shot = os.path.join(tempfile.gettempdir(), "show-frame-%d.png" % i)
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(p[1]), "-i", p[0], "-frames:v", "1", shot], check=True)
            p = shot
        im = Image.open(p).convert("RGB")
        w, h = im.size
        if abs(w / h - 16 / 9) > 0.01:              # centre crop to 16:9
            nh = int(w * 9 / 16)
            if nh <= h:
                im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            else:
                nw = int(h * 16 / 9)
                im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        im = im.resize((1280, 720), Image.LANCZOS)
        im.save(os.path.join(IMG, "ui-%d.webp" % i), "WEBP", quality=80, method=6)
    return len(UI)


if __name__ == "__main__":
    n_shots, n_hits, n_on = trailer()
    n_tools, groups = tools()
    n_ui = ui()
    print("trailer: %d shots, %d hits in the song, %d shots start on a hit" % (n_shots, n_hits, n_on))
    print("tools: %d" % n_tools, groups)
    print("ui pictures: %d" % n_ui)
