"""Audio for a Blue Glow edit: cleaned-up voice, the music bed ducked under it, soft sound design.
Called by blueglow.py (render(name, spec, out_wav)).  Final loudness -14 LUFS."""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
SR = 48000

def load(path, start=0.0, dur=None, af=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + ["-i", path]
    if af: cmd += ["-af", af]
    cmd += ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)
    return a.reshape(-1, ch).copy()

def db(x): return 10 ** (x / 20)
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x, axis=0)
def lp(x, f, order=2): return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x, axis=0)
def env(n, a, d, p=2.0):
    t = np.arange(n) / n; pk = a
    return np.where(t < pk, (t / pk) ** p, np.clip((1 - t) / (1 - pk), 0, 1) ** d)

def whoosh(d=0.55, lo=260, hi=4200, peak=0.6, seed=1):
    """soft airy pass-by: noise through a band that sweeps up then down, panned across"""
    rng = np.random.default_rng(seed); n = int(d * SR); x = rng.standard_normal(n)
    out = np.zeros(n); steps = 24
    for i in range(steps):
        a, b = i * n // steps, (i + 1) * n // steps
        u = (i + 0.5) / steps; f = lo * (hi / lo) ** (1 - abs(2 * (u ** 0.8) - 1) ** 1.3)
        seg = bp(x, f * 0.7, min(f * 1.4, SR / 2 - 100))
        w = np.zeros(n); w[a:b] = 1; w = np.convolve(w, np.hanning(n // steps * 2 + 1), "same") / (n // steps)
        out += seg * w
    out *= env(n, peak, 2.2, 2.4); out /= np.abs(out).max() + 1e-9
    pan = np.linspace(0.25, 0.75, n)
    return np.stack([out * np.cos(pan * np.pi / 2), out * np.sin(pan * np.pi / 2)], 1)

def thump(d=0.9, f0=62, f1=36):
    """soft low hit (felt more than heard), no click"""
    n = int(d * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 9); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 5.5) * np.clip(t / 0.006, 0, 1)
    x += 0.25 * lp(np.random.default_rng(3).standard_normal(n), 420) * np.exp(-t * 26)
    x /= np.abs(x).max(); return np.stack([x, x], 1)

def neon(d=1.6, f=196.0):
    """neon tube switching on: quiet airy shimmer + a soft tone that blooms and fades"""
    n = int(d * SR); t = np.arange(n) / SR; rng = np.random.default_rng(5)
    e = np.clip(t / 0.18, 0, 1) ** 1.5 * np.exp(-t * 2.6)
    tone = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.002 * i)) / (k ** 1.3) for i, k in enumerate((2, 3, 4, 6)))
    air = bp(rng.standard_normal(n), 5200, 11000) * 0.9
    L = (tone * 0.5 + air) * e; R = (np.roll(tone, 190) * 0.5 + np.roll(air, 300)) * e
    x = np.stack([L, R], 1); return x / np.abs(x).max()

def riser(d=2.4):
    n = int(d * SR); t = np.arange(n) / SR; rng = np.random.default_rng(7); u = t / d
    x = rng.standard_normal(n); out = np.zeros(n); steps = 30
    for i in range(steps):
        a, b = i * n // steps, (i + 1) * n // steps; f = 300 * (20 ** ((i + 0.5) / steps))
        seg = bp(x, f * 0.75, min(f * 1.3, SR / 2 - 100)); w = np.zeros(n); w[a:b] = 1
        out += seg * np.convolve(w, np.hanning(n // steps * 2 + 1), "same") / (n // steps)
    out *= u ** 2.6 * np.clip((1 - u) / 0.012, 0, 1); out /= np.abs(out).max()
    return np.stack([out, out[::1] * 0.9], 1)

def put(mix, x, t, gain_db):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    j = min(len(mix), i + len(x))
    if j > i: mix[i:j] += x[: j - i] * db(gain_db)

# voice chain after the neural denoiser: remove rumble and room "boxiness", add presence and air,
# tame sharp S sounds, even out the level
VOICE_AF = ("highpass=f=80:p=2,equalizer=f=290:t=q:w=1.0:g=-3.2,equalizer=f=520:t=q:w=1.4:g=-1.2,"
            "equalizer=f=4300:t=q:w=0.9:g=3.2,highshelf=f=9000:g=4.5,deesser=i=0.35:m=0.5:f=0.5,"
            "acompressor=threshold=-24dB:ratio=3:attack=8:release=160:makeup=5:knee=6,"
            "acompressor=threshold=-12dB:ratio=6:attack=1:release=60,alimiter=limit=0.89")

def fx(x, af):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af,
                        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, np.float32).copy()

def voice(src, T0, D):
    from denoise import denoise
    full = load(src, 0, None, None, ch=1)[:, 0]            # denoise the whole take so the model has settled by T0
    y = fx(denoise(full, keep=0.10), VOICE_AF)
    return y[int(T0 * SR):int((T0 + D) * SR)]

def render(name, sp, out_wav):
    T0, T1 = sp["trim"]; D = T1 - T0; n = int(D * SR)
    v = voice(sp["src"], T0, D); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    v *= db(-18) / (np.sqrt(np.mean(v[np.abs(v) > 1e-3] ** 2)) + 1e-9)
    v *= np.clip(np.arange(n) / (0.05 * SR), 0, 1) * np.clip((n - np.arange(n)) / (0.25 * SR), 0, 1)
    # music bed, ducked by the voice
    m = load(sp["music"], sp.get("music_at", 0.0), D + 0.5, ch=2); m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
    m *= db(-21.5) / (np.sqrt(np.mean(m ** 2)) + 1e-9)
    e = np.abs(v); win = int(0.05 * SR); e = np.sqrt(np.convolve(e ** 2, np.ones(win) / win, "same"))
    e = sosfiltfilt(butter(1, 2.5, "lowpass", fs=SR, output="sos"), e); e = np.clip(e / db(-24), 0, 1)
    duck = 1 - 0.62 * e                                    # speaking: about -7.5 dB, gaps: full bed
    t = np.arange(n) / SR
    swell = np.ones(n)
    for (a, b, g) in sp.get("swells", []):                 # (t_from, t_to, extra dB) in raw-clip time
        swell *= 1 + (db(g) - 1) * np.clip((t - (a - T0)) / 0.8, 0, 1) * np.clip(((b - T0) - t) / 0.8, 0, 1)
    fade = np.clip(t / sp.get("music_in", 0.12), 0, 1) * np.clip((D - t) / sp.get("music_out", 1.4), 0, 1) ** 1.5
    mix = m * (duck * swell * fade)[:, None] * db(sp.get("music_db", 0.0))
    mix += np.stack([v, v], 1)
    # sound design from the edit decisions
    W1, W2, TH, NE, RI = whoosh(0.5, seed=1), whoosh(0.75, 180, 3200, 0.62, seed=2), thump(), neon(), riser()
    for b in sp.get("blocks", []):
        for ln in b["lines"]:
            for (text, style, tt, px) in ln:
                if style == "wall":
                    put(mix, W2, tt - T0 - 0.46, -25); put(mix, TH, tt - T0 - 0.01, -15); put(mix, NE, tt - T0, -31)
                elif style in ("key", "KEY"):
                    put(mix, W1, tt - T0 - 0.30, -29); put(mix, NE, tt - T0, -36)
                    if style == "key": put(mix, TH, tt - T0 - 0.01, -24)
    for c in sp.get("cards", []):
        for it in c["items"]: put(mix, W1, it["t"] - T0 - 0.26, -27)
    for tt in sp.get("risers", []): put(mix, RI, tt - T0 - 2.4, -30)
    for sh in sp["shots"][1:]: put(mix, W1, sh[0] - T0 - 0.30, sp.get("cut_whoosh_db", -38))
    mix = np.tanh(mix * 1.0)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "pcm_s24le", out_wav], stdin=subprocess.PIPE)
    p.stdin.write(mix.astype(np.float32).tobytes()); p.stdin.close(); p.wait()
