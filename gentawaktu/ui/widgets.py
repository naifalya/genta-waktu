"""Komponen antarmuka Genta Waktu (Kivy). Pola mengikuti aplikasi jam bawaan:
daftar berkelompok, kepala halaman Batal/Judul/Simpan, roda jam, saklar, dan kontrol segmen."""
from kivy.animation import Animation
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.graphics.texture import Texture
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, ColorProperty, NumericProperty, ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

from . import gerak as G
from .theme import FONT_BODY, FONT_DISP, SP, TOUCH, C, R, fs, ikon


def gelap(rgba, k=.12):
    r, g, b, a = rgba
    return (r * (1 - k), g * (1 - k), b * (1 - k), a)


def campur(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def tekstur_gradien(warna, vertikal=True):
    n, titik, buf = 64, len(warna) - 1, bytearray()
    for i in (range(n - 1, -1, -1) if vertikal else range(n)):
        t = i / (n - 1) * titik
        k = min(int(t), titik - 1)
        buf += bytes(int(max(0, min(1, v)) * 255) for v in campur(warna[k], warna[k + 1], t - k))
    tex = Texture.create(size=(1, n) if vertikal else (n, 1), colorfmt='rgba')
    tex.blit_buffer(bytes(buf), colorfmt='rgba', bufferfmt='ubyte')
    tex.mag_filter = tex.min_filter = 'linear'
    return tex


# ---------------------------------------------------------------- teks & ikon
class Teks(Label):
    """Label yang membungkus baris dan tingginya mengikuti isi."""

    def __init__(self, teks='', ukuran='isi', warna=None, font=FONT_BODY, tebal=False, rata='left', baris=None, **kw):
        kw.setdefault('size_hint_y', None)
        super().__init__(text=teks, font_size=fs(ukuran) if isinstance(ukuran, str) else ukuran,
                         color=warna or C['text'], font_name=font, bold=tebal, halign=rata, valign='middle', **kw)
        if baris:
            self.max_lines, self.shorten, self.shorten_from = baris, True, 'right'
        # Poppins (judul) sudah punya jarak baris bawaan yang tinggi di Kivy; Inter (isi) diberi sedikit ruang
        self.line_height = 1.0 if font == FONT_DISP else 1.2
        self.bind(width=lambda *a: setattr(self, 'text_size', (self.width, None)),
                  texture_size=lambda *a: setattr(self, 'height', self.texture_size[1]))


class Sebaris(Label):
    def __init__(self, teks='', ukuran='isi', warna=None, font=FONT_BODY, tebal=False, **kw):
        super().__init__(text=teks, font_size=fs(ukuran) if isinstance(ukuran, str) else ukuran,
                         color=warna or C['text'], font_name=font, bold=tebal, size_hint=(None, None), **kw)
        self.bind(texture_size=lambda *a: setattr(self, 'size', self.texture_size))


def Seksi(teks):
    """Judul kelompok kecil berhuruf kapital (seperti pengaturan aplikasi jam)."""
    t = Teks(teks.upper(), 'mini', C['muted'], tebal=True, padding=(dp(4), 0))
    return t


class Ikon(Image):
    def __init__(self, nama, warna=None, ukuran=dp(22), **kw):
        super().__init__(source=ikon(nama), color=warna or C['text'], size_hint=(None, None), size=(ukuran, ukuran), **kw)


# ---------------------------------------------------------------- tata letak
class Permukaan(BoxLayout):
    warna = ColorProperty((0, 0, 0, 0))
    garis = ColorProperty((0, 0, 0, 0))
    radius = NumericProperty(R['md'])
    tekstur = ObjectProperty(None, allownone=True)
    # gaya "tebal": bayangan padat di bawah (seperti tombol mainan), bukan bayangan kabur
    tebal = NumericProperty(0)
    bayangan = ColorProperty((0, 0, 0, 0))
    # sudut berbeda-beda: [kiri-atas, kanan-atas, kanan-bawah, kiri-bawah] (None = semua sama)
    sudut = ObjectProperty(None, allownone=True)

    def __init__(self, otomatis=False, **kw):
        kw.pop('angkat', None)
        super().__init__(**kw)
        with self.canvas.before:
            self._bc = Color(rgba=self.bayangan)
            self._b = RoundedRectangle()
            self._c = Color(rgba=self.warna)
            self._r = RoundedRectangle()
            self._lc = Color(rgba=self.garis)
            self._l = Line(width=dp(1))
        self.bind(pos=self._gambar, size=self._gambar, warna=self._gambar, garis=self._gambar,
                  radius=self._gambar, tekstur=self._gambar, tebal=self._gambar, bayangan=self._gambar,
                  sudut=self._gambar)
        if otomatis:
            self.size_hint_y = None
            self.bind(minimum_height=self.setter('height'))
        self._gambar()

    def _gambar(self, *a):
        r = max(0, min(self.radius, self.width / 2, self.height / 2))
        self._bc.rgba = self.bayangan if self.tebal else (0, 0, 0, 0)
        rr = list(self.sudut) if self.sudut else [r]
        self._b.pos, self._b.size, self._b.radius = (self.x, self.y - self.tebal), self.size, rr
        self._c.rgba = (1, 1, 1, 1) if self.tekstur else self.warna
        self._r.texture = self.tekstur
        self._r.pos, self._r.size, self._r.radius = self.pos, self.size, rr
        self._lc.rgba = self.garis
        if self.width > 2 and self.height > 2:
            self._l.rounded_rectangle = (self.x + .5, self.y + .5, self.width - 1, self.height - 1, max(1, r))
        if self.sudut:
            self._lc.rgba = (0, 0, 0, 0)      # garis tepi hanya untuk sudut yang seragam


class Kartu(Permukaan):
    def __init__(self, **kw):
        kw.setdefault('orientation', 'vertical')
        kw.setdefault('padding', (SP['xl'], SP['lg']))
        kw.setdefault('spacing', SP['sm'])
        kw.setdefault('warna', C['s1'])
        kw.setdefault('garis', C['s2'])
        kw.setdefault('radius', R['lg'])
        kw.setdefault('tebal', dp(4))
        kw.setdefault('bayangan', C['s2'])
        super().__init__(otomatis=True, **kw)


class Kolom(BoxLayout):
    def __init__(self, **kw):
        kw.setdefault('orientation', 'vertical')
        kw.setdefault('spacing', SP['md'])
        super().__init__(size_hint_y=None, **kw)
        self.bind(minimum_height=self.setter('height'))


class Celah(Widget):
    def __init__(self, tinggi=SP['sm'], **kw):
        super().__init__(size_hint_y=None, height=tinggi, **kw)


class GulirDatar(ScrollView):
    def __init__(self, tinggi=dp(52), **kw):
        super().__init__(do_scroll_y=False, size_hint_y=None, height=tinggi, bar_width=0, **kw)
        self.isi = BoxLayout(orientation='horizontal', size_hint=(None, 1), spacing=SP['sm'], padding=(0, dp(4)))
        self.isi.bind(minimum_width=self.isi.setter('width'))
        super().add_widget(self.isi)

    def tambah(self, w):
        self.isi.add_widget(w)

    def kosongkan(self):
        self.isi.clear_widgets()


# ---------------------------------------------------------------- tombol
NOL = (0, 0, 0, 0)
VARIAN = {
    #             latar        teks             garis
    'primer': (C['gold'], C['on_gold'], NOL),
    'sekunder': (C['s2'], C['text'], NOL),
    'garis': (NOL, C['text'], C['line']),
    'teks': (NOL, C['gold_hi'], NOL),
    'bahaya': (NOL, C['red'], NOL),
    'bahaya_penuh': (C['red_d'], (1, 1, 1, 1), NOL),
    'tinta': (C['ink'], C['paper'], NOL),
    'kertas': (C['paper2'], C['ink'], NOL),
    # layar dering (latar mengkudu)
    'putih': (C['putih'], C['mengkudu'], NOL),
    'kaca': ((1, 1, 1, .14), C['putih'], (1, 1, 1, .45)),
}


class Tombol(ButtonBehavior, Permukaan):
    # 0 = diam, 1 = tertekan penuh (muka tombol turun menutupi bayangannya, seperti tombol mainan)
    tekanan = NumericProperty(0)

    def __init__(self, teks='', varian='primer', ikon=None, padat=False, tinggi=dp(52), ukuran='isi', **kw):
        kw.setdefault('padding', (dp(18), 0))
        kw.setdefault('spacing', dp(6))
        kw.setdefault('radius', R['md'])
        super().__init__(orientation='horizontal', size_hint_y=None, height=tinggi, **kw)
        bg, fg, gr = VARIAN[varian]
        self._bg, self.warna, self.garis = bg, bg, gr
        if bg[3] == 1:                       # tombol berisi: tebal seperti tombol mainan
            self.tebal, self.bayangan = dp(4), (C['mengkudu_d'] if varian == 'putih' else gelap(bg, .25))
        self.add_widget(Widget())
        self.ikon = None
        if ikon:
            self.ikon = Ikon(ikon, fg, dp(20), pos_hint={'center_y': .5})
            self.add_widget(self.ikon)
        self.label = Sebaris(teks, ukuran, fg, tebal=True, pos_hint={'center_y': .5})
        self.add_widget(self.label)
        self.add_widget(Widget())
        if padat:
            self.size_hint_x = None
            self.label.bind(texture_size=self._lebar)
            self._lebar()
        self.bind(state=self._tekan, disabled=lambda *a: setattr(self, 'opacity', .4 if self.disabled else 1),
                  tekanan=self._tekanan)

    def _lebar(self, *a):
        w = self.label.texture_size[0] + self.padding[0] * 2 + ((self.ikon.width + self.spacing) if self.ikon else 0)
        self.width = max(w, TOUCH)

    def _tekan(self, *a):
        down = self.state == 'down'
        self.warna = ((.17, .11, .08, .06) if self._bg[3] == 0 else gelap(self._bg)) if down else self._bg
        if self._bg[3] < 1:                  # tombol tipis/transparan: cukup mengecil lalu memantul
            G.tekan(self, down)
            return
        Animation.cancel_all(self, 'tekanan')
        if not G.gerak_aktif():
            self.tekanan = 1 if down else 0
        elif down:
            Animation(tekanan=1, d=.06, t='out_quad').start(self)
        else:                                # klik cepat tetap terlihat: turun dulu, lalu memantul naik
            (Animation(tekanan=1, d=.05) + Animation(tekanan=0, d=.3, t='out_back')).start(self)

    def _tekanan(self, *a):
        G.gerak(self).dy = -dp(3) * self.tekanan
        self.tebal = max(0, dp(4) - dp(3) * self.tekanan)

    @property
    def teks(self):
        return self.label.text

    @teks.setter
    def teks(self, v):
        self.label.text = v


class TombolIkon(ButtonBehavior, Widget):
    def __init__(self, nama, warna=None, latar=None, ukuran=TOUCH, ukuran_ikon=dp(22), label='', radius=None, **kw):
        super().__init__(size_hint=(None, None), size=(ukuran, ukuran), **kw)
        self._latar, self.label_aksesibel = latar or NOL, label
        with self.canvas.before:
            self._c = Color(rgba=self._latar)
            self._e = RoundedRectangle(radius=[radius if radius is not None else ukuran / 2])
        self.img = Ikon(nama, warna, ukuran_ikon)
        self.add_widget(self.img)
        self.bind(pos=self._atur, size=self._atur, state=self._tekan)
        self._atur()

    def _atur(self, *a):
        self._e.pos, self._e.size = self.pos, self.size
        self.img.center = self.center

    def _tekan(self, *a):
        down = self.state == 'down'
        self._c.rgba = ((1, 1, 1, .08) if self._latar[3] == 0 else gelap(self._latar)) if down else self._latar
        G.tekan(self, down)


class Saklar(ButtonBehavior, Widget):
    aktif = BooleanProperty(False)
    _t = NumericProperty(0)

    def __init__(self, aktif=False, **kw):
        super().__init__(size_hint=(None, None), size=(dp(60), TOUCH), **kw)
        with self.canvas:
            self._ct = Color()
            self._track = RoundedRectangle(radius=[dp(16)])
            self._ck = Color()
            self._knob = Ellipse()
        self.bind(pos=self._gambar, size=self._gambar, _t=self._gambar)
        self.aktif = aktif
        self._t = 1 if aktif else 0

    def on_release(self):
        self.aktif = not self.aktif

    def on_aktif(self, *a):
        Animation.cancel_all(self, '_t')
        Animation(_t=1 if self.aktif else 0, d=.2, t='out_quad').start(self)

    def _gambar(self, *a):
        w, h = dp(52), dp(32)
        x, y = self.center_x - w / 2, self.center_y - h / 2
        self._ct.rgba = campur(C['s3'], C['gold'], self._t)
        self._ck.rgba = campur(C['muted'], C['on_gold'], self._t)
        self._track.pos, self._track.size = (x, y), (w, h)
        k = dp(26)
        self._knob.pos, self._knob.size = (x + dp(3) + (w - k - dp(6)) * self._t, y + dp(3)), (k, k)


class Bilah(Widget):
    nilai = NumericProperty(0)
    isi = ColorProperty(C['gold_d'])
    latar = ColorProperty((0, 0, 0, .1))

    def __init__(self, tinggi=dp(8), **kw):
        super().__init__(size_hint_y=None, height=tinggi, **kw)
        with self.canvas:
            self._cl = Color()
            self._bg = RoundedRectangle()
            self._ci = Color()
            self._fg = RoundedRectangle()
        self.bind(pos=self._gambar, size=self._gambar, nilai=self._gambar, isi=self._gambar, latar=self._gambar)
        self._gambar()

    def atur(self, v, animasi=True):
        v = max(0.0, min(1.0, v))
        Animation.cancel_all(self, 'nilai')
        if animasi:
            Animation(nilai=v, d=.18, t='out_quad').start(self)
        else:
            self.nilai = v

    def _gambar(self, *a):
        r = [self.height / 2]
        self._cl.rgba, self._ci.rgba = self.latar, self.isi
        self._bg.pos, self._bg.size, self._bg.radius = self.pos, self.size, r
        self._fg.pos, self._fg.radius = self.pos, r
        self._fg.size = (max(self.height, self.width * self.nilai) if self.nilai > .001 else 0, self.height)


class Segmen(Permukaan):
    def __init__(self, opsi, nilai=None, saat_pilih=None, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(48), padding=dp(4), spacing=dp(4),
                         warna=C['s2'], radius=R['md'], **kw)
        self.saat_pilih, self.tombol = saat_pilih, {}
        for v, teks in opsi:
            b = Tombol(teks, 'teks', tinggi=dp(40), ukuran='kecil', radius=R['sm'], padding=(dp(6), 0))
            b.bind(on_release=lambda w, v=v: self.pilih(v))
            self.tombol[v] = b
            self.add_widget(b)
        self.pilih(nilai if nilai is not None else opsi[0][0], panggil=False)

    def pilih(self, v, panggil=True):
        self.nilai = v
        for k, b in self.tombol.items():
            on = k == v
            b._bg = C['gold'] if on else NOL
            b.warna = b._bg
            b.label.color = C['on_gold'] if on else C['muted']
        if panggil and self.saat_pilih:
            self.saat_pilih(v)


class Cip(ButtonBehavior, Permukaan):
    aktif = BooleanProperty(False)

    def __init__(self, teks, aktif=False, bulat=False, **kw):
        kw.pop('aksen', None)
        kw.pop('palet', None)
        super().__init__(orientation='horizontal', size_hint=(None, None), height=dp(44),
                         padding=(dp(16), 0) if not bulat else (0, 0), radius=R['pill'], **kw)
        self.label = Sebaris(teks, 'kecil', tebal=True, pos_hint={'center_y': .5})
        if bulat:
            self.width = dp(44)
            self.add_widget(Widget())
        self.add_widget(self.label)
        if bulat:
            self.add_widget(Widget())
        else:
            self.label.bind(texture_size=lambda *a: setattr(self, 'width', self.label.texture_size[0] + dp(32)))
        self.bind(aktif=self._gaya, state=self._gaya)
        self.aktif = aktif
        self._gaya()

    def _gaya(self, *a):
        self.warna, self.label.color = (C['gold'], C['on_gold']) if self.aktif else (C['s2'], C['muted'])
        if self.state == 'down':
            self.warna = gelap(self.warna)


class Isian(Permukaan):
    """Kolom teks satu baris bergaya kartu."""

    def __init__(self, teks='', petunjuk='', maks=None, banyak_baris=False, **kw):
        super().__init__(size_hint_y=None, height=dp(96) if banyak_baris else dp(54), warna=C['s1'], garis=C['line'],
                         radius=R['md'], padding=(dp(6), 0), **kw)
        self.input = TextInput(text=teks, hint_text=petunjuk, multiline=banyak_baris, write_tab=False,
                               background_normal='', background_active='', background_color=NOL,
                               foreground_color=C['text'], cursor_color=C['gold'], hint_text_color=C['faint'],
                               selection_color=(.14, .2, .42, .25), font_name=FONT_BODY, font_size=sp(16),
                               padding=[dp(12), dp(16), dp(12), dp(12)])
        if maks:
            self.input.bind(text=lambda w, t: setattr(w, 'text', t[:maks]) if len(t) > maks else None)
        self.input.bind(focus=lambda w, f: setattr(self, 'garis', C['gold_d'] if f else C['line']))
        self.add_widget(self.input)

    @property
    def teks(self):
        return self.input.text

    @teks.setter
    def teks(self, v):
        self.input.text = v


# ---------------------------------------------------------------- daftar berkelompok
class KotakDaftar(Permukaan):
    """Wadah baris berkelompok dengan pemisah tipis antarbaris."""

    def __init__(self, **kw):
        super().__init__(otomatis=True, orientation='vertical', warna=C['s1'], garis=C['line'], radius=R['lg'], **kw)

    def tambah(self, baris):
        if self.children:
            baris.pemisah = True
        self.add_widget(baris)
        return baris


class BarisDaftar(ButtonBehavior, BoxLayout):
    """Satu baris: ikon, judul (+ keterangan), nilai, lalu panah / centang / widget kanan."""

    def __init__(self, judul, ket=None, ikon=None, nilai=None, kanan='chev', terpilih=False, warna_judul=None,
                 rata=None, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(64 if ket else 56),
                         padding=(dp(16), dp(8)), spacing=dp(14), **kw)
        self.pemisah = False
        with self.canvas.before:
            self._cb = Color(rgba=NOL)
            self._bg = Rectangle()
            self._cl = Color(rgba=C['line'])
            self._ln = Rectangle()
        self.bind(pos=self._gambar, size=self._gambar, state=self._gambar)
        if ikon:
            self.add_widget(Ikon(ikon, C['gold'], dp(22), pos_hint={'center_y': .5}))
        # kolom teks setinggi isinya; baris ikut memanjang bila isinya tinggi (mis. jam besar)
        kol = BoxLayout(orientation='vertical', spacing=dp(1), size_hint_y=None, pos_hint={'center_y': .5})
        kol.bind(minimum_height=kol.setter('height'))
        tinggi_min = self.height
        kol.bind(height=lambda w, h: setattr(self, 'height', max(tinggi_min, h + dp(18))))
        self.judul = Teks(judul, 'isi', warna_judul or (C['gold_hi'] if terpilih else C['text']), baris=1,
                          rata=rata or 'left')
        kol.add_widget(self.judul)
        self.ket = None
        if ket:
            self.ket = Teks(ket, 'mini', C['muted'], baris=2, rata=rata or 'left')
            kol.add_widget(self.ket)
        self.add_widget(kol)
        self.nilai = None
        if nilai is not None:
            self.nilai = Teks(nilai, 'kecil', C['muted'], rata='right', baris=1, size_hint_x=.48, pos_hint={'center_y': .5})
            self.add_widget(self.nilai)
        if kanan == 'chev':
            self.add_widget(Ikon('next', C['faint'], dp(18), pos_hint={'center_y': .5}))
        elif kanan == 'check':
            ik = Ikon('check', C['gold'], dp(20), pos_hint={'center_y': .5})
            ik.opacity = 1 if terpilih else 0
            self.add_widget(ik)
        elif isinstance(kanan, Widget):
            kanan.pos_hint = {'center_y': .5}
            self.add_widget(kanan)

    def _gambar(self, *a):
        self._cb.rgba = C['s2'] if self.state == 'down' else NOL
        self._bg.pos, self._bg.size = self.pos, self.size
        self._cl.rgba = C['line'] if self.pemisah else NOL
        self._ln.pos, self._ln.size = (self.x, self.top - 1), (self.width, 1)

    def on_parent(self, *a):
        self._gambar()


def baris_saklar(judul, aktif, saat_ubah, ikon=None, ket=None):
    s = Saklar(aktif)
    s.bind(aktif=lambda w, v: saat_ubah(v))
    b = BarisDaftar(judul, ket, ikon, kanan=s)
    b.bind(on_release=lambda *a: setattr(s, 'aktif', not s.aktif))
    return b


class KepalaHalaman(BoxLayout):
    """Kepala halaman: aksi kiri (Batal / ‹ Kembali), judul di tengah, aksi kanan (Simpan)."""

    def __init__(self, judul, kiri='Batal', saat_kiri=None, kanan=None, saat_kanan=None, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(56), padding=(dp(4), 0), **kw)
        self.add_widget(self._aksi(kiri, saat_kiri, kembali=kiri not in ('Batal',)))
        self.judul = Teks(judul, 'judul', tebal=True, rata='center', baris=1, pos_hint={'center_y': .5})
        self.add_widget(self.judul)
        self.add_widget(self._aksi(kanan, saat_kanan) if kanan else Widget(size_hint_x=None, width=dp(96)))

    def _aksi(self, teks, cb, kembali=False):
        b = Tombol(teks or '', 'teks', ikon='back' if kembali else None, tinggi=dp(44), ukuran='isi',
                   padding=(dp(8), 0), size_hint_x=None, width=dp(96))
        if cb:
            b.bind(on_release=lambda *a: cb())
        return b


class RodaAngka(Widget):
    """Roda angka: geser naik/turun atau ketuk angka di atas/bawah. Menampilkan 5 angka, tengah disorot."""
    nilai = NumericProperty(0)

    def __init__(self, maks, nilai=0, saat_ubah=None, **kw):
        super().__init__(size_hint=(None, None), size=(dp(96), dp(240)), **kw)
        self.maks, self.saat_ubah, self._sisa = maks, saat_ubah, 0
        self.lbl = [Label(font_name=FONT_DISP, font_size=sp(34), size_hint=(None, None)) for _ in range(5)]
        for l in self.lbl:
            self.add_widget(l)
        self.bind(pos=self._tata, size=self._tata, nilai=self._tata)
        self.nilai = nilai

    def _tata(self, *a):
        for i, l in enumerate(self.lbl):
            d = i - 2
            l.text = '%02d' % ((self.nilai + d) % self.maks)
            l.size = (self.width, dp(48))
            l.pos = (self.x, self.y + dp(96) - d * dp(48))
            l.color = C['text'] if d == 0 else (C['faint'][0], C['faint'][1], C['faint'][2], 1 - abs(d) * .35)

    def ubah(self, d):
        self.nilai = (self.nilai + d) % self.maks
        if self.saat_ubah:
            self.saat_ubah()

    def on_touch_down(self, t):
        if self.collide_point(*t.pos):
            t.grab(self)
            t.ud['roda_y0'], t.ud['roda_geser'] = t.y, False
            return True
        return super().on_touch_down(t)

    def on_touch_move(self, t):
        if t.grab_current is not self:
            return super().on_touch_move(t)
        self._sisa += t.dy
        while abs(self._sisa) >= dp(28):
            arah = 1 if self._sisa > 0 else -1
            self.ubah(arah)          # geser ke atas = angka naik (seperti roda)
            self._sisa -= arah * dp(28)
            t.ud['roda_geser'] = True
        return True

    def on_touch_up(self, t):
        if t.grab_current is not self:
            return super().on_touch_up(t)
        t.ungrab(self)
        self._sisa = 0
        if not t.ud.get('roda_geser'):
            d = round((t.y - (self.y + dp(120))) / dp(48))
            if d:
                self.ubah(-d)
        return True


class GulirAman(ScrollView):
    """ScrollView yang TIDAK mencuri geseran dari roda jam (RodaAngka).

    ScrollView Kivy biasanya menunggu sebentar untuk menebak apakah sentuhan itu "menggulir halaman".
    Akibatnya geseran naik/turun di roda jam malah menggulir halaman. Di sini: bila sentuhan dimulai
    di atas roda, guliran halaman dimatikan sampai jari diangkat, sehingga roda langsung bisa digeser.
    """

    def on_touch_down(self, t):
        if self.collide_point(*t.pos) and self._di_atas_roda(t):
            t.ud['gulir_aman'] = self
            self._simpan = self.do_scroll_y
            self.do_scroll_y = False        # halaman diam; sentuhan langsung diteruskan ke roda
        return super().on_touch_down(t)

    def on_touch_up(self, t):
        hasil = super().on_touch_up(t)
        if t.ud.get('gulir_aman') is self:
            self.do_scroll_y = getattr(self, '_simpan', True)
        return hasil

    def _di_atas_roda(self, t):
        """Sentuhan di atas roda jam atau widget lain yang menandai dirinya `tahan_gulir` (mis. kotak ketik)."""
        xy = self.parent.to_window(*t.pos) if self.parent else t.pos     # posisi sentuhan di koordinat layar
        return any((isinstance(w, RodaAngka) or getattr(w, 'tahan_gulir', False)) and w.collide_point(*w.to_widget(*xy))
                   for w in self.walk(restrict=True))


class PengaturJam(BoxLayout):
    def __init__(self, jam='06:00', saat_ubah=None, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(240), **kw)
        h, m = (int(x) for x in jam.split(':'))
        self.saat_ubah = saat_ubah
        with self.canvas.before:
            Color(rgba=C['s2'])
            self._band = RoundedRectangle(radius=[R['md']])
        self.bind(pos=self._band_pos, size=self._band_pos)
        self.add_widget(Widget())
        self.rh = RodaAngka(24, h, self._ubah)
        self.add_widget(self.rh)
        self.add_widget(Label(text=':', font_name=FONT_DISP, font_size=sp(34), color=C['muted'], size_hint_x=None, width=dp(20)))
        self.rm = RodaAngka(60, m, self._ubah)
        self.add_widget(self.rm)
        self.add_widget(Widget())

    def _band_pos(self, *a):
        w = min(self.width * .76, dp(280))
        self._band.pos, self._band.size = (self.center_x - w / 2, self.y + dp(96)), (w, dp(48))

    def _ubah(self):
        if self.saat_ubah:
            self.saat_ubah(self.nilai)

    @property
    def nilai(self):
        return '%02d:%02d' % (self.rh.nilai, self.rm.nilai)



# ---------------------------------------------------------------- ornamen & spanduk
def pita_tumpal(w, warna, tinggi=dp(10), atas=False, sisi=0):
    """Pita tumpal (deret segitiga pucuk rebung) di tepi bawah/atas widget. Ornamen tenun, bukan pola batik."""
    from kivy.core.image import Image as CoreImage

    from .theme import gambar
    tx = CoreImage(gambar('tumpal.png')).texture
    tx.wrap = 'repeat'
    with w.canvas.after:
        Color(rgba=warna)
        r = Rectangle(texture=tx)

    def atur(*a):
        # Jumlah segitiga dibulatkan ke bilangan bulat lalu deretnya ditengahkan. Dulu jumlahnya pecahan
        # (mis. 17,4) sehingga segitiga terakhir terpotong di tepi kanan.
        n = int(max(0, w.width - sisi * 2) // (tinggi * 2))
        lebar = n * tinggi * 2
        r.pos = (w.x + (w.width - lebar) / 2, w.top - tinggi if atas else w.y)
        r.size = (lebar, tinggi)
        # tekstur dari berkas gambar Kivy tersimpan terbalik (v=1 di bawah): di bawah = tegak, di atas = terbalik
        r.tex_coords = (0, 0, n, 0, n, 1, 0, 1) if atas else (0, 1, n, 1, n, 0, 0, 0)
    w.bind(pos=atur, size=atur)
    atur()
    return r


class Spanduk(Permukaan):
    """Spanduk di tab Alarm: alarm terlewat (mengkudu) atau peringatan keandalan (kunyit)."""

    def __init__(self, ikon, judul, isi, aksi, jenis='merah', **kw):
        latar, tinta = (C['mengkudu_s'], (.37, .12, .08, 1)) if jenis == 'merah' else (C['kunyit_s'], (.35, .24, .02, 1))
        super().__init__(otomatis=True, orientation='horizontal', warna=latar, radius=R['lg'],
                         padding=(dp(16), dp(14), dp(12), dp(10)), spacing=dp(12), **kw)
        self.add_widget(Ikon(ikon, tinta, dp(20), pos_hint={'top': 1}))
        k = Kolom(spacing=dp(2))
        k.add_widget(Teks(judul, 'isi', tinta, tebal=True))
        k.add_widget(Teks(isi, 'kecil', tinta))
        baris = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
        for teks, cb in aksi:
            b = Tombol(teks, 'teks', padat=True, tinggi=dp(40), ukuran='kecil', padding=(dp(6), 0))
            b.label.color = tinta
            b.bind(on_release=lambda *x, cb=cb: cb())
            baris.add_widget(b)
        baris.add_widget(Widget())
        k.add_widget(baris)
        self.add_widget(k)


def latar_tenun(w):
    """Latar kain mori + pola tenun samar (belah ketupat) yang diulang. Dipakai semua layar kecuali dering."""
    from kivy.core.image import Image as CoreImage

    from .theme import gambar
    tx = CoreImage(gambar('tenun.png')).texture
    tx.wrap = 'repeat'
    with w.canvas.before:
        Color(rgba=C['bg'])
        dasar = Rectangle()
        Color(1, 1, 1, 1)
        pola = Rectangle(texture=tx)

    def atur(*a):
        dasar.pos = pola.pos = w.pos
        dasar.size = pola.size = w.size
        ukuran = dp(28)
        pola.tex_coords = (0, 0, w.width / ukuran, 0, w.width / ukuran, w.height / ukuran, 0, w.height / ukuran)
    w.bind(pos=atur, size=atur)
    atur()


class TombolTambah(ButtonBehavior, Permukaan):
    """Tombol + di kepala tab (menggantikan tombol melayang yang menutupi daftar). Ditekan = sama seperti Tombol."""

    tekanan = NumericProperty(0)

    def __init__(self, label='Tambah', **kw):
        super().__init__(size_hint=(None, None), size=(dp(44), dp(44)), warna=C['nila'], radius=dp(15),
                         tebal=dp(4), bayangan=C['nila_d'], padding=dp(11), **kw)
        self.label_aksesibel = label
        self.add_widget(Ikon('plus', C['putih'], dp(22)))
        self.bind(state=lambda *a: Tombol._tekan(self), tekanan=lambda *a: Tombol._tekanan(self))
        self._bg = C['nila']
