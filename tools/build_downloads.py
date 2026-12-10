"""Build the downloadable editions of a full text: PDF, EPUB and plain text.

    python3 tools/build_downloads.py analects
    python3 tools/build_downloads.py reflections

Reads texts/<id>.js (and its cover, if it has one) and writes
    downloads/<id>.pdf    a small book (5.5 x 8.5 in) with cover, contents, bookmarks and linked notes
    downloads/<id>.epub   for e-readers, with notes as linked footnotes (needs pandoc)
    downloads/<id>.txt    plain text
Run it again whenever the text or cover changes.

Text conventions (as in texts/*.js): paragraphs are strings, or {"type": "verse",
"lines": [...]} or {"type": "table", "text": ...} or {"type": "figure", "src": ..., "alt": ...}; _underscores_ mark italics; [12]
marks note 12, kept in a part with "kind": "notes".
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
tid = sys.argv[1]
src = open(os.path.join(SITE, "texts", tid + ".js"), encoding="utf-8").read()
T = json.loads(src[src.index("window.TEXT = ") + len("window.TEXT = "):].rstrip().rstrip(";"))
OUT = os.path.join(SITE, "downloads"); os.makedirs(OUT, exist_ok=True)
MAIN = [p for p in T["parts"] if p.get("kind") != "notes"]
NOTES = next((p for p in T["parts"] if p.get("kind") == "notes"), None)
SITE_NAME = "The American Collar Conservative Compendium"

def plain(s): return s.replace("*", "")          # *stars* mark a book title in the metadata
def byline():
    return T["author"] + (", translated by " + T["translator"] if T.get("translator") else "")
def source_note():
    bits = []
    if T.get("translator"):
        bits.append("Translated by " + T["translator"] + (", " + T["edition"] if T.get("edition") else "") + ".")
    elif T.get("edition"):
        bits.append(T["edition"] + ".")
    bits.append(T.get("rights") or "Public domain.")
    if T.get("headnote"): bits.append(T["headnote"])
    name = T.get("sourceName") or ("Project Gutenberg" if "gutenberg.org" in T.get("source", "") else "")
    bits.append("Prepared by " + SITE_NAME + (" from the " + name + " text: " + T["source"] if T.get("source") and name else "."))
    return " ".join(bits)
def part_title(p): return p["heading"] + (": " + p["sub"] if p.get("sub") else "")
def deitalic(s): return s.replace("_", "")
def cap(s): return s[0].upper() + s[1:]

# ---------- plain text ----------
def txt_block(b, first_note=None):
    if isinstance(b, str):
        return ("[%d] " % first_note if first_note else "") + deitalic(b)
    if b["type"] == "verse":
        return ("[%d]\n" % first_note if first_note else "") + "\n".join("    " + deitalic(l) for l in b["lines"])
    if b["type"] == "figure": return "[Figure: %s]" % b.get("alt", "")
    return ("[%d]\n" % first_note if first_note else "") + b["text"]
def build_txt():
    L = [T["title"].upper()]
    if T.get("subtitle"): L.append(cap(T["subtitle"]))
    L += [byline(), "", plain(source_note()), "", ""]
    for p in T["parts"]:
        L += [part_title(p).upper(), ""]
        for c in p["chapters"]:
            if c.get("title") or c.get("label"): L += [c.get("title") or "Chapter " + c["label"], ""]
            for k, b in enumerate(c["paras"]):
                L += [txt_block(b, c.get("note") if k == 0 else None), ""]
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
def md_inline(s):
    s = s.replace("\\", "\\\\").replace("*", "\\*").replace("`", "\\`").replace("<", "\\<")
    s = s.replace("[", "\\[").replace("]", "\\]")
    s = re.sub(r"\\\[(\d+)\\\]", r"[^\1]", s)                 # note markers become footnotes
    s = re.sub(r"_([^_]+)_", r"*\1*", s).replace("_", "\\_")  # italics
    s = re.sub(r"^(\d+)\.", r"\1\\.", s)                      # "1. The Master said" is not a list
    s = re.sub(r"^([#>+\-|])", r"\\\1", s)
    return s
def md_block(b, indent=""):
    if isinstance(b, str): return indent + md_inline(b)
    if b["type"] == "verse": return "\n".join(indent + "| " + md_inline(l) for l in b["lines"])
    if b["type"] == "figure": return indent + "![%s](%s)" % (md_inline(b.get("alt", "")), os.path.join(SITE, b["src"]))
    return "\n".join(indent + l for l in (["```"] + b["text"].split("\n") + ["```"]))
def build_epub():
    with tempfile.TemporaryDirectory() as d:
        md = ["---", "title: " + json.dumps(T["title"])]
        if T.get("subtitle"): md.append("subtitle: " + json.dumps(cap(T["subtitle"])))
        md += ["creator:", "- role: author", "  text: " + json.dumps(T["author"])]
        if T.get("translator"): md += ["- role: translator", "  text: " + json.dumps(T["translator"])]
        md += ["lang: en", "rights: " + json.dumps(T.get("rights") or "Public domain"), "publisher: " + SITE_NAME,
               "description: " + json.dumps(plain(source_note())), "---", ""]
        about = md_inline(source_note()).replace("\\*", "*")
        md += ["# About this edition {.unnumbered}", "", about, ""]
        for p in MAIN:
            md += ["# " + md_inline(part_title(p)), ""]
            for c in p["chapters"]:
                if c.get("title") or c.get("label"): md += ["## " + (c.get("title") or "Chapter " + c["label"]), ""]
                for b in c["paras"]: md += [md_block(b), ""]
        if NOTES:
            for c in NOTES["chapters"]:
                blocks = [md_block(b, "    ") for b in c["paras"]]
                md += ["[^%d]: " % c["note"] + blocks[0].lstrip(), ""]
                for x in blocks[1:]: md += [x, ""]
        open(os.path.join(d, "book.md"), "w", encoding="utf-8").write("\n".join(md))
        css = os.path.join(d, "book.css")
        open(css, "w").write("""
@font-face { font-family: "Libre Caslon Text"; src: url("../fonts/CaslonText.ttf"); }
@font-face { font-family: "Libre Caslon Text"; font-style: italic; src: url("../fonts/CaslonText-Italic.ttf"); }
@font-face { font-family: "Libre Caslon Display"; src: url("../fonts/CaslonDisplay.ttf"); }
body { font-family: "Libre Caslon Text", Georgia, serif; line-height: 1.55; }
h1 { font-family: "Libre Caslon Display", Georgia, serif; font-weight: normal; font-size: 1.7em; margin: 2em 0 1em; }
h2 { font-size: .95em; font-weight: normal; font-style: italic; margin: 1.6em 0 .4em; }
p { margin: 0 0 .7em; text-indent: 0; }
.line-block { margin: 1em 0 1em 1.5em; }
pre { font-size: .62em; white-space: pre; overflow-x: auto; }
a.footnote-ref { text-decoration: none; }
""")
        path = os.path.join(OUT, tid + ".epub")
        cmd = ["pandoc", "book.md", "-f", "markdown-smart", "-o", path, "--toc", "--toc-depth=1", "--split-level=1", "--css", css]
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
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Preformatted,
                                    PageBreak, NextPageTemplate, KeepTogether)
    from reportlab.platypus.tableofcontents import TableOfContents
    from reportlab.lib.fonts import addMapping
    from xml.sax.saxutils import escape

    fd = os.path.join(HERE, "fonts")
    for name, f in (("Caslon", "CaslonText.ttf"), ("Caslon-Italic", "CaslonText-Italic.ttf"),
                    ("Caslon-Bold", "CaslonText-Bold.ttf"), ("CaslonDisplay", "CaslonDisplay.ttf"), ("Sans", "PublicSans.ttf")):
        pdfmetrics.registerFont(TTFont(name, os.path.join(fd, f)))
    pdfmetrics.registerFont(TTFont("Greek", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))   # Caslon has no Greek
    # Caslon has no Chinese either: a small font of just the characters this text uses (tools/cjk_subset.py)
    CJK_RE = r"([\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+)"
    han = set(re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", json.dumps(T, ensure_ascii=False)))
    if han:
        import tempfile, sys as _s; _s.path.insert(0, HERE)
        from cjk_subset import cjk_font
        pdfmetrics.registerFont(TTFont("CJK", cjk_font("".join(han), os.path.join(tempfile.mkdtemp(), "cjk.ttf"))))
    addMapping("Caslon", 0, 0, "Caslon"); addMapping("Caslon", 0, 1, "Caslon-Italic"); addMapping("Caslon", 1, 0, "Caslon-Bold"); addMapping("Caslon", 1, 1, "Caslon-Bold")
    INK, MUTED = HexColor("#2A1E16"), HexColor("#6F5D4E")
    PW, PH = 5.5 * inch, 8.5 * inch
    body = ParagraphStyle("body", fontName="Caslon", fontSize=10.5, leading=15.2, textColor=INK, spaceAfter=5)
    verse = ParagraphStyle("verse", parent=body, leftIndent=22, spaceBefore=4, spaceAfter=9)
    table = ParagraphStyle("table", fontName="Courier", fontSize=5.6, leading=7.4, textColor=INK, spaceBefore=4, spaceAfter=8)
    note = ParagraphStyle("note", parent=body, fontSize=9.2, leading=13, leftIndent=18, firstLineIndent=-18)
    note_more = ParagraphStyle("note_more", parent=note, firstLineIndent=0)
    note_verse = ParagraphStyle("note_verse", parent=note, leftIndent=36, firstLineIndent=0)
    ch = ParagraphStyle("ch", fontName="Caslon-Italic", fontSize=9.5, leading=13, textColor=MUTED, spaceBefore=9, spaceAfter=3)
    part = ParagraphStyle("part", fontName="CaslonDisplay", fontSize=24, leading=28, textColor=INK, spaceAfter=4)
    sub = ParagraphStyle("sub", fontName="Caslon-Italic", fontSize=12, leading=16, textColor=MUTED, spaceAfter=22)
    ttl = ParagraphStyle("ttl", fontName="CaslonDisplay", fontSize=30, leading=34, textColor=INK, alignment=TA_CENTER, spaceAfter=10)
    ctr = ParagraphStyle("ctr", parent=body, alignment=TA_CENTER, fontSize=12, leading=17)
    small_ctr = ParagraphStyle("sc", parent=ctr, fontName="Caslon-Italic", fontSize=10, leading=14, textColor=MUTED)
    fine = ParagraphStyle("fine", parent=body, fontSize=8.5, leading=12, textColor=MUTED, alignment=TA_CENTER)

    def rich(s):
        s = escape(s)
        s = re.sub(r"_([^_]+)_", r"<i>\1</i>", s).replace("_", "")
        s = re.sub(r"\[(\d+)\]", r'<super><a href="#note-\1" color="#9A4A26">\1</a></super>', s)
        s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
        s = re.sub(r"([Ͱ-Ͽἀ-῿̀-ͯ]+)", r'<font name="Greek">\1</font>', s)
        return re.sub(CJK_RE, r'<font name="CJK">\1</font>', s) if han else s
    def flow(b, style=body, vstyle=verse):
        if isinstance(b, str): return Paragraph(rich(b), style)
        if b["type"] == "verse": return Paragraph("<br/>".join(rich(l) for l in b["lines"]), vstyle)
        if b["type"] == "figure":
            from reportlab.platypus import Image as RLImage
            png = os.path.join(__import__("tempfile").gettempdir(), os.path.basename(b["src"]) + ".png")
            im = Image.open(os.path.join(SITE, b["src"])); im.save(png)
            w = 3.6 * inch; h = w * im.height / im.width
            return RLImage(png, width=w, height=h)
        return Preformatted(b["text"], table)

    class Part(Paragraph):
        def __init__(self, text, key, toc_text, style=part):
            super().__init__(text, style); self.key = key; self.toc_text = toc_text
    class Doc(BaseDocTemplate):
        def afterFlowable(self, f):
            if isinstance(f, Part):
                self.notify("TOCEntry", (0, escape(f.toc_text), self.page, f.key))
                self.canv.bookmarkPage(f.key); self.canv.addOutlineEntry(f.toc_text, f.key, level=0)

    def footer(c, d):
        c.saveState(); c.setFont("Caslon", 8.5); c.setFillColor(MUTED)
        c.drawCentredString(PW / 2, 0.45 * inch, str(d.page)); c.setFont("Caslon-Italic", 8)
        c.drawCentredString(PW / 2, PH - 0.5 * inch, T["title"]); c.restoreState()

    path = os.path.join(OUT, tid + ".pdf")
    doc = Doc(path, pagesize=(PW, PH), title=T["title"], author=T["author"],
              subject=plain(source_note()), creator=SITE_NAME)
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
    story += [Spacer(1, 1.3 * inch), Paragraph(escape(T["title"]), ttl)]
    if T.get("subtitle"): story.append(Paragraph(escape(cap(T["subtitle"])), small_ctr))
    story += [Spacer(1, 8), Paragraph(escape(T["author"]), ctr)]
    if T.get("translator"): story.append(Paragraph("<i>translated by " + escape(T["translator"]) + "</i>", ctr))
    story += [Spacer(1, 1.9 * inch), Paragraph(rich(source_note()), fine), PageBreak()]
    toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t", fontName="Caslon", fontSize=9.5, leading=13.5, textColor=INK)]
    story += [Paragraph("Contents", part), Spacer(1, 10), toc, NextPageTemplate("text"), PageBreak()]
    for i, p in enumerate(T["parts"]):
        story.append(Part(escape(p["heading"]), "p%d" % i, part_title(p)))
        story.append(Paragraph(escape(p.get("sub") or ""), sub))
        for c in p["chapters"]:
            if c.get("note"):
                first, rest = c["paras"][0], c["paras"][1:]
                lead = '<a name="note-%d"/><font name="Sans" size="7.5" color="#9A4A26">%d</font>&nbsp;&nbsp;' % (c["note"], c["note"])
                if isinstance(first, str): fl = [Paragraph(lead + rich(first), note)]
                else: fl = [Paragraph(lead, note), flow(first, note_more, note_verse)]
                story.append(KeepTogether(fl + [flow(b, note_more, note_verse) for b in rest[:1]]))
                story += [flow(b, note_more, note_verse) for b in rest[1:]]
                continue
            paras = [flow(x) for x in c["paras"]]
            if c.get("title") or c.get("label"): story.append(KeepTogether([Paragraph(c.get("title") or "Chapter " + c["label"], ch)] + paras[:1])); story += paras[1:]
            else: story += paras
        if i < len(T["parts"]) - 1: story.append(PageBreak())
    doc.multiBuild(story)
    return path

for f in (build_txt(), build_epub(), build_pdf()):
    print("wrote", os.path.relpath(f, SITE), round(os.path.getsize(f) / 1024), "KB")
