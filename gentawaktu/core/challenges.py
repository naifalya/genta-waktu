"""Registri tantangan, pemilihan tantangan, dan kesulitan adaptif.

ATURAN PEMISAHAN (wajib):
- TANTANGAN_UMUM boleh dipilih manual atau lewat mode acak ('mix').
- TANTANGAN_BUDAYA hanya berjalan jika alarm diatur manual ke 'budaya'.
- antrean_acak() HANYA membaca TANTANGAN_UMUM. Jangan pernah menambahkan materi budaya ke sana.
"""
import random
from dataclasses import dataclass

TANTANGAN_UMUM = ('shake', 'math', 'tap', 'type', 'dance', 'memory')
TANTANGAN_BUDAYA = ('budaya',)
MODE_ACAK = 'mix'

LABEL = {
    'shake': 'Goyang perangkat',
    'math': 'Soal matematika',
    'tap': 'Ketuk cepat',
    'type': 'Ketik pepatah',
    'dance': 'Ikuti gerakan',
    'memory': 'Ingat urutan nada & warna',
    'mix': 'Acak (hanya tantangan umum)',
    'budaya': 'Kuis Budaya Nusantara',
}
LABEL_PENDEK = {
    'shake': 'Goyang', 'math': 'Matematika', 'tap': 'Ketuk cepat', 'type': 'Ketik pepatah',
    'dance': 'Ikuti gerakan', 'memory': 'Ingat urutan', 'mix': 'Acak umum', 'budaya': 'Budaya',
}
TINGKAT = ['Mudah', 'Sedang', 'Sulit']

# Target per tingkat (Mudah, Sedang, Sulit) - sama dengan versi web
TARGET = {
    'shake': (20, 40, 70),
    'tap': (30, 60, 100),
    'math': (2, 3, 5),
    'memory': (3, 5, 7),
    'dance': (4, 6, 9),
    'budaya': (3, 4, 5),
}


@dataclass(frozen=True)
class Pilihan:
    grup: str      # 'umum' atau 'budaya'
    jenis: str     # kunci tantangan
    kat: str = ''  # kategori budaya (grup budaya saja)

    @property
    def key(self):
        return '%s:%s' % (self.grup, self.jenis)


def antrean_acak():
    """Kumpulan tantangan untuk mode acak: hanya tantangan umum."""
    return list(TANTANGAN_UMUM)


def pilih_tantangan(alarm, rng=None, terakhir=None):
    """Tentukan tantangan yang dijalankan saat alarm berbunyi."""
    rng = rng or random
    if alarm.ch == 'budaya':
        from .culture import KATEGORI
        kat = alarm.bcat if alarm.bcat in KATEGORI else 'semua'
        return Pilihan('budaya', 'kuis', kat)
    if alarm.ch == MODE_ACAK:
        q = antrean_acak()
        pool = [k for k in q if k != terakhir] if len(q) > 1 else q
        return Pilihan('umum', rng.choice(pool))
    return Pilihan('umum', alarm.ch if alarm.ch in TANTANGAN_UMUM else 'math')


# ---------- Kesulitan adaptif ----------
# Tingkat dasar alarm digeser -1..+1 menurut hasil terakhir. Riwayat disimpan per kunci,
# sehingga hasil kuis budaya ('budaya:kuis') tidak memengaruhi tantangan umum ('umum:*').
BATAS_CEPAT_DETIK = 60


def tingkat_efektif(alarm, adapt_map, key):
    dasar = int(alarm.dif)
    if not alarm.adapt:
        return dasar
    return max(0, min(2, dasar + int(adapt_map.get(key, 0))))


def catat_hasil(adapt_map, key, hasil, salah, detik):
    """hasil: 'selesai' atau 'darurat'. Mengembalikan peta baru."""
    m = dict(adapt_map)
    o = int(m.get(key, 0))
    if hasil == 'darurat' or salah >= 3:
        o -= 1
    elif salah == 0 and detik < BATAS_CEPAT_DETIK:
        o += 1
    m[key] = max(-1, min(1, o))
    return m


# ---------- Generator konten tantangan umum ----------
def soal_matematika(tingkat, rng=None):
    r = rng or random
    if tingkat == 0:
        a, b = r.randint(10, 50), r.randint(10, 50)
        return '%d + %d = ?' % (a, b), a + b
    if tingkat == 1:
        a, b, c = r.randint(6, 12), r.randint(6, 12), r.randint(5, 30)
        return '%d × %d + %d = ?' % (a, b, c), a * b + c
    a, b, c = r.randint(12, 25), r.randint(6, 15), r.randint(20, 90)
    return '%d × %d − %d = ?' % (a, b, c), a * b - c


def _pepatah():
    import json
    import os
    with open(os.path.join(os.path.dirname(__file__), 'data', 'pepatah.json'), encoding='utf-8') as f:
        return json.load(f)


def pilih_pepatah(tingkat, rng=None):
    r = rng or random
    pp = sorted(_pepatah(), key=lambda x: len(x[0]))
    pool = pp[:3] if tingkat == 0 else pp[-3:] if tingkat == 2 else pp
    return tuple(r.choice(pool))


def normalisasi_teks(s):
    import re
    s = s.lower()
    s = re.sub(r'[^\w\s-]', '', s)
    return re.sub(r'\s+', ' ', s).strip()


GERAKAN = [
    ('Joget bebas!', 'all'), ('Gerak ke kiri', 'L'), ('Gerak ke kanan', 'R'),
    ('Angkat tangan tinggi-tinggi', 'T'), ('Lompat-lompat!', 'all'),
    ('Goyang pinggul', 'B'), ('Tepuk lalu putar badan', 'all'),
]


def langkah_gerakan(tingkat, rng=None):
    r = rng or random
    return [r.choice(GERAKAN)[0] for _ in range(TARGET['dance'][tingkat])]


def urutan_memori(tingkat, rng=None):
    r = rng or random
    return [r.randrange(4) for _ in range(TARGET['memory'][tingkat])]
