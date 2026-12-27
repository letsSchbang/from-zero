#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5", "pypdf>=4.0", "pypdfium2>=4.20", "pillow>=10.1"]
# ///
"""From Zero: turns a folder of Markdown sections into premium PDFs.

Run it from the book folder:
    uv run fromzero.py CMD        (packages install themselves)
    python3 fromzero.py CMD       (after: python3 -m pip install markdown pypdf pypdfium2 pillow)

Commands: doctor, init, build, glossary, book, check, preview, estimate, progress.
The file reads top to bottom: settings, look, sections, printing, glossary, book, checks, commands.
The tool makes no network calls. MIT licence.
"""
import argparse, base64, collections, contextlib, copy, datetime, errno, hashlib, html, importlib.util, json, math, os, pathlib
import functools, re, secrets, shutil, signal, subprocess, sys, tempfile, time, unicodedata
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree

HOME = pathlib.Path.home() / ".from-zero"          # personal defaults: outside the skill, so updates keep them
PACKAGES = {"markdown": "markdown", "pypdf": "pypdf", "pypdfium2": "pypdfium2", "PIL": "pillow"}


class Fail(Exception):
    """A problem to explain to the person in plain words, without a traceback."""


def have(module):
    return importlib.util.find_spec(module) is not None


def need(*modules):
    missing = [PACKAGES[m] for m in modules if not have(m)]
    if missing:
        raise Fail("Missing Python package: %s.\n  Easiest: run this tool with uv (`uv run fromzero.py ...`), which installs them by itself."
                   "\n  Or: python3 -m pip install %s" % (", ".join(missing), " ".join(missing)))


def esc(text):
    return html.escape(str(text), quote=True)


def plain(markup):
    """Text of a piece of HTML."""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", markup)).split())


def css_string(text):
    """A safe CSS string. '<' is escaped too, so a title can never close the <style> element."""
    text = " ".join(str(text).split())
    return '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"').replace("<", "\\3c ")


def width_of(text):
    """Rough width in letters: Chinese, Japanese and Korean signs count as two, combining marks as none."""
    return sum(0 if unicodedata.category(c) == "Mn" else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def fold(text):
    """For comparing: capitals, spaces and the kind of quote mark do not matter."""
    text = re.sub("[‘’‚『』]", "'", re.sub("[“”„«»「」]", '"', str(text)))
    return " ".join(text.replace('" ', '"').replace(' "', '"').split()).casefold()


def same(a, b):
    return fold(a) == fold(b)


# opening and closing marks: double, then single. A language that is not listed keeps the marks as typed.
QUOTES = {"de": "„“‚‘", "ja": "「」『』", "fr": ("«\u202f", "\u202f»", "‘", "’"), **dict.fromkeys(("es", "it", "ar"), "«»‘’"),
          **dict.fromkeys("en hi mr pt nl id tr vi ko zh bn ta te kn ml gu pa".split(), "“”‘’")}
INLINE = {"a", "abbr", "b", "bdi", "cite", "del", "em", "i", "ins", "mark", "q", "s", "small", "span", "strong", "sub", "sup", "u", "wbr"}
VERBATIM = r"(<(code|pre|svg|style|script|kbd|samp|math|var)\b.*?</\2\s*>|<[^>]*>)"


def curl(text, lang):
    """Straight quotes and apostrophes become typographic ones. \\0 stands for code inside the text. Web addresses stay as they are."""
    if lang not in QUOTES or not re.search("[\"']", text):
        return list(text)
    marks, out, double, single = QUOTES[lang], list(text), False, False
    kept = {i for m in re.finditer(r"(?:\w+://|www\.)[^\s\"<>]*\w", text) for i in range(*m.span())}
    for i, c in enumerate(text):
        if c not in "\"'" or i in kept:
            continue
        before, after = text[i - 1] if i else " ", text[i + 1] if i + 1 < len(text) else " "
        starts, ends = before.isspace() or before in "([{—–-/\"'“‘«„", after.isspace()
        if lang == "ja":                                        # no spaces between words: an open quote closes at the next mark
            starts = not (double if c == '"' else single) and not before.isdigit() and (starts or c in text[i + 1:] and not (before + after).isascii())
        if c == '"':
            if starts and not ends and not (before == "'" and double):
                out[i], double = marks[0], True
            elif double and not before.isspace():
                out[i], double = marks[1], False
            # else: an inch mark such as 6", or a lone mark: left alone
        elif before.isalnum() and after.isalnum() and (lang != "ja" or (before + after).isascii()):
            out[i] = "’"
        elif starts and not ends and not after.isdigit() and re.search(r"[^\s]'(?!\w)", text[i + 1:], re.A if lang == "ja" else 0):
            out[i], single = marks[2], True
        elif single and not before.isspace():
            out[i], single = marks[3], False
        elif not before.isdigit() and not (starts and ends):
            out[i] = "’"                                        # '90s, the bakers' oven
    return out


def curl_html(markup, lang):
    """The same for HTML: code, drawings and everything inside a tag stay untouched; a quote may span <em> or <a>."""
    parts, run = re.split(VERBATIM, markup, flags=re.S | re.I), []
    parts = [p for i, p in enumerate(parts) if i % 3 != 2]      # drop the inner group: text and tags now alternate

    def settle():
        text = "".join("\0" if verbatim else parts[i] for i, verbatim in run)
        done, at = curl(text, lang), 0
        for i, verbatim in run:
            size = 1 if verbatim else len(parts[i])
            if not verbatim:
                parts[i] = "".join(done[at:at + size])
            at += size
        run.clear()
    for i, part in enumerate(parts):
        if i % 2 == 0:
            parts[i] = re.sub("&quot;", '"', re.sub("&#(?:39|x27);", "'", part))
            run.append((i, False))
        else:
            name = re.match(r"</?\s*([a-zA-Z0-9]+)", part)
            name = name.group(1).lower() if name else "wbr"     # a comment
            if name in ("code", "kbd", "samp", "math", "var"):
                run.append((i, True))
            elif name not in INLINE:
                settle()
    settle()
    return "".join(parts)


UNIT = (r"(?:°|&deg;|(?:[kKMGTcmnµμ]|&micro;)?(?:m|g|s|W|Wh|V|A|Hz|B|b|J|Pa|bar|mol|cal|bps|L|l)|[KMGT]iB|dB|dL|hPa|min|h|t|K|N|Nm|Ω|lb|oz|ft|yd|mi|mph|psi|pp[mb]|ha|rpm|fps|px|pt|USD|EUR)"
        r"(?:[²³]|<sup>[^<]{1,4}</sup>)?")
NUMBER = r"\d+(?:[.,:٫٬\u00a0\u202f]\d+)*(?:<sup>[^<]{1,4}</sup>)?"
MEASURE = re.compile(r"<(code|pre|style|script|kbd|samp|math|var)\b.*?</\1\s*>|<(?:[^<>\"']|\"[^\"]*\"|'[^']*')*>|(?:\w+://|www\.)[^\s<>]+|[^\s<>]+@[^\s<>]+"
                     r"|(?P<size>(?<![A-Za-z0-9_])(?<![A-Za-z0-9_][.,:/_-])(?:(?<!\w)[-−+±~≈])?%s(?:\s?[-–−×]\s?%s)*(?:</(?:strong|em|b|i)>)?"
                     r"(?:(?:\s|&nbsp;|&#160;|&thinsp;)?(?:°[CF]|&deg;[CF]|%s(?:[/·]%s)*)|[A-Za-z]{1,4})(?![A-Za-z0-9_²³]|[-./_@][A-Za-z0-9]))" % (NUMBER, NUMBER, UNIT, UNIT), re.S)


def keep_units(markup):
    """For right-to-left books: 100°C or 5 km would print as C°100 and km 5, so invisible marks keep each one left to right."""
    return MEASURE.sub(lambda m: "\u2066%s\u2069" % m.group() if m.group("size") else m.group(), markup)


def right_to_left_text(m):
    """A drawing text takes its direction from its first letter. With Arabic or Hebrew in it, that must not be a Latin letter."""
    kinds = [k for k in map(unicodedata.bidirectional, plain(m.group())) if k in ("L", "R", "AL")]
    return m.group(1) + "\u200f" + m.group(2) if kinds and kinds[0] == "L" and set(kinds) != {"L"} else m.group()


def heft(text):
    """Like width_of, but capitals count more and the broadest letters most."""
    return width_of(text) + sum(1.4 if c in "WMШЩЮЖ@%" else .4 for c in text if c.isupper() or c in "@%")


def capitals_heft(text):
    """The same for small labels, which are printed in capitals."""
    return heft(text.upper())


def shorten(text, limit, size=width_of):
    if size(text) <= limit:
        return text
    while text and size(text) > limit - 1:
        text = text[:-1]
    return text.rstrip() + "…"


def replace(source, target):
    for last in [False] * 10 * (os.name == "nt") + [True]:          # Windows refuses for a moment while another run reads the file
        try:
            return os.replace(source, target)
        except PermissionError:
            if last:
                raise Fail("Cannot write %s. Is it open in another program? Close it and try again." % target)
            time.sleep(.1)
        except OSError as e:
            raise cannot_write(target, e)


def reason(error):
    """The plain cause of an OSError."""
    return "a file is where a folder should be" if isinstance(error, (FileExistsError, NotADirectoryError)) else error.strerror or str(error) or type(error).__name__


def cannot_write(target, error):
    return Fail("Cannot write %s: %s. What was there before is unchanged." % (target, reason(error)))


def new_temp(target, ending):
    """An empty file with a name of its own beside target, so two runs never share one. `clear_leftovers` knows these names."""
    target = pathlib.Path(target)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        number, name = tempfile.mkstemp(ending, "from-zero-", target.parent)
        os.close(number)
    except OSError as e:
        raise cannot_write(target, e)
    mask = os.umask(0)
    os.umask(mask)
    with contextlib.suppress(OSError):
        os.chmod(name, 0o666 & ~mask)                           # mkstemp makes private files; ours get the usual rights
    return pathlib.Path(name)


def discard(temp):
    if temp:
        with contextlib.suppress(OSError):
            temp.unlink()


@contextlib.contextmanager
def beside(target, ending=".tmp"):
    """A temporary file that takes the place of target when all went well, and goes away when not."""
    temp = new_temp(target, ending)
    try:
        yield temp
        replace(temp, target)
    except OSError as e:
        raise cannot_write(target, e)
    finally:
        discard(temp)


def grab(number):
    """Lock an open file without waiting. The system lets go by itself when a run ends or crashes, so no lock is ever stale."""
    if os.name == "nt":
        import msvcrt
        msvcrt.locking(number, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(number, fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextlib.contextmanager
def only_one(path, wait=30):
    """Hold the lock file `path`; other runs wait for it, then say that the folder is busy."""
    end, number = time.monotonic() + wait, None
    while number is None:
        try:
            number = os.open(path, os.O_RDWR | os.O_CREAT, 0o666)
            grab(number)
            if os.name != "nt" and not os.path.samestat(os.fstat(number), os.stat(path)):
                raise FileNotFoundError                         # the run before us removed this file: take the new one
        except OSError as e:
            if number is not None and errno.errorcode.get(e.errno) in ("ENOTSUP", "EOPNOTSUPP", "ENOLCK", "ENOSYS"):
                print("  note: this disk has no file locks, so do not run two commands here at the same time")
                break
            if number is not None:
                os.close(number)
            elif os.name != "nt" or not isinstance(e, PermissionError):     # on Windows: just being removed
                raise cannot_write(path, e)
            number = None
            if time.monotonic() > end:
                raise Fail("Another run is busy in %s. Nothing was changed; try again in a moment." % path.parent)
            time.sleep(.02)
    try:
        yield
    finally:
        if os.name != "nt":                                     # remove first, then let go; Windows wants it the other way round
            discard(path)
        os.close(number)
        if os.name == "nt":
            discard(path)


def write(path, text):
    """Write through a temporary file, so a crash never leaves half a file."""
    with beside(path) as temp:
        temp.write_text(text, encoding="utf-8")


# ───────────────────────────── settings ─────────────────────────────

DEFAULTS = {
    "title": "", "subtitle": "", "author": "", "date": "", "kicker": "", "edition": "",
    "language": "en", "direction": "ltr", "preset": "curious",
    "learner": {"goal": "", "level": "beginner", "knows": "", "depth": "full", "voice": "", "examples": ""},
    "sources": [], "trusted_sites": [],
    "include": {"diagrams": True, "recap": True, "questions": True, "glossary": True, "sources": True},
    "design": {"theme": "cloth", "page": "A4", "fonts": {"title": "", "body": "", "label": "", "code": ""}, "colors": {}},
    "labels": {},
}
CHOICES = {"direction": ["ltr", "rtl"], "learner.level": ["beginner", "some", "advanced"], "learner.depth": ["short", "full"],
           "design.theme": ["cloth", "ink", "bright"], "design.page": ["A4", "Letter"]}
KINDS = {str: 'text in "quotes"', bool: "true or false", list: "a list in [ ]", dict: "a group in { }"}

LABELS = {
    "en": {"terms_lesson": "Terms from this lesson", "checked": "Facts checked", "not_checked": "Not checked online", "contents": "Contents", "section": "Section", "figure": "Figure", "glossary": "Glossary", "term": "Term",
           "meaning": "Plain meaning", "sections": "Sections", "see": "See", "answers": "Answers", "terms": "Terms from this section",
           "keep": "The one idea to keep", "glossary_question": "Every term, in plain words",
           "glossary_intro": "Look up a word here when you forget what it means. The last column shows the sections where it appears, with the best one to read first."},
    "hi": {"terms_lesson": "इस पाठ के शब्द", "checked": "तथ्य जाँचे गए", "not_checked": "ऑनलाइन जाँच नहीं हुई", "contents": "विषय सूची", "section": "खंड", "figure": "चित्र", "glossary": "शब्दावली", "term": "शब्द",
           "meaning": "सरल अर्थ", "sections": "खंड", "see": "देखें", "answers": "उत्तर", "terms": "इस खंड के शब्द",
           "keep": "याद रखने वाली एक बात", "glossary_question": "हर शब्द, सरल भाषा में",
           "glossary_intro": "जब किसी शब्द का अर्थ याद न रहे, तो यहाँ देखें। आखिरी कॉलम बताता है कि वह शब्द किन खंडों में आता है; सबसे पहले पढ़ने योग्य खंड पहले लिखा है।"},
    "mr": {"terms_lesson": "या धड्यातील शब्द", "checked": "तथ्ये तपासली", "not_checked": "ऑनलाइन तपासलेले नाही", "contents": "अनुक्रमणिका", "section": "विभाग", "figure": "आकृती", "glossary": "शब्दसूची", "term": "शब्द",
           "meaning": "सोपा अर्थ", "sections": "विभाग", "see": "पहा", "answers": "उत्तरे", "terms": "या विभागातील शब्द",
           "keep": "लक्षात ठेवायची एक गोष्ट", "glossary_question": "प्रत्येक शब्द, सोप्या भाषेत",
           "glossary_intro": "एखाद्या शब्दाचा अर्थ आठवत नसेल तर इथे पहा. शेवटचा स्तंभ तो शब्द कोणत्या विभागांत येतो ते दाखवतो; आधी वाचण्याजोगा विभाग पहिला दिला आहे."},
    "es": {"terms_lesson": "Términos de esta lección", "checked": "Datos comprobados", "not_checked": "No comprobado en línea", "contents": "Contenido", "section": "Sección", "figure": "Figura", "glossary": "Glosario", "term": "Término",
           "meaning": "Significado sencillo", "sections": "Secciones", "see": "Véase", "answers": "Respuestas", "terms": "Términos de esta sección",
           "keep": "La idea que debes recordar", "glossary_question": "Cada término, en palabras sencillas",
           "glossary_intro": "Busca aquí una palabra cuando olvides su significado. La última columna muestra las secciones donde aparece; la primera es la mejor para empezar."},
    "fr": {"terms_lesson": "Termes de cette leçon", "checked": "Faits vérifiés", "not_checked": "Non vérifié en ligne", "contents": "Sommaire", "section": "Section", "figure": "Figure", "glossary": "Glossaire", "term": "Terme",
           "meaning": "Sens simple", "sections": "Sections", "see": "Voir", "answers": "Réponses", "terms": "Termes de cette section",
           "keep": "L’idée à retenir", "glossary_question": "Chaque terme, en mots simples",
           "glossary_intro": "Cherchez un mot ici quand vous avez oublié son sens. La dernière colonne indique les sections où il apparaît, en commençant par la meilleure à lire."},
    "de": {"terms_lesson": "Begriffe aus dieser Lektion", "checked": "Fakten geprüft", "not_checked": "Nicht online geprüft", "contents": "Inhalt", "section": "Abschnitt", "figure": "Abbildung", "glossary": "Glossar", "term": "Begriff",
           "meaning": "Einfach erklärt", "sections": "Abschnitte", "see": "Siehe", "answers": "Antworten", "terms": "Begriffe aus diesem Abschnitt",
           "keep": "Der eine Gedanke zum Merken", "glossary_question": "Jeder Begriff, einfach erklärt",
           "glossary_intro": "Schlag hier nach, wenn du die Bedeutung eines Wortes vergessen hast. Die letzte Spalte nennt die Abschnitte, in denen es vorkommt; der beste zum Einstieg steht zuerst."},
    "pt": {"terms_lesson": "Termos desta lição", "checked": "Fatos verificados", "not_checked": "Não verificado on-line", "contents": "Conteúdo", "section": "Seção", "figure": "Figura", "glossary": "Glossário", "term": "Termo",
           "meaning": "Significado simples", "sections": "Seções", "see": "Ver", "answers": "Respostas", "terms": "Termos desta seção",
           "keep": "A ideia para guardar", "glossary_question": "Cada termo, em palavras simples",
           "glossary_intro": "Procure aqui uma palavra quando esquecer o que ela significa. A última coluna mostra as seções em que ela aparece; a primeira é a melhor para começar."},
    "ar": {"terms_lesson": "مصطلحات هذا الدرس", "checked": "تاريخ التحقق من المعلومات", "not_checked": "لم يتم التحقق عبر الإنترنت", "contents": "المحتويات", "section": "القسم", "figure": "الشكل", "glossary": "المصطلحات", "term": "المصطلح",
           "meaning": "المعنى ببساطة", "sections": "الأقسام", "see": "انظر", "answers": "الإجابات", "terms": "مصطلحات هذا القسم",
           "keep": "الفكرة التي يجب أن تبقى معك", "glossary_question": "كل مصطلح بكلمات بسيطة",
           "glossary_intro": "ابحث هنا عن أي كلمة نسيت معناها. يعرض العمود الأخير الأقسام التي ترد فيها، ويأتي أولاً القسم الأفضل للبدء بقراءته."},
}
SIGNALS = ("keep", "answers", "terms", "terms_lesson")               # these words are looked for in the text, so writers must know them
RTL = {"ar", "fa", "he", "ur", "ps", "sd", "ug", "yi", "dv", "ckb"}
SCRIPT_OF = {"hi": "deva", "mr": "deva", "ne": "deva", "sa": "deva", "ar": "arab", "fa": "arab", "ur": "arab", "ps": "arab",
             "sd": "arab", "ug": "arab", "ckb": "arab", "zh": "hans", "ja": "jpan", "ko": "kore", "he": "hebr", "yi": "hebr",
             "bn": "indic", "as": "indic", "ta": "indic", "te": "indic", "kn": "indic", "ml": "indic", "gu": "indic", "pa": "indic",
             "or": "indic", "si": "indic", "th": "thai", "lo": "thai", "km": "thai", "my": "thai"}


def base_language(code):
    return code.lower().replace("_", "-").split("-")[0] or "en"


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise Fail("%s is not valid JSON: line %d, column %d: %s.\n  Usually a missing comma or quote mark just before that place, or a comma after the last item."
                   % (path, e.lineno, e.colno, e.msg))
    except UnicodeDecodeError:
        raise Fail("%s is not saved as UTF-8 text. Save it again with UTF-8 encoding." % path)
    except (ValueError, RecursionError) as e:                   # a number of thousands of digits, or thousands of brackets
        raise Fail("%s is damaged: %s." % (path, e))
    if not isinstance(data, dict):
        raise Fail("%s must hold one group in { }." % path)
    return data


def validate(data, name, warnings, shape=DEFAULTS, prefix=""):
    """Check the types of one settings file; unknown keys are only a warning."""
    for key, value in data.items():
        full = prefix + key
        if full.startswith("design.colors."):
            check_color(key, value, name)
            continue
        if full.startswith("labels."):
            if key not in LABELS["en"]:
                warnings.append('%s: unknown label "%s" (known: %s)' % (name, key, ", ".join(LABELS["en"])))
            if not isinstance(value, str):
                raise Fail('%s: "%s" must be %s.' % (name, full, KINDS[str]))
            continue
        if key not in shape:
            warnings.append('%s: unknown key "%s", ignored' % (name, full))
            continue
        kind = type(shape[key])
        if type(value) is not kind:
            raise Fail('%s: "%s" must be %s, not %s.' % (name, full, KINDS[kind], json.dumps(value, ensure_ascii=False)[:60]))
        if full in CHOICES:
            match = [c for c in CHOICES[full] if c.lower() == value.lower()]
            if not match:
                raise Fail('%s: "%s" is "%s"; choose one of: %s.' % (name, full, value, ", ".join(CHOICES[full])))
            data[key] = match[0]
        if kind is dict:
            validate(value, name, warnings, shape[key], full + ".")


COLOR = re.compile(r"#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,30}|(?:rgb|rgba|hsl|hsla)\([\d\s.,%/]+\)")


def check_color(key, value, name):
    def good(v):
        return isinstance(v, str) and COLOR.fullmatch(v)
    if key == "covers":
        if not (isinstance(value, list) and value and all(isinstance(p, list) and len(p) == 2 and all(map(good, p)) for p in value)):
            raise Fail('%s: "design.colors.covers" must be a list of pairs like [["#1d2a3a","#e2b27a"]] (cover colour, line colour).' % name)
    elif key not in THEMES["cloth"]:
        raise Fail('%s: unknown colour "%s". Known: %s.' % (name, key, ", ".join(THEMES["cloth"])))
    elif not good(value):
        raise Fail('%s: colour "%s" must look like "#b9541a", not %s.' % (name, key, json.dumps(value)))


def merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = copy.deepcopy(value)
    return base


class Book:
    """The settings of the current folder: built-in < personal defaults < book.json."""

    def __init__(self, folder=".", must_exist=True):
        self.dir = pathlib.Path(folder).resolve()
        self.out = self.dir / "out"
        self.warnings = []
        self.data = copy.deepcopy(DEFAULTS)
        given = {}
        for path in (HOME / "defaults.json", self.dir / "book.json"):
            if path.exists():
                layer = read_json(path)
                validate(layer, path.name, self.warnings)
                merge(self.data, layer)
                given.update(layer)
        if must_exist:
            if not (self.dir / "book.json").exists():
                raise Fail("There is no book.json in %s.\n  Go to your book folder first, or start one: fromzero.py init my-book --title \"My book\"" % self.dir)
            if not self["title"].strip():
                raise Fail('book.json has no title. Add a line like  "title": "How rivers work",')
        self.lang = base_language(self["language"])
        for key in ("title", "subtitle", "author", "date", "kicker", "edition"):
            self.data[key] = self.curl(self[key])
        self.rtl = self["direction"] == "rtl" if "direction" in given else self.lang in RTL
        self.script = SCRIPT_OF.get(self.lang, "latn")
        self.labels = {**LABELS["en"], **LABELS.get(self.lang, {}), **self["labels"]}
        self.labels = {k: self.curl(v) for k, v in self.labels.items()}
        if self.lang not in LABELS and must_exist:
            missing = [k for k in LABELS["en"] if self.labels[k] == LABELS["en"][k]]
            if missing:
                self.warnings.append('book.json: no built-in words for language "%s"; translate these under "labels" (English is used until then): %s'
                                     % (self["language"], ", ".join(missing)))
        self.colors = {**THEMES[self["design"]["theme"]], **self["design"]["colors"]}

    def __getitem__(self, key):
        return self.data[key]

    def curl(self, text):
        return "".join(curl(str(text).strip(), self.lang))

    def cover_pair(self, number):
        return self.colors["covers"][number % len(self.colors["covers"])]

    def is_label(self, text, *names):
        """True when a heading is the translated or the English form of one of these labels."""
        return fold(text.strip().rstrip(":：")) in {fold(labels[n]) for n in names for labels in (self.labels, LABELS["en"])}

    def sections(self, wanted=()):
        """Paths of the section files in order; only the wanted ones when numbers are given."""
        folder, found, numbers = self.dir / "sections", {}, [section_number(w) for w in wanted]
        for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
            m = re.match(r"(\d{2,3})-.+", path.stem)
            if not m:
                if path.name not in ("plan.md", "README.md"):
                    self.warnings.append("sections/%s: ignored, the name must start with two digits, like 01-names.md" % path.name)
                continue
            number = int(m.group(1))
            if wanted and number not in numbers:                # someone else's section may be half done; it is only counted
                found.setdefault(number, path)
                continue
            if path.is_dir():
                raise Fail("sections/%s is a folder, but a section must be a text file. Rename or move that folder." % path.name)
            if number in found:
                raise Fail("Two sections have the number %s: %s and %s. Rename one." % (m.group(1), found[number].name, path.name))
            found[number] = path
        if not found:
            raise Fail("There are no sections yet. Put them in %s, named like 01-names.md." % folder)
        if wanted:
            lost = [w for w, n in zip(wanted, numbers) if n not in found]
            if lost:
                raise Fail("No such section: %s. This book has: %s." % (", ".join(lost), ", ".join(p.stem for _, p in sorted(found.items()))))
            found = {n: found[n] for n in numbers}
        return [found[n] for n in sorted(found)]

    def has_one_section(self):
        return sum(bool(re.match(r"\d{2,3}-.+", p.stem)) for p in (self.dir / "sections").glob("*.md")) == 1

    def slug(self):
        """The title as a file name; letters of every script stay."""
        text = "".join(c if unicodedata.category(c)[0] in "LNM" else "-" for c in self["title"].lower())
        text = re.sub("-+", "-", text)[:60].strip("-") or "book"
        return text + "-book" if text in ("glossary", "con", "nul", "aux", "prn") or re.match(r"\d\d+-", text) else text


def section_number(text):
    m = re.match(r"\d{1,3}(?=$|-)", str(text))
    if not m:
        raise Fail('"%s" is not a section number. Use a number like 01.' % text)
    return int(m.group())


# ───────────────────────────── look ─────────────────────────────

THEMES = {
    "cloth": {"ink": "#1b2530", "muted": "#6d675b", "rule": "#d8d0c0", "paper": "#fdfbf7", "accent": "#a84a14", "blue": "#2f5d8a",
              "green": "#2f6b4f", "red": "#a3352b", "sand": "#efe8da", "tint-accent": "#f4ecdf", "tint-blue": "#e6edf3",
              "tint-green": "#e6efe6", "tint-red": "#f6e6e1",
              "covers": [["#1d2a3a", "#e2b27a"], ["#5a2a27", "#efc9a0"], ["#23423a", "#e6cf9a"], ["#2b2f55", "#f0b48a"],
                         ["#7a3f1d", "#f6dfbd"], ["#33323a", "#d9b48f"], ["#1f4652", "#f1cf9c"], ["#4a3050", "#eec6a8"]]},
    "ink": {"ink": "#111111", "muted": "#595959", "rule": "#bfbfbf", "paper": "#ffffff", "accent": "#111111", "blue": "#333333",
            "green": "#333333", "red": "#111111", "sand": "#ededed", "tint-accent": "#dfdfdf", "tint-blue": "#ffffff",
            "tint-green": "#efefef", "tint-red": "#d0d0d0", "covers": [["#ffffff", "#111111"]]},
    "bright": {"ink": "#1c2430", "muted": "#5c6675", "rule": "#d9dee6", "paper": "#ffffff", "accent": "#c2410c", "blue": "#1d5fbf",
               "green": "#15784a", "red": "#c02637", "sand": "#fdf0c8", "tint-accent": "#fff1e6", "tint-blue": "#e8f1fd",
               "tint-green": "#e5f6ec", "tint-red": "#fdeaec",
               "covers": [["#1d5fbf", "#fff3d6"], ["#c2410c", "#fff3e0"], ["#15784a", "#f3f9d2"], ["#6b3fa0", "#ffe3ef"],
                          ["#0f6b78", "#fdf0c8"], ["#b4235a", "#ffe9dc"]]},
}
THEME_CSS = {
    "cloth": "", "bright": "",
    # black and white: boxes differ by line, not colour, and no page of solid toner
    "ink": "pre{background:#fff;color:var(--ink);border:.6pt solid var(--ink)}.box.blue{border:.6pt solid var(--ink)}"
           ".cover::after{content:'';position:absolute;inset:10mm;border:.8pt solid currentColor}",
}
# The first names exist on a Mac, the next on Windows, the last on Linux.
FONTS = {
    "title": '"Hoefler Text","Iowan Old Style",Baskerville,"Palatino Linotype",P052,"TeX Gyre Pagella"',
    "body": 'Charter,"Bitstream Charter","Source Serif 4",Cambria',
    "label": '"Avenir Next","Segoe UI",Inter,"Helvetica Neue"',
    "code": 'Menlo,Consolas,"Cascadia Mono","DejaVu Sans Mono","Liberation Mono"',
}
COMMON = {"title": 'Georgia,"Noto Serif","Liberation Serif"', "body": 'Georgia,"Noto Serif","Liberation Serif"',
          "label": 'Arial,"Noto Sans","Liberation Sans"', "code": '"Courier New"'}
GENERIC = {"title": "serif", "body": "serif", "label": "sans-serif", "code": "monospace"}
SCRIPT_FONTS = {  # script: (serif, sans)
    "deva": ('"ITF Devanagari","Kohinoor Devanagari","Noto Serif Devanagari","Nirmala UI",Mangal,"Noto Sans Devanagari","Lohit Devanagari"',
             '"Kohinoor Devanagari","Nirmala UI","Noto Sans Devanagari","Lohit Devanagari"'),
    "arab": ('"Noto Naskh Arabic","Geeza Pro","Sakkal Majalla","Traditional Arabic","Noto Sans Arabic"',
             '"SF Arabic","Geeza Pro","Noto Sans Arabic","Noto Naskh Arabic"'),
    "hans": ('"Songti SC","Noto Serif CJK SC","Noto Serif SC",SimSun,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC"',
             '"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC","WenQuanYi Micro Hei"'),
    "jpan": ('"Hiragino Mincho ProN","Yu Mincho","Noto Serif CJK JP","Noto Serif JP","MS Mincho"',
             '"Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,"Noto Sans CJK JP","Noto Sans JP"'),
    "kore": ('AppleMyungjo,"Noto Serif CJK KR",Batang,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans CJK KR"',
             '"Apple SD Gothic Neo","Malgun Gothic","Noto Sans CJK KR","Noto Sans KR"'),
}


def font_stack(book, role):
    """The learner's font, ours, the fonts of the book's own script, common ones, then those of the other scripts."""
    chosen = [css_string(n.strip().strip("\"'")) for n in book["design"]["fonts"][role].split(",") if n.strip()]
    scripts = {s: f[role in ("label", "code")] for s, f in SCRIPT_FONTS.items()}
    own = [scripts.pop(book.script)] if book.script in scripts else []
    return ",".join(chosen + [FONTS[role]] + own + [COMMON[role]] + list(scripts.values()) + [GENERIC[role]])


def page_size(book):
    """width, height, side and top margin, bottom margin in mm"""
    return (215.9, 279.4, 25.4, 25.4) if book["design"]["page"] == "Letter" else (210, 297, 25, 23)


def for_script(book, css):
    """Joined and tall scripts need more line height, no letter-spacing, no capitals, no italics and larger small print."""
    if book.script == "latn":
        return css
    css = re.sub(r"letter-spacing:[^;}]+", "letter-spacing:0", css)
    css = css.replace("text-transform:uppercase", "text-transform:none").replace("font:italic ", "font:")
    css = re.sub(r"(?<![\d.])([678](?:\.\d+)?)pt", lambda m: "%.1fpt" % (float(m.group(1)) + 1.2), css)      # small print is hard to read
    if book.script == "arab":
        css = css.replace("10.6pt", "11.6pt")
    return re.sub(r"(pt/|line-height:)(1\.\d+)", lambda m: "%s%.2f" % (m.group(1), min(1.75, float(m.group(2)) + .25)), css)


def page_rules(book, name, pair, left, right):
    """Two named pages: `name` for reading pages, `name`c for the cover.
    Each needs its own size, or Chrome prints it as US Letter."""
    w, h, side, bottom = page_size(book)
    colors = book.colors
    marked = keep_units if book.rtl else str
    small = "font:600 7pt %s;letter-spacing:.13em;color:%s;text-transform:uppercase;white-space:nowrap" % (font_stack(book, "label"), colors["muted"])
    start, end = ("right", "left") if book.rtl else ("left", "right")
    right = shorten(shorten(right, 44), 62, capitals_heft)              # both heads share one line, so a long right one leaves less for the left
    left = shorten(shorten(left, 40), 104 - capitals_heft(right), capitals_heft)
    return for_script(book, "@page %s{size:%smm %smm;margin:%smm %smm %smm;background:%s;\n@top-%s{content:%s;%s}\n@top-%s{content:%s;%s}\n"
                      "@bottom-%s{content:counter(page);font:500 9pt %s;color:%s}}\n@page %sc{size:%smm %smm;margin:0;background:%s}\n"
                      % (name, w, h, side, side, bottom, colors["paper"], start, css_string(marked(left)), small, end, css_string(marked(right)), small,
                         end, font_stack(book, "body"), colors["ink"], name, w, h, pair[0]))


CSS = r"""
:root{@@vars@@;--title:@@f-title@@;--body:@@f-body@@;--label:@@f-label@@;--code:@@f-code@@}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:var(--body);font-size:10.6pt;line-height:1.5;color:var(--ink);margin:0;hyphens:manual;font-variant-numeric:lining-nums}
section{break-before:page}section:first-child{break-before:auto}
.cover{height:@@cover-h@@mm;width:@@w@@mm;position:relative;overflow:hidden;break-after:page}
.cover svg{position:absolute;left:0;top:26mm;width:100%;overflow:visible}
.cover .tl,.cover .tr{position:absolute;top:17mm;font:600 8pt/1.4 var(--label);letter-spacing:.18em;text-transform:uppercase;max-width:45%}
.cover .tl{inset-inline-start:@@side@@mm}.cover .tr{inset-inline-end:@@side@@mm;text-align:end}
.cover .foot{position:absolute;left:0;right:0;bottom:0;padding:7mm @@side@@mm 25mm}
.cover .t{font:400 41pt/1.04 var(--title);letter-spacing:-.012em;overflow-wrap:anywhere;text-wrap:balance}
.cover .tl,.cover .tr,.cover .sub,.cover .q,.cover .b,.toc a span{overflow-wrap:anywhere}
.cover .sub{font:400 17pt/1.25 var(--title);margin-top:4mm;max-width:150mm}
.cover .row{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm;margin-top:7mm;min-height:18mm}
.cover .q{max-width:118mm;font:italic 400 13pt/1.42 var(--title);align-self:flex-start}
.cover .b{font:600 7pt/1.7 var(--label);letter-spacing:.16em;text-transform:uppercase;text-align:end;min-width:34mm;max-width:48mm}
.toc{break-after:page;padding-top:10mm}
.toc .h{font:400 27pt/1.1 var(--title);margin:0 0 9mm}
.toc a{display:flex;color:var(--ink);text-decoration:none;border-top:.5pt solid var(--rule);padding:2.3mm 0;font-size:11pt;break-inside:avoid}
.toc a b{font:600 8pt/2 var(--label);letter-spacing:.1em;color:var(--accent);width:15mm;flex:none}
.toc a.s{border:0;padding:.35mm 0;padding-inline-start:15mm;font-size:9pt;color:var(--muted)}
.toc a:has(+ .s),.toc a:has(+ .two){break-after:avoid}
.toc a.s+a:not(.s){margin-top:2mm}.toc .two{columns:2;column-gap:8mm;padding-inline-start:15mm;margin-bottom:2mm}.toc .two a.s{padding:.5mm 0;font-size:8.6pt}
.toc.tight a{padding-top:1.5mm;padding-bottom:1.5mm}.toc.tight .two a.s{padding:.3mm 0;font-size:8.2pt;line-height:1.4}
.toc.tight .h{margin-bottom:5mm}
.toc .meta{font:500 8pt/1.5 var(--label);color:var(--muted);margin-top:9mm}
.toc.all a{gap:4mm;align-items:baseline}.toc.all a b{width:11mm}
.toc a i{margin-inline-start:auto;padding-inline-start:4mm;font-style:normal;color:var(--muted);min-width:11mm;text-align:end;flex:none;font-variant-numeric:tabular-nums lining-nums}
.toc.all small{display:block;font-size:9pt;color:var(--muted)}
.toc.all.tight{padding-top:4mm}.toc.all.tight a{padding:.75mm 0;font-size:9.6pt;line-height:1.4}.toc.all.tight a b{line-height:1.2}
.toc.letters{display:grid;grid-template-columns:repeat(4,1fr);column-gap:7mm;align-content:start}
.toc.letters .h{grid-column:1/-1}.toc.letters a{font:400 19pt/1.2 var(--title);padding:3.4mm 0}
h2{font:400 23pt/1.15 var(--title);letter-spacing:-.005em;margin:15mm 0 5mm;padding-top:3.2mm;border-top:1.6pt solid var(--ink)}
h2,h3,h4{break-after:avoid;break-inside:avoid;overflow-wrap:break-word}
h2 .n{display:block;font:600 8pt/1.4 var(--label);letter-spacing:.18em;color:var(--accent);margin-bottom:2mm}
h3{font:600 12.4pt/1.35 var(--label);margin:8.5mm 0 2.4mm}
h3 .n{color:var(--accent);margin-inline-end:2.2mm}
h3 .tag{font:500 7.6pt/1.4 var(--label);color:var(--muted);letter-spacing:.05em;margin-inline-start:2mm;white-space:nowrap}
h4{font:600 10.4pt/1.4 var(--label);margin:5.5mm 0 1.4mm}
.fresh{break-before:page;margin-top:0}
.text>h2:first-child{margin-top:0;break-before:auto}
h3.ans{break-before:page;margin-top:0;font:400 17pt/1.2 var(--title)}
p{margin:0 0 2.9mm;orphans:3;widows:3;overflow-wrap:break-word}
a{color:var(--blue);text-decoration:none}
ul,ol{margin:0 0 3.2mm;padding-inline-start:5.6mm}li{margin:0 0 1.25mm;padding-inline-start:.8mm}li>ul,li>ol{margin:1.1mm 0 1mm}
ul>li::marker{color:var(--accent)}ol>li::marker{font:600 9pt/1 var(--label);color:var(--accent)}
p:has(+ ul.opt){break-after:avoid;break-inside:avoid}
ul.opt{list-style:none;padding-inline-start:1mm;break-inside:avoid}ul.opt>li{padding-inline-start:5mm;text-indent:-5mm}
ul.opt>li>*{text-indent:0}ul.opt>li>p:first-child{text-indent:-5mm;margin:0}
table{border-collapse:collapse;width:100%;margin:4mm 0 6mm;font:400 8.9pt/1.45 var(--label);font-variant-numeric:tabular-nums lining-nums;border-top:1.2pt solid var(--ink);border-bottom:1.2pt solid var(--ink)}
thead{display:table-header-group}tr{break-inside:avoid}
th{font-weight:600;font-size:7.8pt;letter-spacing:.05em;text-align:start;padding:2.1mm 0 1.9mm;padding-inline-end:2.6mm;border-bottom:.6pt solid var(--ink);vertical-align:bottom}
td{padding:1.9mm 0;padding-inline-end:2.6mm;border-bottom:.4pt solid var(--rule);vertical-align:top}tr:last-child td{border-bottom:0}td strong{font-weight:600}
th:last-child,td:last-child{padding-inline-end:0}
.box{margin:5mm 0;padding:4mm 5.5mm 1.6mm;background:var(--tint-accent);border-inline-start:2.2pt solid var(--accent);break-inside:avoid;font-size:10.4pt}
.box .lab,.keep .lab{display:block;font:600 7.4pt/1.4 var(--label);letter-spacing:.17em;text-transform:uppercase;color:var(--accent);margin-bottom:1.6mm}
.box.blue{background:var(--tint-blue);border-color:var(--blue)}.box.blue .lab{color:var(--blue)}
.keep{margin:7mm 0;padding:6mm 0;border-top:.6pt solid var(--accent);border-bottom:.6pt solid var(--accent);font:400 15pt/1.42 var(--title);break-inside:avoid}
code{font:400 .84em var(--code);background:var(--sand);padding:.25mm 1.1mm;border-radius:1mm;overflow-wrap:anywhere;direction:ltr;unicode-bidi:isolate}
pre{background:var(--ink);color:var(--paper);padding:4.5mm 5mm;font-size:9pt;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid;direction:ltr;text-align:left;margin:4mm 0 5mm}
pre code{background:none;color:inherit;padding:0;font-size:8.4pt}
figure{margin:6mm 0 7mm;break-inside:avoid;border-top:.6pt solid var(--rule);border-bottom:.6pt solid var(--rule);padding:5mm 0 3mm;font:500 14px/1.3 var(--label);fill:var(--ink)}
figure svg{width:100%;height:auto;max-height:200mm;display:block;direction:ltr}
figure svg text{font-family:var(--label);letter-spacing:0}figure svg text,figure svg tspan[x]{unicode-bidi:plaintext}
figcaption{font:500 8pt/1.45 var(--label);color:var(--muted);margin-top:3mm}figcaption b{color:var(--accent);font-weight:600;letter-spacing:.06em;margin-inline-end:2mm}
img{max-width:100%;max-height:200mm}figure img{display:block;margin:0 auto 2mm}
.cover .t,.cover .q,.cover .sub,.toc .h,.toc.letters a,h2,h3,h4,.keep{font-variant-numeric:lining-nums!important}
hr{border:0;border-top:.5pt solid var(--rule);margin:7mm 0}
.pagebreak{break-after:page;height:0}
.gloss h2{margin:9mm 0 2.5mm;padding-top:2.4mm}
.gloss table{table-layout:fixed;margin:0 0 5mm;font-size:8.6pt;line-height:1.42}
.gloss th,.gloss td{padding-top:1.25mm;padding-bottom:1.25mm;overflow-wrap:break-word}
.gloss th:nth-child(1){width:29%}.gloss th:nth-child(3){width:14%}
.gloss td:nth-child(1){font-weight:600}.gloss td:nth-child(3){color:var(--muted)}.gloss td:nth-child(3) a{color:inherit}.gloss td em{color:var(--blue);font-style:normal;font-weight:500}
/* in print the page colour comes from @page; a colour on body would cover it and leave a pale strip under each cover */
@media screen{html{background:var(--sand)}body{background:var(--paper);max-width:210mm;margin:0 auto}.toc,.text{padding:16mm @@side@@mm}.cover{width:100%}
 figure svg{max-height:none}}
@media screen and (max-width:700px){.cover{height:auto;min-height:150vw;display:flex;flex-direction:column;justify-content:flex-end}.cover .t{font-size:9vw!important}.cover .row{display:block}.cover .foot{position:relative;margin-top:32mm;padding:6mm}
 .cover .tl{inset-inline-start:6mm}.cover .tr{inset-inline-end:6mm}.toc,.text{padding:8mm 6mm}.toc .two{columns:1}table,pre{display:block;overflow-x:auto}}
"""


def base_css(book):
    w, h, side, _ = page_size(book)
    # the cover is 0.4 mm shorter than the page, or a hairline of it spills onto the next page
    slots = {"vars": ";".join("--%s:%s" % (k, v) for k, v in book.colors.items() if k != "covers"), "cover-h": "%.1f" % (h - .4), "w": w, "side": side}
    slots.update({"f-" + role: font_stack(book, role) for role in FONTS})
    css = re.sub("@@(.*?)@@", lambda m: str(slots[m.group(1)]), CSS)
    return for_script(book, css) + THEME_CSS[book["design"]["theme"]]


def cover_art(n, color):
    """Line art for a cover: eight families, varied by section number, drawn on 794 x 640."""
    seed, out, sin, cos, pi = n + 1, [], math.sin, math.cos, math.pi

    def line(points, w=1.1, o=.9):
        out.append('<polyline stroke-width="%s" opacity="%s" points="%s"/>' % (w, o, " ".join("%.1f,%.1f" % p for p in points)))

    def ring(x, y, r, w=1.1, o=.9):
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" stroke-width="%s" opacity="%s"/>' % (x, y, r, w, o))

    family = n % 8
    if family == 0:                                                     # drifting rings
        for i in range(46):
            ring(397 + 90 * sin(i * .07 * (1 + seed % 3 * .3)), 335 + 36 * cos(i * .09), 10 + i * 5.5)
    elif family == 1:                                                   # waves
        for i in range(58):
            line([(x, 60 + i * 9.6 + 38 * sin(x / 95 + seed) * math.exp(-((x - 397 - 60 * sin(i / 9)) / 190) ** 2) * sin(i / 6 + seed)) for x in range(80, 715, 6)])
    elif family == 2:                                                   # grid of targets
        for r in range(9):
            for c in range(10):
                for q in range(1 + (r * c + seed) % 6):
                    ring(92 + c * 68, 70 + r * 62, 4 + q * 5)
    elif family == 3:                                                   # turning rays
        for i in range(72):
            turn = [(i * pi / 36 + t * .9 / 40 * (1 + seed % 3), t * 7.2) for t in range(6, 41)]
            line([(397 + cos(a) * r, 340 + sin(a) * r) for a, r in turn])
    elif family == 4:                                                   # turning squares
        for i in range(24):
            s, a = (22 + i * 11.5) * 1.35, i * (.05 + .01 * (seed % 4)) + pi / 4
            line([(397 + s * cos(a + j * pi / 2), 330 + s * sin(a + j * pi / 2)) for j in range(5)])
    elif family == 5:                                                   # quarter-circle tiles
        for c in range(13):
            for r in range(11):
                f = (c * 7 + r * 5 + seed * 3) % 4
                x, y = 85 + (c + (f in (1, 2))) * 48, 60 + (r + (f in (2, 3))) * 48
                for q in range(1, 6):
                    line([(x + q * 9 * cos(f * pi / 2 + t * pi / 20), y + q * 9 * sin(f * pi / 2 + t * pi / 20)) for t in range(11)], 1)
    elif family == 6:                                                   # bars
        for i in range(60):
            h = 90 + 210 * abs(sin(i / 9.5 + seed)) * (.55 + .45 * sin(i / 3.1))
            line([(95 + i * 10.3, 330 - h), (95 + i * 10.3, 330 + h * .8)], 1.6)
    else:                                                               # crossing threads
        for i in range(52):
            line([(80 + 634 * i / 51, 60), (80 + 634 * (1 - i / 51), 600)], .9)
        for i in range(12):
            ring(397, 330, 20 + i * 22, .9, .6)
    return '<svg viewBox="0 0 794 640" fill="none" stroke="%s" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (color, "".join(out))


COVER_LIMITS = {"title": 120, "subtitle": 300, "question": 300}         # letters: above these `check` warns


def cover(page, pair, seed, title, question="", left="", right="", foot=(), subtitle=""):
    title = shorten(title, 1400, heft)                                  # no text can be so long that the page cuts it off
    question, subtitle = shorten(question, COVER_LIMITS["question"], heft), shorten(subtitle, COVER_LIMITS["subtitle"], heft)
    left, right, *foot = [shorten(x, 168, capitals_heft) for x in (left, right, *foot)]      # about 120 letters
    length, longest = width_of(title), max([width_of(w) for w in title.split()] or [1])
    size = 41 if length <= 28 else 34 if length <= 48 else 28 if length <= 90 else 22
    size = max(16, min(size, 800 / longest))                            # a very long word still fits on its line
    room = 180000 - 150 * heft(subtitle + question)                     # a very long title stays about 11 cm high, less above long small text
    size = min(size, math.sqrt(room / max(1, heft(title))))
    return ('<div class="cover" style="page:%sc;background:%s;color:%s">%s<div class="tl">%s</div><div class="tr">%s</div>'
            '<div class="foot" style="background:%s"><div class="t" style="font-size:%.0fpt">%s</div>%s<div class="row"><div class="q">%s</div><div class="b">%s</div></div></div></div>'
            % (page, pair[0], pair[1], cover_art(seed, pair[1]), esc(left), esc(right), pair[0], size, esc(title), '<div class="sub">%s</div>' % esc(subtitle) if subtitle else "", esc(question), "<br>".join(esc(f) for f in foot if f)))


# ───────────────────────────── sections ─────────────────────────────

FRONT_KEYS = {"title", "question", "tag", "checked", "break_before", "blue_boxes"}
NEW_PAGE = ["recap", "practice questions", "everything in this section"]     # when `break_before` is absent
TAG = re.compile(r"<[a-zA-Z][^<>]*>")
IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml", ".avif": "image/avif"}
OUTSIDE = r"(https?|mailto):"
MAGIC = {".png": b"\x89PNG", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".gif": b"GIF8"}


def is_image(data, ending):
    """The first bytes must fit the file name, so a text file called .png is never carried along."""
    if ending == ".svg":
        return re.sub(rb"<!--.*?-->|<\?.*?\?>|<!DOCTYPE[^>\[]*(?:\[.*?\])?\s*>|^\xef\xbb\xbf", b"", data, flags=re.S | re.I).lstrip()[:4] == b"<svg"
    if ending == ".webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if ending == ".avif":
        return data[4:12] in (b"ftypavif", b"ftypavis", b"ftypmif1")
    return data.startswith(MAGIC[ending])


# what a section may not contain: removed with everything inside, or only the tag itself
GONE = {"script", "iframe", "object", "applet", "video", "audio", "noscript", "template", "foreignobject", "frameset", "noframes", "noembed", "xmp", "plaintext"}
BARE = {"form", "input", "button", "select", "option", "textarea", "label", "embed", "link", "meta", "base", "html", "head", "body", "source", "track", "frame", "param", "area", "map",
        "set", "animate", "animatetransform", "animatemotion", "feimage"}
LOADING = {"srcset", "action", "formaction", "background", "poster", "ping", "manifest", "data", "usemap", "xml:base"}


class Cleaner(HTMLParser):
    """Rebuilds the HTML of a section with every attribute in double quotes, whatever way it was typed, and leaves out what could run, load or send something.
    Links that are not allowed become plain text (kept in self.links); the names of removed parts are in self.removed."""

    def __init__(self, markup):
        super().__init__(convert_charrefs=False)
        self.out, self.removed, self.links, self.open_links, self.inside, self.drawing, self.names = [], [], [], [], None, 0, {}
        self.feed(markup)
        self.close()
        self.markup = "".join(self.out)

    def handle_starttag(self, tag, attrs, end=""):
        if self.inside:
            self.inside[1] += tag == self.inside[0] and not end
            return
        if tag in GONE or tag in BARE or not re.fullmatch(r"[a-z][\w:.-]*", tag):
            self.removed.append("<%s>" % tag)
            self.inside = [tag, 1] if tag in GONE and not end else None
            return
        typed = self.get_starttag_text()                        # the parser gives small letters, but SVG needs viewBox and linearGradient
        self.names[tag] = name = typed[1:len(tag) + 1]
        self.drawing += tag == "svg" and not end
        kept = {}
        for key, value in attrs:
            shown = re.search(r"[\s\"'/](%s)(?![\w:.-])" % re.escape(key), typed, re.I)
            shown = shown.group(1) if shown else key
            if key == "xlink:href":
                key = shown = "href"
            if key in ("target", "download") or key in (k.lower() for k in kept) or not re.fullmatch(r"[\w:.-]+", key):
                continue                                        # browsers use the first one when a name comes twice
            if key.startswith("on") or key in LOADING or key == "src" and tag != "img":
                self.removed.append(key)
            elif key == "href" and tag == "a":
                address = re.sub(r"[\x00-\x1f]+", "", value or "").strip()
                if re.match(OUTSIDE, address, re.I):
                    kept["href"] = address
                elif self.drawing or re.match(r"[a-z][a-z0-9+.-]*:|[/\\]{2}", address, re.I):
                    self.links.append(address)
                    name = "g" if self.drawing else "span"
                else:
                    kept["href"] = address
            elif key == "href" and tag != "image" and not (value or "").startswith("#"):
                self.removed.append("href on <%s>" % tag)
            else:
                kept[shown] = value if value is None or key in ("href", "src", "alt", "title") else self.no_loading(value)
        if tag == "a" and not end:
            self.open_links.append(name)
        self.out.append("<%s%s%s>" % (name, "".join(" " + k + ('="%s"' % esc(v) if v is not None else "") for k, v in kept.items()), end and " /"))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, "/")

    def handle_endtag(self, tag):
        if self.inside:
            self.inside[1] -= tag == self.inside[0]
            self.inside = self.inside if self.inside[1] else None
        elif tag in self.names:
            self.drawing -= tag == "svg" and self.drawing > 0
            self.out.append("</%s>" % (self.open_links.pop() if tag == "a" and self.open_links else self.names[tag]))

    def no_loading(self, css):
        safe = re.sub(r"@import[^;]*;?|url\(\s*[\"']?(?!\s*[\"']?(?:#|data:image/))[^)]*\)?", "none", css, flags=re.I)
        if safe != css:
            self.removed.append("url() to another file")
        return safe

    def handle_data(self, data):
        if not self.inside:
            self.out.append(self.no_loading(data).replace("<", "\\3c ") if self.cdata_elem == "style" else data.replace("<", "&lt;"))

    def handle_entityref(self, name):
        if not self.inside:
            self.out.append("&%s;" % name if name + ";" in html.entities.html5 else "&amp;" + name)

    def handle_charref(self, name):
        if not self.inside:
            self.out.append("&#%s;" % name)


class Section:
    """One Markdown file turned into HTML. Problems found on the way are kept for `build` and `check`."""

    def __init__(self, path, book):
        self.path, self.book, self.stem = path, book, path.stem
        self.digits = re.match(r"\d+", path.stem).group()
        self.number, self.page = int(self.digits), "s" + self.digits
        self.errors, self.warnings, self.contents, self.anchors, self.terms = [], [], [], {}, []
        self.figures, self.drawings, self.has_terms = 0, 0, False
        self.meta, body = front_matter(path, self.warnings)
        self.meta = {k: book.curl(v) for k, v in self.meta.items()}
        self.title = self.meta["title"]
        self.name = "%s %d" % (book.labels["section"], self.number)
        self.fresh = self.listed("break_before") if "break_before" in self.meta else NEW_PAGE
        self.html = self.convert(body)

    def listed(self, key):
        return [fold(x) for x in self.meta.get(key, "").split(",") if x.strip()]

    # Markdown -> styled HTML
    def convert(self, text):
        import markdown
        b = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
        clean = Cleaner(b)
        b, self.bad_links = clean.markup, clean.links
        if clean.removed:
            self.errors.append("removed, because a page may not run, load or send anything: %s" % ", ".join(dict.fromkeys(clean.removed)))
        if re.search(r"<style\b", b, re.I):
            self.warnings.append("an inline <style> changes the whole book, not only this section")
        b = re.sub(r"<svg\b.*?</svg>", self.unique_svg, b, flags=re.S)
        b = TAG.sub(lambda m: re.sub(r'(\sid=)(["\'])(.*?)\2', self.keep_anchor, m.group()), b)
        b = curl_html(b, self.book.lang)
        b = re.sub(r"<h([1-4])([^>]*)>(.*?)</h\1>", self.heading, b, flags=re.S)
        b = re.sub(r'<div class="pagebreak">\s*</div>\s*(?=<h[23][^>]*class="(?:fresh|ans)")', "", b)
        b = re.sub(r"<ul>(?=\s*<li>\s*(?:<p>)?\s*(?:<strong>)?[A-F][.:)])", '<ul class="opt">', b)
        b = self.keep_box(self.boxes(b))
        b = re.sub(r"<p>\s*(<img\b[^>]*>)\s*</p>", self.picture, b)
        b = re.sub(r"<figcaption>", self.caption, b)
        b = re.sub(r"<img\b[^>]*>|<image\b[^>]*>", self.embed, b)
        self.read_terms(b)
        return b

    def unique_svg(self, m):
        """Give every id inside a drawing its own prefix, so two drawings never share an arrowhead."""
        svg = m.group()
        self.drawings += 1
        ids = set(re.findall(r'\sid=["\']([^"\']+)["\']', svg))
        prefix = "%s-g%d-" % (self.page, self.drawings)

        def name(i):
            return prefix + i if i in ids else i

        def tag(t):
            t = re.sub(r'(\sid=)(["\'])(.*?)\2', lambda x: x[1] + x[2] + name(x[3]) + x[2], t.group())
            t = re.sub(r'(href=)(["\'])#(.*?)\2', lambda x: x[1] + x[2] + "#" + name(x[3]) + x[2], t)
            t = re.sub(r'(aria-(?:labelledby|describedby)=)(["\'])(.*?)\2', lambda x: x[1] + x[2] + " ".join(map(name, x[3].split())) + x[2], t)
            return re.sub(r"url\((&quot;|[\"']?)#([^)\"'&]+)\1\)", lambda x: "url(#%s)" % name(x[2]), t)
        return TAG.sub(tag, svg)

    def keep_anchor(self, m):
        if m.group(3).startswith(self.page + "-g"):
            return m.group()
        self.anchors[m.group(3)] = new = "%s-%s" % (self.page, m.group(3))
        return m.group(1) + m.group(2) + new + m.group(2)

    def heading(self, m):
        level, attrs, text = int(m.group(1)), m.group(2), m.group(3).strip()
        words, tag, cls = plain(text), "", ""
        if level == 1:
            self.warnings.append('"# %s": use ## for headings; the title comes from the front matter' % words)
            level = 2
        t = re.search(r"\s*\{([^{}]*)\}\s*$", text) if level == 3 else None
        if t:
            text, tag = text[:t.start()], '<span class="tag">%s</span>' % t.group(1)
        given = re.search(r'\sid="([^"]*)"', attrs)
        ident = given.group(1) if given else "%s-h%d" % (self.page, len(self.anchors) + 1)
        # the same names GitHub gives headings, so [text](#1-the-problem) works
        slug = "".join(c for c in words.lower() if unicodedata.category(c)[0] in "LNM" or c in " -_").strip().replace(" ", "-")
        while slug in self.anchors:
            slug += "-1"
        self.anchors[slug] = ident
        k = re.match(r"(\d+(?:\.\d+)*)[.)]?\s+(.*)", text, re.S) if level < 4 else None
        number, title = (k.group(1), k.group(2)) if k else ("", text)
        shown = '<span class="n">%s</span>' % (number.zfill(2) if level == 2 else number) if number else ""
        if level == 2 and any(f in fold(plain(title)) for f in self.fresh):
            cls = ' class="fresh"'
        if level == 3 and (self.book.is_label(words, "answers") or fold(words).startswith(fold(self.book.labels["answers"]))):
            cls = ' class="ans"'
        if level < 4:
            self.contents.append((level, number, plain(title), ident))
        return '<h%d%s id="%s">%s%s%s</h%d>' % (level, cls, ident, shown, title, tag, level)

    def boxes(self, b):
        """`> **Label:** text` becomes a box. Two labelled paragraphs in one quote become two boxes."""
        blue = self.listed("blue_boxes")

        def one(part):
            k = re.match(r"\s*<p><strong>([^<]{1,60}?)\s*([:：]?)\s*</strong>\s*([:：]?)\s*", part)
            if not k or not (k.group(2) or k.group(3)):
                return '<div class="box">%s</div>' % part
            label, rest = k.group(1), part[k.end():]
            return '<div class="box%s"><span class="lab">%s</span><p>%s</div>' % (" blue" if fold(html.unescape(label)) in blue else "", label, rest[:1].upper() + rest[1:])

        def quote(m):
            parts = re.split(r"(?=<p><strong>[^<]{1,60}?(?:[:：]\s*</strong>|</strong>\s*[:：]))", m.group(1))
            return "".join(one(p) for p in parts if p.strip())
        inner = re.compile(r"<blockquote>((?:(?!<blockquote>).)*?)</blockquote>", re.S)
        while inner.search(b):
            b = inner.sub(quote, b)
        return b

    def keep_box(self, b):
        names = "|".join({re.escape(form(n)) for n in (self.book.labels["keep"], LABELS["en"]["keep"]) for form in (esc, str)})
        label = esc(self.book.labels["keep"])
        return re.sub(r"<p><strong>(?:%s)\s*[:：]?\s*</strong>\s*[:：]?\s*(.*?)</p>" % names,
                      lambda m: '<div class="keep"><span class="lab">%s</span>%s</div>' % (label, m.group(1)[:1].upper() + m.group(1)[1:]), b, flags=re.S | re.I)

    def picture(self, m):
        title = re.search(r'\stitle="([^"]*)"', m.group(1))
        return "<figure>%s%s</figure>" % (m.group(1), "<figcaption>%s</figcaption>" % curl_html(title.group(1), self.book.lang) if title else "")

    def caption(self, m):
        self.figures += 1
        return "<figcaption><b>%s %d.%d</b>" % (esc(self.book.labels["figure"]), self.number, self.figures)

    def embed(self, m):
        """Put the image inside the page. Nothing is ever loaded from the internet."""
        tag = m.group()
        src = re.search(r'\s%s="([^"]*)"' % ("href" if tag.startswith("<image") else "src"), tag)
        name = unquote(html.unescape(src.group(1))).replace("\0", "") if src else ""
        if name.startswith("data:image/"):
            return tag
        ending = pathlib.PurePath(name).suffix.lower()
        if re.match(r"(?:https?:)?[/\\]{2}", name, re.I):
            problem = 'image "%s" is on the internet; save the file next to the section (if you have the right to use it) and link to that' % name[:80]
        elif re.match(r"[a-z][a-z0-9+.-]*:", name, re.I) or not (path := (self.path.parent / name).resolve()).is_relative_to(self.book.dir.resolve()):
            problem = 'image "%s" is outside the book folder; copy it next to the section' % name[:80]      # also when a shortcut (symlink) leads out
        elif not name or not path.is_file():
            problem = 'image "%s" was not found next to the section file' % name
        elif ending not in IMAGE_TYPES:
            problem = 'image "%s": this type is not supported (use %s)' % (name, ", ".join(t[1:] for t in IMAGE_TYPES))
        elif not is_image(data := path.read_bytes(), ending):
            problem = 'image "%s" is not really a %s picture' % (name, ending[1:])
        else:
            return tag[:src.start(1)] + "data:%s;base64,%s" % (IMAGE_TYPES[ending], base64.b64encode(data).decode()) + tag[src.end(1):]
        self.errors.append(problem)
        return "" if tag.startswith("<image") else "<span>[%s]</span>" % esc(name or "image")

    def read_terms(self, b):
        """The two-column table under the "terms" heading feeds the glossary."""
        for m in re.finditer(r"<h2[^>]*>(.*?)</h2>(.*?)(?=<h2|\Z)", b, re.S):
            title = plain(re.sub(r'<span class="n">.*?</span>', "", m.group(1)))
            if not self.book.is_label(title, "terms", "terms_lesson"):
                continue
            for row in re.findall(r"<tr>(.*?)</tr>", re.sub(r"<thead>.*?</thead>", "", m.group(2), flags=re.S), re.S):
                self.has_terms = True
                cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
                if len(cells) != 2 or not plain(cells[0]):
                    self.warnings.append('terms table: this row does not have two cells: "%s"' % plain(row)[:60])
                elif not plain(cells[1]):
                    self.warnings.append('terms table: "%s" has no meaning' % plain(cells[0]))
                else:
                    self.terms.append((plain(cells[0]), cells[1].strip()))

    # links are settled last, because a book can jump between sections and a single PDF cannot
    def linked(self, others=None):
        """HTML with every link settled. others = {full path: Section} when printing the whole book."""
        def link(m):
            href, inner = unquote(html.unescape(m.group(1))), m.group(2)
            if re.match(OUTSIDE, href, re.I):
                return m.group()
            file, _, fragment = href.partition("#")
            target = (others or {}).get((self.path.parent / file).resolve()) if file else self
            ident = target and (target.anchors.get(fragment) if fragment else "sec-" + target.digits)
            if ident:
                return '<a href="#%s">%s</a>' % (ident, inner)
            return "<span>%s</span>" % inner            # a link to a local file would put this computer's folder names in the PDF
        return re.sub(r'<a\b[^>]*?\shref="([^"]*)"[^>]*>(.*?)</a>', link, self.html, flags=re.S)

    def breaks(self):
        """Ids of the headings that were forced onto a new page; the first one follows the contents and does not count."""
        found = re.findall(r'<h[23] class="(?:fresh|ans)" id="([^"]+)"', self.html)
        found += re.findall(r'<div class="pagebreak">\s*</div>\s*<h[23][^>]*\sid="([^"]+)"', self.html)
        return [i for i in found if i != self.contents[0][3]]

    def link_problems(self, known):
        """(True when it is an error, text) for every link that will not work in the PDF. known: {full path: names of the headings there}"""
        for href in self.bad_links:
            yield True, 'link to "%s": only http, https and mailto links, and links inside the book, are allowed; it prints as plain text' % href[:80]
        for href in re.findall(r'<a\b[^>]*?\shref="([^"]*)"', self.html):
            href = unquote(html.unescape(href)).replace("\0", "")
            if re.match(OUTSIDE, href, re.I):
                continue
            file, _, fragment = href.partition("#")
            path = (self.path.parent / file).resolve()
            if not file:
                if fragment not in self.anchors:
                    yield True, 'link to "#%s": there is no such heading in this section' % fragment
            elif not path.exists():
                yield True, 'link to "%s": there is no such file' % href
            elif path.parent != self.path.resolve().parent or not re.match(r"\d{2,3}-.+\.md$", path.name):
                yield False, 'link to "%s" prints as plain text: a PDF cannot carry other files along' % href
            elif fragment:
                if path not in known:
                    try:
                        known[path] = Section(path, self.book).anchors
                    except Fail:
                        known[path] = None                      # not finished yet; the check of that section says so
                if known[path] is not None and fragment not in known[path]:
                    yield True, 'link to "%s": there is no such heading in %s' % (href, path.name)

    def places(self):
        """Ids of the lines in this section's contents list."""
        return [ident for *_, ident in self.contents] if len(self.contents) > 1 else []

    def checked_line(self):
        """"Facts checked: December 2026", or a sentence of its own when they were not checked."""
        labels, value = self.book.labels, self.meta["checked"]
        if self.book.is_label(value.rstrip(" ."), "not_checked"):
            return labels["not_checked"]
        m = re.match(r"not checked(?: online)?(?!\w)", value, re.I)
        return labels["not_checked"] + value[m.end():].rstrip(" .") if m else "%s: %s" % (labels["checked"], value)

    def contents_html(self, pages):
        rows, subs = [], sum(level == 3 for level, *_ in self.contents)
        for level, number, title, ident in self.contents:
            if level == 2:
                rows.append('<a href="#%s"><b>%s</b><span>%s</span><i>%s</i></a>' % (ident, number.zfill(2) if number else "", esc(title), pages.get(ident, "")))
            else:
                rows.append('<a class="s" href="#%s"><span>%s%s</span><i>%s</i></a>' % (ident, number + "&ensp;" if number else "", esc(title), pages.get(ident, "")))
        t = "".join(rows)
        if subs > 11:
            t = re.sub(r'(?:<a class="s".*?</a>)+', lambda m: '<div class="two">%s</div>' % m.group(), t, flags=re.S)
        checked = '<p class="meta">%s</p>' % esc(self.checked_line()) if self.meta.get("checked") else ""
        return '<div class="toc%s"><div class="h">%s</div>%s%s</div>' % (" tight" if subs > 24 or len(rows) > 24 else "", esc(self.book.labels["contents"]), t, checked)

    def subtitle(self):
        """For a book of one lesson: the subtitle of the book, unless it only repeats the title or the question."""
        text = self.book["subtitle"]
        return "" if same(text, self.title) or same(text, self.meta.get("question", "")) else text

    def render(self, alone=False, others=None, covered=True, pages={}):
        """alone: the only section of the project, so the cover does not say "Section 1". covered=False: no cover."""
        book = self.book
        first = cover(self.page, book.cover_pair(self.number), self.number, self.title, self.meta.get("question", ""),
                      book["kicker"] if alone else self.name, self.meta.get("tag", ""), ["" if same(book["title"], self.title) else book["title"], book["author"]],
                      self.subtitle() if alone else "") if covered else ""
        contents = self.contents_html(pages) if len(self.contents) > 1 else ""
        return '<section id="sec-%s" style="page:%s">%s%s<div class="text">%s</div></section>' % (self.digits, self.page, first, contents, self.linked(others))

    def rules(self, alone=False):
        book = self.book
        return page_rules(book, self.page, book.cover_pair(self.number), book["kicker"] if same(book["title"], self.title) else book["title"],
                          self.title if alone else "%s · %s" % (self.name, self.title))


def front_matter(path, warnings):
    """The `key: value` lines at the top of a section, and the text after them."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise Fail("sections/%s is not saved as UTF-8 text." % path.name)
    except OSError as e:
        raise Fail("Cannot read sections/%s: %s." % (path.name, reason(e)))
    m = re.match(r"\s*---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    meta = {}
    for line in m.group(1).split("\n") if m else []:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, colon, value = line.partition(":")
        key, value = key.strip().lower(), value.strip()
        if not colon:
            warnings.append('front matter line without a colon, ignored: "%s"' % line.strip())
            continue
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key not in FRONT_KEYS:
            warnings.append('unknown front matter key "%s", ignored' % key)
        meta[key] = value
    if not meta.get("title"):
        raise Fail("sections/%s has no title. Its first lines must be:\n    ---\n    title: The name of this section\n    ---" % path.name)
    if not meta.get("checked"):
        warnings.append("no `checked:` line, so the reader cannot see when the facts were checked")
    return meta, text[m.end():]


def document(book, title, rules, body, nonce=""):
    """A complete page that needs nothing from outside. The policy line stops it from loading anything."""
    policy = "default-src 'none';img-src data:;style-src 'unsafe-inline';font-src data:" + (";script-src 'nonce-%s'" % nonce if nonce else "")
    css = rules + base_css(book)
    if re.search("[ぁ-ゖァ-ヺｦ-ﾝ]", rules + body):               # Japanese letters: Chinese fonts would draw the kanji in their Chinese form
        for chinese, japanese in zip(SCRIPT_FONTS["hans"], SCRIPT_FONTS["jpan"]):
            css = css.replace(chinese + "," + japanese, japanese + "," + chinese)
    if book.rtl:
        for lines in (r"(<text\b[^>]*>)(.*?</text>)", r"(<tspan\b[^>]*?\sx=[^>]*>)(.*?</tspan>)"):
            body = re.sub(lines, right_to_left_text, body, flags=re.S)
        body = keep_units(body)
    return ('<!DOCTYPE html>\n<html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="%s"><title>%s</title><style>\n%s</style></head><body>%s</body></html>'
            % (esc(book["language"]), "rtl" if book.rtl else "ltr", policy, esc(title), css, body))


def load_sections(book, wanted=()):
    need("markdown")
    return [Section(p, book) for p in book.sections(wanted)]


def section_document(book, s, alone, pages={}):
    return document(book, s.title if alone else "%s: %s" % (s.name, s.title), s.rules(alone), s.render(alone, pages=pages))


# ───────────────────────────── printing ─────────────────────────────

def find_browser():
    """Path of a browser that can print, or None. FROM_ZERO_BROWSER overrides; "none" switches printing off."""
    chosen = os.environ.get("FROM_ZERO_BROWSER", "").strip()
    if chosen:
        if chosen.lower() == "none":
            return None
        path = shutil.which(chosen) or (chosen if pathlib.Path(chosen).is_file() else None)
        if not path:
            raise Fail("FROM_ZERO_BROWSER points to %s, which does not exist." % chosen)
        return path
    home, env, places = pathlib.Path.home(), os.environ.get, []
    if sys.platform == "darwin":
        for name in ("Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser", "Google Chrome Canary"):
            places += [root / (name + ".app") / "Contents/MacOS" / name for root in (pathlib.Path("/Applications"), home / "Applications")]
        cache = home / "Library/Caches/ms-playwright"
    elif os.name == "nt":
        for root in filter(None, (env("PROGRAMFILES"), env("PROGRAMFILES(X86)"), env("LOCALAPPDATA"))):
            places += [pathlib.Path(root) / p for p in (r"Google\Chrome\Application\chrome.exe", r"Chromium\Application\chrome.exe",
                       r"Microsoft\Edge\Application\msedge.exe", r"BraveSoftware\Brave-Browser\Application\brave.exe")]
        cache = pathlib.Path(env("LOCALAPPDATA") or home) / "ms-playwright"
    else:
        names = "google-chrome google-chrome-stable chromium chromium-browser microsoft-edge microsoft-edge-stable brave-browser"
        places += [pathlib.Path(p) for p in map(shutil.which, names.split()) if p]
        cache = home / ".cache/ms-playwright"
    for folder in filter(None, (env("PLAYWRIGHT_BROWSERS_PATH"), cache)):
        folder = pathlib.Path(folder)
        for pattern in ("chromium*/chrome-*/chrome", "chromium*/chrome-*/chrome.exe", "chromium*/chrome-*/*.app/Contents/MacOS/*",
                        "chromium*/chrome-*/headless_shell*", "chromium*/chrome-headless-shell-*/chrome-headless-shell*"):
            places += sorted(folder.glob(pattern), reverse=True) if folder.is_dir() else []
    return next((str(p) for p in places if p.is_file()), None)


def run_browser(browser, page, *options, timeout=120):
    """Run the browser once, hidden, with a throw-away profile. Returns (seconds when it ran out of time, output, error text)."""
    try:
        timeout = int(os.environ.get("FROM_ZERO_TIMEOUT") or timeout)
    except ValueError:
        raise Fail("FROM_ZERO_TIMEOUT must be a number of seconds.")
    lenient = {"ignore_cleanup_errors": True} if sys.version_info >= (3, 10) else {}
    with tempfile.TemporaryDirectory(prefix="from-zero-", **lenient) as temp:
        command = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                   "--disable-background-networking", "--disable-component-update", "--disable-sync", "--use-mock-keychain", "--password-store=basic",
                   "--host-resolver-rules=MAP * ~NOTFOUND", "--user-data-dir=" + os.path.join(temp, "profile")]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.append("--no-sandbox")              # Chrome refuses to start as root (containers) without this; the pages have no scripts
        with open(os.path.join(temp, "out"), "w+b") as out, open(os.path.join(temp, "err"), "w+b") as err:
            try:
                p = subprocess.Popen(command + list(options) + [pathlib.Path(page).resolve().as_uri()], stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                     start_new_session=os.name != "nt")
            except OSError as e:
                raise Fail("The browser did not start: %s (%s)" % (browser, e))
            late = 0
            try:
                p.wait(timeout)
            except subprocess.TimeoutExpired:
                late = timeout
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
                else:
                    try:
                        os.killpg(p.pid, signal.SIGKILL)        # only the group we started
                    except ProcessLookupError:
                        pass
                p.wait()
            out.seek(0), err.seek(0)
            return late, out.read().decode("utf-8", "replace"), err.read().decode("utf-8", "replace")


def last_lines(text):
    return "\n    ".join([l for l in text.strip().splitlines() if l.strip()][-6:]) or "(nothing)"


def print_pdf(browser, page, target, tagged=True):
    """Print a page to a temporary file beside target; the old PDF stays until finish_pdf replaces it."""
    limit = 120 + int(pathlib.Path(page).stat().st_size / 1e6 * 40)
    temp = new_temp(target, ".part")
    try:
        late, _, error = run_browser(browser, page, "--no-pdf-header-footer", "--print-to-pdf=" + str(temp.resolve()),
                                     *([] if tagged else ["--disable-pdf-tagging"]), timeout=limit)
    except BaseException:
        discard(temp)
        raise
    if not (temp.exists() and b"%%EOF" in temp.read_bytes()[-1024:]):   # some versions write the file and then never exit: that is fine
        discard(temp)
        raise Fail("The browser could not print %s%s.\n  Browser: %s\n  It said:\n    %s"
                   % (pathlib.Path(target).with_suffix(".html"), " in %d seconds (set FROM_ZERO_TIMEOUT to allow more)" % late if late else "", browser, last_lines(error)))
    return temp


def print_numbered(browser, page, target, make, wanted, tagged=True):
    """Print, read on which page each wanted place landed, print again, until the numbers in the contents list are true.
    make(pages) gives the HTML for {id: page number}."""
    own, temp = new_temp(page, ".html"), None                   # printed from a copy: another run may write `page` meanwhile
    try:
        if not wanted or not have("pypdf"):
            write(own, make({}))
            if wanted:
                print("  note: the contents list has no page numbers, because the Python package pypdf is missing")
            temp = print_pdf(browser, own, target, tagged)
        else:
            pages = dict.fromkeys(wanted, "000")
            for _ in range(4):
                write(own, make(pages))
                discard(temp)
                temp = print_pdf(browser, own, target, tagged)
                places = destinations(open_pdf(temp, "The file that the browser printed"))
                lost = [i for i in wanted if i not in places]
                if lost:
                    raise Fail("Could not find these places in the printed file: %s" % ", ".join(lost[:10]))
                found = {i: places[i] for i in wanted}
                if found == pages:
                    break
                pages = found
            else:
                raise Fail("The page numbers in the contents list would not settle after 4 prints.")
        replace(own, page)
        done, temp = temp, None
        return done
    finally:
        discard(own)
        discard(temp)


def open_pdf(path, name):
    """The PDF, read by pypdf. pypdf has many kinds of errors for a damaged file; all of them mean the same to the reader."""
    import logging, pypdf
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)       # our own message is enough
    try:
        pdf = pypdf.PdfReader(str(path))
        len(pdf.pages)
        return pdf
    except Exception as e:
        raise Fail("%s is damaged and cannot be read (%s)." % (name, " ".join(str(e).split()) or type(e).__name__))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:24]


def finish_pdf(temp, target, title, book, mark, outline=()):
    """Add title, author, bookmarks and the fingerprint that `check` uses to spot an old PDF. Returns the page count."""
    if not have("pypdf"):
        replace(temp, target)
        return None
    import pypdf
    try:
        writer = pypdf.PdfWriter(clone_from=open_pdf(temp, "The file that the browser printed"))
        places, parent = destinations(writer), None
        for level, text, ident in outline:
            if ident in places:
                item = writer.add_outline_item(title=text, page_number=places[ident] - 1, parent=parent if level else None)
                parent = parent if level else item
        for page in writer.pages:                               # last guard: no link may name a file on this computer
            for note in page["/Annots"] if "/Annots" in page else []:
                note = note.get_object()
                action = note["/A"] if "/A" in note else {}
                if "/URI" in action and not re.match(OUTSIDE, str(action["/URI"]), re.I):
                    action[pypdf.generic.NameObject("/URI")] = pypdf.generic.TextStringObject("")
        writer.add_metadata({"/Title": title, "/Author": book["author"], "/FromZero": mark})
        with beside(target) as done:
            writer.write(str(done))
            count = len(writer.pages)
            writer.close()
    finally:
        discard(temp)
    return count


def destinations(pdf):
    """{id: page number from 1} for every place a link in the PDF can jump to."""
    pages = {p.indirect_reference.idnum: i + 1 for i, p in enumerate(pdf.pages)}
    root = pdf.root_object
    pairs = list(root["/Dests"].get_object().items()) if "/Dests" in root else []
    stack = [root["/Names"].get_object().get("/Dests")] if "/Names" in root else []
    while stack:
        node = stack.pop()
        node = node.get_object() if node is not None else {}
        stack += list(node.get("/Kids", []))
        names = node.get("/Names", [])
        pairs += zip(names[::2], names[1::2])
    found = {}
    for name, place in pairs:
        place = place.get_object()
        place = place["/D"] if isinstance(place, dict) else place
        target = getattr(place.raw_get(0) if hasattr(place, "raw_get") else list.__getitem__(place, 0), "idnum", None)
        if target in pages:
            found[str(name).lstrip("/")] = pages[target]
    return found


NO_BROWSER = ("No browser that can print was found, so there is no PDF, only web pages (HTML).\n"
              "  To get a PDF: open the file in any browser, choose Print, then Save as PDF (turn on \"Background graphics\").\n"
              "  Or install Chrome, Edge, Brave or Chromium and run this again. `doctor` says more.")


@contextlib.contextmanager
def pages_ready():
    """Around printing: the web pages are written before it, so say so when the browser is missing, wrong or fails."""
    try:
        yield
    except Fail as e:
        raise Fail("%s\n  The web pages (HTML) are ready in out/. If the browser is the problem, `doctor` says more." % e)


# ───────────────────────────── glossary ─────────────────────────────

def is_acronym(a, b):
    """True when one text is the short form of the other: TTL / Time To Live."""
    for short, long in ((a, b), (b, a)):
        letters = re.sub(r"[^A-Za-z]", "", short)
        if " " in short or len(short) > 8 or sum(c.isupper() for c in short) < 2 or len(long) <= len(short):
            continue
        rest = iter(long.lower())
        if long[0].lower() == letters[0].lower() and all(c in rest for c in letters.lower()):
            return True
    return False


def both_names(term):
    """("Time To Live", "TTL") for "Time To Live (TTL)", else None."""
    m = re.match(r"(.+?)\s*[(（]([^)）]*)[)）]\s*$", term.strip())
    return m.groups() if m and is_acronym(*m.groups()) else None


def term_key(term):
    """Two spellings of one term get the same key. C, C++ and C# stay apart."""
    term = (both_names(term) or [term])[0]
    text = "".join(c if unicodedata.category(c)[0] in "LNM" or c in "+#" else " " for c in term.casefold())
    text = " ".join(text.split()) or term
    # loaf/loafs are one term; HTTP/HTTPS, DNS and SaaS end in a capital S that belongs to the name
    plural = re.fullmatch(r"[a-z0-9 ]{4,}s", text) and term.rstrip().endswith("s") and not re.search(r"(ss|us|is|https)$", text)
    return text[:-1] if plural else text


def sort_key(term):
    text = re.sub(r"[\u0300-\u036f]", "", unicodedata.normalize("NFKD", term).casefold())
    text = "".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in text).strip()
    return re.sub(r"^ال(?=\w{2})", "", text) or term


class Glossary:
    """All terms of all sections, joined, with the choices from glossary.json."""

    def __init__(self, book, sections):
        self.book, self.title, self.notes = book, book.labels["glossary"], []
        path = book.dir / "glossary.json"
        choices = read_json(path) if path.exists() else {}
        self.notes += ['glossary.json: unknown key "%s", ignored' % k for k in choices if k not in ("overrides", "skip")]
        overrides, skip = choices.get("overrides", {}), choices.get("skip", [])
        if not isinstance(overrides, dict) or not isinstance(skip, list) or not all(isinstance(v, dict) and isinstance(v.get("see", []), list) for v in overrides.values()):
            raise Fail('glossary.json must look like {"overrides":{"Term":{"meaning":"…","main":3,"see":["Alias"]}},"skip":["Term"]}')
        wrong = [t for t, o in overrides.items() if not (isinstance(o.get("meaning") or "", (str, int, float)) and isinstance(o.get("main") or 0, int)
                                                         and all(isinstance(a, (str, int, float)) for a in o.get("see", [])))]
        if wrong or not all(isinstance(x, (str, int, float)) for x in skip):
            raise Fail('glossary.json: %s. Use "meaning":"text", "main":3 and "see":["Alias"]; "skip" is a list of terms.'
                       % ('the entry "%s" is not right' % wrong[0] if wrong else '"skip" holds something that is not a term'))
        pairs = [both_names(term) for s in sections for term, _ in s.terms]
        same = {term_key(short): term_key(long) for long, short in filter(None, pairs) if term_key(short) != term_key(long)}

        def key_of(term):                                       # TTL, Time To Live, TTL (Time To Live) and Time To Live (TTL) are one term
            key, seen = term_key(term), set()
            while key in same and key not in seen:
                seen.add(key)
                key = same[key]
            return min(seen | {key}) if key in seen else key
        rows = {}                                               # key -> [(term, meaning html, section)]
        for s in sections:
            for term, meaning in s.terms:
                meaning = re.sub(r'<a href="(?!https?:)[^"]*"[^>]*>(.*?)</a>', r"\1", meaning, flags=re.S)
                rows.setdefault(key_of(term), []).append((term, meaning, s))
        by_number, skipped = {s.number: s for s in sections}, {key_of(str(t)) for t in skip}
        chosen = {key_of(t): (t, o) for t, o in overrides.items()}
        self.entries, self.different = [], []                   # entries: (term, meaning html, [sections])
        for key, (term, o) in chosen.items():
            if key not in rows:
                if o.get("meaning"):
                    rows[key] = []
                else:
                    self.notes.append('glossary.json: "%s" is in no terms table and has no meaning, left out' % term)
        for key, found in rows.items():
            if key in skipped:
                continue
            name, o = chosen.get(key, (None, {}))
            main = o.get("main")
            if main is not None and main not in by_number:
                raise Fail('glossary.json: "%s" has main %s, but there is no such section.' % (name, json.dumps(main)))
            if len({plain(m).rstrip(".").casefold() for _, m, _ in found}) > 1 and not o.get("meaning") and main is None:
                self.different.append((found[0][0], [(s.digits, plain(m)) for _, m, s in found]))
            pool = [f for f in found if f[2].number == main] or found
            best = max([f for f in pool if len(plain(f[1])) <= 170] or pool, key=lambda f: len(plain(f[1]))) if pool else (name, "", None)
            meaning = esc(book.curl(o["meaning"])) if o.get("meaning") else best[1]
            first = by_number.get(main) or best[2]
            where = ([first] if first else []) + [s for s in sections if s is not first and any(f[2] is s for f in found)]
            self.entries.append((name or best[0], meaning, where))
            self.entries += [(str(alias), "<em>%s</em> %s" % (esc(book.labels["see"]), esc(name)), []) for alias in o.get("see", [])]
        self.entries.sort(key=lambda e: (sort_key(e[0]), e[0]))

    def render(self, jump=False):
        """jump: section numbers become links (inside the book)."""
        labels, groups = self.book.labels, {}
        letters = self.book.script not in ("hans", "jpan", "kore") and len(self.entries) > 12
        for entry in self.entries:
            letter = sort_key(entry[0])[:1].upper() if letters else ""
            groups.setdefault(letter if letter.isalpha() or not letters else "0–9", []).append(entry)
        parts, index = [], []
        for i, (letter, entries) in enumerate(groups.items(), 1):
            if letters:
                index.append('<a href="#gl-%d">%s</a>' % (i, esc(letter)))
                parts.append('<h2 id="gl-%d">%s</h2>' % (i, esc(letter)))
            rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (soft_breaks(term), meaning, ", ".join(
                '<a href="#sec-%s">%d</a>' % (s.digits, s.number) if jump else str(s.number) for s in where)) for term, meaning, where in entries)
            parts.append("<table><thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table>"
                         % (esc(labels["term"]), esc(labels["meaning"]), esc(labels["sections"]), rows))
        contents = '<div class="toc letters"><div class="h">%s</div>%s</div>' % (esc(labels["contents"]), "".join(index)) if len(index) > 5 else ""
        first = cover("gl", self.book.cover_pair(7), 7, self.title, labels["glossary_question"], self.book["title"], "", [self.book["author"]])
        return '<section id="sec-gl" style="page:gl">%s%s<div class="text gloss"><p>%s</p>%s</div></section>' % (first, contents, esc(labels["glossary_intro"]), "".join(parts))

    def rules(self):
        return page_rules(self.book, "gl", self.book.cover_pair(7), self.book["title"], self.title)

    def document(self):
        return document(self.book, "%s: %s" % (self.book["title"], self.title), self.rules(), self.render())


def soft_breaks(term):
    """Let very long one-word names wrap inside their column."""
    return esc(re.sub(r"\S{20,}", lambda m: re.sub(r"(?<=[a-z:.])(?=[A-Z])|(?<=[-:/._])(?=\w)", "\u200b", m.group()), term))


# ───────────────────────────── book ─────────────────────────────

def book_document(book, sections, glossary, pages):
    """The whole book as one page. pages: {id: number} for the contents list; empty = no numbers yet.
    A book of one lesson has one cover and only the contents of that lesson."""
    pair, others, alone = book.cover_pair(0), {s.path.resolve(): s for s in sections}, len(sections) == 1
    items = [("sec-" + s.digits, s.digits, s.title, s.meta.get("question", "")) for s in sections]
    if glossary:
        items.append(("sec-gl", "", glossary.title, book.labels["glossary_question"]))
    roomy = len(items) <= 12
    front = cover("front", pair, 3, book["title"], sections[0].meta.get("question", "") if alone else book["subtitle"], book["kicker"], book["edition"],
                  [book["author"], book["date"]], sections[0].subtitle() if alone else "")
    if not alone:
        rows = "".join('<a href="#%s"><b>%s</b><span>%s%s</span><i>%s</i></a>' % (i, d, esc(t), "<small>%s</small>" % esc(q) if q and roomy else "", pages.get(i, "")) for i, d, t, q in items)
        front += '<div class="toc all%s"><div class="h">%s</div>%s</div>' % ("" if roomy else " tight", esc(book.labels["contents"]), rows)
    rules = page_rules(book, "front", pair, book["title"], book.labels["contents"]) + "".join(s.rules(alone) for s in sections) + (glossary.rules() if glossary else "")
    body = '<section style="page:front">%s</section>%s%s' % (front, "".join(s.render(alone, others, not alone, pages) for s in sections), glossary.render(jump=True) if glossary else "")
    return document(book, book["title"], rules, body)


def book_glossary(book, sections):
    """The glossary for the end of the book, or None. One lesson already ends with its own terms."""
    if not book["include"]["glossary"] or len(sections) < 2:
        return None
    g = Glossary(book, sections)
    return g if g.entries else None


# ───────────────────────────── checks ─────────────────────────────

class PageText(HTMLParser):
    """Collects the text a reader sees, block by block, without code samples and drawings."""
    skip = {"pre", "code", "style", "svg"}
    breaks = {"p", "li", "td", "th", "div", "h2", "h3", "h4", "figcaption", "tr"}

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.depth, self.blocks = 0, [""]
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.depth += tag in self.skip
        if tag in self.breaks:
            self.blocks.append("")

    def handle_endtag(self, tag):
        self.depth -= tag in self.skip
        if tag in self.breaks:
            self.blocks.append("")

    def handle_data(self, data):
        self.blocks[-1] += data if not self.depth else "\x00"       # a mark, so words around code do not join


RAW = [(r"\*\*[^\s*\x00]|[^\s*\x00]\*\*(?=\s|$)", "stars that should be bold"), (r"&(?:lt|gt|amp|quot|nbsp|#\d+);", "an escaped sign"),
       (r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*)?/?>", "an HTML tag"), (r"\]\([^)\s]", "a Markdown link"), (r"(?m)^\s*#{1,6} \S", "a heading that did not work"),
       (r"(?m)^\s*\|.*\|\s*$", "a table that did not work (leave an empty line before it)"), (r"```|~~~", "a code fence"),
       (r"\S\s*\n\s*[-*+] \S", "a list that did not work (leave an empty line before it)")]


def raw_markup(section):
    for block in PageText(section.html).blocks:
        for pattern, what in RAW:
            m = re.search(pattern, block)
            if m:
                yield 'raw markup on the page, %s: "%s"' % (what, " ".join(block[max(0, m.start() - 20):m.end() + 30].replace("\x00", "…").split()))
                break
        if re.search(r"(?:^|\n)\s*A[.)] .*\n\s*B[.)] ", block):
            yield 'answer options run together; write them as a list ("- A. …"): "%s"' % " ".join(block.split())[:60]


# the writing of each language, as Unicode names it; two where both are in use. A language that is not listed uses Latin letters.
WRITING = {**dict.fromkeys("hi mr ne sa".split(), "DEVANAGARI"), **dict.fromkeys("ar fa ur ps ug ckb".split(), "ARABIC"), "sd": "ARABIC DEVANAGARI", "ks": "ARABIC DEVANAGARI",
           "he": "HEBREW", "yi": "HEBREW", "zh": "CHINESE", "yue": "CHINESE", "ja": "JAPANESE", "ko": "HANGUL", "bn": "BENGALI", "as": "BENGALI", "ta": "TAMIL", "te": "TELUGU",
           "kn": "KANNADA", "ml": "MALAYALAM", "gu": "GUJARATI", "pa": "GURMUKHI ARABIC", "or": "ORIYA", "si": "SINHALA", "th": "THAI", "lo": "LAO", "km": "KHMER", "my": "MYANMAR",
           "dv": "THAANA", "el": "GREEK", "hy": "ARMENIAN", "ka": "GEORGIAN", "am": "ETHIOPIC", "ti": "ETHIOPIC", "bo": "TIBETAN", "dz": "TIBETAN",
           **dict.fromkeys("ru uk be bg mk ky tg".split(), "CYRILLIC"), **dict.fromkeys("sr kk uz az mn bs tt".split(), "CYRILLIC LATIN"), "ku": "LATIN ARABIC"}


def main_writing(text):
    """The writing most of a text is in, like "ARABIC", or "" when there is too little text or no clear winner."""
    words = collections.Counter()
    for word in text.split():
        signs = collections.Counter(unicodedata.name(c, "").split(" ")[0] for c in word if c.isalpha())
        for name, n in signs.items():                           # languages without spaces are counted by letters
            words[name] += n / 2 if name in ("CJK", "HIRAGANA", "KATAKANA") else n / 4 if name in ("THAI", "LAO", "KHMER", "MYANMAR", "TIBETAN") else 1
    kana = words.pop("HIRAGANA", 0) + words.pop("KATAKANA", 0)
    kanji = words.pop("CJK", 0)
    words["JAPANESE" if kana * 6 > kanji else "CHINESE"] += kana + kanji
    name, most = words.most_common(1)[0]
    return name if most >= 10 and most > sum(words.values()) / 2 else ""


def mixed_languages(book, sections):
    """Warnings for sections in another writing than the book, and for terms tables the glossary passes over."""
    own = "LATIN" if "latn" in book["language"].lower() else WRITING.get(book.lang, "LATIN")
    for s in sections:
        found = main_writing(" ".join(PageText(s.html).blocks))
        if found and found not in own.split():
            yield ('%s: is mostly in %s letters, but the language of this book is "%s". A book has one language in this version: direction, fonts, fixed words and glossary '
                   'follow "%s". Make a separate book for this section, or translate it' % (s.path.name, found.capitalize(), book["language"], book["language"]))
        if book["include"]["glossary"] and not s.has_terms:
            tables = [m for m in re.finditer(r"<h2[^>]*>(.*?)</h2>((?:(?!<h2).)*)", s.html, re.S) if "<table" in m.group(2)]
            if tables and re.search(r"<tr>\s*(?:<t[hd][^>]*>(?:(?!</?t[hd]).)*</t[hd]>\s*){2}</tr>", tables[-1].group(2), re.S):
                yield ('%s: the glossary does not use the table under "%s". If these are the terms, the heading must be "## %s"'
                       % (s.path.name, plain(re.sub(r'<span class="n">.*?</span>', "", tables[-1].group(1))), book.labels["terms_lesson" if book.has_one_section() else "terms"]))


def drawings(section):
    return re.findall(r"<svg\b.*?</svg>", section.html, re.S)


MEASURE_JS = r"""
const out=[];document.querySelectorAll('[data-s]').forEach(sec=>sec.querySelectorAll('svg').forEach((s,fig)=>{
 const vb=s.viewBox.baseVal;if(!vb||!vb.width){out.push([sec.dataset.s,fig+1,'nobox','','']);return}
 s.style.width=vb.width+'px';s.style.maxHeight='none';const inv=s.getScreenCTM().inverse();
 const box=e=>{const b=e.getBBox(),m=inv.multiply(e.getScreenCTM()),p=[[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].map(q=>[m.a*q[0]+m.c*q[1]+m.e,m.b*q[0]+m.d*q[1]+m.f]);
  const X=p.map(q=>q[0]),Y=p.map(q=>q[1]);return {x:Math.min(...X),y:Math.min(...Y),r:Math.max(...X),b:Math.max(...Y),k:Math.sqrt(Math.abs(m.a*m.d-m.b*m.c)),turn:Math.abs(m.b)>.01}};
 const shown=e=>!e.closest('defs,symbol,marker,clipPath,mask');
 const rects=[...s.querySelectorAll('rect')].filter(shown).map(box).filter(r=>r.r-r.x<vb.width*.95);
 const texts=[...s.querySelectorAll('text')].filter(t=>shown(t)&&t.textContent.trim()).map(t=>({t,w:t.textContent.trim().replace(/\s+/g,' ').slice(0,50),...box(t)}));
 texts.forEach((a,i)=>{const say=(k,x)=>out.push([sec.dataset.s,fig+1,k,a.w,x||'']);
  if(a.x<vb.x-1||a.y<vb.y-1||a.r>vb.x+vb.width+1||a.b>vb.y+vb.height+1)say('outside');
  let px=Infinity;[a.t,...a.t.querySelectorAll('tspan')].forEach(e=>{if([...e.childNodes].some(n=>n.nodeType==3&&n.data.trim()))px=Math.min(px,parseFloat(getComputedStyle(e).fontSize)*a.k)});
  if(px<11.95)say('small',px.toFixed(1)+'px');
  if(!a.turn){const cy=(a.y+a.b)/2,first=getComputedStyle(a.t).direction=='rtl'?a.r-1:a.x+1;
   const hit=px=>rects.filter(r=>!r.turn&&px>r.x&&px<r.r&&cy>r.y&&cy<r.b&&r.b-r.y>.8*(a.b-a.y)).sort((p,q)=>(p.r-p.x)*(p.b-p.y)-(q.r-q.x)*(q.b-q.y))[0];
   if([first,(a.x+a.r)/2].map(hit).some(h=>h&&(a.x<h.x-1||a.r>h.r+1)))say('box')}
  texts.slice(i+1).forEach(c=>{const w=Math.min(a.r,c.r)-Math.max(a.x,c.x),h=Math.min(a.b,c.b)-Math.max(a.y,c.y);
   if(!a.turn&&!c.turn&&w>3&&h>.45*Math.min(a.b-a.y,c.b-c.y))say('overlap',c.w)})})}));
document.body.textContent='FZ['+btoa(unescape(encodeURIComponent(JSON.stringify(out))))+']FZ';
"""


def measure_drawings(book, sections, browser):
    """[section digits, drawing number, kind, words, extra] for each problem, measured by the browser with the real fonts."""
    if not any(map(drawings, sections)):
        return []
    if not browser:
        return [[s.digits, i, *p] for s in sections for i, svg in enumerate(drawings(s), 1) for p in estimate_drawing(svg)]
    nonce = secrets.token_hex(8)
    body = "".join('<div data-s="%s">%s</div>' % (s.digits, "".join("<figure>%s</figure>" % g for g in drawings(s))) for s in sections)
    page = document(book, "measure", "", '%s<script nonce="%s">%s</script>' % (body, nonce, MEASURE_JS), nonce)
    with tempfile.TemporaryDirectory(prefix="from-zero-") as temp:
        path = pathlib.Path(temp) / "measure.html"
        path.write_text(page, encoding="utf-8")
        _, out, error = run_browser(browser, path, "--dump-dom")
    m = re.search(r"FZ\[([A-Za-z0-9+/=]*)\]FZ", out)
    if not m:
        raise Fail("The browser could not measure the drawings. It said:\n    " + last_lines(error))
    return json.loads(base64.b64decode(m.group(1)).decode("utf-8"))


def estimate_drawing(svg):
    """Without a browser: guess text widths. Turned text is left out."""
    try:
        root = ElementTree.fromstring(re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[\da-fA-F]+);)", "&amp;", svg))
        x0, y0, w, h = map(float, re.split(r"[\s,]+", root.get("viewBox", "").strip()))
    except (ElementTree.ParseError, ValueError):
        return [["nobox", "", ""]]
    found, rects, texts = [], [], []

    def number(value, default):
        m = re.match(r"\s*(-?\d*\.?\d+)", value or "")
        return float(m.group(1)) if m else default

    def walk(e, dx, dy, size, anchor):
        move = e.get("transform", "")
        shift = re.fullmatch(r"\s*translate\(\s*(-?[\d.]+)(?:[\s,]+(-?[\d.]+))?\s*\)\s*", move)
        if move and not shift or e.tag.split("}")[-1] in ("defs", "symbol", "marker"):
            return
        if shift:
            dx, dy = dx + float(shift.group(1)), dy + float(shift.group(2) or 0)
        size, anchor = number(e.get("font-size"), size), e.get("text-anchor", anchor)
        if e.tag.split("}")[-1] == "rect" and number(e.get("width"), 0) < w * .95:
            x, y = number(e.get("x"), 0) + dx, number(e.get("y"), 0) + dy
            rects.append((x, y, x + number(e.get("width"), 0), y + number(e.get("height"), 0)))
        if e.tag.split("}")[-1] == "text":
            words = " ".join("".join(e.itertext()).split())
            x, y, wide = number(e.get("x"), 0) + dx, number(e.get("y"), 0) + dy, width_of(words) * size * .52
            x -= wide * {"middle": .5, "end": 1}.get(anchor, 0)
            if words and e.find("{*}tspan") is None and (x < x0 - 4 or x + wide > x0 + w + 4 or y - size * .7 < y0 - 2 or y > y0 + h + 1):
                found.append(["outside", words[:50], ""])
            if words and e.find("{*}tspan") is None:
                texts.append((words, x, y - size * .35, x + wide, size))
            if words and size < 12:
                found.append(["small", words[:50], "%gpx" % size])
        for child in e:
            walk(child, dx, dy, size, anchor)
    walk(root, 0, 0, 14, "start")
    for words, x, y, right, size in texts:
        for at in (x + 1, (x + right) / 2):
            box = min((b for b in rects if b[0] < at < b[2] and b[1] < y < b[3] and b[3] - b[1] > size), key=lambda b: (b[2] - b[0]) * (b[3] - b[1]), default=None)
            if box and (x < box[0] - 4 or right > box[2] + (right - x) * .08 + 4):        # a guess, so with some room
                found.append(["box", words[:50], ""])
                break
    return found


def pdf_mark(path):
    """The fingerprint in the PDF; None without one, False when the file is damaged."""
    try:
        return (open_pdf(path, path.name).metadata or {}).get("/FromZero")
    except Exception:
        return False


def page_fill(book, path):
    """For every page, how far down its content reaches: 0 is empty, 1 is full."""
    import pypdfium2
    from PIL import Image, ImageChops
    _, height, side, bottom = page_size(book)
    found, pdf = [], pypdfium2.PdfDocument(str(path))
    try:
        for i in range(len(pdf)):
            image = pdf[i].render(scale=.35).to_pil().convert("L")
            per_mm = image.height / height
            area = image.crop((0, int((side - 4) * per_mm), image.width, int((height - bottom + 2) * per_mm)))
            box = ImageChops.difference(area, Image.new("L", area.size, image.getpixel((1, 1)))).point(lambda v: 255 * (v > 24)).getbbox()
            found.append(box[3] / area.height if box else 0)
    finally:
        pdf.close()
    return found


# ───────────────────────────── commands ─────────────────────────────

def show_warnings(book, sections=()):
    for w in dict.fromkeys(book.warnings + ["%s: %s" % (s.path.name, w) for s in sections for w in s.warnings]):
        print("  warning: " + w)


def size_text(path):
    size = path.stat().st_size
    return "%.1f MB" % (size / 1e6) if size > 1e6 else "%d KB" % (size // 1000 + 1)


def forget_previews(book, name):
    """Old pictures would show pages that no longer exist."""
    for path in book.out.glob("preview-%s-*.png" % name):
        path.unlink(missing_ok=True)


def clear_leftovers(book):
    """Remove temporary files that a crashed run left in out/ more than an hour ago: only names this tool gives, now or in older versions."""
    stems = [p.stem for p in (book.dir / "sections").glob("[0-9][0-9]*-*.md")] + ["glossary", book.slug()]
    older = {s + e for s in stems for e in (".html.tmp", ".pdf.part", ".pdf.done")}
    for path in book.out.glob("*") if book.out.is_dir() else []:
        with contextlib.suppress(OSError):
            if path.name in older or re.fullmatch(r"from-zero-[a-z0-9_]{8}\.(tmp|part|html)", path.name):
                if path.is_file() and not path.is_symlink() and time.time() - path.stat().st_mtime > 3600:
                    path.unlink()


def cmd_build(args):
    book = Book()
    sections, alone = load_sections(book, args.sections), book.has_one_section()
    clear_leftovers(book)
    show_warnings(book, sections)
    texts = {}
    for s in sections:                                          # all web pages first: they need no browser
        for e in s.errors:
            print("  ERROR: %s: %s" % (s.path.name, e))
        texts[s.stem] = section_document(book, s, alone)
        write(book.out / (s.stem + ".html"), texts[s.stem])
        forget_previews(book, s.digits)
    with pages_ready():
        browser = find_browser()
    for s in sections:
        text, page, pdf = texts[s.stem], book.out / (s.stem + ".html"), book.out / (s.stem + ".pdf")
        if not browser:
            print("out/%s  %d figures" % (page.name, s.figures))
            continue
        outline = [(level - 2, ("%s  %s" % (n, t)).strip(), i) for level, n, t, i in s.contents]
        with pages_ready():
            temp = print_numbered(browser, page, pdf, lambda pages: section_document(book, s, alone, pages), s.places())
            pages = finish_pdf(temp, pdf, s.title, book, digest(text), outline)
        print("out/%s  %s, %d figures, %s" % (pdf.name, "%d pages" % pages if pages else "printed", s.figures, size_text(pdf)))
    if not browser:
        print("\n" + NO_BROWSER)
    return 1 if any(s.errors for s in sections) else 0


def cmd_glossary(args):
    book = Book()
    sections = load_sections(book)
    if len(sections) == 1:
        print("A glossary is not needed: this book has one lesson, and its terms table is already in it. Nothing was made.")
        return 0
    glossary = Glossary(book, sections)
    clear_leftovers(book)
    book.warnings += glossary.notes
    show_warnings(book)
    if not glossary.entries:
        raise Fail('No terms found. Each section needs a heading "## %s" with a two-column table under it.' % book.labels["terms"])
    text, page, pdf = glossary.document(), book.out / "glossary.html", book.out / "glossary.pdf"
    write(page, text)
    forget_previews(book, "glossary")
    with pages_ready():
        browser = find_browser()
        pages = finish_pdf(print_numbered(browser, page, pdf, lambda pages: text, []), pdf, glossary.title, book, digest(text)) if browser else None
    if browser:
        print("out/glossary.pdf  %d entries, %s" % (len(glossary.entries), "%d pages" % pages if pages else "printed"))
    else:
        print("out/glossary.html  %d entries\n\n%s" % (len(glossary.entries), NO_BROWSER))
    if glossary.different:
        print("\nThese terms have different meanings in different sections. The longest text up to 170 letters was used.\nTo choose, set meaning or main for the term in glossary.json:")
    for term, rows in glossary.different:
        print("  %s\n%s" % (term, "\n".join("    %s: %s" % row for row in rows)))
    return 0


def cmd_book(args):
    book = Book()
    sections = load_sections(book)
    glossary = book_glossary(book, sections)
    clear_leftovers(book)
    book.warnings += mixed_languages(book, sections)
    show_warnings(book, sections)
    if glossary and glossary.different:
        print("  warning: these terms have different meanings in different sections: %s. To see them and choose, run glossary" % ", ".join(t for t, _ in glossary.different))
    errors = ["%s: %s" % (s.path.name, e) for s in sections for e in s.errors]
    for e in errors:
        print("  ERROR: " + e)
    page, pdf = book.out / (book.slug() + ".html"), book.out / (book.slug() + ".pdf")
    blank = book_document(book, sections, glossary, {})
    write(page, blank)
    forget_previews(book, "book")
    with pages_ready():
        browser = find_browser()
    if not browser:
        print("out/%s  %d sections (no page numbers in the contents list)\n\n%s" % (page.name, len(sections), NO_BROWSER))
        return 1 if errors else 0
    wanted = [i for s in sections for i in ([] if len(sections) == 1 else ["sec-" + s.digits]) + s.places()] + (["sec-gl"] if glossary else [])
    with pages_ready():
        temp = print_numbered(browser, page, pdf, lambda pages: book_document(book, sections, glossary, pages), wanted, tagged=False)
    outline = []
    for s in sections:
        outline.append((0, s.title if len(sections) == 1 else "%d  %s" % (s.number, s.title), "sec-" + s.digits))
        outline += [(1, ("%s  %s" % (n, t)).strip(), i) for level, n, t, i in s.contents if level == 2]
    if glossary:
        outline.append((0, glossary.title, "sec-gl"))
    count = finish_pdf(temp, pdf, book["title"], book, digest(blank), outline)
    print("out/%s  %d section%s%s, %s, %s" % (pdf.name, len(sections), "s" * (len(sections) > 1), " and glossary" if glossary else "", "%d pages" % count if count else "printed", size_text(pdf)))
    return 1 if errors else 0


def cmd_check(args):
    book = Book()
    sections, some, browser, trouble = load_sections(book, args.sections), bool(args.sections), None, "no browser found"
    try:
        browser = find_browser()
    except Fail as e:
        trouble = str(e)
    errors, warnings, hints, notes, alone = [], [] if some else list(book.warnings), [], [], book.has_one_section()
    known = {s.path.resolve(): s.anchors for s in sections}
    long = [("book.json", k, book[k]) for k in ("title", "subtitle") if not some] + [(s.path.name, k, s.meta.get(k, "")) for s in sections for k in ("title", "question")]
    warnings += ["%s: the %s is very long (%d letters); keep it under about %d, or the cover and the page heads must shrink or shorten it" % (file, k, len(text), COVER_LIMITS[k])
                 for file, k, text in long if (width_of if k == "title" else heft)(text) > COVER_LIMITS[k]]
    for s in sections:
        name = s.path.name + ": "
        links = list(s.link_problems(known))
        found = s.errors + list(raw_markup(s)) + [text for bad, text in links if bad]
        if book["include"]["glossary"] and not s.has_terms:
            found.append('no terms table: add "## %s" with a two-column table' % book.labels["terms_lesson" if alone else "terms"])
        errors += [name + e for e in found]
        warnings += [name + w for w in s.warnings + [text for bad, text in links if not bad]]
        if "not checked" in s.meta.get("checked", "").lower() or book.is_label(s.meta.get("checked", "").rstrip(" ."), "not_checked"):
            notes.append(name + "says its facts were not checked online; tell the reader")
        for i, svg in enumerate(drawings(s), 1):
            used = {c.strip() for c in re.findall(r'(?:fill|stroke|stop-color)\s*[=:]\s*["\']?([^"\';>]+)', svg)}
            fixed = sorted(c for c in used if not re.match(r"var\(|url\(|(?:none|currentColor|transparent|inherit)$", c, re.I))
            if fixed:
                warnings.append("%sdrawing %d has fixed colours (%s); use var(--ink), var(--accent)… so themes can recolour it" % (name, i, ", ".join(fixed[:5])))
    warnings += mixed_languages(book, sections)
    say = {"outside": (errors, 'text "%s" goes outside the drawing%s'), "nobox": (errors, "has no usable viewBox or is not valid SVG%s%s"),
           "small": (warnings, 'text "%s" is smaller than 12px (%s)'), "box": (warnings, 'text "%s" runs out of its box%s'), "overlap": (warnings, 'text "%s" lies over "%s"')}
    files = {s.digits: s.path.name for s in sections}
    try:
        measured = measure_drawings(book, sections, browser)
    except Fail as e:                                           # a check never depends on the browser
        browser, trouble = None, " ".join(str(e).split())
        measured = measure_drawings(book, sections, None)
    for digits, number, kind, words, extra in measured:
        bucket, text = say[kind]
        bucket.append("%s: drawing %d %s" % (files[digits], number, text % (words, extra)))
    if not browser:
        notes.append(trouble.rstrip(".") + ": drawings were only estimated, and PDFs are not required")
    glossary = Glossary(book, sections) if book["include"]["glossary"] and not some else None
    if glossary:
        warnings += glossary.notes + ['"%s" is explained differently in sections %s' % (t, ", ".join(d for d, _ in rows)) for t, rows in glossary.different]

    # is everything in out/ made from the files as they are now?
    made = [(book.out / s.stem, section_document(book, s, alone), "build " + s.digits, s) for s in sections]
    if glossary and not alone and (book.out / "glossary.html").exists():
        made.append((book.out / "glossary", glossary.document(), "glossary", None))
    if not some and (book.out / (book.slug() + ".html")).exists():
        made.append((book.out / book.slug(), book_document(book, sections, book_glossary(book, sections), {}), "book", None))
    whole = book.out / (book.slug() + ".pdf")
    covered = whole.exists() and have("pypdf") and any(c == "book" and pdf_mark(whole) == digest(text) for _, text, c, _ in made)
    single = [s.digits for path, _, _, s in made if s and not path.with_name(path.name + ".pdf").exists()]
    if browser and covered and single:
        notes.append("no separate PDF for section %s; the book PDF is up to date and has %s. To make %s too: run build"
                     % (", ".join(single), *(("it", "it") if len(single) == 1 else ("them all", "them"))))
    for path, text, command, section in made:
        page, pdf = path.with_name(path.name + ".html"), path.with_name(path.name + ".pdf")
        if not pdf.exists():
            if browser and section and not covered:
                errors.append("out/%s is not there yet: run %s" % (pdf.name, command))
            elif not browser and (not page.exists() or page.read_text(encoding="utf-8", errors="replace") != text):
                errors.append("out/%s is missing or out of date: run %s" % (page.name, command))
        elif not have("pypdf"):
            notes.append("PDFs were not checked, because the Python package pypdf is missing")
        elif pdf_mark(pdf) != digest(text):
            errors.append("out/%s is %s: run %s" % (pdf.name, "damaged" if pdf_mark(pdf) is False else "out of date", command))
        elif have("pypdfium2") and have("PIL"):
            try:
                fill = page_fill(book, pdf)
            except Exception:                                   # it opens, but its pages do not
                errors.append("out/%s is damaged: run %s" % (pdf.name, command))
                continue
            empty = [n for n, f in enumerate(fill, 1) if f < .15]
            if section:
                import pypdf
                places = destinations(pypdf.PdfReader(str(pdf)))
                short = sorted({places[i] - 1 for i in section.breaks() if i in places} - set(empty))
                hints += ["out/%s: page %d is only %d%% full, because the next page starts with a forced break; add to it, or remove that break" % (pdf.name, n, fill[n - 1] * 100)
                          for n in short if fill[n - 1] < .5]
            if empty:
                warnings.append("out/%s: nearly empty page%s %s" % (pdf.name, "s" * (len(empty) > 1), ", ".join(map(str, empty[:20]))))
    for kind, items in (("ERROR", errors), ("warning", warnings), ("hint", hints), ("note", notes)):
        for item in dict.fromkeys(items):
            print("%s: %s" % (kind, item))
    print("%d section%s checked: %d errors, %d warnings" % (len(sections), "s" * (len(sections) > 1), len(set(errors)), len(set(warnings))))
    return 1 if errors else 0


def page_list(text, total):
    pages = []
    for part in text.split(","):
        m = re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s*", part)
        if not m:
            raise Fail('--pages "%s" is not clear. Use 1-12 or 3,7,9-10.' % text)
        pages += range(int(m.group(1)), min(total, int(m.group(2) or m.group(1))) + 1)
    return [p for p in dict.fromkeys(pages) if 1 <= p <= total]


def page_name(pages):
    """[4,5,6,9] -> 004-006+009"""
    runs = []
    for p in pages:
        if runs and p == runs[-1][1] + 1:
            runs[-1][1] = p
        else:
            runs.append([p, p])
    return "+".join("%03d" % a if a == b else "%03d-%03d" % (a, b) for a, b in runs)


def cmd_preview(args):
    book = Book()
    need("pypdfium2", "PIL")
    import pypdfium2
    from PIL import Image, ImageDraw
    whole = book.out / (book.slug() + ".pdf")
    if args.what == "glossary":
        pdf, name = book.out / "glossary.pdf", "glossary"
    elif args.what == "book" or not args.what and whole.exists():
        pdf, name = whole, "book"
    else:
        path = book.sections([args.what] if args.what else [])[0]
        pdf, name = book.out / (path.stem + ".pdf"), path.stem.split("-")[0]
    if not pdf.exists():
        raise Fail("out/%s is not there yet. Run build or book first (a PDF needs a browser; see doctor)." % pdf.name)
    try:
        doc = pypdfium2.PdfDocument(str(pdf))
        total = len(doc)
    except (pypdfium2.PdfiumError, OSError):
        raise Fail("out/%s is damaged and cannot be read. Make it again with %s." % (pdf.name, name if name in ("book", "glossary") else "build " + name))
    pages = page_list(args.pages, total) if args.pages else list(range(1, min(total, 48) + 1))
    if not pages:
        raise Fail("out/%s has %d pages; none of those you asked for exist." % (pdf.name, total))
    for start in range(0, len(pages), 12):                      # 12 pages a sheet: still readable, and small enough to look at
        group, gap = pages[start:start + 12], 12
        columns = min(4, len(group))
        wide, images = min(900, 1960 // columns - gap), []
        for p in group:
            image = doc[p - 1].render(scale=wide / doc[p - 1].get_width()).to_pil().convert("RGB")
            ImageDraw.Draw(image).text((8, 6), str(p), fill="#d00000", font_size=22)
            images.append(image)
        wide, tall = max(i.width for i in images), max(i.height for i in images)
        sheet = Image.new("RGB", (columns * (wide + gap) + gap, math.ceil(len(images) / columns) * (tall + gap) + gap), "#777777")
        for k, image in enumerate(images):
            sheet.paste(image, (gap + k % columns * (wide + gap), gap + k // columns * (tall + gap)))
        target = book.out / ("preview-%s-p%s.png" % (name, page_name(group)))
        with beside(target) as temp:
            sheet.save(temp, "PNG")
        print("out/" + target.name)
    doc.close()
    if not args.pages and total > len(pages):
        print("Shown: pages 1 to %d of %d. Use --pages for others." % (len(pages), total))
    return 0


# Measured on one finished book: 31 sections, 1,314 pages, 3.9 million characters of Markdown and drawings.
PAGES_FULL, PAGES_SHORT, CHARS_PER_PAGE = (28, 56), (8, 12), 2970


def cmd_estimate(args):
    book = Book(must_exist=False)
    depth, n = args.depth or book["learner"]["depth"], args.sections
    if n < 1:
        raise Fail("--sections must be 1 or more.")
    low, high = PAGES_SHORT if depth == "short" else PAGES_FULL if n <= 5 else (34, 50)     # many sections average out

    def nice(number):
        return "{:,}".format(int(float("%.2g" % number)))
    factor = 1 if book.script == "latn" else 2                  # other scripts use more tokens for the same text
    print("%d %s section%s: about %s to %s pages." % (n, depth, "s" * (n > 1), nice(n * low), nice(n * high)))
    print("Writing it: roughly %s to %s output tokens." % (nice(n * low * CHARS_PER_PAGE / 3.8 * factor), nice(n * high * CHARS_PER_PAGE / 3.0 * factor)))
    print("Reading sources, checking facts and fixing come on top, and can use as much again or more.")
    print("Basis: one finished book of 31 sections and 1,314 pages, about 42 pages a section. A rough guide, not a price.")
    if factor > 1:
        print('Language "%s" is counted at about twice the tokens of English; that part is a guess.' % book["language"])
    return 0


def show_signals(labels):
    print("Words the tool looks for in your sections:")
    print("  **%s:** …   makes the large quote" % labels["keep"])
    print("  ### %s   starts the answers on a new page" % labels["answers"])
    print("  ## %s   is the table that feeds the glossary" % labels["terms"])
    print("  ## %s   is the same, for a single lesson" % labels["terms_lesson"])


def preset_names():
    """Names of the teaching presets: the built-in ones and the personal ones in ~/.from-zero/presets."""
    return sorted({p.stem for folder in (pathlib.Path(__file__).resolve().parents[1] / "assets/presets", HOME / "presets") for p in folder.glob("*.md")})


def cmd_init(args):
    folder = pathlib.Path(args.dir)
    if not args.title.strip():
        raise Fail("--title must not be empty.")
    if folder.exists() and not folder.is_dir():
        raise Fail("%s is a file, not a folder." % folder)
    settings, warnings, defaults = copy.deepcopy(DEFAULTS), [], HOME / "defaults.json"
    personal = read_json(defaults) if defaults.exists() else {}
    validate(personal, defaults.name, warnings)
    merge(settings, {k: v for k, v in personal.items() if k in DEFAULTS})
    ready, names = ", ".join(LABELS), preset_names()
    for source in (settings, vars(args)):                       # the personal defaults first, then what was typed
        odd = source["language"]
        if odd is not None and not re.fullmatch(r"[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})*", odd.strip()):
            source["language"] = None if source is not settings else DEFAULTS["language"]
            warnings.append('"%s" is not a language code, so "%s" is used. Ready to use: %s. Any other code, like ja, works with your own "labels".' % (odd, settings["language"], ready))
    settings.update({k: getattr(args, k).strip() for k in ("title", "language", "preset") if (getattr(args, k) or "").strip()})
    if args.preset is not None and not args.preset.strip() or settings["preset"] not in names:
        warnings.append('%s. Choose one of: %s. Your own presets go in ~/.from-zero/presets/NAME.md'
                        % ('there is no preset "%s"' % settings["preset"] if settings["preset"] not in names else 'the preset is empty, so "%s" is used' % settings["preset"], ", ".join(names)))
    if args.depth:
        settings["learner"]["depth"] = args.depth
    lang = base_language(settings["language"])
    if args.language or "direction" not in personal:
        settings["direction"] = "rtl" if lang in RTL else "ltr"
    if args.language and lang != base_language(personal.get("language", "en")):
        settings["labels"] = {}                                 # the personal words are in another language
    words = LABELS.get(lang, LABELS["en"])
    settings["labels"] = {**{k: words[k] for k in SIGNALS}, **settings["labels"]}
    if not settings["date"]:
        today = datetime.date.today()
        settings["date"] = today.strftime("%B %Y") if lang == "en" else today.strftime("%Y-%m")
    for w in warnings:
        print("  warning: " + w)
    (folder / "sections").mkdir(parents=True, exist_ok=True)
    (folder / "out").mkdir(exist_ok=True)
    for name, data in (("book.json", settings), ("progress.json", {"sections": {}, "weak": []})):
        if (folder / name).exists():
            print("%s is already there: left as it is" % (folder / name))
        else:
            write(folder / name, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            print("made %s" % (folder / name))
    if personal:
        print("used your personal defaults from ~/.from-zero/defaults.json")
    style, template = folder / "my-style.md", pathlib.Path(__file__).resolve().parents[1] / "assets/my-style.md"
    if style.exists():
        print("%s is already there: left as it is" % style)
    elif (HOME / "my-style.md").exists():
        print("your personal style ~/.from-zero/my-style.md is used; a my-style.md in this folder would win over it")
    elif template.is_file():
        write(style, template.read_text(encoding="utf-8"))
        print("made %s: write there how you like to be taught" % style)
    if lang not in LABELS:
        print('  warning: no built-in words for "%s", so English is used (built in: %s). Translate these under "labels" in book.json: %s' % (settings["language"], ready, ", ".join(LABELS["en"])))
    show_signals({**words, **settings["labels"]})
    print("Next: write %s, then run build from inside the folder." % (folder / "sections" / "01-first.md"))
    return 0


def check_progress(data):
    """Say which entry of progress.json is wrong. The file is never changed here."""
    def fits(entry, **kinds):
        return next((key for key, kind in kinds.items() if key in entry and not (isinstance(entry[key], kind) and entry[key] == entry[key])), None)
    for digits, entry in data["sections"].items():
        key = fits(entry, read=str, confidence=(int, float))
        if key:
            raise Fail('progress.json: section "%s" has a wrong "%s": %s. It must be %s. Nothing was changed.'
                       % (digits, key, json.dumps(entry[key], ensure_ascii=False)[:60], 'a date like "2026-12-27"' if key == "read" else "a number from 1 to 5"))
    for number, entry in enumerate(data["weak"], 1):
        key = next((k for k in ("section", "topic") if k not in entry), None) or fits(
            entry, section=(str, int), topic=str, note=(str, type(None)), wrong=int, unclear=int, last=str, fixed=bool)
        if key:
            raise Fail('progress.json: weak spot %d has a missing or wrong "%s". It must look like {"section":"01","topic":"yeast","note":"","wrong":1,"last":"2026-12-27","fixed":false}.'
                       ' Nothing was changed.' % (number, key))


def one_at_a_time(run):
    """Two runs that save progress take turns, from reading the file to writing it. Looking needs no turn."""
    @functools.wraps(run)
    def turn(args):
        if args.action in ("show", "next"):
            return run(args)
        with only_one(pathlib.Path.cwd() / ".progress.lock"):
            return run(args)
    return turn


@one_at_a_time
def cmd_progress(args):
    book = Book(must_exist=False)
    path, today = book.dir / "progress.json", datetime.date.today().isoformat()
    data = read_json(path) if path.exists() else {}
    done, weak = data.setdefault("sections", {}), data.setdefault("weak", [])
    if not (isinstance(done, dict) and isinstance(weak, list) and all(isinstance(x, dict) for x in [*weak, *done.values()])):
        raise Fail('progress.json must look like {"sections":{"01":{"read":"2026-12-27","confidence":3}},"weak":[]}.')
    check_progress(data)
    names = {}
    for p in sorted((book.dir / "sections").glob("[0-9][0-9]*-*.md")):
        try:
            title = front_matter(p, [])[0]["title"]
        except Fail:
            title = p.stem
        names[p.stem.split("-")[0]] = title
    if not names and not path.exists() and not (book.dir / "book.json").exists():
        raise Fail("This does not look like a book folder: %s" % book.dir)
    action, rest = args.action, args.rest
    hard = sorted((w for w in weak if not w.get("fixed")), key=lambda w: (-w.get("wrong", 1), str(w.get("last", ""))))

    def line(w):
        wrong = w.get("wrong", 1)
        why = ["wrong %d time%s" % (wrong, "s" * (wrong != 1))] * bool(wrong) + ["asked to hear it again"] * bool(w.get("unclear") or not wrong)
        return '%s "%s"%s (%s)' % (w.get("section"), w.get("topic"), ": " + w["note"] if w.get("note") else "", ", ".join(why))
    if action == "show":
        for d in names or done:
            e = done.get(d, {})
            print("%s  %s  (%s%s)" % (d, names.get(d, ""), "read " + str(e["read"]) if "read" in e else "not read yet", ", confidence %s of 5" % e["confidence"] if "confidence" in e else ""))
        print("%d of %d read" % (sum("read" in done.get(d, {}) for d in names), len(names)))
        print("\n".join(["", "Weak spots:"] + ["  section " + line(w) for w in hard]) if hard else "No open weak spots.")
        return 0
    if action == "next":
        unread = [d for d in names if "read" not in done.get(d, {})]
        shaky = [d for d in names if done.get(d, {}).get("confidence", 5) <= 2]
        if hard:
            print("Revisit first: section %s." % line(hard[0]))
        if shaky:
            print("Read again: section %s, %s (confidence %d of 5)." % (shaky[0], names[shaky[0]], done[shaky[0]]["confidence"]))
        if unread:
            print("Read next: section %s, %s." % (unread[0], names[unread[0]]))
        if not (hard or shaky or unread):
            print("Everything is read and no weak spots are open." if names else "There are no sections yet.")
        return 0
    if not rest:
        raise Fail("Say which section, for example: progress %s 01" % action)
    n = section_number(rest[0])
    digits = next((d for d in names if int(d) == n), None if names else "%02d" % n)
    if digits is None:
        raise Fail("No such section: %s. This book has: %s." % (rest[0], ", ".join(names)))
    topic = rest[1].strip() if len(rest) > 1 else ""
    item = next((w for w in weak if str(w.get("section")) == digits and str(w.get("topic", "")).casefold() == topic.casefold()), None)
    if action == "read":
        if topic and topic not in tuple("12345"):
            raise Fail("Confidence is a number from 1 (lost) to 5 (could teach it).")
        entry = done.setdefault(digits, {})
        entry["read"] = today
        if topic:
            entry["confidence"] = int(topic)
        said = ("Marked section %s as read%s." % (digits, ", confidence %s of 5" % topic if topic else ""))
    elif action in ("wrong", "unclear"):
        if not topic:
            raise Fail('Say which topic: progress %s %s "topic" "note"' % (action, digits))
        if not item:
            item = {"section": digits, "topic": topic, "note": "", "wrong": 0, "last": today, "fixed": False}
            weak.append(item)
        item.update({action: item.get(action, 0) + 1}, last=today, fixed=False)
        if len(rest) > 2:
            item["note"] = " ".join(rest[2:])
        said = "Saved: section %s." % line(item)
    else:
        if not item:
            raise Fail("No such weak spot. Open ones: %s" % ("; ".join('%s "%s"' % (w.get("section"), w.get("topic")) for w in hard) or "none"))
        item.update(fixed=True, last=today)
        said = 'Well done: "%s" is fixed.' % item["topic"]
    write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(said)
    return 0


SAMPLES = {"Latin": "Reading", "Devanagari": "पढ़ना", "Arabic": "قراءة", "Chinese": "学习", "Japanese": "まなぶ", "Korean": "공부"}


def cmd_doctor(args):
    good = True

    def line(ok, text, fix=""):
        nonlocal good
        good = good and bool(ok)
        print("%s  %s%s" % ("ok " if ok else "FIX", text, "\n     " + fix if fix and not ok else ""))
    line(sys.version_info >= (3, 10), "Python %d.%d" % sys.version_info[:2], "Install Python 3.10 or newer from python.org, or install uv, which brings its own.")
    if not good:                                                # nothing else can be tested, and packages would go to the wrong Python
        return 1
    for module, package in PACKAGES.items():
        line(have(module), "package " + package, "Run the tool with `uv run`, or: python3 -m pip install " + package)
    browser, book = None, Book(must_exist=False)
    try:
        browser = find_browser()
        line(browser, "browser for printing: %s" % (browser or "none found"), "Install Chrome, Edge, Brave or Chromium, or set FROM_ZERO_BROWSER to its full path. "
             "Without one you still get web pages that you can print yourself.")
        if browser:
            with tempfile.TemporaryDirectory(prefix="from-zero-") as temp:
                page = pathlib.Path(temp) / "test.html"
                page.write_text(document(book, "test", page_rules(book, "s00", ("#fff", "#000"), "test", "test"), '<section style="page:s00"><h2>Title</h2><h3>Label</h3>%s<code>code</code></section>'
                                         % "".join("<p>%s</p>" % t for t in SAMPLES.values())), encoding="utf-8")
                pdf = print_pdf(browser, page, pathlib.Path(temp) / "test.pdf")
                line(True, "test print")
                if have("pypdf"):
                    sheet = open_pdf(pdf, "The test print").pages[0]
                    text = unicodedata.normalize("NFKC", sheet.extract_text())
                    fonts = {re.sub(r"^[A-Z]{6}\+", "", str(f.get_object()["/BaseFont"])[1:]) for f in sheet["/Resources"]["/Font"].values() if "/BaseFont" in f.get_object()}
                    line(True, "fonts found: " + ", ".join(sorted(fonts)))
                    for name, sample in SAMPLES.items():
                        if not any(c in text for c in sample):
                            print("note  no font for %s letters; needed only for books in that script. Install the Noto fonts (fonts.google.com/noto)." % name)
    except Fail as e:
        line(False, str(e), "Correct FROM_ZERO_BROWSER if you set it, or update the browser, or set FROM_ZERO_BROWSER to another one.")
    if (book.dir / "book.json").exists():
        show_signals(book.labels)
    print("\nAll good." if good else "\nFix the lines marked FIX. The rest works.")
    return 0 if good else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="fromzero.py", description="Turns a folder of Markdown sections into premium PDFs. Run it from the book folder.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="CMD")

    def add(name, run, text):
        p = commands.add_parser(name, help=text, description=text)
        p.set_defaults(run=run)
        return p
    add("doctor", cmd_doctor, "check that everything needed is installed")
    p = add("init", cmd_init, "make a new book folder; never overwrites")
    p.add_argument("dir")
    p.add_argument("--title", required=True)
    p.add_argument("--language", help="language code, like en, hi, ar")
    p.add_argument("--preset", help="teaching style: exam, work, curious, child or your own")
    p.add_argument("--depth", choices=["short", "full"], help="one short lesson, or full sections")
    p = add("build", cmd_build, "print sections (all, or the numbers given)")
    p.add_argument("sections", nargs="*", metavar="NN")
    add("glossary", cmd_glossary, "make the glossary from all terms tables")
    add("book", cmd_book, "make one PDF of the whole book")
    p = add("check", cmd_check, "look for mistakes; exit code 1 when there are errors")
    p.add_argument("sections", nargs="*", metavar="NN", help="only these sections, and nothing about the rest of the book")
    p = add("preview", cmd_preview, "make pictures of the pages, to look at them")
    p.add_argument("what", nargs="?", metavar="NN|book|glossary")
    p.add_argument("--pages", help="for example 1-12 or 3,7")
    p = add("estimate", cmd_estimate, "rough size and token use before writing")
    p.add_argument("--sections", type=int, required=True)
    p.add_argument("--depth", choices=["short", "full"])
    p = add("progress", cmd_progress, "what was read, understood and got wrong")
    p.add_argument("action", nargs="?", default="show", choices=["show", "read", "wrong", "unclear", "fixed", "next"])
    p.add_argument("rest", nargs="*", metavar="NN, then confidence 1-5 or topic and note")
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except Fail as e:
        print("Error: %s" % e, file=sys.stderr)
        return 1
    except OSError as e:                                        # disk full, no rights, a file where a folder should be
        print("Error: %s%s." % ("%s: " % e.filename if e.filename else "", reason(e)), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
