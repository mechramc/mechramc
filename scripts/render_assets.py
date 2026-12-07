"""Render the README images (light and dark) with headless Chrome.

Usage: python scripts/render_assets.py
Needs Google Chrome and Pillow. Fonts load from Google Fonts.
"""
import subprocess, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

THEMES = {
    "light": dict(bg="#F1E7D0", panel="#EADFC3", ink="#211E18", soft="#6B6353", rule="#C9BC9E",
                  accent="#8B2E27", tint="#E6CFBB"),
    "dark": dict(bg="#211E18", panel="#2C2820", ink="#F1E7D0", soft="#B8AD95", rule="#4A4436",
                 accent="#E08A7D", tint="#46291F"),
}

BUTTONS = {"website": "Website", "murai-labs": "Murai Labs", "hugging-face": "Hugging Face",
           "scholar": "Scholar", "linkedin": "LinkedIn", "contact": "Contact",
           "more-posts": "More posts", "get-the-book": "Get the book"}

# slug: owner, name, description, tag, language, GitHub language colour
REPOS = {
    "agaram": ("Murai-Labs", "Agaram2.5b", "A Tamil–English chat model trained from scratch. Open weights.", "Tamil AI", "Python", "#3572A5"),
    "orion": ("mechramc", "Orion", "Train and run small LLMs directly on the Apple Neural Engine.", "On-device", "Objective-C", "#438EFF"),
    "under-the-hood": ("mechramc", "Under-the-hood", "Code for the book: build every layer of an LLM from scratch.", "Book", "Python", "#3572A5"),
    "kalavai": ("Murai-Labs", "Kalavai", "Train specialists independently, then fuse them into one model.", "Research", "Python", "#3572A5"),
}

# 24x24 stroke icons
ICONS = {
    "work": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "repos": '<path d="M3 7a2 2 0 012-2h4l2 2h8a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z"/>',
    "papers": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "writing": '<path d="M4 20l4-1L19 8l-3-3L5 16z"/><path d="M14 7l3 3"/>',
    "book": '<path d="M12 6c-2-1.5-5-2-9-2v14c4 0 7 .5 9 2 2-1.500 5-2 9-2V4c-4 0-7 .5-9 2zM12 6v14"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="10" y="10" width="4" height="4"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
}

CSS = """<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Roboto+Slab:wght@600;700&display=block">
<style>*{box-sizing:border-box;margin:0}html,body{background:transparent;overflow:hidden}body{font-family:Inter,'Nirmala UI',sans-serif;color:%(ink)s}
.d{font-family:'Roboto Slab',serif;font-weight:700}.ta{font-family:'Nirmala UI'}svg{fill:none;stroke:%(accent)s;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;display:block}</style>"""


def svg(name, size):
    return f'<svg width={size} height={size} viewBox="0 0 24 24">{ICONS[name]}</svg>'


def banner(t):
    bars = "".join(f'<div style="height:22px;width:{w}px;border-radius:5px;background:{t["panel"]};border:1.5px solid {t["rule"]}"></div>' for w in (196, 196, 196))
    return f"""<div style="width:1280px;height:320px;border-radius:18px;background:{t['bg']};border:2px solid {t['rule']};padding:0 84px 0 74px;display:flex;align-items:center;justify-content:space-between">
<div><div style="width:64px;height:7px;border-radius:4px;background:{t['accent']};margin-bottom:22px"></div>
<div class=d style="font-size:66px;line-height:1.1;letter-spacing:-1px">Ramchand Kumaresan</div>
<div style="font-size:30px;font-weight:500;color:{t['soft']};margin-top:16px">Language models, built from scratch</div>
<div style="font-size:26px;font-weight:600;color:{t['accent']};margin-top:24px">ramchandk.com</div></div>
<div style="display:flex;flex-direction:column;align-items:center;gap:8px">
<div class=ta style="width:196px;height:142px;border-radius:12px;background:{t['panel']};border:2px solid {t['accent']};color:{t['accent']};font-size:92px;line-height:142px;text-align:center">அ</div>{bars}</div></div>"""


def card(t, owner, name, desc, tag, lang, colour):
    return f"""<div style="width:420px;height:172px;border-radius:12px;background:{t['bg']};border:1.5px solid {t['rule']};padding:18px 22px;display:flex;flex-direction:column">
<div style="font-size:14px;color:{t['soft']}">{owner} /</div><div class=d style="font-size:24px;line-height:1.3">{name}</div>
<div style="font-size:15px;line-height:1.4;margin-top:4px">{desc}</div>
<div style="margin-top:auto;display:flex;align-items:center;font-size:13px;color:{t['soft']}"><b style="font-weight:600;color:{t['accent']};background:{t['tint']};border-radius:20px;padding:3px 10px;margin-right:14px">{tag}</b><i style="width:10px;height:10px;border-radius:5px;background:{colour};margin-right:6px"></i>{lang}</div></div>"""


def button(t, label):
    return f'<div style="display:inline-block;height:34px;line-height:31px;border-radius:17px;padding:0 15px;background:{t["bg"]};border:1.5px solid {t["rule"]};font-size:14px;font-weight:600;white-space:nowrap">{label}</div>'


def theme_icon(t, inner):
    return f'<div style="width:48px;height:48px;border-radius:11px;background:{t["bg"]};border:1.5px solid {t["rule"]};display:flex;align-items:center;justify-content:center;color:{t["accent"]}">{inner}</div>'


def jobs(t):
    yield "banner", banner(t)
    for slug, label in BUTTONS.items():
        yield f"button-{slug}", button(t, label)
    for slug, repo in REPOS.items():
        yield f"repo-{slug}", card(t, *repo)
    for n in ("work", "repos", "papers", "writing", "book"):
        yield f"head-{n}", svg(n, 24)
    yield "theme-tamil", theme_icon(t, '<span class=ta style="font-size:25px;line-height:48px">அ</span>')
    yield "theme-hardware", theme_icon(t, svg("chip", 28))
    yield "theme-teaching", theme_icon(t, svg("book", 28))


def main():
    OUT.mkdir(exist_ok=True)
    todo = [(f"{n}-{th}", CSS % t + html) for th, t in THEMES.items() for n, html in jobs(t)]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for i, (name, html) in enumerate(todo, 1):
            page, png = Path(tmp, "p.html"), OUT / f"{name}.png"
            page.write_text(html, encoding="utf-8")
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profile", "--hide-scrollbars",
                            "--force-device-scale-factor=2", "--window-size=1280,400", "--default-background-color=00000000",
                            "--virtual-time-budget=4000", f"--screenshot={png}", page.as_uri()],
                           check=True, capture_output=True, timeout=60)
            im = Image.open(png).convert("RGBA")
            # Heading icons keep their 24px box; everything else is cropped to its edges.
            im = im.crop((0, 0, 48, 48) if name.startswith("head-") else im.getbbox())
            im.save(png, optimize=True)
            print(f"{i}/{len(todo)} {name} {im.size}", flush=True)


if __name__ == "__main__":
    main()
