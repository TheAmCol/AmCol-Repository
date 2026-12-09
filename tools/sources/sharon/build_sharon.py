"""Build texts/sharon-statement.js from sharon-statement.txt (the text as Young America's Foundation publishes it).

    python3 -I tools/sources/sharon/build_sharon.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
paras = [p.strip() for p in open(os.path.join(HERE, "sharon-statement.txt"), encoding="utf-8").read().split("\n\n") if p.strip()]
t = {
    "title": "The Sharon Statement",
    "author": "M. Stanton Evans",
    "language": "English",
    "written": "adopted by Young Americans for Freedom at Sharon, Connecticut, September 11, 1960",
    "edition": "Text as published by Young America’s Foundation",
    "rights": "",
    "headnote": "Drafted by M. Stanton Evans, then a twenty-six-year-old journalist at the Indianapolis News, and adopted by about one hundred young conservatives who met at Great Elm, the Buckley family home in Sharon, Connecticut, on September 11, 1960, to found Young Americans for Freedom. William F. Buckley Jr. hosted the gathering. The statement became YAF’s founding creed and is often called one of the foundational documents of the modern conservative movement.",
    "source": "https://yaf.org/news/the-sharon-statement-a-timeless-declaration-of-conservative-principles/",
    "sourceName": "Young America’s Foundation",
    "downloads": True,
    "parts": [{"heading": "The Sharon Statement", "chapters": [{"label": "", "paras": paras}]}],
}
cover = "images/covers/sharon-statement.webp"
if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
with open(os.path.join(ROOT, "texts", "sharon-statement.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/sharon/build_sharon.py. */\n")
    f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
print(len(paras), "paragraphs")
