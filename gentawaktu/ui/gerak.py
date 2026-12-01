"""Semua animasi kecil Genta Waktu di satu tempat.

Prinsip: gerak singkat dan alami (150-450 ms, melambat di akhir), hanya untuk memberi tanda
("tombol tertekan", "layar berganti", "Si Genta hidup"), tidak untuk hiasan yang mengganggu.
Semua fungsi di sini otomatis mati bila pengguna menyalakan Pengaturan > Kurangi animasi.

Cara kerja: widget diberi "matriks" sendiri (PushMatrix/Translate/Scale ... PopMatrix) di kanvasnya,
sehingga widget bisa digeser/diperbesar tanpa mengganggu tata letak (BoxLayout dsb.).
"""

import math
import weakref

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.event import EventDispatcher
from kivy.graphics import PopMatrix, PushMatrix, Scale, Translate
from kivy.metrics import dp
from kivy.properties import NumericProperty


def gerak_aktif():
    """False bila pengguna memilih Kurangi animasi."""
    app = App.get_running_app()
    ctl = getattr(app, 'ctl', None)
    return not (ctl and ctl.atur.get('kurangi_animasi'))


class Gerak(EventDispatcher):
    """Geser (dx, dy) dan skala sebuah widget lewat kanvas, tanpa mengubah tata letaknya."""

    dx = NumericProperty(0)
    dy = NumericProperty(0)
    skala = NumericProperty(1)

    def __init__(self, w):
        super().__init__()
        self.w = w
        self._t, self._s = Translate(), Scale()
        for i, ins in enumerate((PushMatrix(), self._t, self._s)):
            w.canvas.before.insert(i, ins)        # paling awal: berlaku untuk bayangan, isi, dan anak
        w.canvas.after.add(PopMatrix())
        self.bind(dx=self._ubah, dy=self._ubah, skala=self._ubah)
        w.bind(pos=self._ubah, size=self._ubah)
        self._ubah()

    def _ubah(self, *a):
        self._t.x, self._t.y = self.dx, self.dy
        self._s.origin = self.w.center
        self._s.x = self._s.y = self.skala


def gerak(w):
    """Ambil (atau pasang sekali) objek Gerak milik widget."""
    g = getattr(w, '_gerak', None)
    if g is None:
        g = w._gerak = Gerak(w)
    return g


def nanti(detik, f):
    if detik:
        Clock.schedule_once(lambda dt: f(), detik)
    else:
        f()


# ---------------------------------------------------------------- gerak siap pakai
def pop(w, tunda=0, dari=.6):
    """Muncul sambil 'memantul' (dipakai Si Genta & gelembung sapaan)."""
    if not gerak_aktif():
        return w
    g = gerak(w)
    g.skala, w.opacity = dari, 0
    nanti(tunda, lambda: (Animation(skala=1, d=.45, t='out_back').start(g),
                          Animation(opacity=1, d=.18).start(w)))
    return w


def masuk(w, tunda=0, jarak=dp(12)):
    """Muncul pelan dari sedikit di bawah (dipakai daftar & kartu)."""
    if not gerak_aktif():
        return w
    g = gerak(w)
    g.dy, w.opacity = -jarak, 0
    nanti(tunda, lambda: (Animation(dy=0, d=.32, t='out_cubic').start(g),
                          Animation(opacity=1, d=.24, t='out_quad').start(w)))
    return w


def masuk_berurutan(daftar, jeda=.045, maks=8):
    """Beberapa widget muncul bergantian dari atas ke bawah (berhenti setelah `maks` agar tidak lambat)."""
    for i, w in enumerate(daftar[:maks]):
        masuk(w, tunda=i * jeda)


def geser_masuk(w, arah=1, jarak=dp(36)):
    """Ganti langkah/isi: masuk dari kanan (arah=1) atau kiri (arah=-1) sambil memudar."""
    if not gerak_aktif():
        return w
    g = gerak(w)
    g.dx, w.opacity = jarak * arah, 0
    Animation(dx=0, d=.34, t='out_cubic').start(g)
    Animation(opacity=1, d=.26, t='out_quad').start(w)
    return w


def melayang(w, jarak=dp(5), periode=2.2):
    """Si Genta naik-turun pelan selama terlihat di layar ("bernapas").

    Memakai Clock + weakref: begitu widget dibuang (layar dibangun ulang), gerakan berhenti sendiri.
    """
    if not gerak_aktif():
        return w
    gerak(w)
    ref, mulai = weakref.ref(w), Clock.get_time()   # weakref: jangan menahan widget agar bisa dibuang

    def langkah(dt):
        widget = ref()
        if widget is None:
            return False                         # widget sudah dibuang: hentikan
        if widget.get_root_window() is not None:  # hanya bergerak bila tampil di layar
            widget._gerak.dy = jarak * math.sin(2 * math.pi * (Clock.get_time() - mulai) / periode)
    Clock.schedule_interval(langkah, 1 / 30)
    return w


def tekan(w, turun):
    """Umpan balik tombol: saat ditekan sedikit mengecil, saat dilepas memantul kembali."""
    if not gerak_aktif():
        return
    g = gerak(w)
    Animation.cancel_all(g, 'skala')
    if turun:
        Animation(skala=.95, d=.07, t='out_quad').start(g)
    else:
        (Animation(skala=.95, d=.04) + Animation(skala=1, d=.32, t='out_back')).start(g)


class Putar(EventDispatcher):
    """Sudut putar untuk gambar yang digambar langsung di kanvas (mis. Si Genta di kartu alarm)."""

    sudut = NumericProperty(0)

    def __init__(self, rotate):
        super().__init__()
        self.bind(sudut=lambda *a: setattr(rotate, 'angle', self.sudut))


def goyang(putar):
    """Si Genta diketuk: goyang kiri-kanan sebentar seperti lonceng."""
    if not gerak_aktif():
        return
    Animation.cancel_all(putar)
    (Animation(sudut=12, d=.09, t='out_quad') + Animation(sudut=-10, d=.14, t='in_out_sine')
     + Animation(sudut=6, d=.12, t='in_out_sine') + Animation(sudut=0, d=.22, t='out_back')).start(putar)
