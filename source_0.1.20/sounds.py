"""Makes the mod's two sounds from scratch: the crackle of a log fire (a loop) and a round of coffee. Used by batch18.py."""
import sys, os, subprocess, numpy as np
R = 44100; r = np.random.default_rng(14)
def band(x, lo, hi, loop=True):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def write(x, name, peak, folder):
    os.makedirs(folder + "/sounds", exist_ok=True); x = x / np.abs(x).max() * peak; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(R), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", f"{folder}/sounds/{name}.ogg"], input=(x * 32767).astype("<i2").tobytes(), check=True)
def fire(sec=14):
    n = sec * R; t = np.arange(n) / n; slow = lambda k: 1 + .35 * np.interp(np.arange(n), np.linspace(0, n, k + 1), (lambda q: np.r_[q, q[0]])(r.normal(0, 1, k))); x = band(r.normal(0, 1, n), 60, 260) * slow(20); x /= x.std(); x *= .055; h = band(r.normal(0, 1, n), 900, 3800) * slow(35); x += h / h.std() * .012
    def pop(at, amp, dec, lo, hi):
        m = int(dec * 9 * R); e = np.exp(-np.arange(m) / (dec * R)); p = band(r.normal(0, 1, m), lo, hi) * e; p = p / np.abs(p).max() * amp; i = (int(at * R) + np.arange(m)) % n; np.add.at(x, i, p)
    for _ in range(sec * 17): pop(r.uniform(0, sec), .04 + .16 * r.random() ** 3, r.uniform(.0006, .0022), 1500, 9000)
    for _ in range(sec * 2): pop(r.uniform(0, sec), r.uniform(.25, .6), r.uniform(.0015, .005), 500, 6500)
    for _ in range(9):                          # a run of cracks
        a = r.uniform(0, sec); [pop(a + q, r.uniform(.15, .8), r.uniform(.001, .006), 350, 6000) for q in np.cumsum(r.exponential(.028, 7))]
    return x
def brew(sec=15, machine=True):
    n = sec * R; t = np.arange(n) / R; e = lambda *p: np.interp(t, [a for a, _ in p], [b for _, b in p]); nz = lambda lo, hi: (lambda q: q / q.std())(band(r.normal(0, 1, n), lo, hi)); x = np.zeros(n)
    def tap(at, f, amp, dec=.018): i = int(at * R); m = int(dec * 10 * R); q = np.arange(m) / R; x[i:i + m] += amp * np.exp(-q / dec) * (np.sin(2 * np.pi * f * q) + .7 * r.normal(0, 1, m) * np.exp(-q / .003))
    tap(.15, 1900, .35); tap(.24, 900, .2)       # the kettle's switch
    bub = np.zeros(n)                            # the water: a rumble that rises, with bubbles
    for _ in range(420): a = 2 + 8.8 * r.random() ** .5; i = int(a * R); d = r.uniform(.008, .03); m = int(d * 6 * R); q = np.arange(m) / R; f = r.uniform(260, 900); m = min(m, n - i); bub[i:i + m] += (np.exp(-q / d) * np.sin(2 * np.pi * (f * q + f * 4 * q * q)))[:m] * r.uniform(.2, 1)
    x += nz(150, 1100) * e((0, 0), (.4, .012), (6, .05), (9.4, .10), (10.6, .09), (11.3, .01), (12, 0)) + bub * .05 * e((0, .2), (6, .6), (10, 1), (11.2, 1), (11.6, 0)) + nz(2500, 7500) * e((0, 0), (5, .004), (9.5, .035), (10.6, .035), (11.2, .004), (12.5, 0)); tap(10.9, 1700, .4); tap(10.98, 800, .2)
    hum = np.sin(2 * np.pi * 50 * t) * .5 + np.sin(2 * np.pi * 100 * t) + .55 * np.sin(2 * np.pi * 200 * t + .4) + .3 * np.sin(2 * np.pi * 300 * t); p = e((0, 0), (3.95, 0), (4.05, 1), (11.9, 1), (12.05, 0)) * machine; x += p * (hum * (1 + .15 * np.sin(2 * np.pi * 7 * t)) * .035 + nz(300, 2400) * .022); tap(3.92, 1300, .3); tap(12.0, 1200, .3)
    for _ in range(170 if machine else 0): a = r.uniform(5.2, 13.2) if r.random() < .93 else r.uniform(13, 14); i = int(a * R); m = min(int(.05 * R), n - i); q = np.arange(m) / R; f = r.uniform(900, 2100); x[i:i + m] += np.exp(-q / .007) * np.sin(2 * np.pi * (f * q + 9000 * q * q)) * r.uniform(.02, .07)
    return x * e((0, 1), (14, 1), (sec, 0))
