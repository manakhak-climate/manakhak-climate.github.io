import pathlib

p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")
start = len(s)

OLD_RULE = ".team-hero h2{font-size:clamp(24px,3.4vw,40px)"
NEW_RULE = ".team-hero h2:not(.hero-big){font-size:clamp(24px,3.4vw,40px)"
assert s.count(OLD_RULE) == 1, "rule count %d" % s.count(OLD_RULE)
s = s.replace(OLD_RULE, NEW_RULE, 1)

OLD_TAG = '<h2 style="--i:1"><span>THE</span>'
NEW_TAG = '<h2 class="hero-big" style="--i:1"><span>THE</span>'
assert s.count(OLD_TAG) == 1, "tag count %d" % s.count(OLD_TAG)
s = s.replace(OLD_TAG, NEW_TAG, 1)

assert s.count(NEW_RULE) == 1 and s.count(NEW_TAG) == 1
p.write_text(s, encoding="utf-8")
print("ok: %d -> %d chars" % (start, len(s)))
