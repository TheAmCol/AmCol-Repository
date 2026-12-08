"""Warm a greyish sepia portrait toward the site's usual orange-brown, keeping its light and shade.

In Lab colour, each pixel's a and b (red-green, yellow-blue) are moved toward the median of the whole gallery
(a 21.7, b 29.9) by STRENGTH of the gap between the portrait's own average and that target; the move is full in the
mid-tones and fades out toward white and black, so collars stay pale and shadows stay deep.

    python3 tools/warm_portrait.py images/portraits/will.webp out.webp [strength]
"""
import sys, numpy as np, cv2
from PIL import Image

TARGET = np.array([21.7, 29.9], np.float32)


def warm(im, strength=0.8):
    a = np.array(im.convert("RGBA"))
    rgb = a[..., :3].copy()
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    m = a[..., 3] > 200
    mean = lab[..., 1:][m].mean(0) - 128
    shift = (TARGET - mean) * strength
    L = lab[..., 0] / 255
    w = np.clip(1 - np.abs(L - 0.5) * 1.6, 0.15, 1)[..., None]     # strongest in the mid-tones
    lab[..., 1:] += shift * w
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return Image.fromarray(np.dstack([out, a[..., 3]]), "RGBA")


if __name__ == "__main__":
    s = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
    warm(Image.open(sys.argv[1]), s).save(sys.argv[2], "WEBP", quality=88, method=6)
