"""Draws the small animated scenes of the page: one per "What you get" card that has no picture, and two for the
"doing now" carousel. Each is written to img/icons/sc-<name>.svg; the page inlines it with {{icon_raw:sc-<name>}} inside
<svg class="an" viewBox="0 0 240 120">, and style.css (the "scenes" block) animates it.

    python src/make_scenes.py

Every scene shows what its tool does, and no two share an idea:
  rules     agents tick through CLAUDE.md, then work in Unity for you     todo     questions from agents land in one list, a tap answers
  review    a circle drawn on a screenshot, Looks good, back it goes        dash     the same live rows on a monitor and a phone
  store     one file lights 16 languages                                    camera   a camera dollies round the subject, REC
  blog      an agent snaps its work, it posts itself                                  sync     a change on one machine reaches the others
  lessons   what worked and what didn't, fed to an agent                    next     updates drop into the box, the version ticks
  games     30 days tick by as two games fill to over 70%                   sounds   picked from the pile, placed into the game
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "img", "icons")
UNITY = re.search(r'<path d="([^"]+)"', open(os.path.join(OUT, "si-unity.svg"), encoding="utf-8").read()).group(1)
THUMB = ('<path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 '
         '2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/>')
PAD = ("M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414"
       "A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151"
       "A4 4 0 0 0 17.32 5z")


def bot(s=1.0):
    """An agent's head, centred on 0,0."""
    return ('<g transform="scale(%s)"><rect class="l bf" x="-11" y="-8" width="22" height="17" rx="5"/><circle class="f" cx="-4.2" cy="0.5" r="1.9"/>'
            '<circle class="f" cx="4.2" cy="0.5" r="1.9"/><path class="l" d="M0 -8v-5"/><circle class="f" cx="0" cy="-14.5" r="1.7"/></g>' % s)


def rules():
    o = ['<rect class="d" x="26" y="14" width="74" height="92" rx="8"/><text class="t" x="35" y="29">CLAUDE.md</text>']
    for i, w in enumerate((40, 34, 42, 30, 38)):
        y = 42 + i * 13
        o.append('<rect class="g" x="35" y="%d" width="%d" height="4" rx="2"/><path class="as an-ru-c" style="--i:%d" d="M83 %dl3 3 6-6.5"/>' % (y - 2, w, i, y))
    o.append('<path class="d" stroke-dasharray="2 6" d="M110 60H176"/>')
    o.append('<circle class="as an-ru-ring" cx="204" cy="60" r="20"/>')
    o.append('<g class="an-ru-u"><g transform="translate(186 42) scale(1.5)"><path class="f" d="%s"/></g></g>' % UNITY)
    o.append('<g class="an-ru-bot">%s</g>' % bot())
    return o


def todo():
    o = ['<rect class="d" x="112" y="12" width="104" height="96" rx="10"/>']
    for i, (by, ry) in enumerate(((28, 34), (60, 60), (92, 86))):
        o.append('<g transform="translate(28 %d)">%s</g>' % (by + 3, bot(0.8)))
        o.append('<rect class="g" x="140" y="%d" width="62" height="4" rx="2"/><rect class="g" x="140" y="%d" width="40" height="4" rx="2"/>' % (ry - 6, ry + 2))
        o.append('<g class="an-td-q" style="--i:%d;--by:%dpx;--ry:%dpx"><circle class="a" r="7.5"/><text class="tq" y="3.2" text-anchor="middle">?</text></g>' % (i, by, ry))
        o.append('<g class="an-td-k" style="--i:%d"><circle class="f" cx="126" cy="%d" r="7.5"/><path class="kk" d="M122.4 %dl2.6 2.6 5-5.4"/></g>' % (i, ry, ry))
        o.append('<circle class="l an-td-t" style="--i:%d" cx="126" cy="%d" r="11"/>' % (i, ry))
    return o


def review():
    return ['<g class="an-rv-shot"><rect class="l bf" x="62" y="10" width="116" height="74" rx="8"/><path class="d2" d="M70 76l24-28 14 14 18-22 32 36z"/>'
            '<circle class="g" cx="152" cy="32" r="7"/><circle class="as an-rv-pen" cx="152" cy="32" r="14" pathLength="1"/></g>',
            '<g class="an-rv-btn"><rect class="l bf" x="92" y="93" width="56" height="20" rx="10"/><rect class="a an-rv-ok" x="92" y="93" width="56" height="20" rx="10"/>'
            '<g class="l" transform="translate(112.8 96.2) scale(0.6)">%s</g></g>' % THUMB]


def dash():
    o = ['<rect class="d" x="20" y="14" width="134" height="92" rx="9"/><path class="d" d="M20 30H154"/><circle class="g" cx="30" cy="22" r="2"/><circle class="g" cx="37" cy="22" r="2"/>',
         '<rect class="d" x="172" y="18" width="48" height="84" rx="9"/><path class="d" d="M190 25h12"/>']
    for i, (w, pw) in enumerate(((70, 20), (54, 14), (82, 22), (62, 16))):
        for cx, y, r, bx, bw in ((34, 44 + i * 15, 4.4, 46, w), (183, 40 + i * 14, 3.4, 191, pw)):
            o.append('<circle class="g" cx="%d" cy="%d" r="%s"/><circle class="a an-db-w" style="--i:%d" cx="%d" cy="%d" r="%s"/>' % (cx, y, r, i, cx, y, r))
            o.append('<g class="an-db-k" style="--i:%d"><circle class="f" cx="%d" cy="%d" r="%s"/><path class="kk" d="M%.1f %dl%.1f %.1f %.1f -%.1f"/></g>'
                     % (i, cx, y, r + 0.3, cx - r * 0.5, y, r * 0.36, r * 0.36, r * 0.7, r * 0.75))
            o.append('<rect class="g" x="%d" y="%d" width="%d" height="4" rx="2"/>' % (bx, y - 2, bw))
    return o


def store():
    o = ['<path class="l" d="M30 34h20l12 12v40a4 4 0 0 1-4 4H30a4 4 0 0 1-4-4V38a4 4 0 0 1 4-4z"/><path class="l" d="M50 34v12h12"/>',
         '<rect class="g" x="33" y="56" width="22" height="4" rx="2"/><rect class="g" x="33" y="65" width="16" height="4" rx="2"/><rect class="g" x="33" y="74" width="20" height="4" rx="2"/>',
         '<path class="d" stroke-dasharray="2 5" d="M70 60H94"/><circle class="a an-st-dot" cx="70" cy="60" r="3"/>']
    codes = "EN 简 繁 JA KO RU UK DE FR IT ES LA PT PL TR VI".split()
    for n, c in enumerate(codes):
        x, y = 100 + (n % 4) * 29, 13 + (n // 4) * 24.5
        o.append('<g class="an-st-c" style="--i:%d"><rect class="cb" x="%s" y="%s" width="25" height="19" rx="5"/><text class="t" x="%s" y="%s" text-anchor="middle">%s</text></g>'
                 % (n, x, y, x + 12.5, y + 12.6, c))
    return o


def camera():
    rail = "M34 56Q120 144 206 56"
    return ['<path class="d" stroke-dasharray="3 6" d="%s"/>' % rail,
            '<path class="d" d="M86 32v-8h8M146 24h8v8M154 80v8h-8M94 88h-8v-8"/>',
            '<path class="g2" d="M120 36l20 10-20 10-20-10z"/><path class="g" d="M100 46l20 10v22l-20-10z"/><path class="d2" d="M140 46l-20 10v22l20-10z"/>',
            '<circle class="an-cm-rec" cx="108" cy="13" r="3.2"/><text class="t" x="115" y="16">REC</text>',
            '<g><path class="d" d="M-4 -10L-15 -38M4 -10L15 -38"/><rect class="l bf" x="-11" y="-3" width="22" height="14" rx="3.5"/><path class="l bf" d="M-5 -3l-2-7h14l-2 7"/>'
            '<circle class="an-cm-rec" cx="6.5" cy="4" r="1.9"/>'
            '<animateMotion dur="7s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="spline" '
            'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" path="%s"/></g>' % rail]


def blog():
    o = ['<g transform="translate(40 64)">%s</g>' % bot(1.15),
         '<circle class="l an-bl-flash" cx="74" cy="58" r="12"/>',
         '<rect class="d" x="104" y="8" width="112" height="104" rx="10"/>']
    for k, y in enumerate((40, 68, 96)):
        row = ('<rect class="g" x="114" y="%d" width="26" height="18" rx="3.5"/><path class="d2" d="M117 %dl7-9 5 5 5-7 6 11z"/>'
               '<rect class="%s" x="147" y="%d" width="%d" height="4" rx="2"/><rect class="g" x="147" y="%d" width="%d" height="4" rx="2"/>'
               % (y - 9, y + 7, "f" if k == 0 else "g", y - 6, (54, 46, 50)[k], y + 2, (38, 30, 42)[k]))
        if k == 0:
            row = '<g class="an-bl-new">%s<circle class="a" cx="207" cy="%d" r="3"/></g>' % (row, y - 4)
        o.append(row)
    o.append('<g class="an-bl-shot"><rect class="l bf" x="-13" y="-9" width="26" height="18" rx="3.5"/><path class="d2" d="M-10 7l7-9 5 5 5-7 6 11z"/></g>')
    return o


def sync():
    return ['<path class="d" d="M62 64L104 40M136 40L178 64M68 84H172"/>',
            '<rect class="l bf" x="28" y="62" width="32" height="22" rx="3"/><path class="l" d="M22 90h44"/><rect class="a an-sy-fa" x="31.5" y="65.5" width="25" height="15" rx="1.5"/>',
            '<rect class="l bf" x="106" y="10" width="28" height="38" rx="4"/><rect class="a an-sy-fb" x="109.5" y="13.5" width="21" height="31" rx="2"/>'
            '<path class="d" d="M112 21h16M112 29h16"/><circle class="g" cx="114" cy="39" r="1.7"/>',
            '<rect class="l bf" x="180" y="60" width="34" height="24" rx="3"/><path class="l" d="M197 84v6M188 90h18"/><rect class="a an-sy-fc" x="183.5" y="63.5" width="27" height="17" rx="1.5"/>',
            '<circle class="f an-sy-p1" r="3.2"/><circle class="f an-sy-p2" r="3.2"/><circle class="f an-sy-p3" r="3.2"/><circle class="f an-sy-p4" r="3.2"/>']


def lessons():
    o = ['<rect class="d" x="30" y="36" width="46" height="56" rx="6" transform="rotate(-9 53 64)"/><rect class="d" x="33" y="34" width="46" height="56" rx="6" transform="rotate(5 56 62)"/>',
         '<rect class="l bf" x="32" y="32" width="46" height="56" rx="6"/>']
    for k, y in enumerate((46, 60, 74)):
        mark = '<path class="as" d="M39 %dl2.4 2.4 4.6-5"/>' % y if k != 1 else '<path class="l" d="M39.6 %sl4.8 4.8m0-4.8l-4.8 4.8"/>' % (y - 2.4)
        o.append(mark + '<rect class="g" x="50" y="%d" width="%d" height="4" rx="2"/>' % (y - 2, (20, 14, 18)[k]))
    o.append('<rect class="l bf" x="160" y="44" width="44" height="38" rx="10"/><circle class="f" cx="173" cy="62" r="3"/><circle class="f" cx="191" cy="62" r="3"/>'
             '<path class="l" d="M176 72h12"/><path class="l" d="M182 44v-7"/><circle class="f" cx="182" cy="35" r="2.4"/>')
    for i in range(4):
        o.append('<rect class="g" x="%d" y="94" width="9" height="4" rx="2"/><rect class="a an-ls-p" style="--i:%d" x="%d" y="94" width="9" height="4" rx="2"/>' % (160 + i * 11.7, i, 160 + i * 11.7))
        mark = '<path class="as" d="M-4 0l2.6 2.6 5-5.4"/>' if i % 2 == 0 else '<path class="l" d="M-3 -3l6 6m0-6l-6 6"/>'
        o.append('<g class="an-ls-n" style="--i:%d"><rect class="l bf" x="-11" y="-8" width="22" height="16" rx="4"/>%s</g>' % (i, mark))
    return o


def nxt():
    o = ['<g class="an-nx-box"><path class="l" d="M62 50v38a8 8 0 0 0 8 8h60a8 8 0 0 0 8-8V50"/>'
         '<rect class="g" x="74" y="72" width="13" height="13" rx="3"/><rect class="g" x="93.5" y="72" width="13" height="13" rx="3"/><rect class="g" x="113" y="72" width="13" height="13" rx="3"/></g>',
         '<rect class="d" x="152" y="56" width="46" height="24" rx="12"/><path class="d" stroke-dasharray="2 6" d="M100 2V44"/>']
    for i in range(3):
        o.append('<text class="t tv an-nx-v" style="--i:%d" x="175" y="71.4" text-anchor="middle">v2.%d</text>' % (i, i + 1))
        o.append('<g class="an-nx-c" style="--i:%d"><rect class="l bf" x="-9" y="-9" width="18" height="18" rx="4"/><path class="as" d="M-4 0h8M0 -4v8"/></g>' % i)
    return o


def games():
    o = ['<clipPath id="an-gm-days"><rect class="an-gm-run" x="28" y="10" width="186" height="16"/></clipPath>']
    ticks = "".join('<rect x="%.1f" y="13" width="3" height="9" rx="1.5"/>' % (30 + i * 6.2) for i in range(30))
    o.append('<g class="g">%s</g><g class="vf" clip-path="url(#an-gm-days)">%s</g>' % (ticks, ticks))
    o.append('<g class="cal"><rect x="12" y="12" width="11" height="11" rx="2.4"/><path d="M12 16h11M15.4 10.4v3M19.6 10.4v3"/></g>')
    for n, (gx, lv) in enumerate(((36, 4.3), (132, 3.5))):
        o.append('<g transform="translate(%d 34) scale(3)"><clipPath id="an-gm-c%d"><path d="%s"/></clipPath>'
                 '<g clip-path="url(#an-gm-c%d)"><rect class="vf an-gm-liq" style="--lv:%spx" x="0" y="5" width="24" height="15"/></g>'
                 '<path class="pad" d="%s"/><path class="pad" d="M6 11h4M8 9v4"/><path class="pad dot" d="M15 12h.01M18 10h.01"/></g>' % (gx, n, PAD, n, lv, PAD))
    return o


def sounds():
    def bars(cls, hs=(8, 13, 6, 10)):
        return "".join('<rect class="%s" x="%.1f" y="%.1f" width="2.2" height="%d" rx="1.1"/>' % (cls, -7.1 + k * 4, -h / 2, h) for k, h in enumerate(hs))
    o = []
    for x, y, r, hs in ((34, 34, -10, (6, 11, 8, 4)), (62, 28, 6, (10, 5, 12, 7)), (86, 46, -5, (5, 9, 13, 8)), (30, 62, 4, (12, 7, 5, 10)),
                        (58, 58, -3, (7, 12, 9, 5)), (82, 78, 8, (9, 6, 11, 13)), (44, 88, -7, (11, 8, 5, 9))):
        o.append('<g transform="translate(%d %d) rotate(%d)"><rect class="d" x="-12" y="-11" width="24" height="22" rx="5"/>%s</g>' % (x, y, r, bars("g", hs)))
    for i in range(6):
        sx, sy = 138 + (i % 3) * 31, 44 + (i // 3) * 32
        o.append('<rect class="d" stroke-dasharray="3 4" x="%d" y="%d" width="24" height="22" rx="5"/>' % (sx - 12, sy - 11))
    for i in range(6):
        sx, sy = 138 + (i % 3) * 31, 44 + (i // 3) * 32
        o.append('<g class="an-sn-f" style="--i:%d;--tx:%dpx;--ty:%dpx"><rect class="vf" x="-13" y="-12" width="26" height="24" rx="5.5"/>%s</g>'
                 % (i, sx, sy, bars("bk", ((8, 13, 6, 10), (11, 6, 12, 8), (6, 10, 13, 7), (12, 8, 5, 11), (7, 12, 9, 6), (10, 6, 11, 13))[i])))
    o.append('<g class="an-sn-lens"><circle class="l" r="15"/><path class="l" d="M10.8 10.8l8 8"/></g>')
    return o


SCENES = {"rules": rules, "todo": todo, "review": review, "dash": dash, "store": store, "camera": camera, "blog": blog, "sync": sync,
          "lessons": lessons, "next": nxt, "games": games, "sounds": sounds}

if __name__ == "__main__":
    for name, fn in SCENES.items():
        body = "".join(fn())
        with open(os.path.join(OUT, "sc-%s.svg" % name), "w", encoding="utf-8", newline="\n") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 120">%s</svg>\n' % body)
        print("sc-%s.svg" % name, len(body))
