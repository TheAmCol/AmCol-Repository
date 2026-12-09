"""Build James Fitzjames Stephen's Liberty, Equality, Fraternity (2nd ed., 1874; public domain) for the site's
reader, from Liberty Fund's Online Library of Liberty PDF of their 1993 edition, ed. Stuart D. Warner (lef.pdf; not
committed), read as word boxes (pdftotext -bbox-layout -> lef.bbox.html; not committed).

Only Stephen's text is kept: the dedication (Preface to the First Edition), the seven chapters, the Note on
Utilitarianism, and the Preface to the Second Edition (placed after the text, as in that edition), with his own notes
(marked by asterisks in Liberty Fund's text). Left out: the editor's foreword, note, bibliography, and numbered
notes, his bracketed references to Mill's works, and his other bracketed insertions; Stephen's own insertions, which
that edition sets in braces, are restored to square brackets. Each PDF text block is a paragraph; a block at the top
of a page continues the last one when that one ran to the right margin or the new one starts in lower case.

    python3 -I tools/sources/stephen/build_stephen.py
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NAME = "liberty-equality-fraternity"

EPIGRAPH = [
    {"type": "verse", "lines": ["ἡδύ τι θαρσαλέαις", "τὸν μακρὸν τείνειν βίον ἐλπίσι, φαναῖς",
                                "θυμὸν ἀλδαίνουσαν εὐφροσύναις·", "φρίσσω δέ σε δερκομένα",
                                "μυρίοις μόχθοις διακναιόμενον.", "Ζῆνα γὰρ οὐ τρομέων",
                                "ἐν ἰδίᾳ γνώμῃ σέβει", "θνατοὺς ἄγαν, Προμηθεῦ."]},
    "—_Prom. Vinct._ 535–542",
    {"type": "verse", "lines": ["Sweet is the life that lengthens,", "While joyous hope still strengthens,",
                                "And glad, bright thought sustain;", "But shuddering I behold thee,",
                                "The sorrows that enfold thee", "And all thine endless pain.", "For Zeus thou has despised;",
                                "Thy fearless heart misprized", "All that his vengeance can,", "The wayward will obeying,",
                                "Excess of honour paying,", "Prometheus, unto man."]},
    "—_Prometheus Bound_, translated by G. M. Cookson",
]
FURNITURE = re.compile(r"^(Online Library of Liberty:.*|PLL v6\.0.*|\d{1,3}|http://oll\.libertyfund\.org.*|\[Back to Table of Contents\])$")
MILL_REF = re.compile(r"\s*\[(?:[\dxvi]+(?:[–-][\dxvi]+)?(?:/[\dxvi]+(?:[–-][\dxvi]+)?)? ?(?:L|SW|U)[;,]? ?)+\]")


def blocks():
    s = open(os.path.join(HERE, "lef.bbox.html"), encoding="utf-8").read()
    out = []
    for pi, (_w, _h, body) in enumerate(re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', s, re.S)):
        first = True
        for blk in re.findall(r"<block [^>]*>(.*?)</block>", body, re.S):
            ls = re.findall(r'<line xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)" yMax="[\d.]+">(.*?)</line>', blk, re.S)
            texts = [html.unescape(" ".join(re.findall(r">([^<]*)</word>", l[2]))) for l in ls]
            t = " ".join(texts).strip()
            if not t or FURNITURE.match(t): continue
            out.append({"page": pi, "t": t, "x1": float(ls[-1][1]), "top": first, "lines": texts})
            first = False
    return out


def join(a, b):
    if re.search(r"[A-Za-z]-$", a) and re.match(r"[a-z]", b): return a[:-1] + b
    return a + " " + b


def clean(t):
    t = t.replace("‡", "")
    for a, b in (("I Am, My Dear Strachey,", "I am, my dear Strachey,"),
                 ("Your Sincere Friend And Late Colleague,", "Your sincere friend and late colleague,")):
        t = t.replace(a, b)
    t = MILL_REF.sub("", t)
    t = re.sub(r"\s*\[pp?\. [^\]]*\]", "", t)
    t = re.sub(r"\s*\[(?:sic|Chapter [IVXL]+|Aurelius)\]\s*", lambda m: " " if m.group(0).startswith(" ") and m.group(0).endswith(" ") else (" " if m.group(0).endswith(" ") else ""), t)
    t = re.sub(r"(?<=[A-Za-z.,;:’”)])(\d{1,2})(?=[\s.,;:’”)]|$)", "", t)     # the editor's note figures
    t = re.sub(r"\s*\[(?!\d+\])[^\]]*\]", "", t)          # all other brackets are the editor's
    t = re.sub(r"\{([^}]*)\}", r"[\1]", t)
    t = re.sub(r"\s{2,}", " ", t).replace(" ,", ",").strip()
    return t


def main():
    B = blocks()
    i0 = next(i for i, b in enumerate(B) if b["t"] == "PREFACE TO THE FIRST EDITION")
    i1 = next(i for i, b in enumerate(B) if b["t"] == "Subject") - 1       # the index follows the last preface
    n0 = next(i for i, b in enumerate(B) if b["t"].startswith("[1.]For more on the role of the Stephen family"))
    # all the endnotes, in order; Stephen's are the [*] ones after the editor's own (the first [*] is his)
    notes, cur = [], None
    for b in B[n0:]:
        m = re.match(r"\[(\*|\d+\.)\]\s*(.*)", b["t"])
        if m: notes.append([m.group(1), m.group(2)])
        elif notes: notes[-1][1] = join(notes[-1][1], b["t"])
    stephen = [t for k, t in notes if k == "*"][1:]      # (the last four repeat earlier notes: a fault of the PDF)

    sections, para, prev = [], None, None
    HEADS = {"PREFACE TO THE FIRST EDITION", "NOTE ON UTILITARIANISM", "PREFACE TO THE SECOND EDITION"}
    k = i0
    while k < i1:
        b = B[k]; t = b["t"]
        if t in HEADS or re.fullmatch(r"CHAPTER [A-Z]+", t):
            if para: sections[-1]["paras"].append(para)
            para = None
            title = None
            if t.startswith("CHAPTER"): title = B[k + 1]["t"]; k += 1
            sections.append({"head": t, "title": title, "paras": []}); k += 1; prev = None; continue
        cont = prev is not None and b["top"] and (prev["x1"] > 480 or re.match(r"[a-z]", t))
        if cont and para: para = join(para, t)
        else:
            if para: sections[-1]["paras"].append(para)
            para = t
        prev = b; k += 1
    if para: sections[-1]["paras"].append(para)

    # Stephen's notes: each asterisk in the text, in order, is the next of his notes
    n, out_notes = 0, {}
    for s in sections:
        ps = []
        for p in s["paras"]:
            def star(mm):
                nonlocal n
                if n < len(stephen):
                    n += 1; out_notes[n] = stephen[n - 1]; return "[%d]" % n
                return mm.group(0)
            ps.append(clean(re.sub(r"\*", star, p)))
        s["paras"] = ps
    print("Stephen's notes:", len(stephen), "markers:", n)

    def tc(h):
        small = {"of", "the", "in", "and", "on", "to", "its", "between"}
        w = h.lower().split()
        return " ".join(x if (i and x in small) else x.capitalize() for i, x in enumerate(w))
    parts = [{"heading": "Epigraph", "kind": "front", "chapters": [{"label": "", "paras": EPIGRAPH}]}]
    for s in sections:
        if s["head"].startswith("CHAPTER"):
            parts.append({"heading": tc(s["head"]), "sub": tc(s["title"]), "chapters": [{"label": "", "paras": s["paras"]}]})
        else:
            kind = {"kind": "front"} if "FIRST" in s["head"] else {}
            parts.append(dict({"heading": tc(s["head"]), "chapters": [{"label": "", "paras": s["paras"]}]}, **kind))
    parts.append({"heading": "Notes", "kind": "notes",
                  "chapters": [{"label": "", "note": k, "paras": [clean(v)]} for k, v in sorted(out_notes.items())]})
    t = {"title": "Liberty, Equality, Fraternity", "author": "James Fitzjames Stephen", "language": "English",
         "written": "published 1873; second edition 1874",
         "edition": "London: Smith, Elder, & Co., 2nd ed., 1874; the text of the Liberty Fund edition, ed. Stuart D. Warner (1993)",
         "rights": "", "source": "https://oll.libertyfund.org/titles/stephen-liberty-equality-fraternity-lf-ed",
         "sourceName": "Online Library of Liberty",
         "headnote": ("Stephen’s reply to John Stuart Mill’s On Liberty, The Subjection of Women, and Utilitarianism, "
                      "planned in India and written on his voyage home. Against the creed of “the Religion of "
                      "Humanity,” he argues that liberty depends on the restraints of law and morality, that equality "
                      "beyond equality under law is a delusion, and that indiscriminate fraternity is neither possible "
                      "nor desirable. Only Stephen’s text and notes are given here; the editor’s apparatus is left out."),
         "downloads": True, "parts": parts}
    cover = "images/covers/%s.webp" % NAME
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", NAME + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/stephen/build_stephen.py. Public domain (Stephen's text, 1874). */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(sections), "sections,", sum(len(s["paras"]) for s in sections), "paragraphs")


if __name__ == "__main__":
    main()
