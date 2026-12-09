"""Build two of Irving Kristol's Wall Street Journal columns (1997) for the site's reader, from the text of the
Journal's pages (welfare-state.txt, american-imperium.txt). The Journal's subheads are kept, in italics.

    python3 -I tools/sources/kristol/build_kristol.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

ARTICLES = {
    "kristol-welfare-states-spiritual-crisis": {
        "file": "welfare-state.txt",
        "subheads": ["Flowering of Pathologies", "Public and Communal"],
        "title": "The Welfare State’s Spiritual Crisis",
        "written": "published in The Wall Street Journal, February 3, 1997",
        "headnote": ("Kristol argues that beneath the welfare state’s financial and social crises lies a spiritual one: "
                     "by offering security in place of self-government, it turns the citizen into a subject, and its "
                     "privatized, secular culture leaves souls that no program can satisfy."),
    },
    "kristol-emerging-american-imperium": {
        "file": "american-imperium.txt",
        "subheads": ["Unilateral Guarantee", "Hollywood Missionaries"],
        "title": "The Emerging American Imperium",
        "written": "published in The Wall Street Journal, August 18, 1997",
        "headnote": ("Kristol on how the United States, with little planning and against its own traditions, came to "
                     "preside over an “imperium” of dependent allies in Europe, Latin America, and Southeast Asia, and "
                     "on how thin the moral substance of that imperium is."),
    },
}


def build(name, a):
    lines = [l.strip() for l in open(os.path.join(HERE, a["file"]), encoding="utf-8").read().split("\n")]
    body = [l for l in lines[3:] if l and l != "Gift unlocked article" and not l.startswith("Copyright ©")]
    paras = []
    for l in body:
        l = l.replace("--", "—")
        paras.append("_" + l + "_" if l in a["subheads"] else l)
    t = {
        "title": a["title"], "author": "Irving Kristol", "language": "English", "written": a["written"],
        "edition": "The Wall Street Journal",
        "rights": "© 1997 Dow Jones & Company, Inc. All rights reserved; republished.",
        "rightsShort": "© 1997 Dow Jones & Company, republished",
        "headnote": a["headnote"], "sourceName": "The Wall Street Journal", "downloads": True,
        "parts": [{"heading": a["title"], "chapters": [{"label": "", "paras": paras}]}],
    }
    cover = "images/covers/%s.webp" % name
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/kristol/build_kristol.py. (c) 1997 Dow Jones & Company, Inc.; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(name, len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")


if __name__ == "__main__":
    for n, a in ARTICLES.items(): build(n, a)
