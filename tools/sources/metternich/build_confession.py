"""Build texts/confession-of-faith.js from the Hanover College excerpt of the Internet Modern History
Sourcebook text (Memoirs of Prince Metternich, trans. Mrs. Alexander Napier, Scribner, 1881, vol. 3).
The modern editorial introduction on that page is left out; only Metternich's text is used.

    python3 -I tools/sources/metternich/build_confession.py
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
raw = open(os.path.join(HERE, "confession-hanover.txt"), encoding="utf-8").read()
paras = []
for line in raw.splitlines():
    m = re.match(r"\s*\{\d+\}\s*(.*)", line)
    if not m:
        continue
    p = m.group(1).strip()
    p = re.sub(r"(\.\s?){3,4}|…\.?", "…", p)          # "....", ". . .", "…." all become one ellipsis
    p = p.replace("minds- the", "minds—the").replace(" - which", "—which").replace("word - presumption", "word—presumption")
    p = re.sub(r"\s+…", "…", p).replace("'", "’")
    paras.append(p)
assert len(paras) == 21, len(paras)
# paragraph 7 opens with a gap in the excerpt
paras[6] = "… " + paras[6].lstrip("… ")  # the excerpt opens mid-passage
text = {
    "title": "Political Confession of Faith",
    "subtitle": "Excerpts",
    "author": "Prince Klemens von Metternich",
    "language": "English (translated from the French)",
    "written": "1820",
    "edition": "Memoirs of Prince Metternich, 1815–1829, ed. Prince Richard Metternich, trans. Mrs. Alexander Napier (New York: Charles Scribner’s Sons, 1881), vol. 3, pp. 456–463, 469–471, 473–476",
    "source": "https://history.hanover.edu/courses/excerpts/111met.html",
    "sourceName": "Hanover College, from the Internet Modern History Sourcebook",
    "headnote": "A secret memorandum Metternich wrote for Tsar Alexander I in December 1820, during the Congress of Troppau, setting out the causes of the revolutionary spirit and what the monarchs of Europe should do against it. These are excerpts; gaps in the text are marked by ellipses.",
    "rights": "",
    "downloads": True,
    "parts": [{"heading": "Political Confession of Faith", "chapters": [{"label": "", "paras": paras}]}],
}
cov = "images/covers/confession-of-faith.webp"
if os.path.exists(os.path.join(ROOT, cov)):
    text["cover"] = cov
out = os.path.join(ROOT, "texts", "confession-of-faith.js")
with open(out, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/metternich/build_confession.py. Public domain. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print(out, len(paras))
