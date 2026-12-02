"""Tab Alarm: pemandangan, kartu "Bangun dalam" + Si Genta, daftar alarm, FYI budaya."""
from datetime import datetime

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, Line, PopMatrix, PushMatrix, Rectangle, Rotate, Triangle
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget

from ..core import culture, scheduler
from ..core.models import HARI
from . import gerak as G
from .halaman import (
    CHI,
    Halaman,
    _esc,
    dalam,
    kosong,
    teks_alasan,
    teks_ch,
    teks_hari,
    teks_lewati,
)
from .theme import FONT_DISP, SP, WARNA_RUMAH, C, R, gambar_langit, kunci_topi, maskot, waktu_langit
from .widgets import (
    Ikon,
    Kartu,
    Kolom,
    KotakDaftar,
    Permukaan,
    Saklar,
    Sebaris,
    Spanduk,
    Teks,
    Tombol,
    TombolIkon,
    TombolTambah,
    pita_tumpal,
)


class BarisAlarm(ButtonBehavior, BoxLayout):
    def __init__(self, app, a, saat_ubah, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(96), padding=(dp(20), dp(10), dp(12), dp(10)),
                         spacing=dp(12), **kw)
        self.pemisah = False
        with self.canvas.before:
            self._cb = Color(rgba=(0, 0, 0, 0))
            self._bg = Rectangle()
            self._cl = Color(rgba=(0, 0, 0, 0))
            self._ln = Rectangle()
        self.bind(pos=self._gambar, size=self._gambar, state=self._gambar)
        warna = (lambda on: C['text'] if on else C['faint'])
        kol = BoxLayout(orientation='vertical', spacing=dp(2), size_hint_y=None, pos_hint={'center_y': .5})
        # tinggi baris mengikuti isinya, supaya angka jam besar tidak keluar dari barisnya
        kol.bind(minimum_height=kol.setter('height'))
        kol.bind(height=lambda w, h: setattr(self, 'height', max(dp(88), h + dp(24))))
        self.jam = Teks(a.time, sp(36), warna(a.on), font=FONT_DISP)
        kol.add_widget(self.jam)
        self.lb = Teks('%s · %s' % (a.label or 'Alarm', teks_hari(a.days)), 'kecil', C['muted'] if a.on else C['faint'], baris=1)
        kol.add_widget(self.lb)
        ch = BoxLayout(size_hint_y=None, height=dp(18), spacing=dp(6))
        ch.add_widget(Ikon(CHI[a.ch], C['faint'], dp(15), pos_hint={'center_y': .5}))
        ch.add_widget(Teks(teks_ch(a), 'mini', C['faint'], baris=1, pos_hint={'center_y': .5}))
        kol.add_widget(ch)
        if a.on and a.lewati:
            kol.add_widget(Teks('Lewati ' + teks_lewati(a.lewati), 'mini', C['kunyit_d'], tebal=True))
        self.add_widget(kol)
        s = Saklar(a.on, pos_hint={'center_y': .5})

        def ganti(w, v):
            app.ctl.set_aktif(a.id, v)
            a.on = v
            self.jam.color, self.lb.color = warna(v), C['muted'] if v else C['faint']
            app.jadwalkan()
            if v:
                nb = scheduler.pemicu_berikutnya(a, datetime.now())
                if nb:
                    app.toast('Alarm berbunyi dalam ' + dalam(nb))
            saat_ubah()
        s.bind(aktif=ganti)
        self.add_widget(s)
        self.bind(on_release=lambda *x: app.buka('ubah_alarm', alarm=a))

    def _gambar(self, *a):
        self._cb.rgba = C['s2'] if self.state == 'down' else (0, 0, 0, 0)
        self._bg.pos, self._bg.size = self.pos, self.size
        self._cl.rgba = C['line'] if self.pemisah else (0, 0, 0, 0)
        self._ln.pos, self._ln.size = (self.x, self.top - 1), (self.width, 1)


# ================================================================ TAB ALARM
class TabAlarm(Halaman):
    tab = 'alarm'

    def __init__(self, app, **kw):
        super().__init__(app, name='alarm', **kw)
        sv, self.isi = self.gulir(atas=0)
        self.akar.add_widget(sv)

    def anak_masuk(self):
        return list(reversed(self.isi.children))[1:]      # pemandangan tetap diam, daftar alarm muncul

    def segarkan(self):
        i = self.isi
        i.clear_widgets()
        app = self.app
        # pemandangan Nusantara di kepala tab; ikut tergulir sehingga "mengecil" saat daftar digulir
        suasana = waktu_langit(datetime.now().hour, app.ctl.atur['langit'])
        tinta = C['bg'] if suasana == 'malam' else C['text']
        tambah = TombolTambah('Tambah alarm')
        tambah.bind(on_release=lambda *a: app.buka('ubah_alarm', alarm=None))
        g = TombolIkon('gear', tinta, label='Pengaturan')
        g.bind(on_release=lambda *a: app.buka('pengaturan'))
        langit = Pemandangan(suasana, SP['xl'], app.ctl.atur['provinsi'])
        langit.add_widget(self.kepala_tab('Alarm', tambah, g, warna=tinta))
        i.add_widget(langit)
        # kartu "Alarm berikutnya": nila, angka kunyit, pita tumpal
        # Susunan kartu:  [teks hitung mundur | ruang Si Genta]  lalu  [lencana · Lewati sekali] selebar kartu.
        # (Dulu semuanya dihimpit di kolom kiri sehingga kartu memanjang dan tombol tampak berantakan.)
        k = Kartu(warna=C['nila'], garis=(0, 0, 0, 0), radius=R['xl'], padding=(SP['xl'], SP['lg'], SP['xl'], dp(26)),
                  spacing=dp(8), bayangan=C['nila_d'], tebal=dp(6))
        atas = BoxLayout(size_hint_y=None, spacing=dp(8))
        kol = Kolom(spacing=dp(2), size_hint_x=1)
        self.k_ket = Teks('', 'mini', (1, 1, 1, .78), tebal=True)
        self.k_besar = Teks('', sp(32), C['kunyit'], font=FONT_DISP, tebal=True)
        self.k_sub = Teks('', 'kecil', (1, 1, 1, .88))
        for w in (self.k_ket, self.k_besar, self.k_sub):
            kol.add_widget(w)
        atas.add_widget(kol)
        atas.add_widget(Widget(size_hint_x=None, width=dp(92)))            # tempat Si Genta (digambar di kanvas)
        kol.bind(minimum_height=lambda w, h: setattr(atas, 'height', max(h, dp(88))))
        k.add_widget(atas)
        bawah = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
        # Si Genta di kartu: wajahnya = kebiasaan bangunmu (core/teman.py), topinya = nada / provinsi asal
        nb0 = self.app.ctl.berikutnya()
        tm = app.ctl.teman()
        if tm['lencana']:
            lc = lencana_teman(tm)
            lc.pos_hint = {'center_y': .5}
            lc.bind(on_release=lambda *a: app.buka('terlewat'))          # pantau hari bangun kapan saja
            bawah.add_widget(lc)
        with k.canvas.after:
            PushMatrix()
            putar = Rotate(angle=0)
            Color(1, 1, 1, 1)
            orn = Rectangle(source=maskot(tm['suasana'], kunci_topi(nb0[1].sound if nb0 else '')))
            PopMatrix()
        self._putar = G.Putar(putar)

        def posisi(*_):
            orn.pos, orn.size = (k.right - dp(110), k.top - dp(112)), (dp(100), dp(100))
            putar.origin = (orn.pos[0] + dp(50), orn.pos[1] + dp(92))     # berayun dari gagang, seperti lonceng
        k.bind(pos=posisi, size=posisi)

        def ketuk(w, sentuh):                 # ketuk Si Genta: goyang + satu kalimat pendek
            x, y = orn.pos
            if x <= sentuh.x <= x + dp(100) and y <= sentuh.y <= y + dp(100):
                G.goyang(self._putar)
                self.gelembung(app.ctl.kalimat_teman(), k, orn)
                return True
        k.bind(on_touch_down=ketuk)
        pita_tumpal(k, C['kunyit'], dp(10), sisi=R['xl'] * .6)
        # S5: bangun sebelum alarm -> "Lewati sekali" langsung dari kartu bila alarm sudah dekat
        nb = self.app.ctl.berikutnya()
        batas = self.app.ctl.atur['mendatang'] or 120
        if nb and (nb[0] - datetime.now()).total_seconds() <= batas * 60:
            bawah.add_widget(Widget())                                    # Lewati sekali rata kanan
            lw = Tombol('Lewati sekali', 'kaca', padat=True, tinggi=dp(34), ukuran='mini', radius=dp(17),
                        pos_hint={'center_y': .5})
            lw.bind(on_release=lambda *x, a=nb[1]: self.app._lewati(a))
            bawah.add_widget(lw)
        if bawah.children:
            k.add_widget(bawah)
        # FYI budaya menempel di bawah kartu seperti laci kecil (tidak melayang di dasar layar)
        if app.fyi_tampil():
            wadah = Kolom(spacing=0)
            wadah.add_widget(k)
            laci = BoxLayout(size_hint_y=None, height=dp(46), padding=(dp(10), 0))
            laci.add_widget(self._fyi())
            wadah.add_widget(laci)
            i.add_widget(wadah)
        else:
            i.add_widget(k)
        self.detak()
        # spanduk: alarm terlewat (mengkudu)
        baru = app.ctl.terlewat_baru()
        if baru:
            r = baru[-1]
            judul = '%d alarm terlewat' % len(baru) if len(baru) > 1 else '%s terlewat' % r['jam']

            def lihat():
                app.ctl.tandai_terlewat_dilihat()
                app.buka('terlewat')

            def ok():
                app.ctl.tandai_terlewat_dilihat()
                self.segarkan()
            i.add_widget(Spanduk('alarm', judul, teks_alasan(r, True), [('Lihat', lihat), ('Oke', ok)]))
        # ada izin yang kurang: ikon ⚙ berubah merah (tanpa spanduk tambahan)
        if any(x[2] == 'no' for x in app.keandalan()) and app.ctl.alarms:
            g.img.color = C['mengkudu']
        al = self.app.ctl.alarm_terurut()
        if not al:
            i.add_widget(kosong(None, 'Belum ada alarm', 'Ketuk + di atas.'))
        else:
            kd = KotakDaftar()
            for a in al:
                kd.tambah(BarisAlarm(self.app, a, self.detak))
            i.add_widget(kd)

    def _fyi(self):
        return FYI(culture.budaya_hari_ini(), self.app, self.segarkan)

    def gelembung(self, teks, kartu, orn):
        """Gelembung kata Si Genta di atas kartu; hilang sendiri setelah 3 detik."""
        lama = getattr(self, '_gel', None)
        if lama is not None and lama.parent:
            lama.parent.remove_widget(lama)
        g = Gelembung(teks)
        wx, wy = kartu.to_window(orn.pos[0] + dp(84), kartu.top)      # ujung ekor menunjuk Si Genta
        x, y = self.to_widget(wx, wy)
        g.right_target, g.y = x, y + dp(12)
        self.add_widget(g)
        self._gel = g
        G.pop(g, dari=.7)

        def hilang(dt):
            if g.parent:
                an = Animation(opacity=0, d=.25)
                an.bind(on_complete=lambda *a: g.parent and g.parent.remove_widget(g))
                an.start(g)
        Clock.schedule_once(hilang, 3)

    def detak(self, *a):
        if not hasattr(self, 'k_besar'):
            return
        now = datetime.now()
        nb = self.app.ctl.berikutnya(now)
        td = sorted(self.app.ctl.status().get('tertunda', []), key=lambda x: x['bunyi_pada'])
        ta = self.app.ctl.alarm(td[0]['alarm_id']) if td else None
        if ta:
            self.k_ket.text = 'Ditunda %d/%d' % (td[0]['tunda'], ta.tunda_maks)
            self.k_besar.text = datetime.fromtimestamp(td[0]['bunyi_pada']).strftime('%H:%M')
            self.k_sub.text = ta.label or 'Alarm'
        elif nb:
            t, a = nb
            sisa = dalam(t, now)
            # "kurang dari 1 menit" terlalu panjang untuk angka besar: tampilkan "sebentar lagi"
            self.k_ket.text, self.k_besar.text = ('Berbunyi', 'sebentar lagi') if sisa.startswith('kurang') \
                else ('Bangun dalam', sisa)
            self.k_sub.text = '%s %s%s' % (HARI[(t.weekday() + 1) % 7], a.time, (' · ' + a.label) if a.label else '')
        elif self.app.ctl.alarms:         # ada alarm, tetapi semuanya dimatikan
            self.k_ket.text, self.k_besar.text, self.k_sub.text = 'Si Genta libur', 'Alarm mati', 'Nyalakan salah satu di bawah'
        else:
            self.k_ket.text, self.k_besar.text, self.k_sub.text = 'Si Genta libur', 'Tanpa alarm', 'Ketuk + untuk memasang'
        # angka hitung mundur besar; kalimat sedikit lebih kecil supaya muat di samping Si Genta
        self.k_besar.font_size = sp(32) if any(ch.isdigit() for ch in self.k_besar.text) else sp(28)


class Lencana(ButtonBehavior, Permukaan):
    """Lencana yang bisa diketuk (membuka Riwayat alarm: titik minggu ini & terlewat)."""


def lencana_teman(tm):
    """Lencana kecil di kartu alarm: 'Bangun bareng N hari' (kunyit) atau 'Mulai lagi besok' (nila muda)."""
    lagi = tm['hitungan'] == 0
    p = Lencana(size_hint=(None, None), height=dp(28), warna=C['nila_s'] if lagi else C['kunyit_s'], radius=dp(14),
                padding=(dp(11), 0))
    t = Sebaris(tm['lencana'], 'mini', C['nila_d'] if lagi else C['kunyit_d'], tebal=True, pos_hint={'center_y': .5})
    t.bind(width=lambda *a: setattr(p, 'width', t.width + dp(22)))     # lebar lencana = lebar teks + tepi
    p.add_widget(t)
    return p


class Gelembung(Permukaan):
    """Gelembung kata putih bergaris soga dengan ekor di kanan bawah (menunjuk Si Genta)."""

    def __init__(self, teks, **kw):
        super().__init__(otomatis=True, size_hint_x=None, width=dp(210), warna=C['putih'], garis=C['text'],
                         radius=dp(16), tebal=dp(3), bayangan=C['s3'], padding=(dp(14), dp(10)), **kw)
        self.right_target = None
        self.add_widget(Teks(teks, 'kecil', C['text'], tebal=True))
        with self.canvas.after:
            Color(rgba=C['putih'])
            self._ekor = Triangle()
            Color(rgba=C['text'])
            self._garis_ekor = Line(width=dp(1.1))
        self.bind(pos=self._ekor_atur, size=self._ekor_atur)

    def on_parent(self, w, induk):
        if induk is not None and self.right_target is not None:
            self.x = self.right_target - self.width + dp(26)

    def _ekor_atur(self, *a):
        bx, by = self.right - dp(36), self.y + dp(1)
        self._ekor.points = (bx - dp(8), by, bx + dp(8), by, bx + dp(2), by - dp(10))
        self._garis_ekor.points = (bx - dp(8), by, bx + dp(2), by - dp(10), bx + dp(8), by)


class Pemandangan(FloatLayout):
    """Ilustrasi kepala tab Alarm: langit sesuai waktu + rumah adat provinsi asal.

    Bila provinsi asal sudah dipilih, gambar dasar (tanpa rumah) ditumpuk dengan siluet rumah adat
    provinsi itu yang diwarnai sesuai waktu (WARNA_RUMAH). Gambar dilebarkan sampai tepi layar dan
    sedikit menjulur ke bawah, sehingga kartu "Bangun dalam" tampak menumpang di atas sawah."""

    def __init__(self, suasana, tepi, provinsi_id='', **kw):
        super().__init__(size_hint_y=None, **kw)
        self.tepi, self.julur = tepi, dp(64)
        dasar, rumah = gambar_langit(suasana, provinsi_id)
        self._lapis = []
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self._lapis.append(Rectangle(source=dasar))
            if rumah:
                Color(rgba=WARNA_RUMAH[suasana])
                self._lapis.append(Rectangle(source=rumah))
        self.bind(pos=self._atur, width=self._atur)

    def _atur(self, *a):
        lebar = self.width + self.tepi * 2
        tinggi = lebar * 914 / 1080
        self.height = max(dp(120), tinggi - self.julur)
        for g in self._lapis:
            g.size = (lebar, tinggi)
            g.pos = (self.x - self.tepi, self.top - tinggi)

    def add_widget(self, w, *a, **kw):
        w.pos_hint = {'x': 0, 'top': 1}
        w.size_hint_x = 1
        return super().add_widget(w, *a, **kw)


class FYI(ButtonBehavior, Permukaan):
    """Budaya Hari Ini sebagai sekadar info: satu baris, ketuk untuk membaca, × untuk menyembunyikan hari ini."""

    def __init__(self, e, app, setelah, **kw):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(46), padding=(dp(14), 0, 0, 0),
                         spacing=dp(8), warna=C['kunyit_s'], garis=(0, 0, 0, 0), sudut=[0, 0, R['lg'], R['lg']],
                         tebal=dp(3), bayangan=tuple(C['kunyit'][:3]) + (.45,), **kw)
        self.add_widget(Teks('FYI', 'mini', C['kunyit_d'], tebal=True, size_hint_x=None, width=dp(28),
                             pos_hint={'center_y': .5}))
        self.add_widget(Teks('[b]%s[/b] · %s' % (_esc(e['n']), _esc(e['d'])), 'kecil', C['muted'], baris=1,
                             markup=True, pos_hint={'center_y': .5}))
        x = TombolIkon('close', C['faint'], ukuran=dp(44), ukuran_ikon=dp(16), label='Sembunyikan hari ini',
                       pos_hint={'center_y': .5})

        def sembunyi(*_):
            app.sembunyikan_fyi()
            setelah()
        x.bind(on_release=sembunyi)
        self.add_widget(x)
        self.bind(on_release=lambda *a: app.buka('detail', eid=e['id']))
