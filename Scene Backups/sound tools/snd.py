"""Shared bits: load, filter, cut, loop, save."""
import subprocess, numpy as np
from scipy import signal
SR = 44100

def load(path, start=0, length=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path] + (['-t', str(length)] if length else [])
    raw = subprocess.run(c + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def save(x, path, q=4):
    """Ogg Vorbis by its ending, or mp3."""
    codec = ['-c:a', 'libvorbis', '-q:a', str(q)] if path.endswith('.ogg') else ['-c:a', 'libmp3lame', '-b:a', '96k']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1',
                    '-fflags', '+bitexact', '-flags:a', '+bitexact'] + codec + [path], input=x.astype(np.float32).tobytes(), check=True)

def db(v): return 20 * np.log10(max(v, 1e-9))
def filt(x, lo=None, hi=None, order=2):
    if lo: x = signal.sosfilt(signal.butter(order, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = signal.sosfilt(signal.butter(order, hi, 'lp', fs=SR, output='sos'), x)
    return x
def env(x, ms=10):
    n = int(SR * ms / 1000); k = len(x) // n
    return np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
def fade(x, a=0.004, b=0.03):
    x = x.copy(); n, m = int(a * SR), int(b * SR)
    if n: x[:n] *= np.linspace(0, 1, n)
    if m: x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return x

def events(x, above=12, gap=0.12, least=0.04, peak=20):
    """Stretches that stand out from the background: (start, end, peak dB), in seconds."""
    e = 20 * np.log10(env(x)); floor = np.percentile(e, 15); top = e.max()
    th = max(floor + above, top - 45); out = []; s = None; last = 0
    for i, v in enumerate(e):
        if v > th:
            if s is None: s = i
            last = i
        elif s is not None and (i - last) * 0.01 > gap:
            out.append((s, last + 1)); s = None
    if s is not None: out.append((s, last + 1))
    return [(a * .01, b * .01, e[a:b].max()) for a, b in out if (b - a) * .01 >= least and e[a:b].max() > top - peak], floor, top

def level(x, rms=None, peak=-3):
    """Loudest tenth of a second to rms dB, never over peak dB."""
    if rms is not None: x = x * 10 ** ((rms - db(env(x, 100).max() if len(x) > SR // 10 else np.sqrt((x ** 2).mean()))) / 20)
    p = np.abs(x).max()
    return x * min(1, 10 ** (peak / 20) / p)

def loop(x, cross=3.0):
    """Blends the end into the start, so that it repeats without a seam."""
    n = int(cross * SR); t = np.linspace(0, np.pi / 2, n)
    return np.concatenate([x[-n:] * np.cos(t) + x[:n] * np.sin(t), x[n:-n]])
