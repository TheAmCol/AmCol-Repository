"""Cut individual busts out of a multi-bust image with a grey background."""
import sys, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
from rembg import remove, new_session
SESSION = new_session("isnet-general-use")

src = np.array(Image.open(sys.argv[1]).convert("RGB"))
OUT = sys.argv[2]

def cut(name, box, ellipse=None, trim_socle=True, bottom=None, close=0, solid_below=None):
    x0, y0, x1, y1 = box
    img = src[y0:y1, x0:x1].copy()
    h, w, _ = img.shape
    keep = np.ones((h, w), bool)
    if ellipse:
        cx, cy, a, b = ellipse
        yy, xx = np.mgrid[0:h, 0:w]
        keep = ((xx + x0 - cx) / a) ** 2 + ((yy + y0 - cy) / b) ** 2 <= 1
    cut_rgba = np.array(remove(Image.fromarray(img), session=SESSION))
    fg = (cut_rgba[..., 3] > 128) & keep
    fg = ndi.binary_opening(fg, iterations=1)
    if close:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))
        fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_CLOSE, k).astype(bool) & keep
    if bottom:
        fg[bottom - y0:] = False
        sat = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)[..., 1]
        base = np.zeros_like(fg); base[bottom - y0 - 70:] = True
        fg &= ~((sat > 45) & base)  # wood and brass are saturated; marble is not
    if solid_below:
        fg[solid_below - y0:] |= keep[solid_below - y0:]
    lab, n = ndi.label(fg)
    if n > 1:
        sizes = ndi.sum(fg, lab, range(1, n + 1))
        fg = lab == (1 + int(np.argmax(sizes)))
    fg = ndi.binary_fill_holes(fg)
    if trim_socle:
        widths = fg.sum(1)
        top = np.argmax(widths > 0)
        peak = int(np.argmax(widths))
        for y in range(max(peak, top + int(.55 * (h - top))), h):
            if widths[y] < .62 * widths[peak]:
                fg[y:] = False
                break
    fg = ndi.binary_erosion(fg, iterations=1)
    alpha = np.clip(cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.0) * 1.15, 0, 1)
    ys, xs = np.where(alpha > .02)
    rgba = np.dstack([img, alpha * 255]).astype(np.uint8)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = Image.fromarray(rgba, "RGBA")
    H = 900
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    im.save(f"{OUT}/{name}.webp", "WEBP", quality=88, method=6)
    prev = Image.new("RGBA", (im.width + 60, im.height + 60), (30, 36, 50, 255))
    prev.alpha_composite(im, (30, 30))
    prev.convert("RGB").save(f"{OUT}/{name}_check.jpg", quality=80)
    print(name, im.size)

cut("tocqueville", (0, 30, 330, 470), ellipse=(172, 230, 112, 205), trim_socle=False)
cut("stephen", (600, 30, 912, 560), ellipse=(765, 280, 100, 230), trim_socle=False, close=41, solid_below=300)
cut("babbitt", (0, 600, 305, 1169), trim_socle=False, bottom=1106)
cut("roosevelt", (305, 600, 605, 1169))
cut("chesterton", (605, 600, 912, 1169))
