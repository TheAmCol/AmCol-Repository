"""A small TrueType font with just the Chinese characters a text uses, for the PDF downloads.

ReportLab embeds only TrueType outlines, and the system's CJK fonts (Noto Serif CJK) are CFF-based
collections; so this takes the Traditional Chinese face of Noto Serif CJK (SIL Open Font License),
keeps only the characters given, and converts its outlines to TrueType (quadratic) curves.

    from cjk_subset import cjk_font; path = cjk_font("孟子…", "/tmp/cjk.ttf")
"""
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools import subset
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

SOURCE = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"


def _face(family="Noto Serif CJK TC"):
    coll = TTCollection(SOURCE)
    for i, f in enumerate(coll.fonts):
        if f["name"].getDebugName(1) == family:
            return TTFont(SOURCE, fontNumber=i)
    return TTFont(SOURCE, fontNumber=0)


def cjk_font(chars, out):
    font = _face()
    opts = subset.Options(); opts.desubroutinize = True; opts.layout_features = []; opts.notdef_outline = True
    opts.name_IDs = ["*"]; opts.hinting = False
    sub = subset.Subsetter(opts); sub.populate(text="".join(sorted(set(chars)))); sub.subset(font)
    # CFF to glyf
    order = font.getGlyphOrder(); gs = font.getGlyphSet()
    glyf = newTable("glyf"); glyf.glyphOrder = order; glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs); gs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True)); glyf.glyphs[name] = pen.glyph()
    font["loca"] = newTable("loca"); font["glyf"] = glyf
    for t in ("CFF ", "VORG"):
        if t in font: del font[t]
    glyf.compile(font)
    hmtx = font["hmtx"]
    for name, g in glyf.glyphs.items():
        w, _ = hmtx[name]; hmtx[name] = (w, getattr(g, "xMin", 0))
    maxp = newTable("maxp"); maxp.tableVersion = 0x00010000
    for k in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
              "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"):
        setattr(maxp, k, 1 if k == "maxZones" else 0)
    font["maxp"] = maxp
    post = font["post"]; post.formatType = 2.0; post.extraNames = []; post.mapping = {}; post.glyphOrder = order
    font.sfntVersion = "\000\001\000\000"
    font.save(out)
    return out
