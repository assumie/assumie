"""Build the profile README (pictures + README.md) from scripts/profile/projects.json.

To add a project: put its screenshot in scripts/profile/shots/, add an entry to
projects.json (tools use the keys in LABEL below), then run this script.

Run from the repo root:
    pip install playwright pillow && playwright install chromium
    python scripts/profile/build.py
Writes assets/profile/*.png at 2x. Edit PROJECTS below, then re-run.
Tech logos: Simple Icons (CC0). Fonts: Geist (SIL Open Font License).
"""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skillmap as skillmap_svg
import cards as cards_svg
import hero as hero_svg

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets" / "profile"
ICONS = json.loads((HERE / "icons.json").read_text())

NAME = ("Esther Lee", "Qian Hui")
LINE = ("Year 3 IT degree student.", "I build web apps and automate", "the boring parts.")
EMAIL = "leeqianhui938@gmail.com"
RESUME = "assets/Esther-Lee-Resume.pdf"   # the Resume button appears only when this file exists

DATA = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
# Each project: (id, name, screenshot, one line, tools, building now?, link). Edit projects.json, not this file.
PROJECTS = [(p["id"], p["name"], p.get("screenshot"), p["line"], p["tools"], p.get("building_now", False), p.get("link"))
            for p in DATA["projects"]]
HERO_SHOTS = DATA["hero_shots"]
LABEL = {"python": "Python", "flask": "Flask", "mysql": "MySQL", "html": "HTML", "css": "CSS", "js": "JavaScript", "sheets": "Google Sheets",
         "calendar": "Google Calendar", "three": "Three.js", "webgl": "WebGL", "node": "Node.js", "php": "PHP", "bootstrap": "Bootstrap",
         "jquery": "jQuery", "cpp": "C++", "pabbly": "Pabbly Connect", "speech": "Web Speech API", "xampp": "XAMPP"}
MONO = {"pabbly": "Pb", "speech": "Mic"}   # tools with no Simple Icons logo

THEMES = {
    "light": dict(bg="#FFFFFF", card="#FFFFFF", sunk="#F3F3F0", ink="#17171A", ink2="#55555B", line="#E3E3DE",
                  btn="#17171A", btn_ink="#FFFFFF", wip="#FFE9A8", wip_ink="#6B4A00", chip="#F2F2EF", shadow="#17171A55"),
    "dark": dict(bg="#0D1117", card="#151B23", sunk="#1C232D", ink="#E8ECF1", ink2="#9AA3AE", line="#2B333E",
                 btn="#E8ECF1", btn_ink="#0D1117", wip="#4A3B10", wip_ink="#FFD97A", chip="#232B36", shadow="#00000099"),
}
WIRE = ["#E11D48", "#D97706", "#059669", "#2563EB", "#7C3AED", "#0891B2", "#64748B"]


def logo(k, t, size=34):
    if k in ICONS:
        h = ICONS[k]["h"]; r, g, b = int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16)
        dark = r * .3 + g * .59 + b * .11 < 70
        fill, back = ("#FFFFFF", "#" + h) if dark else ("#" + h, t["chip"])
        return (f'<span class=lg style="width:{size}px;height:{size}px;background:{back}"><svg viewBox="0 0 24 24" '
                f'width="{size * .58}" height="{size * .58}"><path fill="{fill}" d="{ICONS[k]["p"]}"/></svg></span>')
    return f'<span class=lg style="width:{size}px;height:{size}px;background:{t["ink"]};color:{t["bg"]};font:600 {size * .34}px Geist">{MONO[k]}</span>'


def page(t, body, width=1000):
    f = (HERE / "fonts").as_uri()
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Geist;font-weight:400;src:url({f}/geist-sans-latin-400-normal.woff)}}
@font-face{{font-family:Geist;font-weight:600;src:url({f}/geist-sans-latin-600-normal.woff)}}
@font-face{{font-family:Geist;font-weight:700;src:url({f}/geist-sans-latin-700-normal.woff)}}
@font-face{{font-family:GMono;font-weight:400;src:url({f}/geist-mono-latin-400-normal.woff)}}
*{{box-sizing:border-box;margin:0}} html,body{{background:transparent}} body{{font-family:Geist;color:{t["ink"]}}}
#s{{width:{width if isinstance(width, str) else str(width) + "px"}}} .lg{{display:inline-grid;place-items:center;border-radius:10px;flex:none}}
</style><div id=s>{body}</div>"""


def shot(name):
    return (HERE / "shots" / f"{name}.jpg").as_uri()


def hero(t):
    imgs = "".join(f'<img src="{shot(s)}">' for s in HERE_SHOTS) if False else "".join(f'<img src="{shot(s)}">' for s in HERO_SHOTS)
    return f"""<style>
.h{{display:grid;grid-template-columns:minmax(0,1fr) 470px;align-items:center;height:430px;padding:0 8px 0 40px;background:{t["sunk"]};border-radius:24px;overflow:hidden}}
h1{{font:700 66px/1 Geist;letter-spacing:-.035em;color:{t["ink"]}}} p{{font:400 24px/1.4 Geist;color:{t["ink2"]};margin-top:18px}}
.fan{{position:relative;height:430px}} .fan img{{position:absolute;width:330px;border-radius:12px;box-shadow:0 24px 40px -20px {t["shadow"]};border:1px solid {t["line"]}}}
.fan img:nth-child(1){{left:10px;top:80px;transform:rotate(-7deg)}} .fan img:nth-child(2){{left:130px;top:24px;transform:rotate(3deg)}} .fan img:nth-child(3){{left:90px;top:190px;transform:rotate(-1deg)}}
</style><div class=h><div><h1>{NAME[0]}<br>{NAME[1]}</h1><p>{LINE[0]}<br>{LINE[1]}</p></div><div class=fan>{imgs}</div></div>"""


def button(t, label, primary):
    st = f"background:{t['btn']};color:{t['btn_ink']}" if primary else f"background:{t['card']};color:{t['ink']};border:1.5px solid {t['line']}"
    return f'<div style="display:inline-block;font:600 18px Geist;padding:13px 24px;border-radius:12px;{st}">{label}</div>'


def head(t, title, note=""):
    n = f'<span style="font:400 17px Geist;color:{t["ink2"]}">{note}</span>' if note else ""
    return f'<div style="display:flex;justify-content:space-between;align-items:baseline;padding:18px 4px 6px"><span style="font:700 32px Geist;letter-spacing:-.02em">{title}</span>{n}</div>'


def building_note():
    n = sum(1 for p in PROJECTS if p[5])
    words = {0: "", 1: "One is being built right now", 2: "Two are being built right now", 3: "Three are being built right now"}
    return words.get(n, f"{n} are being built right now")


def card(t, p, wide=False):
    pid, name, img, line, tools, now, link = p
    pic = (f'<img src="{shot(img)}" style="width:100%;height:100%;object-fit:cover;object-position:left top">' if img
           else f'<div style="height:100%;display:grid;place-items:center">{logo("cpp", t, 84)}</div>')
    tag = f'<span style="position:absolute;left:14px;top:14px;background:{t["wip"]};color:{t["wip_ink"]};font:600 14px Geist;padding:5px 12px;border-radius:99px">Building now</span>' if now else ""
    go = f'<span style="font:600 15px Geist;color:{t["ink2"]}">Open the code</span>' if link else ""
    return f"""<div style="background:{t["card"]};border:1px solid {t["line"]};border-radius:18px;overflow:hidden;margin:6px">
<div style="position:relative;height:{150 if wide else 270}px;background:{t["sunk"]};overflow:hidden">{pic}{tag}</div>
<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:18px 20px">
<div style="min-width:0"><div style="font:600 22px Geist">{name}</div><div style="font:400 16px Geist;color:{t["ink2"]};margin-top:3px">{line}</div>{go and '<div style="margin-top:8px">' + go + '</div>'}</div>
<div style="display:flex;gap:6px">{"".join(logo(k, t, 36) for k in tools)}</div></div></div>"""


def skillmap(t):
    tools = []
    for p in PROJECTS:
        for k in p[4]:
            if k not in tools: tools.append(k)
    gap_r, gap_l = 44, 44 * (len(tools) - 1) / (len(PROJECTS) - 1)
    ry = {k: 40 + i * gap_r for i, k in enumerate(tools)}; ly = [40 + i * gap_l for i in range(len(PROJECTS))]
    H = int(40 + (len(tools) - 1) * gap_r + 40)
    wires = "".join(f'<path d="M380 {ly[i]} C 540 {ly[i]}, 520 {ry[k]}, 668 {ry[k]}" stroke="{WIRE[i]}" stroke-width="2.6" fill="none" opacity=".6"/>'
                    for i, p in enumerate(PROJECTS) for k in p[4])
    left = "".join(f'<div style="position:absolute;left:0;top:{ly[i] - 34}px;width:380px;height:68px;display:flex;align-items:center;gap:14px;background:{t["card"]};'
                   f'border:1px solid {t["line"]};border-left:5px solid {WIRE[i]};border-radius:12px;padding:7px">'
                   + (f'<img src="{shot(p[2])}" style="width:84px;height:52px;object-fit:cover;object-position:left top;border-radius:7px">' if p[2]
                      else f'<span style="width:84px;height:52px;display:grid;place-items:center;background:{t["sunk"]};border-radius:7px">{logo("cpp", t, 34)}</span>')
                   + f'<div><div style="font:600 17px Geist">{p[1]}</div><div style="font:400 14px Geist;color:{t["ink2"]}">{p[3]}</div></div></div>'
                   for i, p in enumerate(PROJECTS))
    right = "".join(f'<div style="position:absolute;left:668px;top:{ry[k] - 18}px;display:flex;align-items:center;gap:12px;height:36px">{logo(k, t, 36)}'
                    f'<span style="font:500 17px Geist">{LABEL[k]}</span></div>' for k in tools)
    return (f'<div style="background:{t["sunk"]};border-radius:24px;padding:28px 36px"><div style="font:400 17px Geist;color:{t["ink2"]};margin-bottom:14px">'
            f'Each line joins a project to a tool it uses.</div><div style="position:relative;height:{H}px">'
            f'<svg width="928" height="{H}" style="position:absolute;inset:0">{wires}</svg>{left}{right}</div></div>')


def foot(t):
    return f'<div style="text-align:center;padding:26px 0 8px;font:400 22px GMono;color:{t["ink"]}">{EMAIL}</div>'


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in list(OUT.glob("*.png")) + list(OUT.glob("*.svg")): old.unlink()
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        pg = await br.new_page(device_scale_factor=2, viewport={"width": 1100, "height": 1200})
        async def render(name, html, width=1000):
            f = HERE / "_tmp.html"; f.write_text(page(t, html, width), encoding="utf-8")
            await pg.goto(f.as_uri()); await pg.wait_for_timeout(250)
            await pg.locator("#s").screenshot(path=str(OUT / name), omit_background=True)
        for mode, t in THEMES.items():
            (OUT / f"hero-{mode}.svg").write_text(hero_svg.build(t, NAME, LINE), encoding="utf-8")
            await render(f"btn-email-{mode}.png", button(t, "Email me", True), "max-content")
            await render(f"btn-linkedin-{mode}.png", button(t, "LinkedIn", False), "max-content")
            await render(f"btn-resume-{mode}.png", button(t, "Resume (PDF)", False), "max-content")
            await render(f"head-built-{mode}.png", head(t, "What I've built", building_note()))
            for i, p in enumerate(DATA["projects"]):
                (OUT / f"card-{p['id']}-{mode}.svg").write_text(
                    cards_svg.build(t, p, i, ICONS, MONO, LABEL, wide=not p.get("screenshot")), encoding="utf-8")
            await render(f"head-map-{mode}.png", head(t, "What I build with"))
            (OUT / f"skills-{mode}.svg").write_text(skillmap_svg.build(t, DATA["projects"], ICONS, LABEL, MONO, WIRE), encoding="utf-8")
            await render(f"foot-{mode}.png", foot(t))
        await br.close()
    (HERE / "_tmp.html").unlink(missing_ok=True)
    write_readme()
    print("wrote", len(list(OUT.glob("*.png"))), "pictures")

def write_readme():
    def pic(name, alt, w=None, ext="png"):
        ww = f' width="{w}"' if w else ""
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile/{name}-dark.{ext}">'
                f'<img src="assets/profile/{name}-light.{ext}" alt="{alt}"{ww}></picture>')
    link = lambda href, x: f'<a href="{href}">{x}</a>' if href else x
    alt = lambda p: f'{p[1]}: {p[3]}. {", ".join(LABEL.get(k, k) for k in p[4])}.' + (" Building now." if p[5] else "")
    with_shot = [p for p in PROJECTS if p[2]]; no_shot = [p for p in PROJECTS if not p[2]]
    rows = ["<p>\n  " + "\n  ".join(link(p[6], pic(f"card-{p[0]}", alt(p), "49%", ext="svg")) for p in with_shot[i:i + 2]) + "\n</p>"
            for i in range(0, len(with_shot), 2)]
    rows += [link(p[6], pic(f"card-{p[0]}", alt(p), ext="svg")) for p in no_shot]
    resume_btn = ("\n  " + link(RESUME, pic("btn-resume", "Resume (PDF)", "168"))) if (ROOT / RESUME).exists() else ""
    md = f"""{pic("hero", f"{' '.join(NAME)}. {' '.join(LINE)}", ext="svg")}

<p>
  {link("mailto:" + EMAIL, pic("btn-email", "Email me", "150"))}
  {link("https://www.linkedin.com/in/esther0401/", pic("btn-linkedin", "LinkedIn", "124"))}{resume_btn}
</p>

<p>Hi, I’m Esther. I’m studying for a degree in IT and enjoy making useful things, trying out ideas, and learning as I go.<br>
我喜欢把日常的小问题变成简单、实用，也有一点自己风格的作品。</p>

{pic("head-built", "What I've built")}

""" + "\n\n".join(rows) + f"""

{pic("head-map", "What I build with")}

{pic("skills", "Animated map joining each project to the tools it uses.", ext="svg")}

{link("mailto:" + EMAIL, pic("foot", EMAIL))}
"""
    (ROOT / "README.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
