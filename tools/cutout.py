"""Cut a bust off a plain light background and save a trimmed, transparent WebP."""
import sys, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 10
img = np.array(Image.open(src).convert("RGB")).astype(np.float32)
h, w, _ = img.shape
border = np.concatenate([img[:4].reshape(-1,3), img[-4:].reshape(-1,3), img[:, :4].reshape(-1,3), img[:, -4:].reshape(-1,3)])
bg = np.median(border, axis=0)
dist = np.sqrt(((img - bg) ** 2).sum(-1))
near = dist < tol
# background = near-bg pixels connected to the border
lab, _ = ndi.label(near)
edge_labels = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
bgmask = np.isin(lab, edge_labels[edge_labels > 0])
fg = ~bgmask
fg = ndi.binary_fill_holes(fg)
# keep the largest object, drop specks
lab2, n = ndi.label(fg)
if n > 1:
    sizes = ndi.sum(fg, lab2, range(1, n + 1))
    fg = lab2 == (1 + int(np.argmax(sizes)))
# refine edges with GrabCut
mask = np.where(fg, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
mask[ndi.binary_erosion(fg, iterations=12)] = cv2.GC_FGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(img.astype(np.uint8)[:, :, ::-1].copy(), mask, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
fg = np.isin(mask, [cv2.GC_FGD, cv2.GC_PR_FGD])
fg = ndi.binary_fill_holes(ndi.binary_opening(fg, iterations=2))
fg = ndi.binary_erosion(fg, iterations=1)
alpha = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.1)
alpha = np.clip(alpha * 1.15, 0, 1)
ys, xs = np.where(alpha > 0.02)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rgba = np.dstack([img, alpha * 255]).astype(np.uint8)[y0:y1, x0:x1]
im = Image.fromarray(rgba, "RGBA")
# normalise height
H = 900
im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
im.save(out, "WEBP", quality=88, method=6)
print(out, im.size, "bg", bg.round())
