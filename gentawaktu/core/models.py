"""Model data alarm dan agenda, plus migrasi data lama."""
from dataclasses import asdict, dataclass, field, fields

from .challenges import MODE_ACAK, TANTANGAN_BUDAYA, TANTANGAN_UMUM
from .culture import KATEGORI

# Hari memakai konvensi versi web: 0 = Minggu ... 6 = Sabtu
HARI = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab']
URUTAN_HARI = [1, 2, 3, 4, 5, 6, 0]


def hari_js(dt):
    """Ubah datetime.weekday() (Senin=0) ke konvensi 0=Minggu."""
    return (dt.weekday() + 1) % 7


def _jam_valid(t, default):
    try:
        h, m = str(t).split(':')
        h, m = int(h), int(m)
        if 0 <= h < 24 and 0 <= m < 60:
            return '%02d:%02d' % (h, m)
    except (ValueError, AttributeError):
        pass
    return default


@dataclass
class Alarm:
    id: int
    time: str = '06:00'
    label: str = ''
    days: list = field(default_factory=lambda: [1, 2, 3, 4, 5])
    sound: str = 'gamelan'
    vol: int = 15
    ch: str = 'math'          # salah satu TANTANGAN_UMUM, 'mix', atau 'budaya'
    bcat: str = 'semua'       # kategori kuis budaya (hanya dipakai jika ch == 'budaya')
    adapt: bool = True
    dif: int = 1
    note: str = ''
    speak: bool = True
    vib: bool = True
    on: bool = True
    tunda_menit: int = 5      # jeda bangunkan ulang (3/5/10/15)
    tunda_maks: int = 3       # berapa kali dibangunkan ulang (1/2/3/5)
    cek_bangun: bool = False  # tanya "masih bangun?" beberapa menit setelah dimatikan
    lewati: str = ''          # 'YYYY-MM-DD HH:MM' kemunculan yang dilewati sekali
    naik: bool = True         # volume naik bertahap dari 'vol' ke 100% dalam 25 detik

    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)}
        a = cls(**{k: v for k, v in dict(d).items() if k in names})
        return a.normalized()

    def normalized(self):
        """Bersihkan nilai tak dikenal (mis. dari versi lama) agar aman dipakai."""
        self.time = _jam_valid(self.time, '06:00')
        self.days = sorted({int(x) for x in (self.days or []) if str(x).lstrip('-').isdigit() and 0 <= int(x) <= 6})
        if self.ch == 'dance':      # tantangan 'Ikuti gerakan' sudah dihapus: ganti ke Goyang HP
            self.ch = 'shake'
        if self.ch not in TANTANGAN_UMUM and self.ch not in TANTANGAN_BUDAYA and self.ch != MODE_ACAK:
            self.ch = 'math'
        if self.bcat != 'semua' and self.bcat not in KATEGORI:
            self.bcat = 'semua'
        try:
            self.dif = max(0, min(2, int(self.dif)))
        except (TypeError, ValueError):
            self.dif = 1
        try:
            self.vol = max(5, min(100, int(self.vol)))
        except (TypeError, ValueError):
            self.vol = 15
        self.adapt = self.adapt is not False
        self.tunda_menit = self.tunda_menit if self.tunda_menit in (3, 5, 10, 15) else 5
        self.tunda_maks = self.tunda_maks if self.tunda_maks in (0, 1, 2, 3, 5) else 3
        self.cek_bangun = bool(self.cek_bangun)
        self.lewati = str(self.lewati or '')
        self.naik = self.naik is not False
        self.label = str(self.label or '')[:40]
        self.note = str(self.note or '')[:200]
        return self

    def to_dict(self):
        return asdict(self)

    @property
    def sekali(self):
        return not self.days


PENGATURAN_AWAL = {
    'bunyi_maks': 5,          # menit sebelum dering berhenti sendiri lalu tertunda otomatis
    'mendatang': 30,          # menit sebelum alarm untuk notifikasi "alarm mendatang" (0 = mati)
    'cek_bangun_menit': 3,    # menit setelah dimatikan untuk bertanya "masih bangun?"
    'kurangi_animasi': False,
    'langit': True,           # pemandangan tab Alarm mengikuti jam (pagi/siang/malam)
    'kenalan': False,         # layar perkenalan sudah dilihat
    'provinsi': '',           # provinsi asal pengguna ('' = belum dipilih); lihat core/provinsi.py
    'jatah_darurat': 2,       # berapa kali mode darurat boleh dipakai per 7 hari (1, 2, 3, atau 5)
}


def pengaturan_bersih(d):
    p = dict(PENGATURAN_AWAL)
    p.update({k: v for k, v in (d or {}).items() if k in PENGATURAN_AWAL})
    if p['bunyi_maks'] not in (1, 3, 5, 10):
        p['bunyi_maks'] = 5
    if p['mendatang'] not in (0, 15, 30, 60, 120):
        p['mendatang'] = 30
    if p['cek_bangun_menit'] not in (2, 3, 5):
        p['cek_bangun_menit'] = 3
    if p['jatah_darurat'] not in (1, 2, 3, 5):
        p['jatah_darurat'] = 2
    p['kurangi_animasi'] = bool(p['kurangi_animasi'])
    p['langit'] = p['langit'] is not False
    p['kenalan'] = bool(p['kenalan'])
    from . import provinsi
    if not provinsi.by_id(p['provinsi']):
        p['provinsi'] = ''
    return p


@dataclass
class Agenda:
    id: int
    time: str = '09:00'
    date: str = ''            # '' = setiap hari, atau 'YYYY-MM-DD'
    text: str = ''
    snd: str = 'chime'
    vol: int = 60
    rep: int = 30             # ulangi pengingat tiap N detik sampai dikonfirmasi
    speak: bool = True

    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)}
        g = cls(**{k: v for k, v in dict(d).items() if k in names})
        g.time = _jam_valid(g.time, '09:00')
        g.text = str(g.text or '')[:80]
        if g.rep not in (15, 30, 60):
            g.rep = 30
        return g

    def to_dict(self):
        return asdict(self)
