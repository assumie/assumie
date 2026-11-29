"""Animated project cards as self-contained SVGs: each card slides through its
screenshots with a slow pan. Holds on the first screenshot when motion is off."""
import base64, io
from pathlib import Path
from PIL import Image
from skillmap import text, logo_svg, width

HERE = Path(__file__).resolve().parent
CW, PH = 488, 270   # card width, picture height (display px)


def embed(name, w, h):
    im = Image.open(HERE / "shots" / f"{name}.jpg").convert("RGB")
    sw, sh = im.size; s = max(w * 2 / sw, h * 2 / sh)
    im = im.resize((round(sw * s), round(sh * s))).crop((0, 0, w * 2, h * 2))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=70, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def build(t, p, index, icons, mono, labels, wide=False):
    W = 1000 if wide else 500
    cw = W - 12
    shots = p.get("gallery") or ([p["screenshot"]] if p.get("screenshot") else [])
    ph = PH if shots else 150
    has_link = bool(p.get("link"))
    meta_h = 112 if has_link else 92
    H = 6 + ph + meta_h + 6
    n = len(shots); per = 4.0; cycle = max(1, n) * per; start = -(index * 1.3)
    o = [f'<rect x="6.5" y="6.5" width="{cw - 1}" height="{H - 13}" rx="18" fill="{t["card"]}" stroke="{t["line"]}"/>',
         f'<clipPath id="pic"><path d="M7 25 a18 18 0 0 1 18 -18 H{cw - 13} a18 18 0 0 1 18 18 V{6 + ph} H7 Z"/></clipPath>',
         f'<rect x="7" y="7" width="{cw - 2}" height="{ph - 1}" fill="{t["sunk"]}" clip-path="url(#pic)"/>']
    if shots:
        frames = []
        for i, s in enumerate(shots):
            cls = "s" if n > 1 else ""
            frames.append(f'<g class="{cls}" style="animation-delay:{start + i * per:.2f}s"><image class="kb" '
                          f'style="animation-delay:{start + i * per:.2f}s" href="{embed(s, cw, ph)}" x="6" y="6" width="{cw}" height="{ph}" '
                          f'preserveAspectRatio="xMinYMin slice"/></g>')
        o.append(f'<g clip-path="url(#pic)">{"".join(frames)}</g>')
        if n > 1:   # small progress marks show there is more than one screenshot
            for i in range(n):
                o.append(f'<rect class="m" x="{cw - 14 - (n - i) * 26}" y="{ph - 10}" width="20" height="4" rx="2" fill="#FFFFFF" '
                         f'style="animation-delay:{start + i * per:.2f}s"/>')
    else:
        o.append(logo_svg(p["tools"][0], W / 2 - 42, 6 + ph / 2 - 42, t, icons, mono, 84))
    if p.get("building_now"):
        lw = width("Building now", 600, 14) + 24
        o.append(f'<rect x="20" y="20" width="{lw}" height="28" rx="14" fill="{t["wip"]}"/>' + text("Building now", 32, 39, 600, 14, t["wip_ink"]))
    y = 6 + ph
    tw = len(p["tools"]) * 42
    o.append(text(p["name"], 26, y + 36, 600, 22, t["ink"], maxw=cw - tw - 50))
    o.append(text(p["line"], 26, y + 60, 400, 16, t["ink2"], maxw=cw - tw - 50))
    if has_link: o.append(text("Open the code", 26, y + 88, 600, 15, t["ink2"]))
    for i, k in enumerate(p["tools"]):
        o.append(logo_svg(k, cw - 14 - (len(p["tools"]) - i) * 42 + 6, y + 26, t, icons, mono, 36))
    show = 100 / max(1, n)
    style = ("<style>"
             f".s{{opacity:0;animation:show {cycle}s infinite}}"
             f"@keyframes show{{0%{{opacity:0}}{show * .12:.1f}%{{opacity:1}}{show:.1f}%{{opacity:1}}{show * 1.12:.1f}%{{opacity:0}}100%{{opacity:0}}}}"
             f".kb{{transform-box:fill-box;transform-origin:0 0;animation:pan {cycle}s linear infinite}}"
             f"@keyframes pan{{0%{{transform:scale(1)}}{show * 1.12:.1f}%{{transform:scale(1.07)}}100%{{transform:scale(1.07)}}}}"
             f".m{{opacity:.45;animation:mark {cycle}s infinite}}"
             f"@keyframes mark{{0%{{opacity:1}}{show:.1f}%{{opacity:1}}{show * 1.12:.1f}%{{opacity:.45}}100%{{opacity:.45}}}}"
             "@media (prefers-reduced-motion:reduce){.s,.kb,.m{animation:none}.s:first-child{opacity:1}}"
             "</style>")
    label = f'{p["name"]}: {p["line"]}. {", ".join(labels.get(k, k) for k in p["tools"])}.' + (" Building now." if p.get("building_now") else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">'
            f'<title>{label}</title>{style}{"".join(o)}</svg>')
