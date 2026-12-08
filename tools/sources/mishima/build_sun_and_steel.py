"""Build Yukio Mishima's Sun and Steel (translated by John Bester; Kodansha International, 1970) for the site's reader.

Source: an ebook PDF of the Kodansha trade paperback (2003) (sun-and-steel.pdf; not kept in the repository), read
with pdftotext -layout. Rights: (c) 1970 Yukio Mishima; English translation (c) 1970 Kodansha International;
republished on this site with the site owner's statement that permission has been given (8 December 2026).

- A line set in starts a paragraph; a word broken at a line end is joined (wordfreq decides whether its hyphen
  stays). The text is undivided except for the Epilogue and the poem "Icarus", set as verse.
- The few misreadings of the ebook's own OCR are corrected in FIX.

    python3 -I tools/sources/mishima/build_sun_and_steel.py
"""
import json, os, re, subprocess
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

FIX = [("tilings that are farthest", "things that are farthest"), ("constandy", "constantly"), ("greedilv", "greedily"),
       ("autumn..", "autumn."), (" ?", "?"), (" !", "!"), (" ;", ";"), (" :", ":")]


def join(a, b):
    if not a: return b
    m = re.search(r"([A-Za-z]+)-$", a); n = re.match(r"([A-Za-z]+)", b)
    if m and n:
        whole = (m.group(1) + n.group(1)).lower()
        if zipf_frequency(whole, "en") > 0 and not (zipf_frequency(m.group(1).lower(), "en") >= 3 and zipf_frequency(n.group(1).lower(), "en") >= 3 and zipf_frequency(whole, "en") < 2.5):
            return a[:-1] + b
        return a + b
    if a.endswith("—") or b.startswith("—"): return a + b
    return a + " " + b


def build():
    txt = subprocess.run(["pdftotext", "-layout", os.path.join(HERE, "sun-and-steel.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    lines = [l.replace("\f", "").rstrip() for l in txt.split("\n")]
    start = next(i for i, l in enumerate(lines) if l.startswith("Of late, I have come to sense"))
    epi = next(i for i, l in enumerate(lines) if l.strip() == "EPILOGUE—F104")
    ica = next(i for i, l in enumerate(lines) if l.strip() == "ICARUS")
    def paras(L):
        out, cur = [], ""
        for l in L:
            if not l.strip() or re.fullmatch(r"\s*\d+\s*", l): continue
            if l.startswith("  ") and cur: out.append(cur); cur = l.strip()
            else: cur = join(cur, l.strip())
        if cur: out.append(cur)
        return out
    def fix(x):
        x = x.replace("\u200b", "").replace("\u00ad", "")      # the ebook's invisible break marks
        for a, b in FIX: x = x.replace(a, b)
        return x
    body = [fix(p) for p in paras(lines[start:epi])]
    epilogue = [fix(p) for p in paras(lines[epi + 1:ica])]
    poem = [fix(l.strip()) for l in lines[ica + 1:] if l.strip() and not re.fullmatch(r"\s*\d+\s*", l)]
    parts = [
        {"heading": "Sun and Steel", "chapters": [{"label": "", "paras": body}]},
        {"heading": "Epilogue: F104", "chapters": [{"label": "", "paras": epilogue + ["_Icarus_", {"type": "verse", "lines": poem}]}]},
    ]
    t = {
        "title": "Sun and Steel",
        "subtitle": "Art, Action and Ritual Death",
        "author": "Yukio Mishima",
        "language": "Japanese",
        "translator": "John Bester",
        "written": "first published in Japanese as Taiyō to tetsu, 1968; in English, 1970",
        "edition": "Translated by John Bester; Tokyo: Kodansha International, 1970",
        "rights": "Copyright © 1970 by Yukio Mishima. English-language copyright © 1970 by Kodansha International Ltd. All rights reserved; republished.",
        "rightsShort": "© 1970 Yukio Mishima and Kodansha International, republished",
        "headnote": "Mishima’s account of how a bookish boy came to the language of the body, through the sun and the weights of the gymnasium, and of the ideal of action and death that follows from it; written two years before his death, with the epilogue “F104” and the poem “Icarus.”",
        "source": "https://archive.org/details/sunsteel0000mish_g1s2",
        "sourceName": "Internet Archive",
        "cover": "images/covers/sun-and-steel.webp",
        "downloads": True,
        "parts": parts,
    }
    with open(os.path.join(ROOT, "texts", "sun-and-steel.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/mishima/build_sun_and_steel.py. (c) 1970 Yukio Mishima; Kodansha International; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(body), "paragraphs,", len(epilogue), "in the epilogue,", len(poem), "lines of verse,",
          sum(len(p.split()) for p in body + epilogue) + sum(len(l.split()) for l in poem), "words")


if __name__ == "__main__":
    build()
