# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5", "pypdf>=4.0", "pypdfium2>=4.20", "pillow>=10.1"]
# ///
"""Tests for fromzero.py.   uv run tests/test_fromzero.py   (or python3, with the four packages installed)

Tests that print need a browser and are skipped without one. Your own ~/.from-zero is never read or changed.
"""
import importlib.util, io, json, os, pathlib, re, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / "skills/from-zero"
TOOL = ROOT / "scripts/fromzero.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("fromzero", TOOL)
fz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fz)
BROWSER = fz.find_browser()
TERMS = "\n## Terms from this section\n\n| Term | Plain meaning |\n|---|---|\n| Yeast | A tiny living thing. |\n"
FIGURE = ('<figure><svg viewBox="0 0 720 100" xmlns="http://www.w3.org/2000/svg" fill="var(--ink)"><defs><marker id="a"><path d="M0 0"/></marker></defs>'
          '<rect x="20" y="20" width="200" height="60" fill="%s"/><text x="%s" y="55" font-size="%s">%s</text><path d="M0 0" marker-end="url(#a)"/></svg><figcaption>A box</figcaption></figure>\n')


def figure(fill="var(--accent)", x=30, size=14, text="Dough"):
    return "\n" + FIGURE % (fill, x, size, text) + "\n"


def rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


class Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="from zero test ")            # a space in the path, on purpose
        self.addCleanup(temp.cleanup)
        self.home, self.dir = pathlib.Path(temp.name) / "home", pathlib.Path(temp.name) / "my book"
        self.home.mkdir()

    def run_tool(self, *args, browser=None, cwd=None):
        env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "FROM_ZERO_BROWSER": browser or "none", "PYTHONDONTWRITEBYTECODE": "1"}
        r = subprocess.run([sys.executable, str(TOOL), *args], cwd=cwd or self.dir, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
        self.assertNotIn("Traceback", r.stderr)
        self.assertNotIn("Warning", r.stderr)
        r.all = r.stdout + r.stderr
        return r

    def book(self, title="Bread", **settings):
        self.run_tool("init", str(self.dir), "--title", title, cwd=self.home)
        if settings:
            path = self.dir / "book.json"
            path.write_text(json.dumps({**json.loads(path.read_text("utf-8")), **settings}), "utf-8")

    def section(self, number=1, body="## 1. Start\n\nText.\n" + TERMS, front="title: Dough\nchecked: December 2026"):
        (self.dir / "sections").mkdir(parents=True, exist_ok=True)
        (self.dir / ("sections/%02d-part.md" % number)).write_text("---\n%s\n---\n%s" % (front, body), "utf-8")

    def html(self, name="01-part"):
        return (self.dir / ("out/%s.html" % name)).read_text("utf-8")

    def built(self, body, **k):
        self.section(body=body, **k)
        r = self.run_tool("build")
        return r, self.html()


class Settings(Case):
    def test_init_keeps_what_is_there(self):
        self.book("First")
        r = self.run_tool("init", str(self.dir), "--title", "Second", cwd=self.home)
        self.assertEqual(r.returncode, 0)
        self.assertIn("left as it is", r.stdout)
        self.assertEqual(json.loads((self.dir / "book.json").read_text("utf-8"))["title"], "First")

    def test_init_writes_signal_words(self):
        self.run_tool("init", str(self.dir), "--title", "x", "--language", "ar", cwd=self.home)
        data = json.loads((self.dir / "book.json").read_text("utf-8"))
        self.assertEqual(data["direction"], "rtl")
        self.assertEqual(data["labels"]["keep"], fz.LABELS["ar"]["keep"])

    def test_init_unknown_language(self):
        r = self.run_tool("init", str(self.dir), "--title", "x", "--language", "sw", cwd=self.home)
        self.assertEqual(r.returncode, 0)
        self.assertIn("no built-in words", r.all)

    def test_personal_defaults(self):
        (self.home / ".from-zero").mkdir()
        (self.home / ".from-zero/defaults.json").write_text('{"author":"Me","preset":"mine","design":{"theme":"ink"}}')
        self.book()
        data = json.loads((self.dir / "book.json").read_text("utf-8"))
        self.assertEqual((data["author"], data["preset"], data["design"]["theme"], data["design"]["page"]), ("Me", "mine", "ink", "A4"))

    def test_bad_settings_are_explained(self):
        self.book()
        self.section()
        for text, words in [('{"title": "x",}', "not valid JSON"), ("{}", "no title"), ('{"title": 5}', "must be text"), ('[]', "one group"),
                            ('{"title":"x","design":{"theme":"pink"}}', "choose one of"), ('{"title":"x","design":{"colors":{"ink":"red;}"}}}', "must look like"),
                            ('{"title":"x","include":{"glossary":"no"}}', "true or false")]:
            (self.dir / "book.json").write_text(text)
            r = self.run_tool("build")
            self.assertEqual(r.returncode, 1, text)
            self.assertIn(words, r.stderr)

    def test_unknown_key_and_own_preset(self):
        self.book(colour="x", preset="my-own")
        self.section()
        r = self.run_tool("build")
        self.assertEqual(r.returncode, 0)
        self.assertIn('unknown key "colour"', r.stdout)
        self.assertNotIn("my-own", r.all)

    def test_no_book_here(self):
        r = self.run_tool("build", cwd=self.home)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no book.json", r.stderr)

    def test_template_settings_are_valid(self):
        warnings = []
        fz.validate(json.loads((ROOT / "assets/book.json").read_text("utf-8")), "book.json", warnings)
        self.assertEqual(warnings, [])

    def test_label_sets_are_complete(self):
        for language, words in fz.LABELS.items():
            self.assertEqual(set(words), set(fz.LABELS["en"]), language)


    def test_init_depth_and_style_file(self):
        self.run_tool("init", str(self.dir), "--title", "x", "--depth", "short", cwd=self.home)
        self.assertEqual(json.loads((self.dir / "book.json").read_text("utf-8"))["learner"]["depth"], "short")
        self.assertEqual((self.dir / "my-style.md").read_text("utf-8"), (ROOT / "assets/my-style.md").read_text("utf-8"))
        (self.dir / "my-style.md").write_text("mine")
        self.run_tool("init", str(self.dir), "--title", "x", cwd=self.home)
        self.assertEqual((self.dir / "my-style.md").read_text(), "mine")
        (self.home / ".from-zero").mkdir()
        (self.home / ".from-zero/my-style.md").write_text("personal")
        r = self.run_tool("init", str(self.home / "other"), "--title", "x", cwd=self.home)
        self.assertIn("is used", r.stdout)
        self.assertFalse((self.home / "other/my-style.md").exists())

    def test_init_without_the_style_template(self):
        (self.home / "scripts").mkdir()
        alone = self.home / "scripts/fromzero.py"
        alone.write_bytes(TOOL.read_bytes())
        r = subprocess.run([sys.executable, str(alone), "init", str(self.dir), "--title", "x"], env={**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)}, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual((r.returncode, (self.dir / "my-style.md").exists()), (0, False), r.stderr)


class Quotes(Case):
    def test_languages(self):
        for lang, text, good in [("en", """He said "it's 'fine', really" in the '90s ("yes")""", "He said “it’s ‘fine’, really” in the ’90s (“yes”)"), ("hi", '"क" है', "“क” है"), ("mr", '"क"', "“क”"),
                                 ("de", "Er sagt \"geht's\"", "Er sagt „geht’s“"), ("fr", 'dit "l\'eau"', "dit «\u202fl’eau\u202f»"), ("es", '"agua"', "«agua»"),
                                 ("en", "6\" wide, 5' tall -- so...", "6\" wide, 5' tall -- so..."), ("en", "https://a.org/L'x", "https://a.org/L'x"), ("pl", '"x"', '"x"')]:
            self.assertEqual("".join(fz.curl(text, lang)), good)

    def test_only_reading_text_changes(self):
        self.book()
        _, h = self.built('## 1. The "first" one\n\nA *"bold"* `x = "a"` [it\'s](https://a.org/?q=%27b)\n\n```\ny = \'b\'\n```\n' + figure(text='"n"') + TERMS)
        for piece in ("The “first” one", "<em>“bold”</em>", '<code>x = "a"</code>', "y = 'b'", "https://a.org/?q=%27b\">it’s</a>", '>"n"</text>'):
            self.assertIn(piece, h)


class Sections(Case):
    def test_missing_title(self):
        self.book()
        self.section(front="question: Why?")
        r = self.run_tool("build")
        self.assertEqual(r.returncode, 1)
        self.assertIn("01-part.md has no title", r.stderr)

    def test_special_forms(self):
        self.book()
        _, h = self.built("## 1. Start\n\n### 1.1 Mix {page 4}\n\n**The one idea to keep:** wait.\n\n> **Exam note:** blue one\n\n> **Any words:** other\n\n"
                          "**1.** Which?\n\n- A. One\n- B. Two\n\n### Answers\n\n**1. A.** Yes.\n\n## 9. One-page recap\n" + TERMS,
                          front="title: T\nchecked: x\nblue_boxes: Exam note")
        for piece in ('<span class="n">01</span>Start', '<span class="tag">page 4</span>', '<span class="lab">The one idea to keep</span>Wait.', '<div class="box blue"><span class="lab">Exam note</span><p>Blue one',
                      '<div class="box"><span class="lab">Any words</span>', '<ul class="opt">', '<h3 class="ans"', '<h2 class="fresh"'):
            self.assertIn(piece, h)

    def test_break_before(self):
        self.book()
        body = "## 1. One-page recap\n\n## 2. Tables\n" + TERMS
        self.assertNotIn('class="fresh"', self.built(body, front="title: T\nchecked: x\nbreak_before:")[1])
        h = self.built(body, front="title: T\nchecked: x\nbreak_before: tables")[1]
        self.assertRegex(h, r'<h2 class="fresh"[^>]*><span class="n">02')

    def test_translated_forms(self):
        self.run_tool("init", str(self.dir), "--title", "x", "--language", "hi", cwd=self.home)
        words = fz.LABELS["hi"]
        _, h = self.built("## 1. क\n\n**%s:** ख\n\n### %s\n\nग\n\n## %s\n\n| a | b |\n|---|---|\n| x | y |\n" % (words["keep"], words["answers"], words["terms"]))
        self.assertIn('class="keep"', h)
        self.assertIn('class="ans"', h)
        self.assertNotIn("terms table", self.run_tool("check").stdout)

    def test_dangerous_titles(self):
        title = 'A "b" \\ & </style><script>x</script> \'c\''
        self.book(title)
        _, h = self.built("## 1. S\n" + TERMS, front="title: %s\nchecked: x" % title)
        self.assertEqual(h.count("</style>"), 1)
        self.assertNotIn("<script", h)
        self.assertIn('content:"A “b” \\\\ & \\3c /style>', h)
        self.assertEqual(fz.css_string('a"b\\\n<'), '"a\\"b\\\\ \\3c "')

    def test_ids_are_unique_and_code_is_untouched(self):
        self.book()
        _, h = self.built("## 1. S\n" + figure() + figure() + '\n`id="a"` and `href="#a"`\n' + TERMS)
        ids = re.findall(r'\sid="([^"]+)"', re.sub(r"<code>.*?</code>", "", h))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn('<code>id="a"</code>', h)
        self.assertIn("url(#s01-g2-a)", h)

    def test_images(self):
        self.book()
        (self.dir / "sections").mkdir(exist_ok=True)
        (self.dir / "sections/ok pic.png").write_bytes(b"\x89PNG")
        r, h = self.built('## 1. S\n\n![x](ok%20pic.png "Caption")\n' + TERMS)
        self.assertEqual(r.returncode, 0)
        self.assertIn("data:image/png;base64,", h)
        for bad, words in [("https://example.org/a.png", "on the internet"), ("//example.org/a.png", "on the internet"), ("no.png", "not found"), ("01-part.md", "not supported")]:
            r, h = self.built("## 1. S\n\n![x](%s)\n" % bad + TERMS)
            self.assertEqual(r.returncode, 1)
            self.assertIn(words, r.stdout)
            self.assertNotIn('src="http', h)

    def test_no_local_paths_and_no_scripts(self):
        self.book()
        r, h = self.built('## 1. S\n\n[file](02-other.md) [gone](#nope)\n\n<script src="https://example.org/x.js"></script>\n' + TERMS)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("example.org", h)
        self.assertNotIn("02-other.md", h)

    def test_numbers(self):
        self.book()
        self.section(1)
        self.assertIn("No such section: 07", self.run_tool("build", "07").stderr)
        (self.dir / "sections/001-again.md").write_text("---\ntitle: x\n---\n")
        self.assertIn("Two sections", self.run_tool("build").stderr)


class Glossary(Case):
    def test_keys(self):
        for a, b, same in [("HTTP", "HTTPS", False), ("http", "https", False), ("DNS", "DN", False), ("SaaS", "SaaS", True), ("Router", "routers", True), ("TTL (Time To Live)", "TTL", True),
                           ("C", "C++", False), ("Access point", "access-points", True)]:
            self.assertEqual(fz.term_key(a) == fz.term_key(b), same, (a, b))
        for whole in ("class", "status", "analysis", "GPS"):
            self.assertEqual(fz.term_key(whole), whole.lower())

    def test_joins_and_overrides(self):
        self.book()

        def terms(*rows):
            return "## 1. S\n\n## Terms from this section\n\n| Term | Plain meaning |\n|---|---|\n" + "\n".join("| %s | %s |" % r for r in rows)
        self.section(1, terms(("Time To Live (TTL)", "How long."), ("C", "Old."), ("C++", "Newer."), ("Loaf", "Short.")))
        self.section(2, terms(("TTL", "How long."), ("loaves", "x"), ("Loaf", "A longer text."), ("Junk", "x")))
        (self.dir / "glossary.json").write_text(json.dumps({"overrides": {"Loaf": {"meaning": "Bread.", "main": 2, "see": ["Bun"]}}, "skip": ["junk"]}))
        r = self.run_tool("glossary")
        self.assertEqual(r.returncode, 0, r.all)
        rows = [[fz.plain(c) for c in re.findall(r"<td>(.*?)</td>", row)] for row in re.findall(r"<tr>(<td>.*?)</tr>", self.html("glossary"))]
        self.assertEqual(rows, [["Bun", "See Loaf", ""], ["C", "Old.", "1"], ["C++", "Newer.", "1"], ["Loaf", "Bread.", "2, 1"], ["loaves", "x", "2"], ["Time To Live (TTL)", "How long.", "1, 2"]])

    def test_one_lesson_needs_none(self):
        self.book()
        self.section(1, "## 1. S\n" + TERMS.replace("section", "lesson"))
        r = self.run_tool("glossary")
        self.assertEqual((r.returncode, "not needed" in r.stdout, list((self.dir / "out").iterdir())), (0, True, []))
        self.assertNotIn("terms table", self.run_tool("check").stdout)

    def test_reports_different_meanings(self):
        self.book()
        self.section(1)
        self.section(2, "## 1. S\n" + TERMS.replace("A tiny living thing", "Something else"))
        self.assertIn("Something else", self.run_tool("glossary").stdout)
        self.assertIn('"Yeast" is explained differently', self.run_tool("check").stdout)


class Safe(Case):
    """Nothing outside the book folder, and no path of this computer, may end up in a PDF somebody shares."""

    def objects(self, path):
        """Every object of a PDF as text, also the ones in packed streams."""
        import pypdf
        reader = pypdf.PdfReader(str(path))
        return "\n".join(str(o) for o in pypdf.PdfWriter(clone_from=reader)._objects)

    def test_images_stay_inside_the_book(self):
        self.book()
        secret = self.dir.parent / "secret.png"
        secret.write_bytes(b"\x89PNG secret")
        (self.dir / "sections").mkdir(exist_ok=True)
        (self.dir / "sections/fake.png").write_text("my notes")
        (self.dir / "sections/fake.svg").write_text("<!-- <svg> --> notes")
        (self.dir / "good.svg").write_text('<?xml version="1.0"?><!-- x --><svg xmlns="http://www.w3.org/2000/svg"/>')
        cases = [("../../secret.png", "outside the book"), ("%2e%2e/%2e%2e/secret.png", "outside the book"), (secret.as_posix().replace(" ", "%20"), "outside the book"),
                 (secret.as_uri(), "outside the book"), ("fake.png", "not really a png"), ("fake.svg", "not really a svg")]
        try:
            (self.dir / "sections/link.png").symlink_to(secret)
            cases.append(("link.png", "outside the book"))
        except OSError:
            pass                                                # Windows without the right to make symlinks
        for name, words in cases:
            for form in ("![x](%s)", "<img src='%s'>", "<svg viewBox='0 0 9 9'><image xlink:href='%s'/></svg>"):
                with self.subTest(form % name):
                    r, h = self.built("## 1. S\n\n" + form % name + "\n" + TERMS)
                    self.assertIn(words, r.stdout)
                    self.assertNotIn("base64", h)
                    self.assertIn("ERROR: 01-part.md: image", self.run_tool("check").stdout)
        _, h = self.built("## 1. S\n\n<img src=../good.svg>\n" + TERMS)
        self.assertIn('src="data:image/svg+xml;base64,', h)

    BAD = ["<a href='notes.txt'>w</a>", "<a href=notes.txt>w</a>", "<a HREF = '../book.json'>w</a>", '<a title="x>" href="notes.txt">w</a>', "<a href='javascript:alert(1)'>w</a>",
           "<a href=javascript:alert(1)>w</a>", "<a href='java&#10;script:alert(1)'>w</a>", '<a href=" JavaScript:alert(1)">w</a>', "<a href='file:///etc/hosts'>w</a>", "[w](file:///etc/hosts)",
           "<a href=//host/x>w</a>", "<a href='tel:1'>w</a>", "<a href='data:text/html,x'>w</a>", "<svg viewBox='0 0 9 9'><a xlink:href='notes.txt'><text>w</text></a></svg>",
           "<svg viewBox='0 0 9 9'><style><a href='notes.txt'></style></svg> w"]
    GOOD = "<a href='https://a.org/x?a=1&amp;b=2'>w</a> <a href=mailto:a@b.org>w</a> <a href='#1-s'>w</a>"

    def test_only_safe_links(self):
        self.book()
        (self.dir / "sections").mkdir(exist_ok=True)
        (self.dir / "sections/notes.txt").write_text("x")
        for link in self.BAD:
            with self.subTest(link):
                _, h = self.built("## 1. S\n\n" + link + "\n" + TERMS)
                self.assertNotRegex(h.split("<body>")[1], r"(?i)<a [^>]*(?:notes|book\.json|script:|file:|host/|tel:|data:)")
                self.assertIn(">w<" if "style" not in link else "w", h)
                if "style" not in link:
                    self.assertIn("plain text", self.run_tool("check").stdout)
        _, h = self.built("## 1. S\n\n" + self.GOOD + "\n" + TERMS)
        for href in ("https://a.org/x?a=1&amp;b=2", "mailto:a@b.org", "#s01-h1"):
            self.assertIn('<a href="%s">w</a>' % href, h)

    @unittest.skipUnless(BROWSER, "needs a browser")
    def test_links_in_the_printed_file(self):
        self.book()
        body = "## 1. S\n\n" + "\n\n".join(self.BAD) + "\n\n" + self.GOOD + "\n" + TERMS
        self.section(1, body)
        self.section(2, body)
        (self.dir / "sections/notes.txt").write_text("x")
        self.run_tool("build", "1", browser=BROWSER)
        self.run_tool("book", browser=BROWSER)
        for name, times in (("01-part", 1), ("bread", 2)):
            data = self.objects(self.dir / ("out/%s.pdf" % name))
            uris = re.findall(r"'/URI': '([^']*)'", data)
            self.assertEqual(sorted(uris), sorted(["https://a.org/x?a=1&b=2", "mailto:a@b.org"] * times))
            for word in ("file:", "script:", "notes.txt", "book.json"):
                self.assertNotIn(word, data)

    @unittest.skipUnless(BROWSER, "needs a browser")
    def test_last_guard(self):
        self.book()
        temp = self.dir / "x.pdf"
        import pypdf, pypdf.annotations
        w = pypdf.PdfWriter()
        w.add_blank_page(100, 100)
        for i, uri in enumerate(("file:///home/me/x", "https://a.org/")):
            w.add_annotation(0, pypdf.annotations.Link(rect=(0, i * 10, 9, 9 + i * 10), url=uri))
        w.write(str(temp))
        fz.finish_pdf(temp, self.dir / "y.pdf", "t", fz.Book(self.dir), "m")
        data = self.objects(self.dir / "y.pdf")
        self.assertNotIn("file:", data)
        self.assertIn("https://a.org/", data)

    def test_parts_that_run_load_or_send(self):
        self.book()
        for bad, name in [("<script>alert(1)</script>", "script"), ("<scr<script></script>ipt>x", "script"), ("<iframe src=x></iframe>", "iframe"), ("<object data=x></object>", "object"), ("<video poster='x'></video>", "video"),
                          ("<audio src=x></audio>", "audio"), ("<form action='x'><input name=a></form>", "form"), ("<p onclick='x()'>t</p>", "onclick"), ("<p style='background:url(https://a.org/x)'>t</p>", "url()"),
                          ("<style>@import 'x.css'; p{background:url(\"x.png\")}</style>", "url()"), ("<img srcset='https://a.org/x 1x'>", "srcset"), ("<meta http-equiv=refresh content=0>", "meta"),
                          ("<svg viewBox='0 0 9 9'><use href='x.svg#a'/><set attributeName='href' to='javascript:x'/></svg>", "href on &lt;use>".replace("&lt;", "<"))]:
            with self.subTest(bad):
                r, h = self.built("## 1. S\n\n" + bad + "\n\nkept text\n" + TERMS)
                self.assertEqual(r.returncode, 1)
                self.assertIn(name, re.search(r"ERROR: 01-part.md: removed, .*", r.stdout).group())
                body = h.split("<body>")[1]
                self.assertIn("kept text", body)
                self.assertNotRegex(body, r"(?i)<(?:script|iframe|object|video|audio|form|input|meta|set)\b|onclick=|url\((?!#)|@import|srcset=|x\.svg")

    def test_normal_html_is_left_alone(self):
        self.book()
        good = ('<figure><svg viewBox="0 0 9 9" preserveAspectRatio="none"><defs><linearGradient id="g" gradientUnits="userSpaceOnUse"><stop offset="0"/></linearGradient></defs>'
                '<title>T</title><rect fill="url(#g)" width="4" height="4"/></svg></figure>\n\nAT&T, R&D 1 < 2 &copy; &#169; &nbsp;x `<a href=\'x\'>`<br>\n')
        r, h = self.built("## 1. S\n\n" + good + TERMS)
        self.assertNotIn("ERROR", r.stdout)
        for piece in ('viewBox="0 0 9 9" preserveAspectRatio="none"', '<linearGradient id="s01-g1-g" gradientUnits="userSpaceOnUse"', "</linearGradient>", "<title>T</title>", 'fill="url(#s01-g1-g)"',
                      "AT&amp;T, R&amp;D 1 &lt; 2 &copy; &#169; &nbsp;x", "&lt;a href='x'&gt;", "<br"):
            self.assertIn(piece, h)


class Checks(Case):
    def test_check_of_some_sections(self):
        self.book()
        self.section(1)
        self.section(2, "## 1. S\n\n![x](no.png) [x](#nope)\n" + TERMS)
        (self.dir / "sections/03-part.md").write_text("no front matter, still being written")
        self.run_tool("build", "1")
        r = self.run_tool("check", "1")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertNotIn("02-part", r.all)
        self.assertIn("1 section checked: 0 errors, 0 warnings", r.stdout)
        r = self.run_tool("check", "2")
        self.assertEqual((r.returncode, "no.png" in r.stdout, "01-part" in r.stdout), (1, True, False))
        self.assertIn("No such section: 9", self.run_tool("check", "9").stderr)
        self.section(3)
        (self.dir / "sections/03-again.md").write_text("x")
        r = self.run_tool("check", "1")                         # a clash of others is not our problem
        self.assertEqual((r.returncode, "03-" in r.all), (0, False), r.all)
        for args in (("check", "3"), ("check",)):
            self.assertIn("Two sections have the number 03", self.run_tool(*args).stderr)

    def test_links_to_headings_of_other_sections(self):
        self.book()
        self.section(1, "## 1. S\n\n[a](02-part.md#1-start) [b](02-part.md) [c](02-part.md#nope)\n" + TERMS)
        self.section(2)
        for args in ((), ("1",)):
            out = self.run_tool("check", *args).stdout
            self.assertEqual(re.findall(r'link to "([^"]*)"', out), ["02-part.md#nope"])
            self.assertIn("no such heading in 02-part.md", out)

    def test_text_that_runs_out_of_its_box(self):
        self.book()
        long = "this label is much much wider than its own small box"
        for browser in filter(None, ("none", BROWSER)):
            self.section(body="## 1. S\n" + figure(text=long) + TERMS)
            self.assertIn('drawing 1 text "this label', self.run_tool("check", browser=browser).stdout)
            self.section(body="## 1. S\n" + figure() + figure(x=240, text=long) + TERMS)
            self.assertNotIn("runs out", self.run_tool("check", browser=browser).stdout)

    def check(self, body, browser=None):
        self.section(body=body)
        self.run_tool("build")
        return self.run_tool("check", browser=browser)

    def test_clean(self):
        self.book()
        r = self.check("## 1. S\n" + figure() + "\nUse `**kw` and `&lt;`.\n\n```\n| a |\n# x\n**b\n```\n" + TERMS)
        self.assertEqual((r.returncode, "0 errors, 0 warnings" in r.stdout), (0, True), r.stdout)

    def test_errors(self):
        self.book()
        for body, words in [("a **b", "stars"), ("x &amp;lt; y", "escaped sign"), ("text\n| a | b |\n", "a table"), ("text\n- item\n", "a list"), ("**1.** Q?\nA. x\nB. y\n", "run together"),
                            ("[x](#nope)", "no such heading"), ("[x](gone.csv)", "no such file"), (figure(x=700, text="Too far right"), "outside"), ("![x](no.png)", "not found")]:
            r = self.check("## 1. S\n\n" + body + "\n" + TERMS)
            self.assertEqual(r.returncode, 1, body)
            self.assertIn(words, r.stdout)
        self.assertIn("no terms table", self.check("## 1. S\n\nx\n").stdout)

    def test_warnings(self):
        self.book()
        r = self.check("## 1. S\n" + figure(fill="#ff0000", size=9) + TERMS)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("fixed colours (#ff0000)", r.stdout)
        self.assertIn("smaller than 12px", r.stdout)

    def test_stale(self):
        self.book()
        self.check("## 1. S\n" + TERMS)
        self.section(body="## 1. Changed\n" + TERMS)
        r = self.run_tool("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("out of date", r.stdout)


class Progress(Case):
    def test_whole_story(self):
        self.book()
        self.section(1)
        self.section(2, front="title: Oven")
        self.assertIn("Read next: section 01", self.run_tool("progress", "next").stdout)
        self.run_tool("progress", "read", "1", "2")
        self.run_tool("progress", "wrong", "01", "yeast", "mixed up with soda")
        self.run_tool("progress", "wrong", "1", "Yeast")
        data = json.loads((self.dir / "progress.json").read_text("utf-8"))
        self.assertEqual(data["sections"]["01"]["confidence"], 2)
        self.assertEqual((len(data["weak"]), data["weak"][0]["wrong"], data["weak"][0]["note"]), (1, 2, "mixed up with soda"))
        r = self.run_tool("progress", "next").stdout
        self.assertLess(r.index("Revisit first"), r.index("Read next: section 02, Oven"))
        self.assertEqual(self.run_tool("progress", "fixed", "01", "yeast").returncode, 0)
        self.assertIn("No open weak spots", self.run_tool("progress").stdout)

    def test_unclear_is_not_wrong(self):
        self.book()
        self.section(1)
        self.assertEqual(self.run_tool("progress", "unclear", "1", "yeast").returncode, 0)
        for action in ("show", "next"):
            out = self.run_tool("progress", action).stdout
            self.assertIn("asked to hear it again", out)
            self.assertNotIn("wrong", out)
        self.run_tool("progress", "wrong", "1", "yeast")
        self.assertIn("(wrong 1 time, asked to hear it again)", self.run_tool("progress").stdout)

    def test_mistakes(self):
        self.book()
        self.section(1)
        for args in (["read"], ["read", "9"], ["read", "1", "8"], ["wrong", "1"], ["fixed", "1", "x"], ["read", "abc"]):
            self.assertEqual(self.run_tool("progress", *args).returncode, 1, args)
        (self.dir / "progress.json").write_text("{broken")
        self.assertIn("not valid JSON", self.run_tool("progress", "read", "1").stderr)
        self.assertEqual((self.dir / "progress.json").read_text(), "{broken")


class Other(Case):
    def test_estimate(self):
        r = self.run_tool("estimate", "--sections", "31", cwd=self.home)
        low, high = (int(x.replace(",", "")) for x in re.search(r"about ([\d,]+) to ([\d,]+) pages", r.stdout).groups())
        self.assertTrue(low < 1314 < high)

    def test_no_browser(self):
        self.book()
        self.section()
        r = self.run_tool("build")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Save as PDF", r.stdout)
        self.assertTrue((self.dir / "out/01-part.html").exists() and not (self.dir / "out/01-part.pdf").exists())
        self.assertEqual(self.run_tool("book").returncode, 0)
        self.assertEqual(self.run_tool("doctor").returncode, 1)
        self.assertIn("does not exist", self.run_tool("build", browser="/no/such/browser").stderr)

    @unittest.skipIf(os.name == "nt", "uses a shell script")
    def test_browser_that_fails_or_hangs(self):
        self.book()
        self.section()
        bad = self.home / "bad"
        bad.write_text("#!/bin/sh\necho 'it broke' >&2\nexit 3\n")
        bad.chmod(0o755)
        (self.dir / "out/01-part.pdf").write_text("old")
        r = self.run_tool("build", browser=str(bad))
        self.assertEqual((r.returncode, "it broke" in r.stderr), (1, True))
        self.assertEqual((self.dir / "out/01-part.pdf").read_text(), "old")
        bad.write_text("#!/bin/sh\nsleep 60\n")
        os.environ["FROM_ZERO_TIMEOUT"] = "1"
        self.addCleanup(os.environ.pop, "FROM_ZERO_TIMEOUT")
        self.assertIn("in 1 seconds", self.run_tool("build", browser=str(bad)).stderr)


@unittest.skipUnless(BROWSER, "no browser that can print")
class Printed(Case):
    def pdf(self, name="01-part"):
        import pypdf
        return pypdf.PdfReader(io.BytesIO((self.dir / ("out/%s.pdf" % name)).read_bytes()))

    def picture(self, page, name="01-part"):
        import pypdfium2
        doc = pypdfium2.PdfDocument(str(self.dir / ("out/%s.pdf" % name)))
        try:
            return doc[page].render(scale=110 / 72).to_pil().convert("RGB")
        finally:
            doc.close()

    def assert_edges(self, page, name, color):
        """The outermost 6 pixels on every side have one colour: no pale strip, no hairline of a neighbour."""
        image = self.picture(page, name)
        w, h = image.size
        for box in ((0, h - 6, w, h), (0, 0, w, 6), (0, 0, 6, h), (w - 6, 0, w, h)):
            self.assertEqual({c for _, c in image.crop(box).getcolors(10 ** 6)}, {rgb(color)}, (name, page, box))

    def test_themes_and_sizes(self):
        """Every page has the chosen size, covers reach every edge, no blank page follows them, and variables colour the drawings."""
        points = {"A4": (595, 842), "Letter": (612, 792)}
        self.book()
        for theme in fz.THEMES:
            for paper, size in points.items():
                with self.subTest(theme=theme, paper=paper):
                    self.dir.joinpath("book.json").write_text(json.dumps({"title": "Bread", "design": {"theme": theme, "page": paper}}))
                    self.section(1, "## 1. S\n" + figure() + TERMS)
                    self.section(2)
                    for command in (["build", "1"], ["book"]):
                        self.assertEqual(self.run_tool(*command, browser=BROWSER).returncode, 0)
                    look, covers = fz.THEMES[theme], fz.THEMES[theme]["covers"]
                    self.assertEqual((len(self.pdf().pages), len(self.pdf("bread").pages)), (3, 10))
                    for p in [*self.pdf().pages, *self.pdf("bread").pages]:
                        self.assertTrue(abs(p.mediabox.width - size[0]) < 1.5 and abs(p.mediabox.height - size[1]) < 1.5, p.mediabox)
                    self.assertIn(rgb(look["accent"]), {c for _, c in self.picture(2).getcolors(10 ** 6)})
                    for page, name, color in [(0, "01-part", covers[1 % len(covers)][0]), (1, "01-part", look["paper"]), (0, "bread", covers[0][0]), (1, "bread", look["paper"]),
                                              (2, "bread", covers[1 % len(covers)][0]), (3, "bread", look["paper"]), (8, "bread", covers[7 % len(covers)][0])]:
                        self.assert_edges(page, name, color)

    def test_one_lesson_has_one_cover(self):
        self.book("Bread")
        self.section()
        self.assertEqual(self.run_tool("book", browser=BROWSER).returncode, 0)
        pages = [p.extract_text() for p in self.pdf("bread").pages]
        self.assertEqual(len(pages), 3)
        self.assertIn("Contents", pages[1])
        self.assertIn("Yeast", pages[2])

    def test_same_title_and_subtitle(self):
        self.book("  How DOUGH works ", subtitle="A short lesson")
        self.section(front="title: How dough works\nquestion: Why wait?\nchecked: x")
        for command, name in (("build", "01-part"), ("book", "how-dough-works")):
            self.run_tool(command, browser=BROWSER)
            pages = [" ".join(p.extract_text().split()) for p in self.pdf(name).pages]
            self.assertEqual(pages[0].lower().count("how dough works"), 1, pages[0])
            self.assertIn("A short lesson", pages[0])
            self.assertIn("Why wait?", pages[0])

    def test_contents_numbers_are_true(self):
        self.book()
        body = "".join("## %d. Part %d\n\n%s\n\n### %d.1 Inner %d\n\nx\n\n" % (i, i, "Words. " * 900, i, i) for i in range(1, 6)) + TERMS
        self.section(1, body)
        self.section(2, body)
        for command, name, first in (("build", "02-part", 1), ("book", "bread", None)):
            self.assertEqual(self.run_tool(command, browser=BROWSER).returncode, 0)
            texts = [" ".join(p.extract_text().split()) for p in self.pdf(name).pages]
            lists = [i for i, t in enumerate(texts) if "Facts checked" in t]
            self.assertEqual(len(lists), 1 if first else 2)
            for at in lists:
                for i in range(1, 6):
                    for word in ("Part", "Inner"):
                        page = int(re.search(r"%s %d (\d+)" % (word, i), texts[at]).group(1))
                        self.assertIn("%s %d" % (word, i), texts[page - 1])
                        self.assertGreater(page, at + 1)

    def test_hint_and_previews(self):
        self.book()
        self.section(body="## 1. S\n\n" + "Words. " * 150 + "\n\n## 2. One-page recap\n" + TERMS)
        self.run_tool("build", browser=BROWSER)
        r = self.run_tool("check", browser=BROWSER)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertRegex(r.stdout, r"hint: out/01-part.pdf: page 3 is only \d+% full")
        self.assertIn("preview-01-p001+003-004.png", self.run_tool("preview", "1", "--pages", "1,3-4").stdout)
        self.run_tool("book", browser=BROWSER)
        self.run_tool("preview", "book", "--pages", "2")
        self.run_tool("build", "1", browser=BROWSER)
        self.assertEqual([p.name for p in (self.dir / "out").glob("preview-*")], ["preview-book-p002.png"])

    def test_book_numbers_links_and_privacy(self):
        self.book("Thirty")
        for n in range(1, 31):
            self.section(n, "## 1. S\n\n[next](%02d-part.md) [here](#1-s)\n\n" % (n % 30 + 1) + "Words. " * (400 * (n % 3)) + "\n" + TERMS.replace("Yeast", "Yeast %d" % n), "title: Part number %d with a longer name\nchecked: x" % n)
        for _ in range(2):                                              # running twice gives the same book
            r = self.run_tool("book", browser=BROWSER)
            self.assertEqual(r.returncode, 0, r.all)
        pdf = self.pdf("thirty")
        contents = pdf.pages[1].extract_text() + pdf.pages[2].extract_text()
        starts = [o for o in pdf.outline if not isinstance(o, list)]
        self.assertEqual(len(starts), 31)
        for n, item in enumerate(starts[:30], 1):
            page = pdf.get_destination_page_number(item) + 1
            self.assertRegex(contents, r"Part number %d with a longer name\s*%d(?!\d)" % (n, page))
            self.assertRegex(" ".join(pdf.pages[page - 1].extract_text().split()), r"Part number %d\b" % n)      # its cover
        links = [a.get_object()["/A"].get("/URI", "") for p in pdf.pages for a in p.get("/Annots", []) if "/A" in a.get_object()]
        self.assertFalse([l for l in links if str(l).startswith("file:")])
        self.run_tool("build", browser=BROWSER)
        r = self.run_tool("check", browser=BROWSER)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.section(3, "## 1. Changed\n" + TERMS)
        r = self.run_tool("check", browser=BROWSER).stdout
        self.assertIn("out/thirty.pdf is out of date", r)
        self.assertIn("out/03-part.pdf is out of date", r)
        self.assertIn("preview-book-p001-004.png", self.run_tool("preview", "book", "--pages", "1-4").stdout)

    def test_measured_drawings(self):
        self.book()
        self.section(body="## 1. S\n" + figure(x=690, text="Outside") + figure(size=10) + figure(text="Far too many words for one small box") + TERMS)
        self.run_tool("build", browser=BROWSER)
        r = self.run_tool("check", browser=BROWSER).stdout
        for words in ("drawing 1 text \"Outside\" goes outside", "drawing 2 text \"Dough\" is smaller than 12px (10.0px)", "drawing 3 text \"Far too many words for one small box\" runs out"):
            self.assertIn(words, r)

    def test_doctor(self):
        r = self.run_tool("doctor", browser=BROWSER, cwd=self.home)
        self.assertEqual(r.returncode, 0, r.all)
        self.assertIn("All good", r.stdout)


class Robust(Case):
    """Several runs at once, full disks, damaged files, wrong browsers."""

    def start(self, *args, browser="none"):
        env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "FROM_ZERO_BROWSER": browser, "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.Popen([sys.executable, str(TOOL), *args], cwd=self.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")

    def together(self, *runs, browser="none"):
        started = [self.start(*r, browser=browser) for r in runs]
        said = [p.communicate(timeout=600)[0] for p in started]
        self.assertEqual([p.returncode for p in started], [0] * len(runs), said)
        self.assertNotIn("Traceback", "".join(said))

    def leftovers(self):
        return sorted(p.name for p in self.dir.rglob("*") if re.search(r"\.(tmp|part|done|lock)$|^from-zero-", p.name))

    def fails(self, *args, says, **k):
        r = self.run_tool(*args, **k)                                   # run_tool also refuses a traceback
        self.assertEqual(r.returncode, 1, r.all)
        self.assertIn(says, r.stderr)
        self.assertEqual(self.leftovers(), [])
        return r

    def test_parallel_progress_saves_everything(self):
        self.book()
        self.section()
        self.together(*(("progress", "wrong", "01", "topic%d" % i, "x") for i in range(10)))
        weak = json.loads((self.dir / "progress.json").read_text("utf-8"))["weak"]
        self.assertEqual(sorted(w["topic"] for w in weak), ["topic%d" % i for i in range(10)])
        self.assertEqual(self.leftovers(), [])

    def test_busy_and_stale_locks(self):
        self.book()
        self.section()
        lock = self.dir / ".progress.lock"
        lock.write_text("left by a crash")                              # nobody holds it
        self.assertEqual(self.run_tool("progress", "read", "1").returncode, 0)
        self.assertFalse(lock.exists())
        with fz.only_one(lock):
            with self.assertRaisesRegex(fz.Fail, "Another run is busy"):
                with fz.only_one(lock, wait=.1):
                    pass
            self.assertEqual(self.run_tool("progress").returncode, 0)   # looking does not wait
        self.assertFalse(lock.exists())

    def test_parallel_builds_without_a_browser(self):
        self.book()
        for n in (1, 2, 3):
            self.section(n)
        self.together(*[("build",)] * 4, *[("book",)] * 4, *[("glossary",)] * 2)
        self.assertEqual(self.leftovers(), [])

    @unittest.skipUnless(BROWSER, "no browser that can print")
    def test_parallel_builds_print(self):
        self.book()
        self.section(1)
        self.section(2)
        self.together(("build",), ("build",), ("book",), ("book",), ("glossary",), ("glossary",), browser=BROWSER)
        self.assertEqual(self.leftovers(), [])
        r = self.run_tool("check", browser=BROWSER)
        self.assertEqual(r.returncode, 0, r.all)
        for name in ("01-part", "02-part", "bread", "glossary"):
            self.assertTrue(len(fz.open_pdf(self.dir / ("out/%s.pdf" % name), name).pages))
            self.assertNotIn(">000<", self.html(name))
        if os.name != "nt":                                             # the usual rights, not the private ones of a temporary file
            (self.dir / "plain").write_text("")
            rights = {p: (self.dir / p).stat().st_mode & 0o777 for p in ("plain", "out/01-part.pdf", "out/01-part.html")}
            self.assertEqual(len(set(rights.values())), 1, rights)

    def test_disk_full(self):
        import errno
        from unittest import mock
        self.book()
        target = self.dir / "progress.json"
        before = target.read_bytes()
        with mock.patch.object(pathlib.Path, "write_text", side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with self.assertRaisesRegex(fz.Fail, "progress.json: No space left on device"):
                fz.write(target, "new")
        self.assertEqual((target.read_bytes(), self.leftovers()), (before, []))

    def test_disk_full_while_the_pdf_is_finished(self):
        import errno, pypdf
        from unittest import mock
        (self.dir / "out").mkdir(parents=True)
        pdf, w = self.dir / "out/a.pdf", pypdf.PdfWriter()
        pdf.write_text("old")
        temp = fz.new_temp(pdf, ".part")
        w.add_blank_page(100, 100)
        w.write(str(temp))
        with mock.patch.object(pypdf.PdfWriter, "write", side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with self.assertRaisesRegex(fz.Fail, "a.pdf: No space left on device"):
                fz.finish_pdf(temp, pdf, "A", {"author": ""}, "x")
        self.assertEqual((pdf.read_text(), self.leftovers()), ("old", []))

    def test_things_in_the_way(self):
        self.book()
        self.section()
        (self.dir / "out").rmdir()
        (self.dir / "out").write_text("mine")
        for command in ("build", "book"):
            self.assertEqual(self.fails(command, says="a file is where a folder should be").stderr.strip().count("\n"), 0)
        self.fails("init", str(self.dir), "--title", "x", says="a file is where a folder should be")
        self.assertEqual((self.dir / "out").read_text(), "mine")
        (self.dir / "out").unlink()
        (self.dir / "out/01-part.html").mkdir(parents=True)
        self.fails("build", says="Cannot write")
        (self.dir / "sections/02-a.md").mkdir()
        for command in ("build", "book", "check", "glossary"):
            self.fails(command, says="sections/02-a.md is a folder")

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "needs folder rights")
    def test_unwritable_folder(self):
        self.book()
        self.section()
        before = (self.dir / "progress.json").read_bytes()
        for folder in (self.dir / "out", self.dir):
            folder.chmod(0o555)
            self.addCleanup(folder.chmod, 0o755)
        self.fails("build", says="Permission denied")
        self.assertNotIn("Marked", self.fails("progress", "read", "1", says="Permission denied").stdout)
        self.assertEqual((self.dir / "progress.json").read_bytes(), before)

    def test_confidence_is_one_digit(self):
        self.book()
        self.section()
        before = (self.dir / "progress.json").read_bytes()
        for bad in ("12", "34", "12345", "0", "6"):
            self.fails("progress", "read", "01", bad, says="from 1 (lost) to 5")
        self.assertEqual((self.dir / "progress.json").read_bytes(), before)
        self.assertEqual(self.run_tool("progress", "read", "01", "5").returncode, 0)

    def test_damaged_progress(self):
        self.book()
        self.section()
        path, good = self.dir / "progress.json", {"section": "01", "topic": "a"}
        wrong = ({"wrong": "two"}, {"note": 5}, {"topic": None}, {"last": 3}, {"fixed": "no"}, {"unclear": []})
        for bad in ('{"sections": {"01": {"confidence": "high"}}}', '{"sections": {"01": {"read": 5}}}', '{"sections": []}', '{"weak": null}', "[]", "",
                    "[" * 200000, '{"weak": [{"section": "01"}]}', '{"n": %s}' % ("9" * 5000), *(json.dumps({"weak": [{**good, **w}, good]}) for w in wrong)):
            path.write_text(bad, "utf-8")
            for args in ((), ("next",), ("read", "1", "3"), ("wrong", "1", "a", "b"), ("fixed", "1", "a")):
                self.fails("progress", *args, says="progress.json")
            self.assertEqual(path.read_text("utf-8"), bad)
        path.write_bytes(b"\xff\xfe\x00")
        self.fails("progress", "read", "1", says="UTF-8")
        self.assertEqual(path.read_bytes(), b"\xff\xfe\x00")

    def test_damaged_glossary_choices(self):
        self.book()
        self.section(1)
        self.section(2)
        path = self.dir / "glossary.json"
        for bad in ("{", '{"overrides": {"Yeast": {"main": [1]}}}', '{"overrides": {"Yeast": {"main": "1"}}}', '{"overrides": {"Yeast": {"meaning": {"a": 1}}}}',
                    '{"overrides": {"Yeast": {"see": [["x"]]}}}', '{"overrides": {"Yeast": null}}', '{"skip": [{}]}', '{"skip": "Yeast"}'):
            path.write_text(bad, "utf-8")
            for command in ("glossary", "book", "check"):
                self.fails(command, says="glossary.json")
            self.assertEqual(path.read_text("utf-8"), bad)
        path.write_text('{"overrides": {"Yeast": {"main": 2, "see": ["Rising agent"]}}, "skip": [404]}', "utf-8")
        self.assertEqual(self.run_tool("glossary").returncode, 0)

    def test_damaged_pdf(self):
        self.book()
        self.section()
        self.run_tool("build")
        pdf = self.dir / "out/01-part.pdf"
        for bad in (b"", b"old", b"%PDF-1.4\n" + b"\0" * 3000 + b"%%EOF"):
            pdf.write_bytes(bad)
            r = self.run_tool("check")
            self.assertEqual(r.returncode, 1)
            self.assertIn("out/01-part.pdf is damaged: run build 01", r.stdout)
            self.fails("preview", "1", says="out/01-part.pdf is damaged")
            self.assertEqual(pdf.read_bytes(), bad)

    def test_old_python(self):
        """By pretending, and with the real one when this computer has it."""
        from unittest import mock
        import contextlib
        said = io.StringIO()
        with mock.patch.object(fz.sys, "version_info", (3, 9, 6)), contextlib.redirect_stdout(said):
            self.assertEqual(fz.cmd_doctor(None), 1)
        self.assertIn("FIX  Python 3.9\n     Install Python 3.10 or newer", said.getvalue())
        self.assertNotIn("pip install", said.getvalue())
        old = "/usr/bin/python3"
        if os.path.exists(old) and subprocess.run([old, "-c", "import sys; sys.exit(sys.version_info >= (3, 10))"], capture_output=True).returncode == 0:
            r = subprocess.run([old, str(TOOL), "doctor"], cwd=self.home, env={**os.environ, "HOME": str(self.home), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stderr, r.stdout.count("FIX")), (1, "", 1), r.stdout)

    def test_wrong_browser_leaves_all_pages(self):
        self.book()
        for n in (1, 2, 3):
            self.section(n, "## 1. S\n" + figure() + TERMS)
        for browser, says in [("/nonexist", "does not exist")] + [(p, "could not print") for p in ("/usr/bin/true", "/usr/bin/false") if os.path.exists(p)]:
            for command, names in (("build", ["01-part", "02-part", "03-part"]), ("book", ["bread"]), ("glossary", ["glossary"])):
                for name in names:
                    (self.dir / ("out/%s.html" % name)).unlink(missing_ok=True)
                    (self.dir / ("out/%s.pdf" % name)).write_text("old")
                self.assertIn("web pages (HTML) are ready", self.fails(command, says=says, browser=browser).stderr)
                for name in names:
                    self.assertIn("</html>", self.html(name))
                    self.assertEqual((self.dir / ("out/%s.pdf" % name)).read_text(), "old")
                    (self.dir / ("out/%s.pdf" % name)).unlink()
            r = self.run_tool("check", browser=browser)
            self.assertEqual(r.returncode, 0, r.all)
            self.assertIn("drawings were only estimated", r.stdout)

    def test_old_leftovers_are_removed(self):
        self.book()
        self.section()
        out = self.dir / "out"
        ours = ["from-zero-abcd1234.tmp", "from-zero-abcd1234.part", "from-zero-abcd1234.html", "01-part.pdf.part", "01-part.html.tmp", "bread.pdf.done", "glossary.html.tmp"]
        theirs = ["film.mp4.part", "notes.tmp", "from-zero-notes.tmp", "thesis.pdf.part", "from-zero-abcd1234.pdf"]
        for name in ours + theirs:
            (out / name).write_text("x")
            os.utime(out / name, (1e9, 1e9))
        (out / "from-zero-new_1234.part").write_text("x")
        (out / "from-zero-folder12.tmp").mkdir()
        self.assertEqual(self.run_tool("build").returncode, 0)
        self.assertEqual({p.name for p in out.iterdir()}, {*theirs, "from-zero-new_1234.part", "from-zero-folder12.tmp", "01-part.html"})


class Languages(Case):
    ARABIC = "التبخر هو تحول الماء السائل إلى بخار في الهواء ثم يعود مطرا إلى الأرض كل يوم. "
    JAPANESE = "健太さんは毎晩寝て、朝に起きます。ある日、夜更かしをすると、目が開きませんでした。"

    def test_units_in_arabic(self):
        for text, good in [("عند 100°C في", "عند [100°C] في"), ("(25 °C).", "([25 °C])."), ("و5 km/h", "و[5 km/h]"), ("10-15 km", "[10-15 km]"), ("10 m<sup>2</sup>", "[10 m<sup>2</sup>]"),
                           ("عام 2026 Google", "عام 2026 Google"), ("71%", "71%"), ("<code>5 km</code>", "<code>5 km</code>"), ("https://a.org/5km a@5km.org", "https://a.org/5km a@5km.org"),
                           ('<img alt="a > 5 km" title="5 km">', '<img alt="a > 5 km" title="5 km">')]:
            self.assertEqual(fz.keep_units(text).replace("\u2066", "[").replace("\u2069", "]"), good)
        self.book("ماء عند 100°C", language="ar", direction="rtl")
        _, h = self.built("## 1. عند 100°C\n\nنص `100°C` [100°C](https://a.org/100°C)\n\n```\n5 km\n```\n" + figure(text="عند 5 km") + TERMS, front="title: ماء\nchecked: x")
        for piece in ('content:"ماء عند \u2066100°C\u2069"', "</span>عند \u2066100°C\u2069</h2>", "<code>100°C</code>", 'href="https://a.org/100°C">\u2066100°C\u2069</a>', "<code>5 km\n</code>", ">عند \u20665 km\u2069</text>"):
            self.assertIn(piece, h)
        self.book("Water")
        (self.dir / "book.json").write_text('{"title":"Water"}')
        self.assertNotIn("\u2066", self.built("## 1. At 100°C\n" + TERMS)[1])

    @unittest.skipUnless(BROWSER, "no browser")
    def test_full_stop_in_arabic_drawings(self):
        self.book("ماء", language="ar", direction="rtl")
        lines = ["يصعد إلى الأعلى.", "DNA هو جزيء.", "It goes up."]
        texts = "".join('<text x="360" y="%d" text-anchor="%s">%s</text>' % (20 * i + 20, a, w) for i, (w, a) in enumerate((w, a) for w in lines for a in ("start", "middle", "end")))
        texts += "<text y=\"220\">%s</text>" % "".join('<tspan x="360" dy="20">%s</tspan>' % w for w in lines)
        script = ("const o=[];document.querySelectorAll('text').forEach(t=>{const s=t.textContent,b=t.getBBox();for(let i=0;i<s.length;i++)if(s[i]=='.'){"
                  "const e=t.getExtentOfChar(i),p=t.getExtentOfChar(i-1);o.push([b.x,b.x+b.width,e.x<p.x])}});document.body.textContent='FZ'+JSON.stringify(o)+'FZ'")
        page = self.dir / "t.html"
        page.write_text(fz.document(fz.Book(self.dir), "t", "", '<figure><svg viewBox="0 0 720 400" font-size="16">%s</svg></figure><script nonce="n">%s</script>' % (texts, script), "n"), "utf-8")
        found = json.loads(re.search(r"FZ(\[\[.*?\]\])FZ", fz.run_browser(BROWSER, page, "--dump-dom")[1]).group(1))
        self.assertEqual([left for *_, left in found], [True] * 6 + [False] * 3 + [True, True, False])
        for i, (x, end, _) in enumerate(found[:9]):
            self.assertAlmostEqual([x, (x + end) / 2, end][i % 3], 360, delta=1.5)
        self.assertAlmostEqual(found[9][0], 360, delta=1.5)

    def test_japanese_fonts_when_there_is_kana(self):
        def first(h):
            return [h.index(a) < h.index(b) for a, b in (("Hiragino Mincho", "Songti SC"), ("Hiragino Sans", "PingFang SC"))]
        self.book()
        self.assertEqual(first(self.built("## 1. S\n\nThe word 直す.\n" + TERMS)[1]), [True, True])
        self.assertEqual(first(self.built("## 1. S\n\nThe word 直.\n" + TERMS)[1]), [False, False])
        self.book("x", language="zh")
        self.assertEqual(first(self.built("## 1. S\n\nThe word 直す.\n" + TERMS)[1]), [False, False])

    def test_japanese_quotes(self):
        for text, good in [('午後に"どうしても"目が', "午後に「どうしても」目が"), ('"彼は\'はい\'と言った"。', "「彼は『はい』と言った」。"), ('Appleの"Mac"と"iPad"', "Appleの「Mac」と「iPad」"),
                           ('27"の画面と"大型"の', '27"の画面と「大型」の'), ("don't", "don’t"), ('一つだけ"残る', '一つだけ"残る')]:
            self.assertEqual("".join(fz.curl(text, "ja")), good)
        self.assertEqual(fz.curl_html('<p>彼の"<em>声</em>"と<code>"a"</code></p>', "ja"), '<p>彼の「<em>声</em>」と<code>"a"</code></p>')

    def test_mixed_languages(self):
        self.book()
        self.section(1, "## 1. S\n\nThe words قلم and 直す and नमस्ते are foreign, the rest of this is plain English text.\n" + TERMS)
        for command in ("book", "check"):
            r = self.run_tool(command).stdout
            self.assertNotIn("letters, but", r)
            self.assertNotIn("does not use the table", r)
        terms = "\n## %s\n\n| A | B |\n|---|---|\n| x | y |\n"
        self.section(2, "## 1. S\n\n" + self.ARABIC * 3 + terms % "مصطلحات هذا القسم", "title: x\nchecked: x")
        self.section(3, "## 1. S\n\n" + self.JAPANESE * 3 + TERMS, "title: x\nchecked: x")
        for command in ("book", "check"):
            r = self.run_tool(command).stdout
            for words in ("02-part.md: is mostly in Arabic letters", '02-part.md: the glossary does not use the table under "مصطلحات هذا القسم"', "03-part.md: is mostly in Japanese letters"):
                self.assertIn(words, r)
            self.assertNotIn("01-part.md: ", r)
            self.assertNotIn("03-part.md: the glossary", r)
        for language, text, warned in [("ar", self.ARABIC, False), ("ja", self.JAPANESE, False), ("zh", self.JAPANESE, True), ("ja", "睡眠不足会使人疲劳" * 5, True), ("ru", "Вода поднимается вверх и падает " * 3, False),
                                       ("hi", "पानी ऊपर जाता है और नीचे आता है " * 3, False), ("hi", "Only English words are here " * 3, True), ("ko", "물은 위로 올라가고 " * 5, False)]:
            section = type("S", (), {"html": "<p>%s</p>" % text, "has_terms": True, "path": pathlib.Path("01-a.md")})
            (self.dir / "book.json").write_text(json.dumps({"title": "x", "language": language}), "utf-8")
            self.assertEqual(len(list(fz.mixed_languages(fz.Book(self.dir), [section]))), int(warned), language)

    @unittest.skipUnless(BROWSER, "no browser")
    def test_check_after_book_needs_no_section_pdfs(self):
        self.book()
        self.section(1)
        self.section(2)
        r = self.run_tool("check", browser=BROWSER)
        self.assertIn("ERROR: out/01-part.pdf is not there yet", r.stdout)
        self.run_tool("book", browser=BROWSER)
        r = self.run_tool("check", browser=BROWSER)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("note: no separate PDF for section 01, 02", r.stdout)
        self.section(2, "## 1. Changed\n" + TERMS)
        r = self.run_tool("check", browser=BROWSER)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ERROR: out/01-part.pdf is not there yet", r.stdout)


class Polish(Case):
    LONG = ("Why does bread dough rise when you leave it alone in a warm kitchen " * 9)[:500].strip()

    def test_not_checked_online_is_a_sentence(self):
        for lang, words in fz.LABELS.items():
            self.assertTrue(words["not_checked"] and (lang == "en" or words["not_checked"] != fz.LABELS["en"]["not_checked"]), lang)
        self.book()
        body = "## 1. S\n\nx\n" + TERMS
        for value, line in (("not checked online", "Not checked online"), ("Not checked online.", "Not checked online"), ("not checked", "Not checked online"),
                            ("not checked online, December 2026", "Not checked online, December 2026"), ("December 2026", "Facts checked: December 2026")):
            _, h = self.built(body, front="title: T\nchecked: " + value)
            self.assertIn('<p class="meta">%s</p>' % line, h)
        self.book(language="hi", labels={})
        _, h = self.built(body, front="title: T\nchecked: not checked online")
        self.assertIn('<p class="meta">%s</p>' % fz.LABELS["hi"]["not_checked"], h)
        self.book(language="en", labels={"not_checked": "Written from memory"})
        for value in ("not checked online", "written from memory"):
            _, h = self.built(body, front="title: T\nchecked: " + value)
            self.assertIn('<p class="meta">Written from memory</p>', h)
            self.assertIn("were not checked online; tell the reader", self.run_tool("check").stdout)

    def test_long_title_warning(self):
        self.book("B" * 121)
        self.section(1, front="title: %s\nquestion: %s\nchecked: x" % ("T " * 60, "q " * 151))
        self.section(2, front="title: %s\nchecked: x" % self.LONG)
        r = self.run_tool("check").stdout
        self.assertIn("book.json: the title is very long (121 letters)", r)
        self.assertNotIn("01-part.md: the title", r)
        self.assertIn("01-part.md: the question is very long", r)
        self.assertIn("02-part.md: the title is very long (%d letters)" % len(self.LONG), r)

    def test_page_heads_fit_side_by_side(self):
        book = fz.Book(self.home, must_exist=False)
        for text in (self.LONG, self.LONG.upper(), "W" * 500):
            left, right = re.findall(r'content:"([^"]*)"', fz.page_rules(book, "x", ("#fff", "#000"), text, "Section 12 · " + text))
            self.assertLessEqual(fz.heft(left.upper()) + fz.heft(right.upper()), 104)
            self.assertTrue(left.endswith("…") and right.startswith("Section 12 · ") and right.endswith("…"))
        self.assertIn('content:"How dough works"', fz.page_rules(book, "x", ("#fff", "#000"), "How dough works", "Section 1 · Dough"))

    @unittest.skipUnless(BROWSER, "no browser that can print")
    def test_covers_hold_any_text(self):
        """Measured in the browser: nothing on a cover is cut off, and the title stays clear of the labels at the top."""
        script = ("const o=[];document.querySelectorAll('.cover').forEach(c=>{const b=c.getBoundingClientRect(),f=c.querySelector('.foot').getBoundingClientRect();"
                  "let low=0,out=0;c.querySelectorAll('.tl,.tr').forEach(e=>low=Math.max(low,e.getBoundingClientRect().bottom));"
                  "c.querySelectorAll('.tl,.tr,.t,.sub,.q,.b').forEach(e=>{const r=document.createRange();r.selectNodeContents(e);for(const q of r.getClientRects())"
                  "if(q.width&&(q.left<b.left-1||q.right>b.right+1||q.bottom>b.bottom+1||q.top<b.top-1))out++});o.push(Math.round(f.top-low)+':'+out)});document.body.textContent='FZ['+o.join(' ')+']FZ'")
        texts = (self.LONG, self.LONG.upper(), "W" * 500, "MW " * 170, "क्यों फूलता है " * 40, "面团为什么会" * 80, self.LONG * 10)
        for language in ("en", "hi"):
            for paper in ("A4", "Letter"):
                self.home.joinpath("book.json").write_text(json.dumps({"title": "x", "language": language, "design": {"page": paper}}), "utf-8")
                book = fz.Book(self.home)
                covers = "".join(fz.cover("x", ("#fff", "#000"), 1, t, t, t, t, [t, t], t) for t in texts)
                page = self.home / "covers.html"
                page.write_text(fz.document(book, "x", "", covers + '<script nonce="n">%s</script>' % script, "n"), "utf-8")
                _, out, _ = fz.run_browser(BROWSER, page, "--dump-dom")
                found = [tuple(map(int, x.split(":"))) for x in re.search(r"FZ\[(.*?)\]FZ", out).group(1).split()]
                self.assertEqual(len(found), len(texts))
                for text, (room, cut) in zip(texts, found):
                    self.assertEqual((room >= 0, cut), (True, 0), (language, paper, text[:30], room))

    @unittest.skipUnless(BROWSER, "no browser that can print")
    def test_one_endless_word_does_not_shrink_the_pages(self):
        """A word wider than the page makes Chrome print every page smaller; the cover then no longer reaches the edges."""
        import pypdfium2
        self.book("W" * 500, design={"theme": "cloth"})
        self.section(1, front="title: %s\nchecked: x" % ("Wm" * 250))
        self.section(2)
        self.assertEqual(self.run_tool("book", browser=BROWSER).returncode, 0)
        doc = pypdfium2.PdfDocument(str(next((self.dir / "out").glob("*.pdf"))))
        self.addCleanup(doc.close)
        image = doc[0].render(scale=1).to_pil().convert("RGB")
        self.assertEqual(image.getpixel((image.width - 4, image.height - 4)), rgb(fz.THEMES["cloth"]["covers"][0][0]))

    def test_ink_tints_differ_in_grey(self):
        def light(color):
            return sum(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), (v / 255 for v in rgb(color))))
        look = fz.THEMES["ink"]
        tints = {k: look[k] for k in look if k.startswith("tint-")}
        greys = sorted(rgb(c)[0] for c in tints.values())
        self.assertGreaterEqual(min(b - a for a, b in zip(greys, greys[1:])), 15, tints)
        self.assertGreaterEqual(rgb(look["tint-blue"])[0] - rgb(look["tint-accent"])[0], 30)
        for name, tint in tints.items():
            for text in ("ink", "muted", "accent", "blue", "green", "red"):
                self.assertGreaterEqual((light(tint) + .05) / (light(look[text]) + .05), 4.5, (name, text))

    def test_init_explains_odd_choices(self):
        def init(*options):
            path = self.dir / "book.json"
            path.unlink(missing_ok=True)
            r = self.run_tool("init", str(self.dir), "--title", "x", *options, cwd=self.home)
            self.assertEqual(r.returncode, 0)
            data = json.loads(path.read_text("utf-8"))
            return r.stdout, data["preset"], data["language"]
        self.assertIn('no preset "exma". Choose one of: child, curious, exam, work.', init("--preset", "exma")[0])
        for odd in ("", " ", "hindi", "en us", "12"):
            text, _, language = init("--language", odd)
            self.assertIn('"%s" is not a language code, so "en" is used. Ready to use: en, hi, mr,' % odd, text)
            self.assertEqual(language, "en")
        self.assertIn("(built in: en, hi, mr,", init("--language", "sw")[0])
        text, preset, _ = init("--preset", "")
        self.assertEqual(("the preset is empty" in text, preset), (True, "curious"))
        (self.home / ".from-zero/presets").mkdir(parents=True)
        (self.home / ".from-zero/presets/mine.md").write_text("x")
        (self.home / ".from-zero/defaults.json").write_text('{"language":"fr","preset":"mine"}')
        for options, want in (((), ("mine", "fr")), (("--preset", "exam", "--language", "pt-BR"), ("exam", "pt-BR"))):
            text, *got = init(*options)
            self.assertEqual((tuple(got), "warning" in text), (want, False), text)
        self.assertIn("curious, exam, mine, work", init("--preset", "nope")[0])
        self.assertEqual(init("--language", "hindi")[2], "fr")          # back to the personal default, not to English

    def test_book_mentions_different_meanings(self):
        self.book()
        self.section(1)
        self.section(2)
        self.assertNotIn("different meanings", self.run_tool("book").stdout)
        self.section(2, "## 1. S\n" + TERMS.replace("A tiny living thing", "Something else"))
        r = self.run_tool("book")
        self.assertEqual(r.returncode, 0)
        self.assertIn("different meanings in different sections: Yeast.", r.stdout)
        (self.dir / "glossary.json").write_text('{"overrides":{"Yeast":{"main":2}}}')
        self.assertNotIn("different meanings", self.run_tool("book").stdout)


if __name__ == "__main__":
    unittest.main()
