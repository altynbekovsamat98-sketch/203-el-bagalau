# Generates a soft piano + pad background track (royalty-free, synthesized).
import numpy as np, wave, sys
SR = 48000
dur = float(sys.argv[2]); out = sys.argv[1]
t = np.arange(int(SR * dur)) / SR
mix = np.zeros_like(t)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
# C - G/B - Am - F, 2.4 s per chord
prog = [[48, 55, 64, 67, 72], [47, 55, 62, 67, 74], [45, 52, 60, 64, 69], [41, 53, 57, 60, 65]]
bar = 2.4
for k in range(int(dur / bar) + 1):
    ch = prog[k % 4]; t0 = k * bar
    seg = (t >= t0) & (t < t0 + bar + 1.5)
    tt = t[seg] - t0
    env = np.minimum(tt / 0.6, 1) * np.exp(-tt * 0.5)
    for m in ch[:3]:
        mix[seg] += 0.05 * env * (np.sin(2*np.pi*hz(m)*tt) + 0.3*np.sin(2*np.pi*hz(m)*1.003*tt))
    # arpeggio "piano" notes
    for j, m in enumerate([ch[2], ch[3], ch[4], ch[3]]):
        n0 = t0 + j * bar / 4
        s = (t >= n0) & (t < n0 + 2.5)
        u = t[s] - n0
        e = np.exp(-u * 2.2) * np.minimum(u / 0.005, 1)
        f = hz(m + 12)
        mix[s] += 0.09 * e * (np.sin(2*np.pi*f*u) + 0.35*np.sin(4*np.pi*f*u) + 0.12*np.sin(6*np.pi*f*u))
# simple reverb-ish echo
d = int(0.23 * SR)
for g in (0.35, 0.2, 0.1):
    mix[d:] += g * mix[:-d]; d += int(0.17 * SR)
fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 3.0))
mix *= np.clip(fade, 0, 1)
mix = mix / np.max(np.abs(mix)) * 0.8
st = np.stack([mix, np.roll(mix, 240)], 1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
