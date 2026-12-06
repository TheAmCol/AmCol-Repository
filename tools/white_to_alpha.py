"""Turn a vignetted portrait on a plain white background into a transparent image.
Light areas inside the figure (collars, cravats) stay solid; only the outer fade becomes transparent.

    python3 tools/white_to_alpha.py input.png images/portraits/name.webp
"""
import sys, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
rgb = np.array(Image.open(src).convert("RGB")).astype(np.float32)
ink = (765 - rgb.sum(-1)) / 3                      # 0 on white, higher where there is ink
soft = np.clip(ink / 22, 0, 1)                     # how "non-white" each pixel is
figure = ndi.binary_closing(soft > .2, iterations=6)
figure = ndi.binary_fill_holes(figure)
lab, n = ndi.label(figure)
if n > 1:
    sizes = ndi.sum(figure, lab, range(1, n + 1)); figure = lab == (1 + int(np.argmax(sizes)))
core = cv2.GaussianBlur(ndi.binary_erosion(figure, iterations=14).astype(np.float32), (0, 0), 6)
alpha = np.maximum(soft, core) * figure.astype(np.float32)
alpha = cv2.GaussianBlur(alpha, (0, 0), .8)
# remove the white the soft edge was blended with, so the fade is clean on any paper
a3 = np.maximum(alpha, 1e-3)[..., None]
col = np.clip((rgb - 255 * (1 - a3)) / a3, 0, 255)
img = np.dstack([col, alpha * 255]).astype(np.uint8)
im = Image.fromarray(img, "RGBA"); im = im.crop(im.getbbox())
H = 640; im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
im.save(out, "WEBP", quality=88, method=6)
print(out, im.size)
