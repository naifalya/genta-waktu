"""Data dan fungsi BACA-SAJA untuk Jelajah Budaya Nusantara.

Modul ini sengaja tidak mengimpor apa pun yang berkaitan dengan alarm atau tantangan:
membaca informasi budaya tidak boleh memicu alarm/tantangan.
"""
import json
import os
from datetime import date

_DATA = os.path.join(os.path.dirname(__file__), 'data', 'budaya.json')
with open(_DATA, encoding='utf-8') as _f:
    _RAW = json.load(_f)

KATEGORI = dict(_RAW['kategori'])          # kunci -> label
PULAU = list(_RAW['pulau'])                 # wilayah, urut barat ke timur
PORTAL = dict(_RAW['portal'])               # sumber telusur umum {t, u}
ENTRI = list(_RAW['entri'])                 # daftar materi


def by_id(eid):
    for e in ENTRI:
        if e['id'] == eid:
            return e
    return None


def _hari_ke(d):
    return (d - date(1970, 1, 1)).days


def budaya_hari_ini(d=None):
    d = d or date.today()
    return ENTRI[_hari_ke(d) % len(ENTRI)]


def fakta_bersumber():
    """Hanya fakta yang punya sumber spesifik yang dapat diperiksa."""
    return [e for e in ENTRI if e.get('f') and e.get('s')]


def tahukah_hari_ini(d=None):
    d = d or date.today()
    F = fakta_bersumber()
    t = F[(_hari_ke(d) * 5 + 2) % len(F)]
    if t is budaya_hari_ini(d):
        t = F[(F.index(t) + 1) % len(F)]
    return t


def wilayah_terisi():
    return [p for p in PULAU if any(e['p'] == p for e in ENTRI)]


def saring(kat='', wilayah='', cari=''):
    q = (cari or '').lower().strip()
    out = []
    for e in ENTRI:
        if kat and e['k'] != kat:
            continue
        if wilayah and e['p'] != wilayah:
            continue
        if q:
            teks = ' '.join([e['n'], e['d'], e['r'], KATEGORI[e['k']], e['p']]).lower()
            if q not in teks:
                continue
        out.append(e)
    return out
