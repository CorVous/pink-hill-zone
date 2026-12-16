"""Throwaway: bake Rug_BackingThreads.png, the dye of every backing thread, irregular rather than a tartan.
Covers 4x4 tiles of Rug_Backing.png (2 m of rug) at 512 px a tile, so its pattern repeats four times less often.
Dye runs across the threads are random lengths, some threads are left undyed, and each thread changes dye along
its length the way space-dyed yarn does."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst, preview = sys.argv[1:4]
x = np.asarray(Image.open(src)).astype(float) / 255
h = x[..., 3]
N = h.shape[0]
TILES, OUT = 4, 2048
S = OUT // TILES                      # 512 px a tile

def thread_index(img, axis, f):
    F = np.fft.fft2(img - img.mean())
    k = np.fft.fftfreq(N) * N
    KY, KX = np.meshgrid(k, k, indexing="ij")
    across, along = (KX, KY) if axis == 1 else (KY, KX)
    band = np.exp(-((across - f) ** 2) / (2 * 9 ** 2)) * np.exp(-(along ** 2) / (2 * 10 ** 2))
    phase = np.angle(np.fft.ifft2(F * band))
    pos = np.arange(N)[None, :] if axis == 1 else np.arange(N)[:, None]
    carrier = 2 * np.pi * f * pos / N
    d = np.angle(np.exp(1j * (phase - carrier)))
    return np.round((carrier + d) / (2 * np.pi)).astype(int) % f

kw = thread_index(h, 1, 82)
kf = thread_index(h, 0, 86)
sv = ndimage.uniform_filter(h, (17, 3), mode="wrap")
sh = ndimage.uniform_filter(h, (3, 17), mode="wrap")
warp = ndimage.gaussian_filter((sv > sh).astype(float), 0.8, mode="wrap")
warp = np.clip((warp - 0.5) * 3 + 0.5, 0, 1)

# Down to 512 a tile (nearest for the indices, area for the mask).
kw_s = kw[::2, ::2]
kf_s = kf[::2, ::2]
warp_s = warp.reshape(S, 2, S, 2).mean((1, 3))

# The flora's dyes (sRGB): muhly pink, wine, gold, moss green, violet, lilac; then undyed jute.
dyes = np.array([[0.88, 0.42, 0.58], [0.58, 0.17, 0.30], [0.86, 0.60, 0.26],
                 [0.54, 0.60, 0.36], [0.42, 0.36, 0.74], [0.74, 0.60, 0.86], [0.70, 0.57, 0.46]])
rng = np.random.default_rng(5)

def threads(n):
    """Dye of each of n threads along its OUT-pixel length (it wraps)."""
    # Runs across the threads: mostly 1-3 threads of a dye, now and then a wider band.
    base = []
    last = -1
    while len(base) < n:
        d = rng.choice(7, p=[0.16, 0.13, 0.15, 0.13, 0.13, 0.14, 0.16])
        if d == last:
            continue
        base += [d] * int(rng.choice([1, 1, 1, 1, 2, 2, 3, 4, 6]))
        last = d
    base = base[:n]
    col = np.zeros((n, OUT, 3))
    t = np.arange(OUT)
    for i in range(n):
        # Space-dyed: the thread takes other dyes in stretches of 3-30 cm (12-120 px), blending over a few px.
        cuts = np.sort(rng.choice(OUT, int(rng.integers(2, 9)), replace=False))
        seg = np.searchsorted(cuts, t) % len(cuts)
        pick = np.where(rng.random(len(cuts)) < 0.55, base[i], rng.integers(0, 7, len(cuts)))
        c = dyes[pick[seg]]
        c = ndimage.uniform_filter1d(c, 9, axis=0, mode="wrap")
        c *= 1 + rng.normal(0, 0.07)                      # how deeply this thread took the dye
        col[i] = c
    return np.clip(col, 0, 1)

W = threads(82 * TILES)               # warps run along v (rows of the image)
F = threads(86 * TILES)               # wefts run along u

Y, X = np.mgrid[0:OUT, 0:OUT]
ty, tx = Y // S, X // S
ly, lx = Y % S, X % S
gw = tx * 82 + kw_s[ly, lx]
gf = ty * 86 + kf_s[ly, lx]
m = warp_s[ly, lx][..., None]
out = W[gw, Y] * m + F[gf, X] * (1 - m)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(dst)

# Preview: the dyes shaded by the backing, 1 m square.
lum = x[..., :3].mean(2)
lum_s = lum.reshape(S, 2, S, 2).mean((1, 3))
L = lum_s[ly, lx][..., None] / lum.mean()
Image.fromarray((np.clip(out * L, 0, 1)[:1024, :1024] * 255).astype(np.uint8)).resize((768, 768)).save(preview)
