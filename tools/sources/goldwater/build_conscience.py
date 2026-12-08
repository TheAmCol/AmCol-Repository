"""Build Barry Goldwater's The Conscience of a Conservative (Victor Publishing Company, 1960) for the site's reader.

Source: Project Gutenberg EBook #74319 (released August 27, 2024), from scans at HathiTrust, saved as pg74319.txt.
Public domain in the United States: Gutenberg posts it as unprotected (the 1960 copyright was not renewed).

- The page numbers set in brackets ([9] … [123]) are dropped; the three footnotes ([1]-[3]) become notes.
- The drop capitals ("Ihave", "Iagree") are mended; titles and case names are set in italics (lost in the plain text).
- Chapter Ten's section heads (in capitals) are set as italic headings.

    python3 -I tools/sources/goldwater/build_conscience.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

NUM = {"ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4", "FIVE": "5", "SIX": "6", "SEVEN": "7", "EIGHT": "8", "NINE": "9", "TEN": "10"}
ITALIC = [("A Democrat Looks At His Party", 1), ("A Republican Looks At His Party", 1), ("A Republican Looks at His Party", 1),
          ("Aristotle’s Politics", 1), ("Brown v. Board of Education", 1), ("United States v. Butler", 1), ("Wickard v. Filburn", 1),
          ("Chicago Tribune", 1), ("The New York Times, January 18, 1960", 1)]
FIX = [("Ihave been much concerned", "I have been much concerned"), ("Iagree with lobbyists", "I agree with lobbyists")]


def build():
    raw = open(os.path.join(HERE, "pg74319.txt"), encoding="utf-8").read()
    body = raw[raw.index("FOREWORD\n"): raw.index("FOOTNOTES:")]
    notes_txt = raw[raw.index("FOOTNOTES:") + 10: raw.index("Publisher icon.")]
    body = body[:body.index("Table of Contents")] + body[body.index("CHAPTER ONE"):]
    body = re.sub(r"\[(\d{2,3})\]", "", body)                      # page numbers
    body = re.sub(r"(?m)^\[\d+\]\s*$", "", body)
    parts, cur = [], None
    lines = [l.strip() for l in body.split("\n")]
    i = 0
    while i < len(lines):
        l = lines[i]
        if not l: i += 1; continue
        if l == "FOREWORD":
            cur = {"heading": "Foreword", "chapters": [{"label": "", "paras": []}]}; parts.append(cur); i += 1; continue
        m = re.fullmatch(r"CHAPTER (\w+)", l)
        if m:
            cur = {"heading": "Chapter " + NUM[m.group(1)], "sub": lines[i + 1], "chapters": [{"label": "", "paras": []}]}
            parts.append(cur); i += 2; continue
        if re.fullmatch(r"[A-Z“”’ ]{6,}", l):                        # a section head of Chapter Ten
            l = "_" + l.title().replace("“Exchange”", "“Exchange”").replace("’S", "’s").replace(" To ", " to ") + "_"
        for a, b in FIX: l = l.replace(a, b)
        for a, _ in ITALIC: l = l.replace(a, "_" + a + "_")
        cur["chapters"][0]["paras"].append(l); i += 1
    notes = []
    for m in re.finditer(r"\[(\d)\](.+)", notes_txt):
        notes.append({"label": "", "note": int(m.group(1)), "paras": [m.group(2).strip()]})
    parts.append({"heading": "Notes", "kind": "notes", "chapters": notes})
    blob = json.dumps(parts, ensure_ascii=False)
    assert re.findall(r"\[(\d+)\]", blob.split('"Notes"')[0]) == ["1", "2", "3"], re.findall(r"\[(\d+)\]", blob)
    t = {
        "title": "The Conscience of a Conservative",
        "author": "Barry Goldwater",
        "language": "English",
        "written": "first published March 1960",
        "edition": "Shepherdsville, Kentucky: Victor Publishing Company, 1960",
        "rights": "Public domain in the United States: the 1960 copyright was not renewed.",
        "headnote": "The book, drafted with L. Brent Bozell from Goldwater’s speeches and writings, that made the Arizona senator the voice of the conservative movement and helped carry him to the Republican nomination in 1964. The text follows Project Gutenberg’s transcription; its three footnotes are gathered at the end.",
        "source": "https://www.gutenberg.org/ebooks/74319",
        "sourceName": "Project Gutenberg",
        "cover": "images/covers/conscience-of-a-conservative.webp",
        "downloads": True,
        "parts": parts,
    }
    with open(os.path.join(ROOT, "texts", "conscience-of-a-conservative.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/goldwater/build_conscience.py from Project Gutenberg EBook #74319. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    paras = [p for x in parts[:-1] for p in x["chapters"][0]["paras"]]
    print(len(parts) - 1, "parts,", len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")
    print([p for p in paras if p.startswith("_")])


if __name__ == "__main__":
    build()
