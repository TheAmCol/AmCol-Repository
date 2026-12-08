"""Set each sepia portrait into a loose, painterly wash and dissolve its edges into it,
baking the result into one transparent image per person (like an oil sketch on canvas)."""
import sys, glob, os, json, numpy as np, cv2
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
CW, CH = 760, 860            # canvas
PH = 780                     # portrait height on canvas
# Some sources show more of the figure than others, so their faces come out small.
# tools/portrait_zoom.json enlarges those (1.3 = 30% larger); what runs past the canvas
# at the foot or sides is trimmed and faded.
ZOOM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "portrait_zoom.json")))
# Sources that came out greyer than the rest are warmed toward the usual orange-brown (tools/warm_portrait.py);
# the originals in images/portraits stay untouched.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warm_portrait import warm   # noqa: E402
WARM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "portrait_warm.json")))

def fractal(h, w, rng, base=6, octaves=5):
    out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = base * 2 ** o
        small = rng.random((max(2, int(s * h / w)), s)).astype(np.float32)
        out += amp * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= .55
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-6)

def wash(rng):
    h, w = CH, CW
    a = np.zeros((h, w), np.float32)
    dark = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    # a soft ground of colour behind the shoulders and to one side
    side = rng.choice([-1, 1])
    g = np.exp(-(((xx - w * (.5 + .12 * side)) / (w * .42)) ** 2 + ((yy - h * .62) / (h * .36)) ** 2))
    a += g * .38
    # broad, loose strokes, mostly diagonal, gathered around the figure
    for _ in range(int(rng.integers(16, 24))):
        x = w * (.5 + rng.normal(0, .26)); y = h * rng.uniform(.18, .95)
        L = rng.uniform(180, 460); W_ = rng.uniform(50, 150)
        t = np.deg2rad(rng.normal(-32 * side, 22))
        dx, dy = np.cos(t) * L / 2, np.sin(t) * L / 2
        lay = np.zeros((h, w), np.float32)
        cv2.line(lay, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), 1.0, int(W_), cv2.LINE_AA)
        # dry-brush: bristle streaks along the stroke direction
        bristle = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), sigmaX=14, sigmaY=1.2)
        bristle = (bristle - bristle.min()) / (np.ptp(bristle) + 1e-6)
        lay = cv2.GaussianBlur(lay, (0, 0), rng.uniform(5, 11)) * (.55 + .7 * bristle)
        s = rng.uniform(.10, .22)
        a = a + lay * s * (1 - a)
        if rng.random() < .3: dark = np.maximum(dark, lay * rng.uniform(.4, 1))
    tex = fractal(h, w, rng)
    a *= (.6 + .65 * tex)
    # keep it inside the canvas: soft, ragged outer edge
    d = np.sqrt(((xx - w / 2) / (w * .5)) ** 2 + ((yy - h * .55) / (h * .5)) ** 2)
    edge = np.clip((1.0 - d + (fractal(h, w, rng, 4) - .5) * .35) / .35, 0, 1)
    a = np.clip(a * edge * 1.7, 0, .78)
    light = np.array([205, 140, 96], np.float32); deep = np.array([140, 74, 40], np.float32)
    t = np.clip(dark * .7 + (tex - .5) * .4 + .2, 0, 1)[..., None]
    rgb = light * (1 - t) + deep * t
    return np.dstack([rgb, a * 255]).astype(np.float32)

def edge_feather(alpha, rng):
    """Keep the whole bust; soften only a narrow, brushy outer edge and the last bit of the bottom."""
    h, w = alpha.shape
    sil = (alpha > 100).astype(np.uint8)
    din = cv2.distanceTransform(sil, cv2.DIST_L2, 5)
    n = fractal(h, w, rng, 8)
    yy = np.mgrid[0:h, 0:w][0]
    # Around the head the band is narrow and nearly smooth, so a face in profile (forehead, nose, glasses)
    # keeps its outline; from the shoulders down it widens into the loose, brushy edge.
    rows = np.where(sil.any(1))[0]
    top = rows[0] if len(rows) else 0
    t = np.clip((yy - (top + .30 * (h - top))) / (.22 * (h - top)), 0, 1)   # 0 at the head, 1 at the shoulders
    width, rough = 7 + 19 * t, 4 + 18 * t
    edge = np.clip((din + (n - .5) * rough) / width, 0, 1)
    bottom = np.clip((h * .965 - yy + (n - .5) * 50) / (h * .11), 0, 1)
    return edge * bottom

def over(dst, src_rgba, x, y):
    h, w = src_rgba.shape[:2]
    reg = dst[y:y + h, x:x + w]
    sa = src_rgba[..., 3:4] / 255; da = reg[..., 3:4] / 255
    oa = sa + da * (1 - sa)
    rgb = (src_rgba[..., :3] * sa + reg[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[y:y + h, x:x + w] = np.dstack([rgb, oa * 255])

os.makedirs(OUT, exist_ok=True)
for i, f in enumerate(sorted(glob.glob(os.path.join(SRC, "*.webp")))):
    name = os.path.splitext(os.path.basename(f))[0]
    rng = np.random.default_rng(sum(map(ord, name)) * 7)
    canvas = wash(rng)
    p = Image.open(f).convert("RGBA")
    if os.path.basename(f)[:-5] in WARM: p = warm(p, WARM[os.path.basename(f)[:-5]])
    p = p.resize((round(p.width * PH / p.height), PH), Image.LANCZOS)
    pa = np.array(p).astype(np.float32)
    if p.width > CW - 90:
        s = (CW - 90) / p.width
        p = p.resize((CW - 90, round(PH * s)), Image.LANCZOS); pa = np.array(p).astype(np.float32)
    z = ZOOM.get(name, 1.0)
    if z != 1.0:
        p = p.resize((round(p.width * z), round(p.height * z)), Image.LANCZOS)
        pa = np.array(p).astype(np.float32)
        if pa.shape[1] > CW - 20:                                   # trim the sides evenly
            cut = (pa.shape[1] - (CW - 20)) // 2; pa = pa[:, cut:cut + CW - 20]
        if pa.shape[0] > CH - 26:                                   # trim the foot, keep the head
            pa = pa[:CH - 26]
        h, w = pa.shape[:2]
        fade = np.ones((h, w), np.float32)
        fade *= np.clip(np.arange(h)[::-1, None] / 70.0, 0, 1)      # soft foot
        edge = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
        fade *= np.clip(edge / 50.0, 0, 1)                          # soft sides
        pa[..., 3] *= fade
    pa[..., 3] *= edge_feather(pa[..., 3], rng)
    px, py = (CW - pa.shape[1]) // 2, CH - pa.shape[0] - 8
    # hold the wash to a halo around the figure's outline, not across it
    sil = np.zeros((CH, CW), np.uint8)
    sil[py:py + pa.shape[0], px:px + pa.shape[1]] = (pa[..., 3] > 60)
    dout = cv2.distanceTransform(1 - sil, cv2.DIST_L2, 5)
    halo = np.exp(-(dout / 85) ** 1.4)
    canvas[..., 3] *= (.12 + .88 * halo)
    over(canvas, pa, px, py)
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".webp"), "WEBP", quality=86, method=6)
    print(name)
