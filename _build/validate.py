"""Validate the built pages: well-formed HTML structure, lang/dir attributes,
internal links, and leftover English in translated pages.
Usage: python3 _build/validate.py"""
import os, re, sys, json
from html.parser import HTMLParser
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build import LANGS, PAGES, fname  # noqa: E402
from check_strings import residue  # noqa: E402

VOID = {"meta", "link", "br", "img", "hr", "input"}
BLOCK = {"p", "ul", "li", "h1", "h2", "nav", "details", "main", "div", "summary"}


class Strict(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.links, self.ids = [], [], [], set()
        self.html_attrs = None
        self.text_by_p = []
        self._cur = None

    def handle_starttag(self, tag, attrs):
        names = [a for a, _ in attrs]
        if len(names) != len(set(names)):
            self.errors.append(f"duplicate attribute in <{tag}>")
        a = dict(attrs)
        if tag == "html":
            self.html_attrs = a
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag in BLOCK and self.stack and self.stack[-1] == "p":
            self.errors.append(f"<{tag}> inside <p>")
        if tag in ("p", "li", "h1", "h2"):
            self._cur = []
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unexpected </{tag}>, open: {self.stack[-3:]}")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()
        if tag in ("p", "li", "h1", "h2") and self._cur is not None:
            self.text_by_p.append("".join(self._cur))
            self._cur = None

    def handle_data(self, data):
        if self._cur is not None and "nav" not in self.stack and "summary" not in self.stack:
            self._cur.append(data)


def main():
    problems = []
    files = [fname(p, c) for c, *_ in LANGS for p in PAGES]
    existing = set(os.listdir(ROOT))
    for f in files:
        code = next(c for c, *_ in LANGS if f in (fname(p, c) for p in PAGES))
        meta = next(l for l in LANGS if l[0] == code)
        path = os.path.join(ROOT, f)
        if not os.path.exists(path):
            problems.append(f"{f}: missing"); continue
        src = open(path, encoding="utf-8").read()
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", src):
            problems.append(f"{f}: control character")
        if not src.startswith("<!doctype html>"):
            problems.append(f"{f}: no doctype")
        p = Strict(); p.feed(src); p.close()
        if p.stack:
            problems.append(f"{f}: unclosed {p.stack}")
        problems += [f"{f}: {e}" for e in p.errors]
        ha = p.html_attrs or {}
        if ha.get("lang") != meta[1]:
            problems.append(f"{f}: lang={ha.get('lang')} expected {meta[1]}")
        if meta[3] != (ha.get("dir") == "rtl"):
            problems.append(f"{f}: dir={ha.get('dir')}")
        for t in ("<title>", "<main>", "<h1>"):
            if src.count(t) != 1:
                problems.append(f"{f}: {t} count {src.count(t)}")
        for href in p.links:
            u = urlsplit(href)
            if u.scheme in ("http", "https", "mailto"):
                continue
            target = u.path or "index.html"
            if target in ("./", ""):
                target = "index.html"
            if target not in existing:
                problems.append(f"{f}: broken link {href}")
        if code not in ("en", "tr"):
            for t in p.text_by_p:
                r = residue(t)
                if len(r) >= 2:
                    problems.append(f"{f}: English? {t[:80]!r} {r[:6]}")
        # the page must contain all 34 picker entries
        if src.count('hreflang="') < 2 * (len(LANGS) - 1):
            problems.append(f"{f}: picker incomplete")
    print(f"checked {len(files)} files, {len(problems)} problem(s)")
    for x in problems:
        print("  ", x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
