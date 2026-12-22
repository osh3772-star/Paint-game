"""The little synthesiser behind the game's own sounds."""
import wave
from pathlib import Path
import numpy as np
bank = Path(__file__).resolve().parents[2] / 'Assets/Resources/FlowFX'
SR = 48000; rng = np.random.default_rng(12)


def load(name):
    with wave.open(str(bank / (name + '.wav'))) as f: a = np.frombuffer(f.readframes(-1), '<i2') / 32768
    return a / abs(a).max()


class Voice:
    def __init__(s, sec): s.t = np.arange(round(sec * SR)) / SR; s.sec = sec; s.y = s.t * 0
    def env(s, attack, decay, at=0): u = s.t - at; return np.clip(u / attack, 0, 1) * np.exp(-np.maximum(u - attack, 0) / decay) * (u >= 0)
    def add(s, y, gain): s.y += y / max(1e-6, abs(y).max()) * gain; return s
    def wet(s, name, speed, gain, at=0): a = load(name); return s.add(np.interp((s.t - at) * SR * speed, np.arange(len(a)), a, 0, 0), gain)
    def tone(s, a, b, bend, gain, attack=.002, decay=.05, parts=(1,), at=0, wobble=0):
        u = np.maximum(s.t - at, 0); f = b + (a - b) * np.exp(-u / bend) if bend else np.full_like(u, a); ph = 2 * np.pi * np.cumsum(f * (1 + wobble * np.sin(u * 38))) / SR
        return s.add(sum(g * np.sin(ph * (k + 1)) for k, g in enumerate(parts)) * s.env(attack, decay, at), gain)
    def air(s, lo, hi, gain, attack=.01, decay=.05, at=0, peak=None):
        """Noise through a moving band: lo to hi in Hz, rising to peak on the way when given."""
        n = rng.normal(size=len(s.t)); x = np.clip((s.t - at) / (s.sec - at), 0, 1); f = lo + (hi - lo) * x if peak is None else np.interp(x, [0, .4, 1], [lo, peak, hi]); a = b = 0.; o = np.empty(len(n))
        for i in range(len(n)): k = 2 * np.sin(np.pi * min(f[i], 5200) / SR); h = n[i] - a - .55 * b; b += k * h; a += k * b; o[i] = b
        return s.add(o * s.env(attack, decay, at), gain)
    def save(s, name, loud):
        y = s.y - s.y.mean(); y *= np.clip(s.t * 900, 0, 1) * np.clip((s.sec - s.t) * 60, 0, 1); w = int(.03 * SR); e = np.sqrt(np.convolve(y * y, np.ones(w) / w, 'same')).max(); y = np.tanh(y * loud / e * 1.25) / 1.25; y *= min(1, .62 / abs(y).max())
        with wave.open(str(bank / (name + '.wav')), 'wb') as f: f.setparams((1, 2, SR, 0, 'NONE', 'NONE')); f.writeframes((y * 32767).astype('<i2').tobytes())
        q = np.abs(np.fft.rfft(y)); print(f'{name:10} {s.sec:.2f}s peak {abs(y).max():.2f} centroid {(q * np.fft.rfftfreq(len(y), 1 / SR)).sum() / q.sum():.0f}')
