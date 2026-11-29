"""Animated hero: name on the left, a terminal on the right that types itself out.
Pure SVG + CSS (transform and opacity only); holds the finished terminal when motion is off."""
from skillmap import text, width

LINES = [  # (is_command, text)
    (True, "whoami"),
    (False, "esther lee qian hui, IT student @ UTeM, year 3"),
    (True, "cat goal.txt"),
    (False, "AI engineer"),
    (True, "ls building/"),
    (False, "ecotech/   classops/"),
]
CYCLE = 13.0


def build(t, name, line):
    W, H = 1000, 430
    term_bg, term_ink, prompt, dim, ok = "#0B0F14", "#E6EDF3", "#7EE787", "#8B949E", "#79C0FF"
    o = [f'<rect width="{W}" height="{H}" rx="24" fill="{t["sunk"]}"/>',
         text(name[0], 40, 170, 700, 66, t["ink"]), text(name[1], 40, 240, 700, 66, t["ink"]),
         text(line[0], 42, 300, 400, 24, t["ink2"]), text(line[1], 42, 334, 400, 24, t["ink2"])]
    X, Y, TW, TH = 470, 44, 490, 342
    o.append(f'<clipPath id="term"><rect x="{X}" y="{Y}" width="{TW}" height="{TH}" rx="16"/></clipPath>')
    o.append(f'<rect x="{X}" y="{Y}" width="{TW}" height="{TH}" rx="16" fill="{term_bg}" stroke="{t["line"]}"/>')
    o.append(text("esther@utem: ~", X + 22, Y + 32, "mono", 14, dim))
    o.append(f'<line x1="{X}" y1="{Y + 48}" x2="{X + TW}" y2="{Y + 48}" stroke="#21262D"/>')
    css, body = [], []
    t_now, y = 0.6, Y + 86
    for i, (cmd, s) in enumerate(LINES):
        size = 18
        if cmd:
            body.append(text("$", X + 22, y, "mono", size, prompt))
            tx = X + 44; tw = width(s, "mono", size)
            body.append(text(s, tx, y, "mono", size, term_ink))
            dur = 0.09 * len(s)
            a, b = t_now / CYCLE * 100, (t_now + dur) / CYCLE * 100
            # a cover in the terminal colour slides off the command, one letter at a time
            body.append(f'<rect class="cv c{i}" x="{X + 18}" y="{y - size}" width="{tw + 32}" height="{size + 8}" fill="{term_bg}"/>')
            css.append(f".c{i}{{animation:c{i} {CYCLE}s infinite}}@keyframes c{i}{{0%,{a:.2f}%{{transform:translateX(0);animation-timing-function:steps({len(s) + 2})}}"
                       f"{b:.2f}%,94%{{transform:translateX({tw + 32:.0f}px)}}95%,100%{{transform:translateX(0)}}}}")
            t_now += dur + 0.35
        else:
            fill = ok if i == 3 else term_ink
            body.append(f'<g class="o o{i}">{text(s, X + 22, y, "mono", size, fill, maxw=TW - 44)}</g>')
            a = t_now / CYCLE * 100
            css.append(f".o{i}{{animation:o{i} {CYCLE}s infinite}}@keyframes o{i}{{0%,{a:.2f}%{{opacity:0}}{a + .3:.2f}%,94%{{opacity:1}}95%,100%{{opacity:0}}}}")
            t_now += 0.9
        y += 40
    a = t_now / CYCLE * 100
    body.append(f'<g class="o op">{text("$", X + 22, y, "mono", 18, prompt)}<rect class="cur" x="{X + 44}" y="{y - 16}" width="10" height="20" fill="{term_ink}"/></g>')
    css.append(f".op{{animation:op {CYCLE}s infinite}}@keyframes op{{0%,{a:.2f}%{{opacity:0}}{a + .3:.2f}%,94%{{opacity:1}}95%,100%{{opacity:0}}}}")
    css.append(".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
    css.append("@media (prefers-reduced-motion:reduce){.cv,.o,.cur{animation:none}.cv{opacity:0}.o{opacity:1}}")
    o.append(f'<g clip-path="url(#term)">{"".join(body)}</g>')
    label = f"{' '.join(name)}. {' '.join(line)} A terminal types: whoami, {LINES[1][1]}; cat goal.txt, {LINES[3][1]}; ls building/, {LINES[5][1]}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">'
            f'<title>{label}</title><style>.o{{opacity:0}}{"".join(css)}</style>{"".join(o)}</svg>')
