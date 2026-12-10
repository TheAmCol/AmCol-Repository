"""Build texts/but-im-a-conservative.js from the text of The Atlantic's online archive
(tools/sources/viereck/but-im-a-conservative-atlantic.txt, copied from the page).
The page furniture (share buttons, links to other stories) is dropped and the scan's slips are corrected.

    python3 -I tools/sources/viereck/build_but_im_a_conservative.py
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
lines = [l.strip() for l in open(os.path.join(HERE, "but-im-a-conservative-atlantic.txt"), encoding="utf-8").read().splitlines()]

JUNK = {"Share", "Saved Stories", "Save", "Magazine Cover image", "View This Story as a PDF", "Open", "Recommended Reading",
        "View More", "Explore the April 1940 Issue", "By Peter Viereck", "April 1940 Issue"}
JUNK_STARTS = ("See this story as it appeared", "Check out more from this issue")
# the "Recommended Reading" box: links to unrelated stories, between two known lines
start = lines.index("Recommended Reading"); end = next(i for i in range(start, len(lines)) if lines[i].startswith("Even during the height"))
lines = lines[:start] + lines[end:]
body = [l for l in lines[3:] if l and l not in JUNK and not l.startswith(JUNK_STARTS)]   # skip title and the editors' pull quote

FIX = [  # slips in the online scan
    ("cornmunazi", "communazi"), ("Society, as 1 would", "Society, as I would"), ("teach a child to, read", "teach a child to read"),
    ("'What matters more, however", "What matters more, however"), ("Only so can we learn, the decent", "Only so can we learn the decent"),
    ("energy and, change", "energy and change"), ("economic interests yes, even their economic interests- and", "economic interests—yes, even their economic interests—and"),
    ("Chamber.. lain umbrella", "Chamberlain umbrella"), ("also-to those", "also to those"), ("wheat crop - much", "wheat crop—much"),
    ("'National Socialists' whether", "'National Socialists,' whether"),
]
def curly(p):
    p = re.sub(r'(^|[\s(—\[])"', r"\1“", p).replace('"', "”")
    p = re.sub(r"(\w)'(\w)", r"\1’\2", p)                     # apostrophes
    p = re.sub(r"(^|[\s(—\[“])'", r"\1‘", p)                   # opening single quotes
    return p.replace("'", "’")

chapters, cur, title = [], [], ""
i = 0
while i < len(body):
    l = body[i]
    if l in ("II", "III", "IV", "V"):
        chapters.append({"label": "", "title": title, "paras": cur} if title else {"label": "", "paras": cur}); cur, title = [], l
    else:
        if l.endswith(",") and i + 1 < len(body) and body[i + 1][0].islower():   # a paragraph split across a page break
            l = l + " " + body[i + 1]; i += 1
        for a, b in FIX: l = l.replace(a, b)
        cur.append(curly(l))
    i += 1
chapters.append({"label": "", "title": title, "paras": cur})
# the epigraph: Thucydides, set as two lines
ep = chapters[0]["paras"]; assert ep[1].startswith("—Thucydides"), ep[:2]
chapters[0]["paras"] = [{"type": "verse", "lines": [ep[0], ep[1]]}] + ep[2:]
# the Nation manifesto Viereck quotes, set apart as a quotation
for c in chapters:
    for k, p in enumerate(c["paras"]):
        if isinstance(p, str) and p.startswith("Reactionaries … ") or (isinstance(p, str) and p.startswith("Reactionaries ...")):
            c["paras"][k] = "“" + p.replace("...", "…") + "”"
text = {
    "title": "But—I’m a Conservative!",
    "author": "Peter Viereck",
    "language": "English",
    "written": "published in The Atlantic Monthly, April 1940",
    "edition": "*The Atlantic Monthly*, vol. 165, no. 4 (April 1940)",
    "rights": "© 1940 The Atlantic Monthly Company. All rights reserved; republished.",
    "rightsShort": "© 1940 The Atlantic Monthly Company, republished",
    "headnote": "Written at twenty-three, after the Hitler-Stalin pact, when The Atlantic’s editors asked Viereck for the meaning of young liberalism and he answered with this. The text follows The Atlantic’s online archive; its scanning slips are corrected.",
    "source": "https://www.theatlantic.com/magazine/archive/1940/04/but-im-a-conservative/304434/",
    "sourceName": "The Atlantic",
    "downloads": True,
    "parts": [{"heading": "But—I’m a Conservative!", "chapters": chapters}],
}
cov = "images/covers/but-im-a-conservative.webp"
if os.path.exists(os.path.join(ROOT, cov)):
    text["cover"] = cov
with open(os.path.join(ROOT, "texts", "but-im-a-conservative.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/viereck/build_but_im_a_conservative.py. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print([ (c.get("title"), len(c["paras"])) for c in chapters ])
