"""Animated skill map as a self-contained SVG (GitHub plays SVG animation in READMEs).

Dots travel along each line from a project to the tools it uses.
Text is drawn as vector paths and screenshots are embedded, because GitHub
shows README pictures without loading fonts or other files.
"""
import base64, io
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

HERE = Path(__file__).resolve().parent
_F = {}


def _font(w):
    if w not in _F:
        name = "geist-mono-latin-400-normal.woff" if w == "mono" else f"geist-sans-latin-{w}-normal.woff"
        _F[w] = TTFont(HERE / "fonts" / name)
    return _F[w]


def width(s, w, size):
    f = _font(w); cmap = f.getBestCmap(); h = f["hmtx"]
    return sum(h[cmap.get(ord(c), cmap[ord("?")])][0] for c in s) * size / f["head"].unitsPerEm


def text(s, x, y, w, size, fill, maxw=None):
    if maxw:
        while width(s, w, size) > maxw and size > 10: size -= 0.5
    f = _font(w); cmap = f.getBestCmap(); gs = f.getGlyphSet(); h = f["hmtx"]; k = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); cx = x
    for c in s:
        g = cmap.get(ord(c), cmap[ord("?")]); gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y))); cx += h[g][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def thumb(name):
    im = Image.open(HERE / "shots" / f"{name}.jpg").convert("RGB")
    w, h = im.size; tw, th = 168, 104   # crop from the top-left, like the cards
    scale = max(tw / w, th / h); im = im.resize((round(w * scale), round(h * scale)))
    im = im.crop((0, 0, tw, th)); buf = io.BytesIO(); im.save(buf, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def logo_svg(k, x, y, t, icons, mono, size=36):
    if k in icons:
        hx = icons[k]["h"]; r, g, b = int(hx[:2], 16), int(hx[2:4], 16), int(hx[4:], 16)
        dark = r * .3 + g * .59 + b * .11 < 70
        fill, back = ("#FFFFFF", "#" + hx) if dark else ("#" + hx, t["chip"])
        s = size * .58 / 24
        return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="10" fill="{back}"/>'
                f'<path transform="translate({x + size * .21} {y + size * .21}) scale({s})" fill="{fill}" d="{icons[k]["p"]}"/>')
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="10" fill="{t["ink"]}"/>'
            + text(mono[k], x + size / 2 - width(mono[k], 600, 12) / 2, y + size / 2 + 4.5, 600, 12, t["bg"]))


def build(t, projects, icons, labels, mono, colours):
    tools = []
    for p in projects:
        for k in p["tools"]:
            if k not in tools: tools.append(k)
    W, top, gap_r = 1000, 116, 46
    H = int(top + (len(tools) - 1) * gap_r + 60)
    gap_l = (len(tools) - 1) * gap_r / max(1, len(projects) - 1)
    ry = {k: top + i * gap_r for i, k in enumerate(tools)}
    ly = [top + i * gap_l for i in range(len(projects))]
    X0, X1 = 420, 712   # wire start (card edge) and end (logo edge)
    o = [f'<rect width="{W}" height="{H}" rx="24" fill="{t["sunk"]}"/>',
         text("Each line joins a project to a tool it uses. The moving lights travel from each project to its tools.", 36, 44, 400, 17, t["ink2"])]
    defs, wires, dots = [], [], []
    for i, p in enumerate(projects):
        c = colours[i % len(colours)]
        for j, k in enumerate(p["tools"]):
            pid = f"w{i}_{j}"
            d = f"M{X0} {ly[i]:.1f} C {X0 + 150} {ly[i]:.1f}, {X1 - 150} {ry[k]}, {X1} {ry[k]}"
            wires.append(f'<path id="{pid}" d="{d}" stroke="{c}" stroke-width="2.4" fill="none" opacity=".35"/>')
            delay = -((i * 0.37 + j * 0.53) % 1.8)
            dots.append(f'<path class="flow" d="{d}" stroke="{c}" style="animation-delay:{delay:.2f}s"/>')
    for i, p in enumerate(projects):
        y = ly[i] - 36; c = colours[i % len(colours)]
        o.append(f'<rect x="36" y="{y}" width="{X0 - 36}" height="72" rx="12" fill="{t["card"]}" stroke="{t["line"]}"/>')
        o.append(f'<rect x="36" y="{y}" width="5" height="72" rx="2" fill="{c}"/>')
        if p.get("screenshot"):
            defs.append(f'<clipPath id="c{i}"><rect x="50" y="{y + 9}" width="88" height="54" rx="7"/></clipPath>')
            o.append(f'<image href="{thumb(p["screenshot"])}" x="50" y="{y + 9}" width="88" height="54" preserveAspectRatio="xMinYMin slice" clip-path="url(#c{i})"/>')
        else:
            o.append(f'<rect x="50" y="{y + 9}" width="88" height="54" rx="7" fill="{t["sunk"]}"/>' + logo_svg(p["tools"][0], 76, y + 18, t, icons, mono, 36))
        o.append(text(p["name"], 152, y + 32, 600, 18, t["ink"], maxw=X0 - 170))
        o.append(text(p["line"], 152, y + 54, 400, 14, t["ink2"], maxw=X0 - 170))
    for k in tools:
        o.append(logo_svg(k, X1, ry[k] - 18, t, icons, mono, 36))
        o.append(text(labels.get(k, k), X1 + 50, ry[k] + 6, 400, 17, t["ink"]))
    style = ("<style>.flow{fill:none;stroke-width:5;stroke-linecap:round;stroke-dasharray:16 104;"
             "animation:flow 1.8s linear infinite}@keyframes flow{from{stroke-dashoffset:120}to{stroke-dashoffset:0}}"
             "@media (prefers-reduced-motion:reduce){.flow{animation:none;opacity:.6}}</style>")
    label = "Map joining each project to its tools. " + " ".join(
        f'{p["name"]}: {", ".join(labels.get(k, k) for k in p["tools"])}.' for p in projects)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">'
            f'<title>{label}</title>{style}<defs>{"".join(defs)}</defs>'
            + o[0] + o[1] + "".join(wires) + "".join(dots) + "".join(o[2:]) + "</svg>")
