"""Cover for Reagan's "A Time for Choosing" (1964): type only, until a picture is chosen.

Layers: paper; the title, set large in the middle of the cover; the speaker and the date of the broadcast.
"""
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill=INK):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 150)
    centre("A Time", T, 430)
    centre("for Choosing", T, 590)
    d.line([(W / 2 - 90, 800), (W / 2 + 90, 800)], fill=INK + (160,), width=2)
    centre("Ronald Reagan", F("CaslonText.ttf", 48), 840)
    centre("October 27, 1964", F("CaslonText-Italic.ttf", 36), 910)
    return img
