"""Data 38 provinsi (baca saja): rumah adat, alat musik, pakaian & topi adat, sapaan pagi, nada daerah.

Sumber data dan cara membuatnya: tools/data_provinsi.py. Modul ini, seperti culture.py,
tidak mengimpor apa pun dari alarm/tantangan: membaca data budaya tidak memicu alarm.
"""
import json
import os

_PATH = os.path.join(os.path.dirname(__file__), 'data', 'provinsi.json')
with open(_PATH, encoding='utf-8') as _f:
    _RAW = json.load(_f)

SEMUA = list(_RAW['provinsi'])          # urut barat ke timur
SUMBER = dict(_RAW['sumber'])
_ID = {p['id']: p for p in SEMUA}
_NADA = {p['nada']: p for p in SEMUA}
BAWAAN = 'jateng'                        # provinsi awal sebelum pengguna memilih


def by_id(pid):
    return _ID.get(pid)


def dari_nada(nada):
    """Provinsi pemilik nada daerah, atau None untuk nada umum (dentang, sirene, dll.)."""
    return _NADA.get(nada)


def per_pulau():
    """[(pulau, [provinsi...]), ...] untuk daftar pilihan yang dikelompokkan."""
    out = []
    for p in SEMUA:
        if not out or out[-1][0] != p['pulau']:
            out.append((p['pulau'], []))
        out[-1][1].append(p)
    return out


# kata kunci tambahan untuk mengenali provinsi dari teks asal daerah materi budaya
_KATA = {
    'sumbar': ('Minangkabau',), 'sumut': ('Batak', 'Toba'), 'sulsel': ('Toraja', 'Bugis', 'Makassar'),
    'jakarta': ('Betawi', 'Jakarta'), 'ntb': ('Lombok', 'Sasak'), 'ntt': ('Rote', 'Sabu'),
    'papuapegunungan': ('Baliem',), 'diy': ('Yogyakarta',), 'sulut': ('Minahasa',), 'aceh': ('Gayo',),
    'jatim': ('Ponorogo',), 'jabar': ('Sunda',), 'banten': ('Lebak',),
}


def dari_teks(teks):
    """Tebak provinsi dari teks asal daerah, mis. 'Minangkabau, Sumatera Barat' -> sumbar. None bila lintas daerah."""
    t = teks or ''
    # nama terpanjang dulu, supaya 'Papua Pegunungan' tidak tertangkap sebagai 'Papua'
    for p in sorted(SEMUA, key=lambda x: -len(x['nama'])):
        if p['nama'] in t or any(k in t for k in _KATA.get(p['id'], ())):
            return p
    return None


def sapaan(nada, jam):
    """(sapaan, keterangan, id_budaya atau None) untuk layar Selamat Pagi, mengikuti provinsi nada alarm."""
    p = dari_nada(nada)
    if 4 <= jam < 11 and p:
        s = p['sapaan']
        return s['t'], '%s · %s' % (s['b'], p['nama']), p['budaya']
    if 4 <= jam < 11:
        return 'Selamat pagi!', 'Kamu berhasil bangun.', None
    s = 'Selamat siang!' if 11 <= jam < 15 else 'Selamat sore!' if 15 <= jam < 18 else 'Selamat malam!'
    return s, 'Kamu berhasil bangun.', p['budaya'] if p else None
