"""DSP – small sound toolbox shared by the mixer: filters, shaped noise, rooms, loudness, dynamics. Everything is numpy, 44.1 kHz, stereo = (n, 2)."""
import wave
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100


def n(s): return max(1, int(round(s * SR)))
def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(n(d)) / SR
def rng(seed): return np.random.default_rng(seed)
def stereo(x, pan=0.0):
    """constant power pan, -1 left .. 1 right"""
    if x.ndim == 2: return x
    a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2) * 0.9


def read(path):
    with wave.open(path, 'rb') as w:
        ch, sw, sr, k = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes(); raw = w.readframes(k)
    x = np.frombuffer(raw, '<i2').astype(np.float64) / 32768 if sw == 2 else np.frombuffer(raw, '<i4').astype(np.float64) / 2 ** 31
    x = x.reshape(-1, ch)
    if sr != SR: q = np.arange(int(len(x) * SR / sr)) * sr / SR; x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in range(ch)], 1)
    return x[:, 0] if ch == 1 else x


def write(path, x):
    y = np.clip(x + (np.random.default_rng(1).random(x.shape) - np.random.default_rng(2).random(x.shape)) / 65536, -1, 1)
    with wave.open(path, 'wb') as w: w.setnchannels(x.shape[1] if x.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())


# ---------------------------------------------------------------- filters
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * 0.45), 'lowpass', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, min(b, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x, axis=0)
def peak(x, f, g, q=1.0):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); a0 = 1 + al / A
    return lfilter([(1 + al * A) / a0, -2 * c / a0, (1 - al * A) / a0], [1, -2 * c / a0, (1 - al / A) / a0], x, axis=0)
def shelf(x, f, g, high=True):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt(2); s = 2 * np.sqrt(A) * al; k = 1 if high else -1
    b = [A * ((A + 1) + k * (A - 1) * c + s), -2 * k * A * ((A - 1) + k * (A + 1) * c), A * ((A + 1) + k * (A - 1) * c - s)]
    a = [(A + 1) - k * (A - 1) * c + s, 2 * k * ((A - 1) - k * (A + 1) * c), (A + 1) - k * (A - 1) * c - s]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


# ---------------------------------------------------------------- sources
def noise(d, seed=0): return rng(seed).standard_normal(n(d))
def curve(d, pts, log=False):
    """breakpoints (seconds, value)"""
    t = tt(d); x = [p[0] for p in pts]; y = [np.log(p[1]) if log else p[1] for p in pts]; v = np.interp(t, x, y); return np.exp(v) if log else v
def swept(d, f, width=0.45, seed=0):
    """noise whose colour follows the curve f (Hz): wind, whooshes, risers. width in octaves"""
    N, H = 2048, 512; x = rng(seed).standard_normal(n(d) + N * 2); w = np.hanning(N + 1)[:-1]; out = np.zeros(len(x) + N); fr = np.fft.rfftfreq(N, 1 / SR); fr[0] = 1; lf = np.log2(fr)
    F = np.interp(np.arange(0, len(x) - N, H), np.arange(len(f)) + N, f)
    for i, a in enumerate(range(0, len(x) - N, H)): out[a:a + N] += np.fft.irfft(np.fft.rfft(x[a:a + N] * w) * np.exp(-0.5 * ((lf - np.log2(F[i])) / width) ** 2)) * w
    y = out[N:N + n(d)]; return y / (np.abs(y).max() + 1e-9)
def tone(d, f, dec=None, ph=0.0):
    """sine; f may be a curve; dec = seconds to fall by 60 dB"""
    t = tt(d); p = 2 * np.pi * (np.cumsum(f) / SR if np.ndim(f) else f * t) + ph; y = np.sin(p); return y * np.exp(-6.9 * t / dec) if dec else y
def fade(x, a=0.005, b=0.02):
    y = x.copy(); i, j = min(n(a), len(y)), min(n(b), len(y)); u, v = np.linspace(0, 1, i), np.linspace(1, 0, j)
    if y.ndim == 2: u, v = u[:, None], v[:, None]
    y[:i] *= u; y[-j:] *= v; return y
def bell(d, at=0.4, p=2.0): t = np.linspace(0, 1, n(d)); return np.where(t < at, (t / at) ** p, ((1 - t) / (1 - at)) ** p)
def norm(x, peak_=1.0): return x / (np.abs(x).max() + 1e-9) * peak_
def put(bus, x, t, g=1.0):
    """adds x to the bus at time t (seconds)"""
    i = int(round(t * SR)); x = stereo(x)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(bus) - i)
    if m > 0: bus[i:i + m] += x[:m] * g
def resample(x, r):
    """plays x at r times its speed (tape style)"""
    q = np.arange(int(len(x) / r)) * r
    return np.interp(q, np.arange(len(x)), x) if x.ndim == 1 else np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


# ---------------------------------------------------------------- rooms
_rooms = {}
def room(rt, pre=0.012, bright=6000, seed=7):
    """stereo impulse response of a room: reverberation time, distance of the walls, brightness of the materials"""
    k = (rt, pre, bright)
    if k not in _rooms:
        d = rt * 1.15; t = tt(d); g = rng(seed); out = np.zeros((n(d), 2))
        for c in range(2):
            for a, b, m in ((90, 500, 1.1), (500, 2500, 1.0), (2500, bright, 0.55)): out[:, c] += bp(g.standard_normal(len(t)), a, b) * np.exp(-6.9 * t / (rt * m))
            out[:, c] *= np.minimum(1, t / 0.006 + 0.1)
            for q in range(7): i = n(0.004 + g.random() * min(0.07, rt * 0.08)); out[i, c] += (1 - q / 9) * g.choice([-1, 1]) * 3.2
        out /= np.sqrt((out ** 2).sum(0)).mean(); _rooms[k] = np.concatenate([np.zeros((n(pre), 2)), out])
    return _rooms[k]
def reverb(x, rt, wet, pre=0.012, bright=6000):
    """only the room (no direct sound), at wet dB"""
    x = stereo(x); h = room(rt, pre, bright); return np.stack([fftconvolve(x[:, c], h[:, c]) for c in range(2)], 1) * db(wet)


# ---------------------------------------------------------------- levels
def env(x, a=0.005, r=0.09, step=64):
    """peak follower in blocks"""
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); k = -(-len(m) // step); m = np.pad(m, (0, k * step - len(m))).reshape(k, step).max(1); ca, cr = np.exp(-step / SR / a), np.exp(-step / SR / r); y = np.empty(k); v = 0.0
    for i, q in enumerate(m): c = ca if q > v else cr; v = c * v + (1 - c) * q; y[i] = v
    return np.interp(np.arange(len(x)), np.arange(k) * step + step / 2, y)
def comp(x, thr=-22, ratio=3.0, a=0.005, r=0.09, knee=6.0):
    e = 20 * np.log10(env(x, a, r) + 1e-6) - thr; o = np.where(e <= -knee / 2, 0, np.where(e >= knee / 2, e, (e + knee / 2) ** 2 / (2 * knee))); g = db(-o * (1 - 1 / ratio)); return x * (g[:, None] if x.ndim == 2 else g)
def _kw(x):
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    return lfilter([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621], x, axis=0)
def lufs(x, gate=True):
    """integrated loudness (BS.1770, coefficients of 48 kHz: the error at 44.1 is below 0.2 dB)"""
    x = stereo(x) if x.ndim == 1 else x; y = _kw(x) ** 2; w, h = n(0.4), n(0.1)
    if len(y) < w: return -0.691 + 10 * np.log10(y.mean(0).sum() + 1e-12)
    c = np.concatenate([np.zeros((1, 2)), np.cumsum(y, 0)]); i = np.arange(0, len(y) - w + 1, h); p = ((c[i + w] - c[i]) / w).sum(1); L = -0.691 + 10 * np.log10(p + 1e-12)
    if not gate: return L
    q = p[L > -70]
    if not len(q): return -99.0
    q = p[L > max(-70, -0.691 + 10 * np.log10(q.mean()) - 10)]; return -0.691 + 10 * np.log10(q.mean() + 1e-12)
def level(x, top=-19, ratio=2.4, a=0.12, r=0.7):
    """slow hand on the fader: passages whose loudness goes over `top` LUFS come down, attacks and quiet passages stay as they are"""
    p = (_kw(x) ** 2).sum(1); w = n(0.3); c = np.concatenate([[0], np.cumsum(p)]); i = np.arange(0, len(p), 256); lo, hi = np.maximum(0, i - w // 2), np.minimum(len(p), i + w // 2); L = -0.691 + 10 * np.log10((c[hi] - c[lo]) / (hi - lo) + 1e-12); o = np.maximum(0, L - top) * (1 - 1 / ratio); ca, cr = np.exp(-256 / SR / a), np.exp(-256 / SR / r); y = np.empty(len(o)); v = 0.0
    for k, q in enumerate(o): u = ca if q > v else cr; v = u * v + (1 - u) * q; y[k] = v
    return x * db(-np.interp(np.arange(len(x)), i, y))[:, None]
def limit(x, ceil=-1.2, look=0.004, rel=0.12):
    c = db(ceil); m = np.abs(x).max(1); w = n(look); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(m, (0, w)), w + 1).max(1)[:len(m)]; g = np.minimum(1, c / (from_ + 1e-9)); step = 32; k = -(-len(g) // step); G = np.pad(g, (0, k * step - len(g)), constant_values=1).reshape(k, step).min(1); r = np.exp(-step / SR / rel); v = 1.0; y = np.empty(k)
    for i, q in enumerate(G): v = min(q, 1 - (1 - v) * r); y[i] = v
    s = np.interp(np.arange(len(x)), np.arange(k) * step + step / 2, np.minimum(y, np.minimum(np.roll(y, 1), np.roll(y, -1)))); return np.clip(x * s[:, None], -c, c)
