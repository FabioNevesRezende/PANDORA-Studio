"""Procedural sound-effect generator for the chibi story engine.

Makes every effect type the films use (whoosh for blur-whips, gunshot, bullet whizz, wet impact, fire,
paper slap, gavel, door slam, footsteps, crowd, wind, engine idle, ambience beds) from noise and oscillators,
so you own every sound outright. No shimmer, jingle or bell sounds are generated on purpose.

  python sfx_gen.py --out sfx            # writes all effects as 48 kHz mono WAV (a few variants each)
  python sfx_gen.py --out sfx --only whoosh gunshot --variants 5

Needs: Python 3.9+, numpy. Optional: scipy (not required).
"""
import argparse, os, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=0.3, shape=3.0):
    """attack-release envelope with exponential tail"""
    x = np.linspace(0, 1, n)
    att = np.clip(x / max(a, 1e-4), 0, 1) if a > 0 else 1
    rel = np.exp(-shape * x / max(r, 1e-4))
    return att * rel


def onepole_lp(x, cutoff):
    """one-pole low-pass; cutoff may be an array (swept filter)"""
    c = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def hp(x, cutoff):
    return x - onepole_lp(x, cutoff)


def bandnoise(n, lo, hi):
    w = rng.standard_normal(n)
    return hp(onepole_lp(w, hi), lo)


def norm(x, peak=0.89):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


# ---------------------------------------------------------------- effects
def whoosh(d=0.35, up=True):
    n = int(SR * d); x = np.linspace(0, 1, n)
    sweep = (300 + 5200 * (x if up else 1 - x) ** 1.5)
    body = onepole_lp(rng.standard_normal(n), sweep)
    e = np.sin(np.pi * x) ** 1.6
    return norm(hp(body, 120) * e)


def gunshot(d=0.9):
    n = int(SR * d)
    crack = bandnoise(n, 900, 9000) * env(n, 0.0005, 0.04, 8)
    boom = onepole_lp(rng.standard_normal(n), 220) * env(n, 0.002, 0.5, 6) * 6
    thump = np.sin(2 * np.pi * 55 * t_axis(d)) * env(n, 0.001, 0.25, 9)
    tail = bandnoise(n, 200, 2500) * env(n, 0.02, 0.9, 4) * 0.25
    return norm(crack + boom + thump + tail)


def bullet_whizz(d=0.45):
    n = int(SR * d); t = t_axis(d); x = t / d
    f = 3200 - 2200 * x  # doppler drop
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4
    air = onepole_lp(rng.standard_normal(n), 2000 + 4000 * np.sin(np.pi * x))
    return norm((tone + air) * np.sin(np.pi * x) ** 3)


def impact(d=0.5, wet=True):
    n = int(SR * d); t = t_axis(d)
    thud = np.sin(2 * np.pi * (90 - 40 * t / d) * t) * env(n, 0.001, 0.18, 7)
    smack = bandnoise(n, 400, 4000) * env(n, 0.0005, 0.05, 9)
    sq = bandnoise(n, 1500, 6000) * env(n, 0.01, 0.25, 5) * (0.5 if wet else 0)
    return norm(thud * 1.4 + smack + sq)


def fire(d=4.0):
    n = int(SR * d)
    roar = onepole_lp(rng.standard_normal(n), 400) * 3
    roar *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t_axis(d))
    crackle = np.zeros(n)
    for _ in range(int(d * 35)):
        i = rng.integers(0, n - 2000); L = rng.integers(200, 1500)
        crackle[i:i + L] += bandnoise(L, 1500, 9000) * env(L, 0.0002, 0.02, 10) * rng.uniform(0.3, 1)
    return norm(roar + crackle * 1.5)


def fire_whoosh(d=1.4):
    return norm(whoosh(d, up=True) * 0.6 + fire(d) * 0.6 * np.linspace(0, 1, int(SR * d)))


def paper_slap(d=0.25):
    n = int(SR * d)
    return norm(bandnoise(n, 600, 7000) * env(n, 0.0005, 0.06, 7) + np.sin(2 * np.pi * 120 * t_axis(d)) * env(n, 0.001, 0.05, 9) * 0.5)


def gavel(d=0.5):
    n = int(SR * d); t = t_axis(d)
    knock = sum(np.sin(2 * np.pi * f * t) * env(n, 0.0005, r, 8) * a for f, r, a in ((180, 0.12, 1), (430, 0.06, 0.6), (910, 0.03, 0.3)))
    return norm(knock + bandnoise(n, 1000, 6000) * env(n, 0.0002, 0.01, 10) * 0.5)


def door_slam(d=0.9):
    n = int(SR * d); t = t_axis(d)
    body = np.sin(2 * np.pi * 70 * t) * env(n, 0.001, 0.3, 6) * 1.5
    rattle = bandnoise(n, 300, 3000) * env(n, 0.001, 0.4, 7)
    return norm(body + rattle + impact(d, wet=False) * 0.5)


def footstep(d=0.3, heavy=True):
    n = int(SR * d)
    return norm(onepole_lp(rng.standard_normal(n), 300 if heavy else 900) * env(n, 0.002, 0.08, 8) * 3 + bandnoise(n, 2000, 8000) * env(n, 0.001, 0.02, 10) * 0.3)


def footsteps(d=3.0, rate=1.8, heavy=True):
    out = np.zeros(int(SR * d))
    for k in range(int(d * rate)):
        i = max(0, int((k / rate + rng.uniform(-0.02, 0.02)) * SR))
        s = footstep(0.3, heavy) * rng.uniform(0.7, 1)
        L = min(len(s), len(out) - i)
        if L > 0:
            out[i:i + L] += s[:L]
    return norm(out)


def crowd(d=4.0, angry=True):
    n = int(SR * d); out = np.zeros(n)
    for _ in range(40 if angry else 25):  # many formant-filtered voices
        f0 = rng.uniform(100, 240); t = t_axis(d)
        vib = 1 + 0.05 * np.sin(2 * np.pi * rng.uniform(3, 7) * t + rng.uniform(0, 6))
        voice = np.sign(np.sin(2 * np.pi * np.cumsum(np.full(n, f0) * vib) / SR))
        voice = onepole_lp(voice, rng.uniform(700, 1500))
        amp = np.clip(onepole_lp(rng.standard_normal(n), 3) * 40, 0, None)
        out += voice * amp
    return norm(hp(out, 120) + bandnoise(n, 300, 3000) * 0.2)


def wind(d=3.0):
    n = int(SR * d); x = t_axis(d)
    gust = 0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * x) ** 2
    return norm(onepole_lp(rng.standard_normal(n), 300 + 1200 * gust) * gust)


def engine_idle(d=4.0):
    t = t_axis(d); f = 28 + 1.5 * np.sin(2 * np.pi * 0.3 * t)
    puff = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6
    return norm(onepole_lp(puff, 250) + onepole_lp(rng.standard_normal(len(t)), 150) * 0.5)


def ambience(d=10.0, night=False):
    n = int(SR * d)
    bed = onepole_lp(rng.standard_normal(n), 180) * 2 + bandnoise(n, 200, 1200) * 0.15
    if night:  # crickets: short filtered chirps (not tonal bells)
        for _ in range(int(d * 6)):
            i = rng.integers(0, n - 3000); L = 2400
            bed[i:i + L] += bandnoise(L, 3500, 5500) * env(L, 0.002, 0.1, 6) * 0.25
    return norm(bed, 0.3)


def low_hit(d=1.2):
    n = int(SR * d); t = t_axis(d)
    return norm(np.sin(2 * np.pi * (60 - 25 * t / d) * t) * env(n, 0.002, 0.8, 4) + onepole_lp(rng.standard_normal(n), 120) * env(n, 0.001, 0.3, 6))


EFFECTS = {
    "whoosh": lambda: whoosh(0.3), "whoosh_long": lambda: whoosh(0.6), "gunshot": gunshot, "bullet_whizz": bullet_whizz,
    "impact_wet": lambda: impact(0.5, True), "impact_dry": lambda: impact(0.4, False), "fire": fire, "fire_whoosh": fire_whoosh,
    "paper_slap": paper_slap, "gavel": gavel, "door_slam": door_slam, "footsteps_heavy": lambda: footsteps(3, 1.8, True),
    "crowd_angry": lambda: crowd(4, True), "crowd_murmur": lambda: crowd(5, False) * 0.6, "wind_gust": wind, "engine_idle": engine_idle,
    "ambience_day": lambda: ambience(10, False), "ambience_night": lambda: ambience(10, True), "low_hit": low_hit,
}


def write_wav(path, x):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="sfx")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--variants", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for name, fn in EFFECTS.items():
        if a.only and name not in a.only:
            continue
        for v in range(a.variants):
            rng = np.random.default_rng(1000 + v * 17 + sum(map(ord, name)) % 997)
            globals()["rng"] = rng
            write_wav(os.path.join(a.out, f"{name}_{v + 1}.wav"), fn())
        print("made", name)
