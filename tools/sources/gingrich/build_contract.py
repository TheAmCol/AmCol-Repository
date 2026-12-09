"""Build texts/contract-with-america.js: Newt Gingrich's House speech of September 22, 1994,
introducing the Contract with America, from the excerpt in contract.pdf (a school reader's
reprint of the Congressional Record). The Congressional Record is a public-domain government
work; the reader's own headnote and study question are left out.

    python3 -I tools/sources/gingrich/build_contract.py
"""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

t = subprocess.run(["pdftotext", "-layout", os.path.join(HERE, "contract.pdf"), "-"], capture_output=True, text=True).stdout
t = t[t.index("   Mr. Speaker, I think at the beginning"):t.index("Source: ")]
lines = [l for l in t.split("\n")
         if not re.match(r"^\s*\d+\s*$", l) and "McDougal Littell" not in l and "A C ONTRACT WITH A MERICA" not in l]
paras, cur = [], []
for l in lines:
    if not l.strip(): continue
    if re.match(r"^   \S", l) and cur:                   # a new paragraph is indented three spaces
        paras.append(" ".join(cur)); cur = []
    cur.append(l.strip())
paras.append(" ".join(cur))
paras = [re.sub(r"\s+", " ", re.sub(r"(\w)- (\w)", r"\1-\2", p)).strip() for p in paras]
text = {
    "title": "Introducing the Contract with America",
    "subtitle": "The Capitol Steps Contract and Cynicism in Washington, DC",
    "author": "Newt Gingrich",
    "language": "English",
    "written": "speech in the House of Representatives, September 22, 1994",
    "edition": "Congressional Record, vol. 140, no. 134 (September 22, 1994); excerpt",
    "headnote": "House Minority Whip Gingrich of Georgia introduced the Contract with America on the House floor five days before more than 300 Republican candidates signed it on the Capitol steps, pledging to bring ten bills to a vote in the first hundred days of a Republican Congress. In November Republicans won both houses of Congress, taking the House for the first time in forty years. This is an excerpt; the ellipses mark omitted passages.",
    "source": "https://www.govinfo.gov/content/pkg/CREC-1994-09-22/html/CREC-1994-09-22-pt1-PgH44.htm",
    "sourceName": "Congressional Record",
    "downloads": True,
    "parts": [{"heading": "Introducing the Contract with America", "chapters": [{"label": "", "paras": paras}]}],
}
cover = "images/covers/contract-with-america.webp"
if os.path.exists(os.path.join(ROOT, cover)): text["cover"] = cover
with open(os.path.join(ROOT, "texts", "contract-with-america.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/gingrich/build_contract.py. Public-domain text (Congressional Record). */\n")
    f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")
for p in paras: print("  |", p[:90])
