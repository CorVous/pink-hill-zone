"""Throwaway: map each pixel of Rug_Backing.png to the thread it belongs to.
R = 1 on warp (threads running along v), 0 on weft. G = warp thread's random value. B = weft thread's random value."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst, preview = sys.argv[1:4]
x = np.asarray(Image.open(src)).astype(float) / 255
h = x[..., 3]
N = h.shape[0]

def thread_index(img, axis, f):
    """Index of the thread under each pixel, for threads spaced f per tile across `axis` (1 = they run along v)."""
    F = np.fft.fft2(img - img.mean())
    ky = np.fft.fftfreq(N) * N
    kx = np.fft.fftfreq(N) * N
    KY, KX = np.meshgrid(ky, kx, indexing="ij")
    across, along = (KX, KY) if axis == 1 else (KY, KX)
    # One-sided band around the thread frequency: an analytic signal whose phase counts the threads.
    band = np.exp(-((across - f) ** 2) / (2 * 9 ** 2)) * np.exp(-(along ** 2) / (2 * 10 ** 2))
    a = np.fft.ifft2(F * band)
    phase = np.angle(a)
    pos = np.arange(N)[None, :] if axis == 1 else np.arange(N)[:, None]
    carrier = 2 * np.pi * f * pos / N
    d = np.angle(np.exp(1j * (phase - carrier)))
    k = np.round((carrier + d) / (2 * np.pi)).astype(int) % f
    return k, np.abs(a)

kw, aw = thread_index(h, 1, 82)   # warp: vertical threads, 82 across u
kf, af = thread_index(h, 0, 86)   # weft: horizontal threads, 86 across v

# Which thread is on top: the one the image looks like here, from the height stretched along each direction.
sv = ndimage.uniform_filter(h, (17, 3), mode="wrap")
sh = ndimage.uniform_filter(h, (3, 17), mode="wrap")
warp = ndimage.gaussian_filter((sv > sh).astype(float), 0.8, mode="wrap")
warp = np.clip((warp - 0.5) * 3 + 0.5, 0, 1)

rng = np.random.default_rng(7)
rw = rng.random(82)
rf = rng.random(86)

# Dyed threads, laid in bands like a tartan: runs of 2-7 threads of one dye, no two neighbouring bands alike.
# The flora's dyes (sRGB): muhly pink, wine, gold, moss green, violet, lilac.
dyes = np.array([[0.88, 0.42, 0.58], [0.58, 0.17, 0.30], [0.86, 0.60, 0.26],
                 [0.54, 0.60, 0.36], [0.42, 0.36, 0.74], [0.74, 0.60, 0.86]])
def bands(n, seed):
    r = np.random.default_rng(seed)
    out, last = [], -1
    while len(out) < n:
        d = r.choice([i for i in range(6) if i != last])
        out += [d] * int(r.integers(2, 8))
        last = d
    out = np.array(out[:n])
    if out[0] == out[-1]:                       # the tile wraps: keep the seam from merging two bands
        out[-1] = (out[-1] + 3) % 6
    return out
bw, bf = bands(82, 11), bands(86, 23)
dyed = dyes[bw[kw]] * warp[..., None] + dyes[bf[kf]] * (1 - warp[..., None])
Image.fromarray((dyed * 255 + 0.5).astype(np.uint8)).save(dst)

# Preview: colour each thread so the mapping can be checked by eye.
pal = np.array([[0.85, 0.35, 0.5], [0.75, 0.62, 0.85], [0.45, 0.62, 0.35], [0.85, 0.65, 0.3], [0.55, 0.15, 0.25], [0.3, 0.3, 0.6]])
cw = pal[(rw[kw] * 6).astype(int) % 6]
cf = pal[(rf[kf] * 6).astype(int) % 6]
col = cw * warp[..., None] + cf * (1 - warp[..., None])
lum = x[..., :3].mean(2, keepdims=True)
prev = np.clip(col * lum / lum.mean(), 0, 1)
Image.fromarray((prev[:256, :256] * 255).astype(np.uint8)).resize((768, 768), Image.NEAREST).save(preview)
