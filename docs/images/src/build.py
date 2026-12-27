# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "pypdfium2"]
# ///
"""Makes the README images. Run:  uv run docs/images/src/build.py [hero] [social] [pages]

hero, social: drawn here as HTML + SVG, printed by headless Chrome.
pages: real pages of the sample book, picked by the text on them.
       Override with  --pdf FILE --pick cover,contents,diagram,questions  (page numbers from 1).
FROM_ZERO_BROWSER sets another Chrome / Chromium / Edge.
"""
import argparse, math, os, pathlib, re, shutil, subprocess, sys, tempfile
from PIL import Image

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
REPO = OUT.parent.parent
SAMPLE = REPO / "examples" / "how-the-internet-works" / "out"


# ---------- line art: one family of thin lines per subject, on a 210 x 170 field ----------
def _line(pts, w=.5, o=.95):
    return '<polyline points="%s" stroke-width="%s" opacity="%s"/>' % (" ".join("%.2f,%.2f" % p for p in pts), w, o)

def _ring(x, y, rx, ry, w=.5, rot=0, o=.95):
    return '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" stroke-width="%s" opacity="%s" transform="rotate(%s %.2f %.2f)"/>' % (x, y, rx, ry, w, o, rot, x, y)

def art_internet():
    """A globe of meridians and parallels."""
    c, r, L = (105, 84), 68, []
    for i in range(10):
        L.append(_ring(*c, r * math.sin(i * math.pi / 18), r, .55, 18))
    L.append(_ring(*c, r, r, .8))
    g = []
    for i in range(1, 12):
        a = -math.pi / 2 + i * math.pi / 12
        y, h = c[1] + r * math.sin(a), r * math.cos(a)
        g.append(_line([(c[0] - h, y), (c[0] + h, y)], .55))
    return "".join(L) + '<g transform="rotate(18 105 84)">%s</g>' % "".join(g)

def art_music():
    """A plucked string: standing waves that share their two ends."""
    L = []
    for i in range(-13, 14):
        a = i / 13 * 66
        L.append(_line([(22 + t * 1.66, 88 + a * math.sin(t / 100 * math.pi * 3) * (.72 + .28 * math.cos(t / 100 * math.pi * 2))) for t in range(101)], .55))
    return "".join(L)

def art_finance():
    """Compound growth: the same start, a slightly better rate each time."""
    L = []
    for i in range(24):
        k = .25 + i * .125
        L.append(_line([(24 + t * 1.62, 146 - 124 * (i + 1) / 24 * (math.exp(k * t / 100) - 1) / (math.exp(k) - 1)) for t in range(101)], .55))
    return "".join(L)

def art_biology():
    """A double helix, leaning."""
    L, a, b = [], [], []
    f = lambda t: 103 + 25 * math.sin(t)
    for j in range(0, 241):
        t = j / 240 * math.pi * 4
        y = 4 + j / 240 * 164
        a.append((f(t), y)); b.append((f(t + math.pi), y))
        if j % 6 == 0:
            L.append(_line([a[-1], b[-1]], .5, .8))
    for d in (0, 2.4, 4.8):
        L.append(_line([(x + d, y) for x, y in a], .6)); L.append(_line([(x + d, y) for x, y in b], .6))
    return '<g transform="rotate(24 105 86)">%s</g>' % "".join(L)

BOOKS = [
    ("How the Internet Works", "What happens between a click and a page?", "#1d2a3a", "#e2b27a", art_internet),
    ("Music Theory", "Why do some notes sound right together?", "#5a2a27", "#efc9a0", art_music),
    ("Personal Finance", "How does money grow while you sleep?", "#23423a", "#e6cf9a", art_finance),
    ("Human Biology", "How do cells become a person?", "#4a3050", "#eec6a8", art_biology),
]

def cover(book, width):
    title, question, cloth, foil, art = book
    return ('<div class="bk" style="--u:%.4fpx;--c:%s;--f:%s"><svg viewBox="0 0 210 170">%s</svg>'
            '<div class="t">%s</div><div class="q">%s</div></div>') % (width / 210, cloth, foil, art(), title, question)

CSS = """
*{box-sizing:border-box;margin:0}html,body{background:transparent}
.im{position:relative;overflow:hidden;background:#f3ecdf;color:#1b2530;-webkit-font-smoothing:antialiased}
.name{font-family:"Hoefler Text","Iowan Old Style",Baskerville,Georgia,serif;font-weight:400;letter-spacing:-.02em;line-height:1}
.tag{font-family:Charter,Georgia,serif}
.lab{font-family:"Avenir Next","Segoe UI",Helvetica,sans-serif;font-weight:600;color:#a84a14}
.bk{position:absolute;width:calc(var(--u)*210);height:calc(var(--u)*297);background:var(--c);color:var(--f);
 box-shadow:0 1px 2px rgba(40,28,12,.28),0 10px 18px -6px rgba(40,28,12,.30),0 26px 44px -14px rgba(40,28,12,.32);border-radius:1px 3px 3px 1px}
.bk:before{content:"";position:absolute;inset:0 auto 0 0;width:calc(var(--u)*9);border-right:1px solid rgba(0,0,0,.28);box-shadow:1px 0 0 rgba(255,255,255,.07)}
.bk svg{position:absolute;left:calc(var(--u)*4);top:calc(var(--u)*14);width:calc(var(--u)*202);fill:none;stroke:var(--f);overflow:visible;stroke-linejoin:round}
.bk .t{position:absolute;left:calc(var(--u)*21);right:calc(var(--u)*12);bottom:calc(var(--u)*53);font:400 calc(var(--u)*27)/1.03 "Hoefler Text","Iowan Old Style",Baskerville,Georgia,serif;letter-spacing:-.012em}
.bk .q{text-wrap:balance;position:absolute;left:calc(var(--u)*21);right:calc(var(--u)*16);top:calc(var(--u)*252);font:italic 400 calc(var(--u)*11.6)/1.25 "Hoefler Text","Iowan Old Style",Baskerville,Georgia,serif;opacity:.92}
"""

def page(w, h, body, extra=""):
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>From Zero</title><style>%s%s</style><div class="im" style="width:%dpx;height:%dpx">%s</div></html>' % (CSS, extra, w, h, body)

def at(html, x, y):
    return html.replace('style="', 'style="left:%dpx;top:%dpx;' % (x, y), 1)

def hero():
    bw, bh, g = 232, 328, 30
    x, y = 1002, 42
    b = "".join([at(cover(BOOKS[0], bw), x, y + 30), at(cover(BOOKS[2], bw), x, y + 30 + bh + g),
                 at(cover(BOOKS[1], bw), x + bw + g, y), at(cover(BOOKS[3], bw), x + bw + g, y + bh + g)])
    t = ('<div style="position:absolute;left:104px;top:244px;width:800px"><div class="name" style="font-size:156px;margin-left:-6px">From Zero</div>'
         '<div class="tag" style="font-size:40px;line-height:1.38;margin-top:40px;width:760px">Nothing assumed. Everything explained.</div><div class="tag" style="font-size:27px;line-height:1.5;margin-top:22px;width:760px;color:#6d675b">Pick any subject. Get a quick lesson,<br>study notes or a whole book.</div></div>')
    return page(1600, 800, t + b, ".im{border-radius:20px}")

def social(ledge=506):
    """Our own covers, standing in a room made with Adobe Firefly (social-room.jpg)."""
    bw, g = 158, 16
    bh, x = round(bw * 297 / 210), 1280 - 4 * bw - 3 * g - 62
    b = "".join(at(cover(BOOKS[i], bw), x + n * (bw + g), ledge - bh) for n, i in enumerate((0, 1, 2, 3)))
    foot = "".join('<div class="ft" style="left:%dpx;top:%dpx;width:%dpx"></div>' % (x + n * (bw + g) - 4, ledge - 5, bw + 26) for n in range(4))
    t = ('<div style="position:absolute;left:62px;top:150px;width:480px"><div class="name" style="font-size:100px;margin-left:-4px;white-space:nowrap">From Zero</div>'
         '<div class="tag" style="font-size:30px;line-height:1.36;margin-top:28px">Nothing assumed.<br>Everything explained.</div></div>')
    return page(1280, 640, foot + t + b, ".im{background:#f3ecdf url(social-room.jpg) center/cover}"
                ".ft{position:absolute;height:13px;background:rgba(48,30,10,.55);filter:blur(6px);border-radius:50%}"
                ".bk{box-shadow:0 0 2px rgba(40,28,12,.3),14px -2px 26px -4px rgba(48,30,10,.38)}")


# ---------- pages.png ----------
def find_sample():
    """The sample book if there is one, else the first section PDF."""
    pdfs = [p for p in sorted(SAMPLE.glob("*.pdf")) if "glossary" not in p.name]
    books = [p for p in pdfs if not re.match(r"(section-)?\d", p.name, re.I)]
    return (books or pdfs or [None])[0]

def pick_pages(doc):
    text = [p.get_textpage().get_text_range() for p in doc]
    first = lambda f, start=0: next((i for i in range(start, len(text)) if f(text[i])), None)
    contents = first(lambda t: re.search(r"\bcontents\b", t, re.I), 1)
    after = (contents or 0) + 1
    diagram = first(lambda t: re.search(r"FIG\.?\s*\d", t, re.I) and len(t) > 700, after)
    questions = first(lambda t: re.search(r"practice questions", t, re.I) and re.search(r"^\s*B\.", t, re.M), after)
    return [0, contents, diagram, questions]

def pages(pdf=None, pick=None):
    import pypdfium2 as pdfium
    pdf = pathlib.Path(pdf) if pdf else find_sample()
    if not pdf or not pdf.exists():
        sys.exit("pages: no sample PDF in %s yet. Build the sample, then run this again." % SAMPLE)
    doc = pdfium.PdfDocument(str(pdf))
    idx = [int(x) - 1 for x in pick.split(",")] if pick else pick_pages(doc)
    if None in idx or len(idx) != 4:
        sys.exit("pages: could not find all four pages in %s (found %s). Use --pick 1,2,5,9" % (pdf.name, [None if i is None else i + 1 for i in idx]))
    print("pages: %s, pages %s" % (pdf.name, ", ".join(str(i + 1) for i in idx)))
    w, gap, pad = 350, 32, 52
    ims = []
    for n, i in enumerate(idx):
        im = doc[i].render(scale=2 * w / doc[i].get_width()).to_pil().convert("RGB")
        im.save(SRC / ("page-%d.png" % (n + 1)), optimize=True); ims.append(im)
    h = round(ims[0].height / 2)
    b = "".join('<img src="page-%d.png" alt="" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;box-shadow:0 1px 2px rgba(40,28,12,.22),0 12px 26px -8px rgba(40,28,12,.28)">'
                % (n + 1, pad + n * (w + gap), pad, w, h) for n in range(4))
    return page(1600, h + 2 * pad, b, ".im{border-radius:20px}")


# ---------- printing ----------
def browser():
    for c in [os.environ.get("FROM_ZERO_BROWSER"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "google-chrome", "chromium", "chromium-browser", "microsoft-edge", "chrome"]:
        if c and (os.path.exists(c) or shutil.which(c)):
            return c
    sys.exit("No Chrome, Chromium or Edge found. Set FROM_ZERO_BROWSER.")

def shoot(name, html):
    (SRC / (name + ".html")).write_text(html, encoding="utf-8")
    w, h = map(int, re.search(r'class="im" style="width:(\d+)px;height:(\d+)px', html).groups())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        big = pathlib.Path(tmp) / "big.png"
        # drawn at 3x and scaled down, so hairlines stay smooth
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--user-data-dir=" + tmp + "/p",
                        "--force-device-scale-factor=3", "--default-background-color=00000000",
                        "--window-size=%d,%d" % (w, h + 200), "--screenshot=" + str(big), (SRC / (name + ".html")).as_uri()],
                       check=True, capture_output=True, timeout=120)
        im = Image.open(big).convert("RGBA").crop((0, 0, w * 3, h * 3)).resize((w, h), Image.LANCZOS)
    if name == "social":  # a photo, so JPG: GitHub's limit for sharing pictures is 1 MB
        out = OUT / "social.jpg"
        im.convert("RGB").save(out, quality=93, subsampling=0, optimize=True)
        assert out.stat().st_size < 1_000_000, "too big for GitHub"
    else:
        out = OUT / (name + ".png")
        im.save(out, optimize=True)
        if out.stat().st_size > 1_000_000:
            im.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)
    print("%s  %dx%d  %d KB" % (out.name, w, h, out.stat().st_size // 1024))

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("what", nargs="*", default=[]); a.add_argument("--pdf"); a.add_argument("--pick")
    a = a.parse_args()
    for n in a.what or ["hero", "social", "pages"]:
        shoot(n, {"hero": hero, "social": social, "pages": lambda: pages(a.pdf, a.pick)}[n]())
