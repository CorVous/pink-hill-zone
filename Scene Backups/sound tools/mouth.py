"""Makes a mouth sound not quite human: a little higher, with an uneven warble and a faint second voice that strays from the first."""
import subprocess, numpy as np
from snd import SR, filt, env

#               semitones up, warble (semitones), flutter in loudness, second voice (dB)
STRENGTHS = {'little': (2.0, 0.35, 0.10, -16), 'between': (3.0, 0.75, 0.18, -11), 'strange': (5.0, 1.8, 0.35, -6)}

def higher(x, semis):
    p = np.concatenate([x, np.zeros(SR // 2)]).astype(np.float32)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                          f'rubberband=pitch={2 ** (semis / 12)}:transients=smooth:pitchq=quality', '-f', 'f32le', '-'], input=p.tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)[:len(x) + SR // 20]

def wander(n, rng, fast=6.5):
    """Uneven wobble, about -1 to 1: a tremble whose speed and depth keep drifting, over a slower sway."""
    t = np.arange(n) / SR
    def drift(every): k = int(n / SR / every) + 4; return np.interp(t / every, np.arange(k), rng.uniform(-1, 1, k))
    speed = fast * (1 + 0.3 * drift(0.35))
    return np.sin(2 * np.pi * np.cumsum(speed) / SR + rng.uniform(0, 6.28)) * (0.7 + 0.3 * drift(0.25)) + 0.45 * drift(0.22)

def warble(x, semis, flutter, rng):
    w = wander(len(x), rng)
    at = np.cumsum(2 ** (semis * (w - w.mean()) / 12)); at -= at[0]
    return np.interp(at, np.arange(len(x)), x, right=0) * (1 + flutter * w)

def alien(x, strength='between', seed=1):
    up, wob, flut, second = STRENGTHS[strength]; rng = np.random.default_rng(seed)
    a = warble(higher(x, up), wob, flut, rng)
    b = warble(higher(x, up + 0.35), wob * 1.5, flut, rng)
    d = int(0.017 * SR); b = np.concatenate([np.zeros(d), b])[:len(a)]
    return a + b * 10 ** (second / 20)

def wall(x):
    """As heard through a wall"""
    return filt(filt(x, 110, 900), None, 1400)
