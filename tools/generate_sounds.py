"""Render nada sintetis Genta Waktu menjadi file WAV yang dapat diputar berulang (loop).

Nada-nada ini adalah port langsung dari versi web (Web Audio API). Setiap file berisi tepat
satu siklus pola nada, jadi aman diputar dengan loop=True.

Jalankan:  python tools/generate_sounds.py
Hanya memakai pustaka standar Python (wave, math, array).
"""
import array
import math
import os
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(__file__), '..', 'gentawaktu', 'assets', 'sounds')


def osc(kind, phase):
    p = phase % 1.0
    if kind == 'sine':
        return math.sin(2 * math.pi * p)
    if kind == 'square':
        return 1.0 if p < 0.5 else -1.0
    if kind == 'sawtooth':
        return 2.0 * p - 1.0
    if kind == 'triangle':
        return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p
    raise ValueError(kind)


def render(length_s, notes):
    """notes: daftar (mulai_detik, f1, f2, durasi, jenis, gain)."""
    n = int(length_s * RATE)
    buf = [0.0] * n
    for start, f1, f2, dur, kind, gain in notes:
        s0 = int(start * RATE)
        cnt = int(dur * RATE)
        phase = 0.0
        for i in range(cnt):
            j = s0 + i
            if j >= n:
                break
            t = i / RATE
            f = f1 + (f2 - f1) * (t / dur)
            phase += f / RATE
            if t < 0.02:
                env = t / 0.02
            elif t > dur - 0.04:
                env = max(0.0, (dur - t) / 0.04)
            else:
                env = 1.0
            buf[j] += osc(kind, phase) * gain * env
    peak = max(1e-9, max(abs(x) for x in buf))
    scale = 0.8 / peak
    return array.array('h', (int(max(-1, min(1, x * scale)) * 32767) for x in buf))


def save(name, samples):
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def build():
    S = {}
    S['chime'] = render(2.0, [(0, 880, 880, .3, 'triangle', .5), (.32, 1175, 1175, .45, 'triangle', .5)])
    S['pop'] = render(1.5, [(0, 660, 880, .12, 'sine', .55), (.18, 880, 1100, .14, 'sine', .55)])
    S['harp'] = render(1.8, [(i * .16, f, f, .5, 'sine', .5) for i, f in enumerate([523, 659, 784, 1047])])
    S['siren'] = render(1.0, [(0, 600, 1500, .5, 'sawtooth', .5), (.5, 1500, 600, .5, 'sawtooth', .5)])
    S['beep'] = render(1.0, [(i * .25, 1800, 1800, .1, 'square', .45) for i in range(3)])
    S['horn'] = render(1.4, [(0, 440, 440, .5, 'square', .5), (0, 262, 262, .5, 'sawtooth', .3),
                             (.7, 554, 554, .5, 'square', .5), (.7, 330, 330, .5, 'sawtooth', .3)])
    S['buzzer'] = render(.6, [(0, 150, 150, .45, 'sawtooth', .55), (0, 158, 158, .45, 'square', .35)])
    bell = []
    for i, b in enumerate([880, 1175, 1320, 1175]):
        bell += [(i * .35, b, b, .3, 'triangle', .5), (i * .35, b * 2.01, b * 2.01, .25, 'sine', .25)]
    S['bell'] = render(1.4, bell)
    S['melody'] = render(1.76, [(i * .22, f, f, .2, 'triangle', .55)
                                for i, f in enumerate([523, 659, 784, 1047, 784, 659, 523, 392])])
    S['rocket'] = render(1.2, [(0, 400, 400, .2, 'square', .5), (.25, 900, 900, .2, 'square', .5),
                               (.5, 400, 1400, .6, 'sawtooth', .5)])
    # nada pendek untuk tantangan (tidak di-loop)
    for i, f in enumerate([330, 440, 550, 660]):
        S['mem%d' % i] = render(.3, [(0, f, f, .25, 'sine', .6)])
    S['ok'] = render(.25, [(0, 880, 1175, .2, 'triangle', .5)])
    S['nope'] = render(.3, [(0, 300, 200, .25, 'square', .35)])
    for k, v in S.items():
        save(k, v)
    return sorted(S)


if __name__ == '__main__':
    print('Dibuat:', ', '.join(build()))
