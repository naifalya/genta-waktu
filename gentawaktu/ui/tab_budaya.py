"""Tab Budaya (bacaan saja, tidak pernah memicu alarm): ubin kategori, daftar, detail."""

from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.stacklayout import StackLayout
from kivy.uix.widget import Widget

from ..core import culture
from . import gerak as G
from .halaman import (
    KIC,
    KPENDEK,
    Halaman,
    kosong,
)
from .theme import FONT_DISP, SP, C, R, maskot, nada_daerah
from .widgets import (
    BarisDaftar,
    Celah,
    Cip,
    Ikon,
    Isian,
    Kartu,
    KepalaHalaman,
    Kolom,
    KotakDaftar,
    Permukaan,
    Seksi,
    Teks,
    gelap,
    pita_tumpal,
)


class ItemBudaya(ButtonBehavior, BoxLayout):
    def __init__(self, e, **kw):
        super().__init__(orientation='vertical', size_hint_y=None, padding=(dp(16), dp(14)), spacing=dp(3), **kw)
        self.pemisah = False
        with self.canvas.before:
            self._cb = Color(rgba=(0, 0, 0, 0))
            self._bg = Rectangle()
            self._cl = Color(rgba=(0, 0, 0, 0))
            self._ln = Rectangle()
        self.bind(pos=self._gambar, size=self._gambar, state=self._gambar, minimum_height=self.setter('height'))
        self.add_widget(Teks(e['n'], 'judul', font=FONT_DISP, tebal=True))
        self.add_widget(Teks(e['d'], 'mini', C['gold']))
        self.add_widget(Teks(e['r'], 'kecil', C['muted'], baris=2))
        self.eid = e['id']

    def _gambar(self, *a):
        self._cb.rgba = C['s2'] if self.state == 'down' else (0, 0, 0, 0)
        self._bg.pos, self._bg.size = self.pos, self.size
        self._cl.rgba = C['line'] if self.pemisah else (0, 0, 0, 0)
        self._ln.pos, self._ln.size = (self.x, self.top - 1), (self.width, 1)


# warna ubin kategori bergiliran dari pewarna alam (sama dengan versi web): (latar, ikon, bayangan)
WARNA_UBIN = [('kunyit_s', 'kunyit_d', 'kunyit'), ('mengkudu_s', 'mengkudu', 'mengkudu'),
              ('daun_s', 'daun', 'daun'), ('nila_s', 'nila', 'nila')]


class Ubin(ButtonBehavior, BoxLayout):
    def __init__(self, ikon, label, urutan=0, **kw):
        super().__init__(orientation='vertical', size_hint_y=None, height=dp(104), spacing=dp(8), **kw)
        lt, ik, by = WARNA_UBIN[urutan % 4]
        self._lt = C[lt]
        self.kotak = Permukaan(size_hint=(None, None), size=(dp(66), dp(66)), warna=C[lt], radius=dp(22),
                               pos_hint={'center_x': .5}, tebal=dp(4), bayangan=tuple(C[by][:3]) + (.3,))
        self.kotak.add_widget(Widget())
        kol = BoxLayout(orientation='vertical')
        kol.add_widget(Widget())
        kol.add_widget(Ikon(ikon, C[ik], dp(30), pos_hint={'center_x': .5}))
        kol.add_widget(Widget())
        self.kotak.add_widget(kol)
        self.kotak.add_widget(Widget())
        self.add_widget(self.kotak)
        self.add_widget(Teks(label, 'mini', C['muted'], rata='center'))
        self.bind(state=self._tekan)

    def _tekan(self, *a):
        down = self.state == 'down'
        self.kotak.tebal = dp(1) if down else dp(4)
        self.kotak.warna = gelap(self._lt, .05) if down else self._lt


# ================================================================ TAB BUDAYA (bacaan saja)
class TabBudaya(Halaman):
    """Membaca materi budaya. Tidak memanggil apa pun yang berkaitan dengan alarm/tantangan."""
    tab = 'budaya'

    def anak_masuk(self):
        return list(reversed(self.badan.children))

    def __init__(self, app, **kw):
        super().__init__(app, name='budaya', **kw)
        sv, isi = self.gulir()
        self.akar.add_widget(sv)
        isi.add_widget(self.judul_tab('Budaya'))
        self.cari = Isian('', 'Cari angklung, rendang, Papua…', maks=40)
        self.cari.input.bind(text=lambda *a: self.segarkan())
        isi.add_widget(self.cari)
        self.badan = Kolom(spacing=SP['md'])
        isi.add_widget(self.badan)

    def segarkan(self):
        b, q = self.badan, self.cari.teks.strip()
        b.clear_widgets()
        if q:
            h = culture.saring(cari=q)
            b.add_widget(Seksi('%d hasil' % len(h)) if h else kosong(None, 'Tidak ditemukan', 'Coba kata lain.'))
            if h:
                b.add_widget(daftar_budaya(self.app, h))
            return
        e = culture.budaya_hari_ini()
        kd = KartuHariIni(e)
        kd.bind(on_release=lambda *a: self.app.buka('detail', eid=e['id']))
        b.add_widget(kd)
        b.add_widget(Celah(SP['sm']))
        b.add_widget(Seksi('Kategori'))
        g = GridLayout(cols=4, spacing=(dp(6), dp(10)), size_hint_y=None)
        g.bind(minimum_height=g.setter('height'))
        for n, k in enumerate(culture.KATEGORI):
            u = Ubin(KIC[k], KPENDEK[k], n)
            u.bind(on_release=lambda w, k=k: self.app.buka('kategori', kat=k))
            g.add_widget(u)
        b.add_widget(g)


class KartuHariIni(ButtonBehavior, Kartu):
    """Budaya hari ini: Si Genta memakai aksesori daerah asal materi + pita tumpal."""

    def __init__(self, e, **kw):
        super().__init__(orientation='horizontal', padding=(SP['md'], SP['md'], SP['lg'], dp(20)), spacing=SP['md'], **kw)
        self.add_widget(Image(source=maskot('senang', nada_daerah(e['d'])), size_hint=(None, None), size=(dp(76), dp(76)),
                              pos_hint={'center_y': .5}))
        k = Kolom(spacing=dp(2), pos_hint={'center_y': .5})
        k.add_widget(Teks('HARI INI', 'mini', C['kunyit_d'], tebal=True))
        k.add_widget(Teks(e['n'], 'h2', font=FONT_DISP, tebal=True))
        k.add_widget(Teks(e['d'], 'mini', C['muted']))
        self.add_widget(k)
        pita_tumpal(self, C['kunyit'], dp(8), sisi=R['lg'] * .6)


def daftar_budaya(app, entri):
    kd = KotakDaftar()
    for e in entri:
        it = ItemBudaya(e)
        it.bind(on_release=lambda w: app.buka('detail', eid=w.eid))
        if kd.children:
            it.pemisah = True
        kd.add_widget(it)
    return kd


class Kategori(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='kategori', **kw)

    def siapkan(self, kat):
        self.kat, self.wil = kat, ''
        self._bangun()

    def _bangun(self):
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman(culture.KATEGORI[self.kat], 'Budaya', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        pool = [e for e in culture.ENTRI if e['k'] == self.kat]
        wil = [p for p in culture.PULAU if any(e['p'] == p for e in pool)]
        if len(wil) > 1:
            st = StackLayout(size_hint_y=None, spacing=dp(8))
            st.bind(minimum_height=st.setter('height'))
            for p in [''] + wil:
                c = Cip(p or 'Semua daerah', p == self.wil)
                c.bind(on_release=lambda w, p=p: self._pilih(p))
                st.add_widget(c)
            isi.add_widget(st)
        isi.add_widget(daftar_budaya(self.app, [e for e in pool if not self.wil or e['p'] == self.wil]))

    def _pilih(self, p):
        self.wil = p
        self._bangun()


class Detail(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='detail', **kw)

    def siapkan(self, eid):
        e = culture.by_id(eid)
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('', 'Kembali', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        isi.add_widget(Teks(culture.KATEGORI[e['k']].upper(), 'mini', C['gold'], tebal=True))
        bj = BoxLayout(size_hint_y=None, height=dp(80), spacing=dp(8))
        bj.add_widget(Teks(e['n'], sp(30), font=FONT_DISP, tebal=True, pos_hint={'center_y': .5}))
        gun = Image(source=maskot('senang', nada_daerah(e['d'])), size_hint=(None, None), size=(dp(76), dp(76)),
                    pos_hint={'center_y': .5})
        bj.add_widget(G.pop(gun, tunda=.15))
        isi.add_widget(bj)
        asal = BoxLayout(size_hint_y=None, height=dp(22), spacing=dp(6))
        asal.add_widget(Ikon('pin', C['gold'], dp(16), pos_hint={'center_y': .5}))
        asal.add_widget(Teks('dari ' + e['d'], 'kecil', C['muted'], pos_hint={'center_y': .5}))
        isi.add_widget(asal)
        for p in e['i']:
            isi.add_widget(Teks(p, sp(16.5), C['text']))
        if e.get('f'):
            f = Kartu(warna=C['kunyit_s'], garis=(0, 0, 0, 0), spacing=dp(6))
            f.add_widget(Teks('Tahukah kamu?', 'isi', C['ink'], font=FONT_DISP, tebal=True))
            f.add_widget(Teks(e['f'], 'kecil', C['ink']))
            s = BarisDaftar('Sumber: ' + e['s']['t'], kanan=None, warna_judul=C['nila'])
            s.padding = (0, 0)
            s.bind(on_release=lambda *a: self.app.jembatan.buka_url(e['s']['u']))
            f.add_widget(s)
            isi.add_widget(f)
        lnk = BarisDaftar('Telusuri di ' + culture.PORTAL['t'], ikon='luar', kanan=None, warna_judul=C['gold_hi'])
        lnk.padding = (0, 0)
        lnk.bind(on_release=lambda *a: self.app.jembatan.buka_url(culture.PORTAL['u']))
        isi.add_widget(lnk)
        sv.scroll_y = 1
