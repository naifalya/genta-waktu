"""Nada alarm daerah untuk 34 provinsi (empat lainnya memakai nada lama: gamelan, angklung, talempong, suling).

Setiap nada adalah sintesis ORISINAL yang meniru KARAKTER alat musik provinsi itu (bukan rekaman):
  gong     : bilah logam bergetar panjang (gamelan, bonang, garantung)
  kayu     : bilah kayu pendek dan jernih (kolintang, kelintang kayu, polopalo, jatung utang)
  bambu    : tabung bambu berongga (rindik, gamolan)
  gendang  : kulit gendang dengan nada turun (gordang, dol, ganda, rampak bedug, gendang beleq)
  tifa     : gendang tinggi khas timur
  serunai  : tiup lidah ganda yang nyaring (serune kalee)
  suling   : tiup bambu lembut dengan getaran
  pikon    : harpa mulut bambu yang berdengung
  triton   : tiup kerang yang rendah dan bergeser
  tanjidor : tiup logam (terompet, klarinet) + tambur
  akordeon : lidah logam dipompa, berakor
  gambus/sampe/kecapi/sasando : alat petik (Karplus-Strong) dengan kecerahan berbeda
  rebab    : alat gesek dengan vibrato
Melodi dibuat dari tangga nada pentatonis (slendro/pelog-ish/mayor) dengan benih acak = id provinsi,
jadi hasilnya selalu sama setiap kali dibuat ulang.

Kebutuhan: numpy, ffmpeg (untuk OGG Vorbis dan MP3).  Jalankan:  python tools/nada_daerah.py
"""
import json
import os
import random
import subprocess
import tempfile
import wave
import zlib

import numpy as np

SR = 22050
ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'gentawaktu', 'assets', 'sounds')
WEB = os.path.join(ROOT, 'web', 'nada')

TANGGA = {
    'slendro': [0, 2.4, 4.8, 7.2, 9.6],
    'pelog': [0, 1, 3, 7, 8],
    'mayor': [0, 2, 4, 7, 9],
    'minor': [0, 3, 5, 7, 10],
    'melayu': [0, 1, 4, 5, 7],
}


def f(semi, dasar):
    return dasar * 2 ** (semi / 12)


def env(n, serang=.005, lepas=1.0):
    t = np.arange(n) / SR
    e = np.exp(-t / max(lepas, 1e-3))
    a = int(serang * SR)
    if a > 0:
        e[:a] *= np.linspace(0, 1, a)
    return e


def logam(fr, dur, lepas=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * fr * t) + .6 * np.sin(2 * np.pi * fr * 1.004 * t)
         + .35 * np.sin(2 * np.pi * fr * 2.76 * t) * np.exp(-t * 3) + .2 * np.sin(2 * np.pi * fr * 5.4 * t) * np.exp(-t * 6))
    return y * env(n, .003, lepas)


def kayu(fr, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * fr * t) + .5 * np.sin(2 * np.pi * fr * 3.9 * t) * np.exp(-t * 25)
    return y * env(n, .002, .18)


def bambu(fr, dur, getar=False):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * fr * t) + .4 * np.sin(2 * np.pi * fr * 3 * t) * np.exp(-t * 8)
    if getar:
        y *= .6 + .4 * np.sin(2 * np.pi * 14 * t)
    return y * env(n, .004, .45)


def gendang(fr, dur, tinggi=False):
    n = int(dur * SR)
    t = np.arange(n) / SR
    turun = fr * (1 + 1.5 * np.exp(-t * 30))
    fase = 2 * np.pi * np.cumsum(turun) / SR
    rng = np.random.default_rng(int(fr))
    bising = rng.standard_normal(n) * np.exp(-t * (60 if tinggi else 40)) * .5
    return (np.sin(fase) + bising) * env(n, .001, .12 if tinggi else .22)


def tiup(fr, dur, terang=.5, vibrato=5.0, napas=.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr_t = fr * (1 + .006 * np.sin(2 * np.pi * vibrato * t))
    fase = 2 * np.pi * np.cumsum(fr_t) / SR
    y = sum((terang ** (k - 1)) * np.sin(k * fase) / k ** .3 for k in range(1, 9))
    rng = np.random.default_rng(int(fr * 10))
    y = y + napas * rng.standard_normal(n)
    e = np.minimum(1, t / .06) * np.minimum(1, (dur - t) / .08)
    return y * np.clip(e, 0, 1)


def pikon(fr, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fase = 2 * np.pi * fr * t
    sapu = 3 + 2.5 * np.sin(2 * np.pi * 1.2 * t)               # resonansi mulut bergeser
    y = sum(np.sin(k * fase) * np.exp(-((k - sapu) ** 2) / 2) for k in range(1, 10))
    return y * np.clip(np.minimum(1, t / .02) * np.minimum(1, (dur - t) / .05), 0, 1)


def petik(fr, dur, terang=.996, redam=.5):
    """Karplus-Strong: dawai dipetik."""
    n = int(dur * SR)
    p = max(2, int(SR / fr))
    rng = np.random.default_rng(int(fr * 7))
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = terang * (redam * buf[i % p] + (1 - redam) * buf[(i + 1) % p])
    return out


def campur(panjang, nada):
    """nada: daftar (mulai_detik, sinyal). Hasil dinormalisasi."""
    y = np.zeros(int(panjang * SR))
    for mulai, s in nada:
        a = int(mulai * SR)
        b = min(len(y), a + len(s))
        y[a:b] += s[:b - a]
    y /= max(1e-9, np.max(np.abs(y)))
    return y * .85


# keluarga bunyi -> (tangga, nada dasar Hz, ketukan detik, pembuat bunyi)
KELUARGA = {
    'gong': ('slendro', 392, .32, lambda fr, d: logam(fr, d)),
    'kayu': ('mayor', 523, .18, lambda fr, d: kayu(fr, d)),
    'bambu': ('pelog', 587, .22, lambda fr, d: bambu(fr, d)),
    'gendang': ('minor', 110, .2, None),
    'tifa': ('minor', 180, .16, None),
    'serunai': ('melayu', 587, .26, lambda fr, d: tiup(fr, d, .75, 6, .02)),
    'suling': ('pelog', 784, .34, lambda fr, d: tiup(fr, d, .25, 5, .06)),
    'pikon': ('mayor', 196, .3, lambda fr, d: pikon(fr, d)),
    'triton': ('minor', 147, .6, lambda fr, d: tiup(fr * np.linspace(1, 1.06, int(d * SR)).mean(), d, .55, 3, .04)),
    'tanjidor': ('mayor', 392, .24, lambda fr, d: tiup(fr, d, .7, 4.5, .01)),
    'akordeon': ('melayu', 440, .26, lambda fr, d: tiup(fr, d, .65, 0.1, .0) + .7 * tiup(fr * 1.003, d, .65, 0.1, .0)),
    'gambus': ('melayu', 294, .2, lambda fr, d: petik(fr, d, .995, .5)),
    'sampe': ('mayor', 392, .2, lambda fr, d: petik(fr, d, .997, .6)),
    'kecapi': ('pelog', 440, .17, lambda fr, d: petik(fr, d, .996, .55)),
    'sasando': ('mayor', 523, .14, lambda fr, d: petik(fr, d, .998, .6)),
    'rebab': ('pelog', 392, .4, lambda fr, d: tiup(fr, d, .8, 5.5, .015)),
}


def lagu(pid, bunyi):
    """Satu siklus nada (6-8 detik) yang aman diputar berulang."""
    rng = random.Random(zlib.crc32(pid.encode()))
    tangga, dasar, ketuk, buat = KELUARGA[bunyi]
    skala = TANGGA[tangga]
    nada = []
    t = 0.0
    if bunyi in ('gendang', 'tifa'):                    # pola ritme + sedikit melodi gong kecil
        pola = [rng.choice([1, 1, .5, .5, 2]) for _ in range(16)]
        for i, k in enumerate(pola):
            tinggi = bunyi == 'tifa' or i % 4 == 3
            fr = dasar * (1.6 if tinggi else 1) * rng.choice([1, 1, 1.12])
            nada.append((t, gendang(fr, .5, tinggi)))
            if i % 4 == 0:
                nada.append((t, .35 * logam(f(rng.choice(skala), 523), 1.2, .8)))
            t += ketuk * k
        return campur(max(t, 6.0), nada)
    jumlah = int(6.5 / ketuk)
    langkah = 0
    for i in range(jumlah):
        langkah = max(0, min(9, langkah + rng.choice([-2, -1, -1, 1, 1, 2])))
        oktaf, derajat = divmod(langkah, 5)
        fr = f(skala[derajat] + 12 * oktaf, dasar)
        panjang = ketuk * (2 if i % 8 == 7 else 1)
        if i % 8 == 7 or rng.random() > .15:
            nada.append((t, buat(fr, panjang * (3 if bunyi in ('gong', 'sasando', 'sampe') else 1.4))))
        if bunyi in ('tanjidor', 'akordeon') and i % 4 == 0:   # akor iringan
            for s in (0, 4 if tangga == 'mayor' else 3, 7):
                nada.append((t, .35 * buat(f(s, dasar / 2), ketuk * 3.5)))
        if bunyi == 'tanjidor' and i % 2 == 0:
            nada.append((t, .5 * gendang(120, .3)))
        t += panjang
    return campur(t + .6, nada)


def simpan(y, nama):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WEB, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
        jalur = tmp.name
    with wave.open(jalur, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    try:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', jalur, '-c:a', 'libvorbis', '-q:a', '2',
                        os.path.join(OUT, nama + '.ogg')], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', jalur, '-c:a', 'libmp3lame', '-b:a', '40k',
                        os.path.join(WEB, nama + '.mp3')], check=True)
    finally:
        os.unlink(jalur)


def main():
    data = json.load(open(os.path.join(ROOT, 'gentawaktu', 'core', 'data', 'provinsi.json'), encoding='utf-8'))
    lama = {'gamelan', 'angklung', 'talempong', 'suling'}
    dibuat = []
    for p in data['provinsi']:
        if p['nada'] in lama:
            continue
        simpan(lagu(p['id'], p['bunyi']), p['nada'])
        dibuat.append(p['nada'])
    print(len(dibuat), 'nada daerah dibuat')


if __name__ == '__main__':
    main()
