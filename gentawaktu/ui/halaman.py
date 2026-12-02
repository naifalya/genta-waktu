"""Dasar bersama semua halaman: teks bantu (hari, hitung mundur, alasan terlewat), kelas Halaman, layar kosong."""
from datetime import datetime

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen

from ..core import culture
from ..core.models import HARI, URUTAN_HARI
from . import gerak as G
from .theme import FONT_DISP, SP, C, maskot
from .widgets import (
    GulirAman,
    Kolom,
    Teks,
    TombolIkon,
    latar_tenun,
)

HARI1 = ['M', 'S', 'S', 'R', 'K', 'J', 'S']
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
CH = {'shake': ('Goyang HP', 'Goyangkan HP sampai penuh'), 'math': ('Matematika', 'Jawab beberapa soal hitungan'),
      'tap': ('Ketuk cepat', 'Ketuk terus tanpa jeda'), 'type': ('Ketik pepatah', 'Ketik ulang pepatah Nusantara'),
      'memory': ('Ingat urutan', 'Ulangi urutan nada & warna'),
      'mix': ('Acak', 'Pilih otomatis dari tantangan umum'), 'budaya': ('Kuis Budaya Nusantara', 'Jawab kuis seputar budaya')}
CHI = {'shake': 'ch_shake', 'math': 'ch_math', 'tap': 'ch_tap', 'type': 'ch_type',
       'memory': 'ch_memory', 'mix': 'ch_mix', 'budaya': 'budaya'}
KIC = {k: 'k_' + k for k in ('musik', 'tari', 'bahasa', 'kuliner', 'rumah', 'cerita', 'main', 'lain')}
KPENDEK = {'musik': 'Alat musik', 'tari': 'Tarian', 'bahasa': 'Bahasa', 'kuliner': 'Kuliner', 'rumah': 'Rumah adat',
           'cerita': 'Cerita rakyat', 'main': 'Permainan', 'lain': 'Kriya'}


def teks_ch(a):
    if a.ch == 'budaya':
        return 'Kuis budaya' + ('' if a.bcat == 'semua' else ' · ' + culture.KATEGORI[a.bcat])
    return CH[a.ch][0]


def teks_hari(days):
    if not days:
        return 'Sekali'
    if len(days) == 7:
        return 'Setiap hari'
    if sorted(days) == [1, 2, 3, 4, 5]:
        return 'Hari kerja'
    if sorted(days) == [0, 6]:
        return 'Akhir pekan'
    return ', '.join(HARI[d] for d in URUTAN_HARI if d in days)


def dalam(t, now=None):
    now = now or datetime.now()
    m = max(0, round((t - now).total_seconds() / 60))
    j, m = divmod(m, 60)
    if j >= 24:
        return '%d hari %d jam' % divmod(j, 24)
    return ('%d jam %d menit' % (j, m)) if j else ('%d menit' % m if m else 'kurang dari 1 menit')


def teks_lewati(x):
    return kapan(datetime.strptime(x, '%Y-%m-%d %H:%M'))


def kapan(t):
    """datetime -> 'Sab 09:40' (nama hari lebih mudah dibaca daripada tanggal angka)."""
    return '%s %s' % (HARI[(t.weekday() + 1) % 7], t.strftime('%H:%M'))


def teks_alasan(r, singkat=False):
    d = r.get('dicoba', [])
    if r.get('alasan') == 'tidak_sempat':
        from ..core.mesin import penyebab_tidak_sempat
        return ('Tidak sempat berbunyi · ' if singkat else 'Tidak sempat berbunyi. ') + penyebab_tidak_sempat(r, singkat)
    if singkat:
        return 'Dibangunkan %d×, tak ada respons' % len(d) if len(d) > 1 else 'Tak ada respons'
    return 'Tak ada respons · ' + ' · '.join(d)


def _esc(s):
    from kivy.utils import escape_markup
    return escape_markup(s)


def kosong(suasana, judul, ket):
    """Keadaan kosong dengan Si Genta (suasana: 'tidur'/'senang', atau None tanpa maskot)."""
    k = Kolom(spacing=dp(6), padding=(0, dp(36)))
    if suasana:
        k.add_widget(G.melayang(Image(source=maskot(suasana), size_hint=(None, None), size=(dp(110), dp(110)),
                                      pos_hint={'center_x': .5})))
    k.add_widget(Teks(judul, 'h2', font=FONT_DISP, tebal=True, rata='center'))
    k.add_widget(Teks(ket, 'kecil', C['muted'], rata='center'))
    return k


# ================================================================ dasar
class Halaman(Screen):
    tab = None

    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        latar_tenun(self)                       # kain mori + pola tenun samar
        self.akar = BoxLayout(orientation='vertical')
        self.add_widget(self.akar)

    def gulir(self, bawah=dp(120), atas=SP['sm']):
        sv = GulirAman(bar_width=0, effect_cls='ScrollEffect')     # roda jam tetap bisa digeser
        isi = Kolom(padding=(SP['xl'], atas, SP['xl'], bawah), spacing=SP['md'])
        sv.add_widget(isi)
        return sv, isi

    def judul_tab(self, judul, ket=None, warna=None):
        k = Kolom(spacing=dp(4), padding=(dp(2), dp(18), 0, dp(6)))
        k.add_widget(Teks(judul, 'h1', warna or C['text'], font=FONT_DISP, tebal=True))
        if ket:
            k.add_widget(Teks(ket, 'kecil', C['muted']))
        return k

    def kepala_tab(self, judul, *tombol, warna=None):
        """Baris judul tab + tombol di kanan (mis. + dan ⚙)."""
        b = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(6))
        b.add_widget(self.judul_tab(judul, warna=warna))
        for t in tombol:
            t.pos_hint = {'center_y': .45}
            b.add_widget(t)
        return b

    def fab(self, saat_tekan, label):
        b = TombolIkon('plus', C['on_gold'], latar=C['gold'], ukuran=dp(58), ukuran_ikon=dp(26), label=label, radius=dp(20))
        b.pos_hint = {'right': .95}
        b.y = dp(86)
        b.bind(on_release=lambda *a: saat_tekan())
        self.add_widget(b)
        return b

    def on_pre_enter(self, *a):
        self.segarkan()
        if self.tab:                       # tab utama: isi muncul bergantian dari atas (±0,3 detik)
            G.masuk_berurutan(self.anak_masuk())

    def anak_masuk(self):
        """Widget yang dianimasikan masuk saat tab dibuka (diisi oleh tiap tab)."""
        return []

    def segarkan(self):
        pass
