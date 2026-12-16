import pathlib
import re

OLD_TITLE = "<title>\u0645\u0646\u0627\u062e\u0643</title>"
NEW_TITLE = "<title>\u0645\u0646\u0627\u062e\u0643 | \u0637\u0642\u0633 \u0662\u0667 \u0645\u062d\u0627\u0641\u0638\u0629 \u0645\u0635\u0631\u064a\u0629 \u0648\u062a\u063a\u064a\u0651\u0631 \u0627\u0644\u0645\u0646\u0627\u062e</title>"
OLD_DESC = '<meta name="description" content="\u0645\u0646\u0627\u062e\u0643 | Climate Tech - \u0645\u0646\u0635\u0629 \u062a\u0641\u0627\u0639\u0644\u064a\u0629 \u0639\u0646 \u0627\u0644\u0645\u0646\u0627\u062e \u0641\u064a \u0645\u0635\u0631">'
NEW_DESC = '<meta name="description" content="\u0627\u0639\u0631\u0641 \u0637\u0642\u0633 \u0623\u064a \u0645\u062d\u0627\u0641\u0638\u0629 \u0641\u064a \u0645\u0635\u0631\u060c \u062c\u0631\u0651\u0628 \u0645\u062d\u0627\u0643\u0627\u0629 \u0627\u0644\u062a\u063a\u064a\u0631 \u0627\u0644\u0645\u0646\u0627\u062e\u064a\u060c \u0648\u0627\u062d\u0633\u0628 \u0628\u0635\u0645\u062a\u0643 \u0627\u0644\u0643\u0631\u0628\u0648\u0646\u064a\u0629 \u0641\u064a \u062f\u0642\u064a\u0642\u0629.">'
CANON = '<link rel="canonical" href="https://manakhak-climate.github.io/">'

CSS_EDITS = [
    (".phero h1{", ".phero h1,.phero h2{"),
    (".team-hero h1 span{", ".team-hero h1 span,.team-hero h2 span{"),
    (".team-hero h1 .w2{", ".team-hero h1 .w2,.team-hero h2 .w2{"),
    (".team-hero h1{", ".team-hero h1,.team-hero h2{"),
]

p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")
start_len = len(s)

assert s.count(OLD_TITLE) == 1, "title count %d" % s.count(OLD_TITLE)
s = s.replace(OLD_TITLE, NEW_TITLE, 1)

assert s.count(OLD_DESC) == 1, "desc count %d" % s.count(OLD_DESC)
s = s.replace(OLD_DESC, NEW_DESC, 1)

if 'rel="canonical"' not in s:
    s = s.replace(NEW_DESC, NEW_DESC + CANON, 1)
assert s.count('rel="canonical"') == 1, "canonical count"

for old, new in CSS_EDITS:
    assert s.count(old) == 1, "css selector count for %s: %d" % (old, s.count(old))
    s = s.replace(old, new, 1)

opens = [m.start() for m in re.finditer(r"<h1(?=[\s>])", s)]
closes = [m.start() for m in re.finditer(r"</h1>", s)]
assert len(opens) == 6, "h1 opens %d" % len(opens)
assert len(closes) == 6, "h1 closes %d" % len(closes)
assert closes[0] > opens[0] and opens[1] > closes[0], "h1 nesting unexpected"

edits = []
for pos in opens[1:]:
    edits.append((pos, 3, "<h2"))
for pos in closes[1:]:
    edits.append((pos, 5, "</h2>"))
for pos, ln, new in sorted(edits, reverse=True):
    s = s[:pos] + new + s[pos + ln:]

assert len(re.findall(r"<h1(?=[\s>])", s)) == 1, "h1 open not 1"
assert s.count("</h1>") == 1, "h1 close not 1"
assert len(re.findall(r"<h2(?=[\s>])", s)) == 22, "h2 opens %d" % len(re.findall(r"<h2(?=[\s>])", s))
assert s.count("</h2>") == 22, "h2 closes %d" % s.count("</h2>")
assert NEW_TITLE in s and NEW_DESC in s and CANON in s

pathlib.Path("index.html").write_text(s, encoding="utf-8")

pathlib.Path("sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    "  <url><loc>https://manakhak-climate.github.io/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>\n"
    "</urlset>\n",
    encoding="utf-8",
)
pathlib.Path("robots.txt").write_text(
    "User-agent: *\nAllow: /\n\nSitemap: https://manakhak-climate.github.io/sitemap.xml\n",
    encoding="utf-8",
)

print("index.html: %d -> %d chars" % (start_len, len(s)))
print("h1: 1, h2: %d, canonical: 1, sitemap.xml + robots.txt written" % len(re.findall(r"<h2(?=[\s>])", s)))
