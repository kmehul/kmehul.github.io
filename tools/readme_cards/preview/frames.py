"""The two kinds of page the preview shows: a design's website and its GitHub README, each as one self-contained document.

{{THEME}}, {{START}} and {{FONTS}} are filled in when a page is opened (by app.html, or by make.py for the pictures).
"""
import base64
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "out"
sys.path.insert(0, str(HERE.parent))
from kit import BA, FONTS, SITE  # noqa: E402

DESIGNS = {"linear": "Linear", "editorial": "Editorial", "vercel": "Vercel"}
LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
FACES = {  # file: family, style, weights the site asks Google Fonts for
    "inter": ("Inter", "normal", "300 700"), "geist": ("Geist", "normal", "300 700"), "geistmono": ("Geist Mono", "normal", "400 500"),
    "franklin": ("Libre Franklin", "normal", "400 700"), "newsreader": ("Newsreader", "normal", "300 700"), "newsreader-i": ("Newsreader", "italic", "300 600")}
USES = {"linear": ["inter"], "editorial": ["newsreader", "newsreader-i", "franklin"], "vercel": ["geist", "geistmono"]}
ORDER = ["top", "about", "experience", "citibike", "charts", "drain", "imdb", "food", "tracker", "skills", "education", "contact"]

BRIDGE = """<script>
(function (d, P) {
  var root = d.documentElement, order = %s, quiet = 0;
  function theme(t) { root.dataset.theme = t; root.style.colorScheme = t; d.dispatchEvent(new CustomEvent('theme', { detail: t })); }
  function tell(m) { if (parent !== window) parent.postMessage(m, '*'); }
  function top(e) { var y = 0; while (e) { y += e.offsetTop; e = e.offsetParent; } return y; }  // where a block sits once its fade-in has settled
  function marks() {
    var m = order.map(function (id) { var e = d.getElementById(id) || d.querySelectorAll('.finding')[{ charts: 0, drain: 1 }[id]]; return e && { id: id, y: id === 'top' ? 0 : top(e) }; }).filter(Boolean);
    m.push({ id: '', y: root.scrollHeight }); return m;
  }
  function where() { var m = marks(), y = scrollY + 90, i = 0; while (i < m.length - 2 && m[i + 1].y <= y + 2) i++; return { id: m[i].id, k: Math.min(1, Math.max(0, y - m[i].y) / (m[i + 1].y - m[i].y || 1)) }; }
  function go(p, smooth) {
    var m = marks(), want = order.indexOf(p.id), i = 0;
    m.forEach(function (a, n) { if (a.id && order.indexOf(a.id) <= want) i = n; });
    var y = p.id === 'top' && !p.k ? 0 : m[i].y + (m[i].id === p.id ? p.k || 0 : 0) * (m[i + 1].y - m[i].y) - (p.k == null ? 76 : 90);
    scrollTo({ top: Math.max(0, y), behavior: smooth ? 'smooth' : 'instant' });
  }
  theme(P.theme);
  addEventListener('message', function (e) { if (e.source !== parent || !e.data) return; if (e.data.theme) theme(e.data.theme); if (e.data.go) go(e.data.go, true); });
  addEventListener('scroll', function () { if (quiet) return; quiet = setTimeout(function () { quiet = 0; tell({ at: where() }); }, 120); }, { passive: true });
  addEventListener('keydown', function (e) { if ((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) tell({ key: e.key }); });
  addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); var s = d.getElementById('form-status'); if (s) s.textContent = 'This is a preview, so nothing was sent.'; }, true);
  addEventListener('load', function () { d.fonts.ready.then(function () { if (P.at && (P.at.id !== 'top' || P.at.k)) go(P.at); tell({ ready: true }); }); });
})(document, {"theme": "{{THEME}}", "at": {{START}}});
</script>""" % json.dumps(ORDER)


def font_css(design):
    face = lambda f, fam, style, w: f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{base64.b64encode((FONTS / (f + '.woff2')).read_bytes()).decode()}) format('woff2');unicode-range:{LATIN}}}"
    return "".join(face(f, *FACES[f]) for f in USES[design])


def once(rx, new, s, n=1):
    s, k = re.subn(rx, lambda m: new, s, flags=re.S)
    assert k == n, (rx, k)
    return s


def website(design):
    s = (SITE / "designs" / f"{design}.html").read_text()
    s = re.sub(r'\n  <link rel="(?:preconnect|canonical|icon)"[^>]*>|\n  <link rel="stylesheet" href="https://fonts[^>]*>|\n  <meta (?:property="og:|name="(?:twitter:|robots|color-scheme))[^>]*>', "", s)
    s = once(r'  <script>\(function \(d, m\).*?</script>', BRIDGE + "\n  <style>{{FONTS}}</style>", s)
    s = re.sub(r'<link rel="stylesheet" href="\.\./(css/[\w-]+\.css)[^"]*">', lambda m: "<style>\n" + (SITE / m[1]).read_text() + "</style>", s)
    s = re.sub(r'<script src="\.\./(js/[\w-]+\.js)[^"]*"></script>', lambda m: "<script>\n" + (SITE / m[1]).read_text() + "</script>", s)
    s = once(r'<a class="preview-badge".*?</a>\n?', "", s)
    s = once(r'(?<=<html lang="en") data-design="(?:linear|editorial|vercel)"(?: data-theme="\w+")?', f' data-design="{design}" data-theme="{{{{THEME}}}}"', s)
    s = re.sub(r'href="\.\./KumarMehul_Resume\.pdf" download', 'href="https://kmehul.github.io/KumarMehul_Resume.pdf" target="_blank" rel="noopener"', s)
    left = re.findall(r'(?:src|href)="(?!https://|mailto:|#)[^"]*"|url\((?!data:|#|[\'"]?data:)[^)]*\)|<link[^>]*>', re.sub(r"<script.*?</script>", "", s, flags=re.S))
    assert not left, left[:5]
    return s


README_CSS = """
:root { --page: #fff; --ink: #1f2328; --line: #d1d9e0; }
:root[data-theme=dark] { --page: #0d1117; --ink: #f0f6fc; --line: #3d444d; }
body { margin: 0; background: var(--page); color: var(--ink); font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
main { box-sizing: border-box; max-width: 896px; margin: 24px auto; padding: 16px 24px 8px; border: 1px solid var(--line); border-radius: 6px; }
.file { margin: 0 0 16px; font: 12px/18px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
p { margin: 0 0 16px; } p[align] { text-align: center; } img { max-width: 100%; vertical-align: middle; } .card { width: 100%; }
@media (max-width: 600px) { main { margin: 0; padding: 16px; border: 0; } }
"""
README_JS = """
(function (d) {
  var cards = {{CARDS}}, fonts = {{CARDFONTS}}, phone = matchMedia('(max-width: 600px)');
  function draw() {
    var t = d.documentElement.dataset.theme;
    d.querySelectorAll('img[data-c]').forEach(function (i) {
      var c = i.dataset.c, s = cards[(phone.matches && i.className ? 'm/' : '') + c + '-' + t];
      i.src = 'data:image/svg+xml,' + encodeURIComponent(s.replace('/*FONTS*/', function () { return fonts; }));
    });
  }
  draw(); d.addEventListener('theme', draw); phone.addEventListener('change', draw);
})(document);
"""
LINKS = {"linkedin": "https://linkedin.com/in/kmehul992", "portfolio": "https://kmehul.github.io", "email": "mailto:kumar-mehul_1@outlook.com"}


def readme(design):
    """The README's own order, wording of the picture descriptions and links, read from the profile repo's README."""
    src = (Path(BA.__file__).resolve().parent.parent / "README.md").read_text()
    out, seen = [], {}
    names = {"header": "top", "toolkit": "skills"}
    for block in re.findall(r"<p(?: align=\"center\")?>.*?</p>", src, re.S):
        links = re.findall(r'<a href="([^"]+)">.*?<img alt="([^"]*)" src="assets/btn-(\w+)-light\.svg"', block, re.S)
        if links:
            last = "top" in seen and "education" in seen
            out.append(f'<p align="center"{" id=contact" if last else ""}>' + " &nbsp; ".join(f'<a href="{u}" target="_blank" rel="noopener"><img alt="{a}" data-c="btn-{b}" height="40"></a>' for u, a, b in links) + "</p>")
            continue
        alt, name = re.search(r'<img alt="([^"]*)" src="assets/(\w+)-light\.svg" width="100%"', block).groups()
        ident = names.get(name, name)
        seen[ident] = 1
        out.append(f'<p id="{ident}"><img class="card" alt="{alt}" data-c="{name}"></p>')
    assert len(seen) == 9, seen
    return (f'<!DOCTYPE html>\n<html lang="en" data-theme="{{{{THEME}}}}">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>README, {DESIGNS[design]}</title>\n{BRIDGE}\n<style>{README_CSS}</style>\n</head>\n<body>\n<main>\n<p class="file">kmehul/README.md</p>\n'
            + "\n".join(out) + f"\n</main>\n<script>{README_JS}</script>\n</body>\n</html>\n")


def cards(design):
    d = CARDS / design
    return {str(f.relative_to(d))[:-4]: f.read_text() for f in sorted(d.rglob("*.svg"))}, (d / "fonts.css").read_text()


def fill(page, theme, start=None, fonts="", svgs=None, card_fonts=""):
    """One finished document, the same way app.html puts it together."""
    js = lambda v: json.dumps(v).replace("<", "\\u003c")
    for k, v in (("{{CARDS}}", js(svgs or {})), ("{{CARDFONTS}}", js(card_fonts)), ("{{FONTS}}", fonts), ("{{START}}", js(start)), ("{{THEME}}", theme)):
        page = page.replace(k, v)
    return page


if __name__ == "__main__":  # every page as a file, for the pictures
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for d in DESIGNS:
        svgs, cf = cards(d)
        for t in ("light", "dark"):
            (out / f"{d}-site-{t}.html").write_text(fill(website(d), t, fonts=font_css(d)))
            (out / f"{d}-readme-{t}.html").write_text(fill(readme(d), t, svgs=svgs, card_fonts=cf))
    print(*(f"{f.name} {f.stat().st_size // 1024} KB" for f in sorted(out.glob("*.html"))), sep="\n")
