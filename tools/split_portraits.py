"""Split a sheet of vignetted, transparent portraits into separate images, in reading order.
Each portrait is found from its solid core, then cut with its own soft edge."""
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
src, prefix = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA"); arr = np.array(im)
core = ndi.binary_erosion(arr[..., 3] > 200, iterations=4)
lab, n = ndi.label(core)
objs = [(i + 1, sl) for i, sl in enumerate(ndi.find_objects(lab)) if (sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) > 15000]
rowh = np.median([sl[0].stop - sl[0].start for _, sl in objs])
objs.sort(key=lambda o: (int((o[1][0].start + o[1][0].stop) / 2 // rowh), o[1][1].start))
# each pixel belongs to its nearest core, so soft edges are split between neighbours
cores = np.isin(lab, [i for i, _ in objs])
_, (iy, ix) = ndi.distance_transform_edt(~cores, return_indices=True)
owner = lab[iy, ix]
for k, (i, sl) in enumerate(objs, 1):
    pad = 26
    y0, y1 = max(0, sl[0].start - pad), min(im.height, sl[0].stop + pad)
    x0, x1 = max(0, sl[1].start - pad), min(im.width, sl[1].stop + pad)
    piece = arr[y0:y1, x0:x1].copy()
    piece[..., 3] = np.where(owner[y0:y1, x0:x1] == i, piece[..., 3], 0)
    out = Image.fromarray(piece, "RGBA")
    bb = out.getbbox(); out = out.crop(bb)
    out.save(f"{prefix}{k:02d}.png")
    print(k, out.size)
