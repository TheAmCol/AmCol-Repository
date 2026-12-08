"""One layout for the Carlyle covers (and others that borrow it, with their own author): title (one to three lines), author, and a painting from below the title to
the foot (lower_painting), credited at the foot."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def carlyle_cover(k, image, lines, credit, size=112, top=None, author="Thomas Carlyle", note=None, **paint):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()
    step = round(size * 1.0)
    y_title = 54 if len(lines) > 1 else 66
    y_author = y_title + step * len(lines) + 24
    t = top or max(380, y_author + (150 if note else 96))
    lower_painting(k, img, image, top=t, height=k.H - t + 20, **paint)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", size)
    for i, line in enumerate(lines):
        centre(line, T, y_title + i * step, INK)
    centre(author, F("CaslonText.ttf", 40), y_author, INK)
    if note: centre(note, F("CaslonText-Italic.ttf", 36), y_author + 54, INK)
    d.text((40, H - 46), credit, font=F("CaslonText-Italic.ttf", 19), fill=INK + (190,))
    return img
