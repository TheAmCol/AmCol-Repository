"""Add version tags to the site's own files so browsers fetch fresh copies after an update.

Rewrites local script, stylesheet and image links in every .html file to end in ?v=<content hash>,
and sets ASSET_VERSION in contributors.js from the painted portraits. Run before each commit:

    python3 tools/stamp_versions.py
"""
import hashlib, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent

def digest(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()[:8]

# 1. Portraits referenced from contributors.js, and the full texts in texts/
painted = sorted((ROOT / "images" / "painted").glob("*.webp")) + sorted((ROOT / "texts").glob("*.js"))
h = hashlib.sha1()
for f in painted:
    h.update(f.name.encode()); h.update(f.read_bytes())
contrib = ROOT / "contributors.js"
text = contrib.read_text()
text = re.sub(r'window\.ASSET_VERSION = "[^"]*";', f'window.ASSET_VERSION = "{h.hexdigest()[:8]}";', text)
contrib.write_text(text)

# 2. Links in the HTML pages (contributors.js is hashed after its update above)
link = re.compile(r'((?:src|href)=")((?!https?:|//|#|mailto:)[^"?#]+\.(?:js|css|webp|jpg|png|svg))(\?v=[0-9a-f]+)?(")')
for page in sorted(ROOT.glob("*.html")):
    html = page.read_text()
    def stamp(m):
        target = ROOT / m.group(2)
        if not target.exists():
            return m.group(0)
        return f"{m.group(1)}{m.group(2)}?v={digest(target)}{m.group(4)}"
    new = link.sub(stamp, html)
    if new != html:
        page.write_text(new)
        print("stamped", page.name)
