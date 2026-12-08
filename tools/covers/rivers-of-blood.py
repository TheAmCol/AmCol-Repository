"""Cover for Enoch Powell's speech at Birmingham, April 20, 1968: type only, until a picture is chosen."""
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill=INK):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 140)
    centre("Speech at", T, 440)
    centre("Birmingham", T, 590)
    d.line([(W / 2 - 90, 790), (W / 2 + 90, 790)], fill=INK + (160,), width=2)
    centre("Enoch Powell", F("CaslonText.ttf", 48), 830)
    centre("April 20, 1968", F("CaslonText-Italic.ttf", 36), 900)
    return img
