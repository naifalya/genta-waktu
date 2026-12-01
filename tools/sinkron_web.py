"""Sinkronkan data versi web (web/genta-waktu.html) dengan sumber Python.

Web adalah satu file HTML. Bagian yang berasal dari data Python ditandai /*<NAMA>*/ ... /*</NAMA>*/
dan diisi ulang oleh skrip ini, jadi data budaya, 38 provinsi, topi Si Genta, pemandangan, dan
nada daerah selalu sama dengan aplikasi Android.

Jalankan dari folder proyek (setelah tools/data_provinsi.py dan tools/nada_daerah.py):
    python tools/sinkron_web.py
"""

import base64
import json
import os
import re
import sys

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(AKAR, 'tools'))
sys.path.insert(0, AKAR)

import maskot  # noqa: E402
import pemandangan  # noqa: E402

HTML = os.path.join(AKAR, 'web', 'genta-waktu.html')
DATA = os.path.join(AKAR, 'gentawaktu', 'core', 'data')
NADA_LAMA = ('gamelan', 'angklung', 'talempong', 'suling')   # sudah tertanam sejak versi awal


def js(nilai):
    return json.dumps(nilai, ensure_ascii=False, separators=(',', ':'))


def blok_budaya():
    d = json.load(open(os.path.join(DATA, 'budaya.json'), encoding='utf-8'))
    return 'var BUDAYA=' + js(d['entri']) + ';'


def blok_genta():
    prov = json.load(open(os.path.join(DATA, 'provinsi.json'), encoding='utf-8'))['provinsi']
    ringkas = [{'id': p['id'], 'n': p['nama'], 'pulau': p['pulau'], 'rumah': p['rumah'], 'musik': p['musik']['n'],
                'topi': p['topi']['n'], 'bentuk': p['topi']['bentuk'], 'sapa': [p['sapaan']['t'], p['sapaan']['b']],
                'nada': p['nada'], 'budaya': p['budaya'], 'rb': p['rumah_bentuk']} for p in prov]
    return ('var PROV=' + js(ringkas) + ';\nvar KATA_PROV=' + js(_kata()) + ';\nvar GENTA_AKS=' + js(maskot.AKSESORI) + ';')


def _kata():
    from gentawaktu.core import provinsi
    return {k: list(v) for k, v in provinsi._KATA.items()}


def blok_langit():
    w = ('pagi', 'siang', 'malam')
    prov = json.load(open(os.path.join(DATA, 'provinsi.json'), encoding='utf-8'))['provinsi']
    bentuk = sorted({p['rumah_bentuk'] for p in prov})

    def ramping(svg):
        return re.sub(r'>\s+<', '><', svg.replace(' width="390" height="330"', ' preserveAspectRatio="xMidYMax slice"', 1))

    langit = {x: ramping(pemandangan.pemandangan(x)) for x in w}
    dasar = {x: ramping(pemandangan.pemandangan(x, tanpa_rumah=True)) for x in w}
    rumah = {b: ramping(pemandangan.lapisan_rumah(b)).replace('#FFFFFF', 'currentColor') for b in bentuk}
    return ('var LANGIT=' + js(langit) + ';\nvar LANGIT_DASAR=' + js(dasar) + ';\nvar RUMAH_SVG=' + js(rumah) +
            ';\nvar WARNA_RUMAH=' + js(pemandangan.WARNA_RUMAH) + ';')


def blok_nada():
    folder = os.path.join(AKAR, 'web', 'nada')
    isi = {}
    for f in sorted(os.listdir(folder)):
        k = f[:-4]
        if f.endswith('.mp3') and k not in NADA_LAMA:
            isi[k] = base64.b64encode(open(os.path.join(folder, f), 'rb').read()).decode()
    return 'Object.assign(window.NADA,' + js(isi) + ');'


def ganti(html, nama, isi):
    pola = re.compile(r'/\*<%s>\*/.*?/\*</%s>\*/' % (nama, nama), re.S)
    assert pola.search(html), 'penanda %s tidak ditemukan' % nama
    return pola.sub(lambda m: '/*<%s>*/%s/*</%s>*/' % (nama, isi, nama), html, count=1)


def main():
    html = open(HTML, encoding='utf-8').read()
    for nama, f in (('BUDAYA', blok_budaya), ('GENTA', blok_genta), ('LANGIT', blok_langit), ('NADA_DAERAH', blok_nada)):
        html = ganti(html, nama, f())
    open(HTML, 'w', encoding='utf-8').write(html)
    print('web/genta-waktu.html diperbarui (%d KB)' % (len(html.encode()) // 1024))


if __name__ == '__main__':
    main()
