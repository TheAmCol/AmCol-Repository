"""Cover for the Mencius.

Layers: paper; Shitao (1642-1707), an album leaf of a temple among pines below Feilai Peak, Hangzhou, with his
poem ("painted below Feilai Peak at Yunyin", signed Qingxiang Shitao); ink and colour on paper; public domain
(tools/data/shitao-feilai-peak.png); the title and a red seal reading 孟子 ("Mencius"), like the Analects.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()
    # the leaf without its mount; the poem at the left kept in view
    lower_painting(k, img, "shitao-feilai-peak.png", crop=(0.035, 0.035, 0.97, 0.94), focus=0.355, colour=1.0, haze=0.08)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Mencius", F("CaslonDisplay.ttf", 124), 62, INK)
    centre("Mengzi", F("CaslonText.ttf", 42), 226, INK)
    centre("translated by Robert Eno", F("CaslonText-Italic.ttf", 27), 284, INK + (210,))
    # seal: 孟子 cut in white from red, as on the Analects
    s = 120; seal = Image.new("RGBA", (s, s * 2 - 20), k.SEAL + (255,))
    sd = ImageDraw.Draw(seal); f = ImageFont.truetype(k.CJK, 92, index=1)
    for i, ch in enumerate("孟子"):
        sd.text((14, 4 + i * 100), ch, font=f, fill=PAPER + (255,))
    rng = np.random.default_rng(5)
    a = np.asarray(seal.split()[3]).astype(float)
    a[rng.random(a.shape) < 0.06] *= 0.5
    seal.putalpha(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(0.7)))
    seal = seal.rotate(2, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(seal, (W - seal.width - 46, 380))
    small = F("CaslonText-Italic.ttf", 19)
    note = "Shitao, a temple below Feilai Peak. Album leaf, ink and colour on paper"
    d.text((W - 70 - d.textlength(note, font=small), H - 52), note, font=small, fill=INK + (190,))
    return img
