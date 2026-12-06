"""Build the downloadable editions of a full text: PDF, EPUB and plain text.

    python3 tools/build_downloads.py analects

Reads texts/<id>.js (and its cover, if it has one) and writes
    downloads/<id>.pdf    a small book (5.5 x 8.5 in) with cover, contents and bookmarks
    downloads/<id>.epub   for e-readers (needs pandoc)
    downloads/<id>.txt    plain text
Run it again whenever the text changes.
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
tid = sys.argv[1]
src = open(os.path.join(SITE, "texts", tid + ".js"), encoding="utf-8").read()
T = json.loads(src[src.index("window.TEXT = ") + len("window.TEXT = "):].rstrip().rstrip(";"))
OUT = os.path.join(SITE, "downloads"); os.makedirs(OUT, exist_ok=True)

def byline():
    s = T["author"]
    if T.get("translator"): s += ", translated by " + T["translator"]
    return s
def source_note():
    bits = []
    if T.get("translator"):
        bits.append("Translated by " + T["translator"] + (", " + T["edition"] if T.get("edition") else "") + ".")
    bits.append("Public domain.")
    bits.append("Prepared by The American Collar Conservative Compendium" + (" from the Project Gutenberg text: " + T["source"] if T.get("source") else "."))
    return " ".join(bits)
def part_title(p): return p["heading"] + (": " + p["sub"] if p.get("sub") else "")

# ---------- plain text ----------
def build_txt():
    L = [T["title"].upper(), byline(), ""]
    L += [source_note().replace("*", ""), "", ""]
    for p in T["parts"]:
        L += [part_title(p).upper(), ""]
        for c in p["chapters"]:
            if c.get("label"): L += ["Chapter " + c["label"], ""]
            for para in c["paras"]: L += [para, ""]
        L.append("")
    path = os.path.join(OUT, tid + ".txt")
    open(path, "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return path

def cover_jpg():
    if not T.get("cover"): return None
    tmp = os.path.join(tempfile.gettempdir(), tid + "-cover.jpg")
    Image.open(os.path.join(SITE, T["cover"])).convert("RGB").save(tmp, quality=90)
    return tmp

# ---------- EPUB (pandoc) ----------
def md_escape(s):
    s = re.sub(r"^(\d+)\.", r"\1\\.", s)            # "1. The Master said" is not a list
    return s.replace("*", "\\*").replace("_", "\\_")
def build_epub():
    with tempfile.TemporaryDirectory() as d:
        md = ["---", "title: " + json.dumps(T["title"]), "creator:", "- role: author", "  text: " + json.dumps(T["author"])]
        if T.get("translator"): md += ["- role: translator", "  text: " + json.dumps(T["translator"])]
        md += ["lang: en", "rights: Public domain", "publisher: The American Collar Conservative Compendium",
               "description: " + json.dumps(source_note().replace("*", "")), "---", ""]
        md += ["# About this edition {.unnumbered}", "", source_note(), ""]
        for p in T["parts"]:
            md += ["# " + part_title(p), ""]
            for c in p["chapters"]:
                if c.get("label"): md += ["## Chapter " + c["label"], ""]
                for para in c["paras"]: md += [md_escape(para), ""]
        open(os.path.join(d, "book.md"), "w", encoding="utf-8").write("\n".join(md))
        css = os.path.join(d, "book.css")
        open(css, "w").write("""
@font-face { font-family: "Libre Caslon Text"; src: url("../fonts/CaslonText.ttf"); }
@font-face { font-family: "Libre Caslon Text"; font-style: italic; src: url("../fonts/CaslonText-Italic.ttf"); }
@font-face { font-family: "Libre Caslon Display"; src: url("../fonts/CaslonDisplay.ttf"); }
body { font-family: "Libre Caslon Text", Georgia, serif; line-height: 1.55; }
h1 { font-family: "Libre Caslon Display", Georgia, serif; font-weight: normal; font-size: 1.9em; margin: 2em 0 1em; }
h2 { font-size: .95em; font-weight: normal; font-style: italic; margin: 1.6em 0 .4em; }
p { margin: 0 0 .7em; text-indent: 0; }
""")
        path = os.path.join(OUT, tid + ".epub")
        cmd = ["pandoc", "book.md", "-o", path, "--toc", "--toc-depth=1", "--split-level=1", "--css", css]
        for f in ("CaslonText.ttf", "CaslonText-Italic.ttf", "CaslonDisplay.ttf"):
            cmd += ["--epub-embed-font", os.path.join(HERE, "fonts", f)]
        cov = cover_jpg()
        if cov: cmd += ["--epub-cover-image", cov]
        subprocess.run(cmd, cwd=d, check=True)
    return path

# ---------- PDF (reportlab) ----------
def build_pdf():
    from reportlab.lib.pagesizes import inch
    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                    PageBreak, NextPageTemplate, Flowable, KeepTogether)
    from reportlab.platypus.tableofcontents import TableOfContents
    from reportlab.lib.fonts import addMapping
    from xml.sax.saxutils import escape

    fd = os.path.join(HERE, "fonts")
    for name, f in (("Caslon", "CaslonText.ttf"), ("Caslon-Italic", "CaslonText-Italic.ttf"),
                    ("Caslon-Bold", "CaslonText-Bold.ttf"), ("CaslonDisplay", "CaslonDisplay.ttf"), ("Sans", "PublicSans.ttf")):
        pdfmetrics.registerFont(TTFont(name, os.path.join(fd, f)))
    addMapping("Caslon", 0, 0, "Caslon"); addMapping("Caslon", 0, 1, "Caslon-Italic"); addMapping("Caslon", 1, 0, "Caslon-Bold"); addMapping("Caslon", 1, 1, "Caslon-Bold")
    INK, MUTED, RULE = HexColor("#2A1E16"), HexColor("#6F5D4E"), HexColor("#D9CBB4")
    PW, PH = 5.5 * inch, 8.5 * inch
    body = ParagraphStyle("body", fontName="Caslon", fontSize=10.5, leading=15.2, textColor=INK, spaceAfter=5)
    ch = ParagraphStyle("ch", fontName="Caslon-Italic", fontSize=9.5, leading=13, textColor=MUTED, spaceBefore=9, spaceAfter=3)
    part = ParagraphStyle("part", fontName="CaslonDisplay", fontSize=26, leading=30, textColor=INK, spaceAfter=4)
    sub = ParagraphStyle("sub", fontName="Caslon-Italic", fontSize=12, leading=16, textColor=MUTED, spaceAfter=22)
    ttl = ParagraphStyle("ttl", fontName="CaslonDisplay", fontSize=34, leading=38, textColor=INK, alignment=TA_CENTER, spaceAfter=10)
    ctr = ParagraphStyle("ctr", parent=body, alignment=TA_CENTER, fontSize=12, leading=17)
    note = ParagraphStyle("note", parent=body, fontSize=8.5, leading=12, textColor=MUTED, alignment=TA_CENTER)

    class Part(Paragraph):
        def __init__(self, text, key):
            super().__init__(text, part); self.key = key
    class Doc(BaseDocTemplate):
        def afterFlowable(self, f):
            if isinstance(f, Part):
                self.notify("TOCEntry", (0, f.getPlainText(), self.page, f.key))
                self.canv.bookmarkPage(f.key); self.canv.addOutlineEntry(f.getPlainText(), f.key, level=0)

    def footer(c, d):
        c.saveState(); c.setFont("Caslon", 8.5); c.setFillColor(MUTED)
        c.drawCentredString(PW / 2, 0.45 * inch, str(d.page)); c.setFont("Caslon-Italic", 8)
        c.drawCentredString(PW / 2, PH - 0.5 * inch, T["title"]); c.restoreState()

    path = os.path.join(OUT, tid + ".pdf")
    doc = Doc(path, pagesize=(PW, PH), title=T["title"], author=T["author"],
              subject=source_note().replace("*", ""), creator="The American Collar Conservative Compendium")
    m = 0.72 * inch
    frame = Frame(m, 0.8 * inch, PW - 2 * m, PH - 1.75 * inch, id="f")
    full = Frame(0, 0, PW, PH, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="full")
    cov = cover_jpg()
    def cover_page(c, d):
        if cov: w = PH * 2 / 3; c.drawImage(cov, (PW - w) / 2, 0, w, PH)  # fill the page, trimming the sides
    doc.addPageTemplates([PageTemplate("cover", [full], onPage=cover_page), PageTemplate("plain", [frame]), PageTemplate("text", [frame], onPage=footer)])

    story = []
    if cov: story += [Spacer(1, 1), NextPageTemplate("plain"), PageBreak()]
    else: story += [NextPageTemplate("plain")]
    story += [Spacer(1, 1.6 * inch), Paragraph(escape(T["title"]), ttl), Paragraph(escape(T["author"]), ctr)]
    if T.get("translator"): story.append(Paragraph("<i>translated by " + escape(T["translator"]) + "</i>", ctr))
    story += [Spacer(1, 2.4 * inch), Paragraph(re.sub(r"\*([^*]+)\*", r"<i>\1</i>", escape(source_note())), note), PageBreak()]
    toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t", fontName="Caslon", fontSize=10, leading=15, textColor=INK)]
    story += [Paragraph("Contents", part), Spacer(1, 10), toc, NextPageTemplate("text"), PageBreak()]
    for i, p in enumerate(T["parts"]):
        story.append(Part(escape(p["heading"]), "p%d" % i))
        story.append(Paragraph(escape(p.get("sub") or ""), sub))
        for c in p["chapters"]:
            paras = [Paragraph(escape(x), body) for x in c["paras"]]
            if c.get("label"): story.append(KeepTogether([Paragraph("Chapter " + c["label"], ch)] + paras[:1])); story += paras[1:]
            else: story += paras
        if i < len(T["parts"]) - 1: story.append(PageBreak())
    doc.multiBuild(story)
    return path

for f in (build_txt(), build_epub(), build_pdf()):
    print("wrote", os.path.relpath(f, SITE), round(os.path.getsize(f) / 1024), "KB")
