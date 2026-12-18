"""Build the Cat Jam 3D support, privacy and terms pages in every language.

Source text lives in _build/strings/<lang>.json (en.json is the master).
Run from anywhere:  python3 _build/build.py
Output goes to the repository root:
  en: index.html, privacy.html, terms.html   (these auto-redirect by browser language)
  others: index-<lang>.html, privacy-<lang>.html, terms-<lang>.html
GitHub Pages (Jekyll) ignores this _build folder.
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# code, html lang, native name, rtl
LANGS = [
    ("ar", "ar", "العربية", True),
    ("ca", "ca", "Català", False),
    ("cs", "cs", "Čeština", False),
    ("da", "da", "Dansk", False),
    ("de", "de", "Deutsch", False),
    ("el", "el", "Ελληνικά", False),
    ("en", "en", "English", False),
    ("es", "es", "Español", False),
    ("fi", "fi", "Suomi", False),
    ("fr", "fr", "Français", False),
    ("he", "he", "עברית", True),
    ("hi", "hi", "हिन्दी", False),
    ("hr", "hr", "Hrvatski", False),
    ("hu", "hu", "Magyar", False),
    ("id", "id", "Bahasa Indonesia", False),
    ("it", "it", "Italiano", False),
    ("ja", "ja", "日本語", False),
    ("ko", "ko", "한국어", False),
    ("ms", "ms", "Bahasa Melayu", False),
    ("nb", "nb", "Norsk bokmål", False),
    ("nl", "nl", "Nederlands", False),
    ("pl", "pl", "Polski", False),
    ("pt-BR", "pt-BR", "Português (Brasil)", False),
    ("ro", "ro", "Română", False),
    ("ru", "ru", "Русский", False),
    ("sk", "sk", "Slovenčina", False),
    ("sl", "sl", "Slovenščina", False),
    ("sv", "sv", "Svenska", False),
    ("th", "th", "ไทย", False),
    ("tr", "tr", "Türkçe", False),
    ("uk", "uk", "Українська", False),
    ("vi", "vi", "Tiếng Việt", False),
    ("zh-Hans", "zh-Hans", "简体中文", False),
    ("zh-Hant", "zh-Hant", "繁體中文", False),
]
CODES = [l[0] for l in LANGS]
PAGES = ("index", "privacy", "terms")
BASE_URL = "https://cakarsuapps.github.io/cat-jam/"


def fname(page, code):
    return f"{page}.html" if code == "en" else f"{page}-{code}.html"


def link(page, code):
    # English pages redirect by browser language, so links to them force English.
    if code == "en":
        return "./?lang=en" if page == "index" else f"{page}.html?lang=en"
    return fname(page, code)


CSS = """:root { --bg: #fff8ef; --text: #3a2e39; --muted: #7a6a78; --accent: #d9622b; --line: #f0dfcf; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #1b1619; --text: #f1e9ee; --muted: #b3a3ad; --accent: #ffa36e; --line: #352b31; }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; overflow-wrap: break-word; }
:lang(ja) { font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", "Yu Gothic", Meiryo, "Noto Sans JP", "Noto Sans CJK JP", sans-serif; }
:lang(ko) { font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", "Noto Sans CJK KR", sans-serif; }
:lang(zh-Hans) { font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC", sans-serif; }
:lang(zh-Hant) { font-family: -apple-system, BlinkMacSystemFont, "PingFang TC", "Microsoft JhengHei", "Noto Sans TC", "Noto Sans CJK TC", sans-serif; }
:lang(th) { font-family: -apple-system, BlinkMacSystemFont, Thonburi, "Leelawadee UI", Tahoma, "Noto Sans Thai", sans-serif; }
:lang(hi) { font-family: -apple-system, BlinkMacSystemFont, "Kohinoor Devanagari", "Devanagari Sangam MN", "Nirmala UI", Mangal, "Noto Sans Devanagari", sans-serif; }
:lang(ar) { font-family: -apple-system, BlinkMacSystemFont, "SF Arabic", "Geeza Pro", "Segoe UI", Tahoma, "Noto Sans Arabic", sans-serif; }
:lang(he) { font-family: -apple-system, BlinkMacSystemFont, "SF Hebrew", "Arial Hebrew", "Segoe UI", Arial, "Noto Sans Hebrew", sans-serif; }
main { max-width: 720px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 1.7rem; line-height: 1.25; margin: 0 0 4px; }
h2 { font-size: 1.15rem; margin: 2rem 0 0.5rem; padding-top: 1rem; border-top: 1px solid var(--line); }
.meta, .lang, .note { color: var(--muted); font-size: 0.9rem; }
.note { font-style: italic; }
:lang(ja) .note, :lang(ko) .note, :lang(zh-Hans) .note, :lang(zh-Hant) .note, :lang(th) .note, :lang(hi) .note, :lang(ar) .note, :lang(he) .note { font-style: normal; }
.lang { text-align: end; margin: 0 0 16px; }
.lang summary { cursor: pointer; display: inline-block; padding: 4px 12px; border: 1px solid var(--line); border-radius: 999px; list-style: none; }
.lang summary::-webkit-details-marker { display: none; }
.lang summary::after { content: " \\25BE"; }
.lang[open] summary::after { content: " \\25B4"; }
.lang ul { list-style: none; margin: 8px 0 0; padding: 10px 12px; border: 1px solid var(--line); border-radius: 12px; display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 4px 14px; line-height: 1.8; }
.lang li { margin: 0; }
a { color: var(--accent); }
main > ul { padding-inline-start: 1.2rem; padding-inline-end: 0; }"""


def redirect_script(page):
    """Only on the English pages: send the browser to its best language; ?lang=xx forces one."""
    codes = ",".join(f'"{c.lower()}":"{c}"' for c in CODES)
    return f"""<script>
(function () {{
  try {{
    var page = "{page}";
    var S = {{{codes}}};
    function pick(tag) {{
      var t = String(tag || "").toLowerCase().replace(/_/g, "-");
      if (!t) return null;
      if (S[t]) return S[t];
      var p = t.split("-")[0];
      if (p === "zh") return /-(hant|tw|hk|mo)(-|$)/.test(t) ? "zh-Hant" : "zh-Hans";
      if (p === "pt") return "pt-BR";
      if (p === "no" || p === "nn" || p === "nb") return "nb";
      if (p === "iw") return "he";
      if (p === "in") return "id";
      return S[p] || null;
    }}
    function go(code) {{
      if (code && code !== "en") location.replace(page + "-" + code + ".html" + location.hash);
    }}
    var m = /[?&]lang=([^&#]*)/i.exec(location.search);
    if (m) {{
      var forced = pick(decodeURIComponent(m[1]));
      if (forced) {{ go(forced); return; }}
    }}
    var langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
    for (var i = 0; i < langs.length; i++) {{
      var c = pick(langs[i]);
      if (c) {{ go(c); return; }}
    }}
  }} catch (e) {{}}
}})();
</script>"""


def picker(page, code, s):
    me = next(l for l in LANGS if l[0] == code)
    items = []
    for c, hl, name, rtl in LANGS:
        d = ' dir="rtl"' if rtl else ""
        if c == code:
            items.append(f'<li><strong lang="{hl}"{d} aria-current="page">{name}</strong></li>')
        else:
            items.append(f'<li><a href="{link(page, c)}" hreflang="{hl}" lang="{hl}"{d}>{name}</a></li>')
    return (f'<details class="lang"><summary>{s["ui.language"]}: <span lang="{me[1]}">{me[2]}</span></summary>\n'
            f'<nav aria-label="{html.escape(s["ui.language"])}"><ul>\n' + "\n".join(items) + "\n</ul></nav>\n</details>")


def fill(text, code):
    return text.replace("{privacy}", link("privacy", code)).replace("{terms}", link("terms", code))


def body_blocks(page, code, s, templates):
    out = []
    if page == "index":
        out += ["<h1>Cat Jam 3D</h1>",
                f"<p>{s['index.tagline']}</p>",
                f"<p>{fill(s['index.links'], code)}</p>",
                "",
                f"<h2>{s['index.support']}</h2>",
                f"<p>{s['index.contact']}</p>",
                f'<p class="meta">{s["index.meta"]}</p>']
        return out
    in_ul = False
    for tag, attr, key in templates[page]:
        if tag == "li" and not in_ul:
            out.append("<ul>"); in_ul = True
        if tag != "li" and in_ul:
            out.append("</ul>"); in_ul = False
        if tag == "h2":
            out.append("")
        a = f" {attr}" if attr else ""
        ind = "  " if tag == "li" else ""
        out.append(f"{ind}<{tag}{a}>{fill(s[key], code)}</{tag}>")
        if key.endswith(".date") and code != "en":
            out.append(f'<p class="note">{s["ui.note"]}</p>')
    if in_ul:
        out.append("</ul>")
    return out


def page_title(page, s):
    if page == "index":
        return "Cat Jam 3D"
    return html.unescape(s[f"{page}.title"])


def render(page, code, s, templates):
    me = next(l for l in LANGS if l[0] == code)
    dir_attr = ' dir="rtl"' if me[3] else ""
    alts = "\n".join(f'<link rel="alternate" hreflang="{hl}" href="{BASE_URL}{fname(page, c) if not (page == "index" and c == "en") else ""}">'
                     for c, hl, _, _ in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{BASE_URL}{"" if page == "index" else fname(page, "en")}">'
    head = [
        "<!doctype html>",
        f'<html lang="{me[1]}"{dir_attr}>',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{html.escape(page_title(page, s), quote=False)}</title>",
    ]
    if code == "en":
        head.append(redirect_script(page))
    head += [alts, "<style>", CSS, "</style>", "</head>", "<body>", "<main>", picker(page, code, s)]
    return "\n".join(head + body_blocks(page, code, s, templates) + ["</main>", "</body>", "</html>", ""])


def main():
    templates = json.load(open(os.path.join(HERE, "templates.json"), encoding="utf-8"))
    import sys
    for code in (sys.argv[1:] or CODES):
        s = json.load(open(os.path.join(HERE, "strings", f"{code}.json"), encoding="utf-8"))
        for page in PAGES:
            with open(os.path.join(ROOT, fname(page, code)), "w", encoding="utf-8") as f:
                f.write(render(page, code, s, templates))
    print(f"built {len(sys.argv[1:] or CODES) * len(PAGES)} pages")


if __name__ == "__main__":
    main()
