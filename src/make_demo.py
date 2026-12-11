# The first screen's demo (12/11): the Trailer Maker at work, above the first buy button.
# Its own outputs for our next game: the sketch cut it made from one song (a video, no sound: the song is licensed for
# the trailer, not for this page) and that song's map with the 64 planned shots, drawn in the page's own look so the
# page can run a playhead over it in step with the video.
#   python src/make_demo.py          writes img/demo-trailer.mp4, img/demo-trailer.webp, img/icons/demo-plan.svg
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "img")
SONG = "C:/Dev/song-trailer/out/country_rock_edit/country_rock_edit.songmap.json"
SHOTS = "C:/Dev/song-trailer/out/chicken_problem_sketch/shotlist.txt"
CUT = "C:/Dev/song-trailer/out/chicken_problem_sketch/chicken_problem_sketch.mp4"
ORANGE = "#d97757"
W, H = 1000, 132
X0, X1 = 8.0, 992.0


def plan():
    song = json.load(open(SONG, encoding="utf-8"))
    dur = song["duration"]
    shots = []
    for line in open(SHOTS, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 8 or not p[0].strip().isdigit():
            continue
        shots.append({"a": float(p[1]), "b": float(p[2]), "kind": p[5].strip()})
    hits = song["hits"]
    top, base = 12.0, 64.0     # the song's energy
    row, rh = 86.0, 36.0       # the shots

    def X(t):
        return X0 + (X1 - X0) * t / dur

    ts, en = song["curves"]["times"], song["curves"]["energy"]
    step = max(1, int(len(ts) / (dur / 0.45)))
    pts = []
    for i in range(0, len(ts), step):
        lo, hi = max(0, i - step), min(len(ts), i + step + 1)
        pts.append((ts[i], sum(en[lo:hi]) / (hi - lo)))
    if pts[-1][0] < dur:
        pts.append((dur, pts[-1][1]))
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
    area = line + " L%.1f,%.1f L%.1f,%.1f Z" % (X1, base + 6, X0, base + 6)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">' % (W, H),
         '<g class="dp" data-x0="%g" data-x1="%g" data-dur="%.3f" fill="none">' % (X0, X1, dur),
         '<defs><linearGradient id="dp-a" x1="0" y1="%d" x2="0" y2="%d" gradientUnits="userSpaceOnUse">' % (top, base + 6),
         '<stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         '<linearGradient id="dp-p" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>',
         '<stop offset="1" stop-color="#fff" stop-opacity=".12"/></linearGradient></defs>',
         '<path d="%s" fill="url(#dp-a)"/>' % area]
    blocks, threads, on_hit = [], [], 0
    for s in shots:
        xa, xb = X(s["a"]) + 0.8, X(s["b"]) - 0.8
        near = min(hits, key=lambda h: abs(h["time"] - s["a"]))
        lands = abs(near["time"] - s["a"]) <= 0.2
        on_hit += lands
        kind = s["kind"]
        tag = 'class="dp-s%s" data-a="%.3f"' % (" dp-hit" if lands else "", s["a"])
        if kind == "card":
            blocks.append('<rect %s x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" stroke="#fff" stroke-opacity=".34" stroke-width="1.2"/>'
                          % (tag, xa + 0.6, row + 0.6, max(1.0, xb - xa - 1.2), rh - 1.2))
        else:
            op = "1" if kind == "title" else ".5" if kind == "reveal" else ".2" if kind == "story" else ".11"
            blocks.append('<rect %s x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#fff" fill-opacity="%s"/>'
                          % (tag, xa, row, max(1.0, xb - xa), rh, op))
        if lands:
            threads.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-opacity=".5" stroke-width="1"/>'
                           % (X(near["time"]), arc_y(near["time"]) + 5, X(s["a"]) + 0.8, row - 4, ORANGE))
            blocks.append('<rect x="%.1f" y="%.1f" width="1.8" height="%.1f" rx=".9" fill="%s"/>' % (X(s["a"]) + 0.8, row, rh, ORANGE))
    o += threads
    o.append('<path d="%s" stroke="#e7e7ea" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' % line)
    for h in hits:
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (X(h["time"]), arc_y(h["time"]), 2.0 + 2.4 * float(h.get("strength", 0.5)), ORANGE))
    o += blocks
    # the playhead, drawn at x = 0: the page moves it
    o.append('<g class="dp-ph" transform="translate(%.1f,0)"><rect x="-46" y="2" width="46" height="%.1f" fill="url(#dp-p)"/>' % (X0, H - 6))
    o.append('<path d="M0,2 V%.1f" stroke="#fff" stroke-opacity=".9" stroke-width="1.4"/></g>' % (H - 4))
    o.append("</g></svg>")
    open(os.path.join(IMG, "icons", "demo-plan.svg"), "w", encoding="utf-8", newline="\n").write("".join(o))
    return len(shots), len(hits), on_hit, dur


def video():
    out = os.path.join(IMG, "demo-trailer.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", CUT, "-an", "-vf", "scale=854:480:flags=lanczos", "-c:v", "libx264",
                    "-preset", "slow", "-crf", "32", "-pix_fmt", "yuv420p", "-profile:v", "main", "-movflags", "+faststart",
                    "-g", "48", out], check=True)
    poster = os.path.join(IMG, "demo-trailer.webp")  # the golden egg, 3 s in
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3.0", "-i", CUT, "-frames:v", "1", "-vf", "scale=854:480:flags=lanczos",
                    "-c:v", "libwebp", "-quality", "80", poster], check=True)
    return os.path.getsize(out), os.path.getsize(poster)


if __name__ == "__main__":
    n, hits, on_hit, dur = plan()
    size, psize = video()
    print("plan: %d shots, %d hits, %d on a hit, %.1f s; video %d KB, poster %d KB" % (n, hits, on_hit, dur, size // 1024, psize // 1024))
