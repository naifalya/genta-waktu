"""Layar dering, mode darurat, layar Selamat Pagi, dan pengingat agenda."""
import time
from datetime import datetime

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, PopMatrix, PushMatrix, Rectangle, Rotate, Triangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from ..core.challenges import TINGKAT
from . import gerak as G
from . import tantangan
from .theme import FONT_DISP, SP, C, R, kunci_topi, maskot
from .widgets import Bilah, Celah, Ikon, Isian, Kartu, Kolom, Permukaan, Teks, Tombol, pita_tumpal

DETIK_DARURAT, DETIK_DARURAT_UJI = 60, 8


class Goyang(Image):
    """Si Genta yang bergoyang panik saat alarm berbunyi (satu-satunya animasi berulang di aplikasi)."""
    sudut = NumericProperty(0)

    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            PushMatrix()
            self._rot = Rotate(angle=0, axis=(0, 0, 1))
        with self.canvas.after:
            PopMatrix()
        self.bind(sudut=self._atur, pos=self._atur, size=self._atur)

    def _atur(self, *a):
        self._rot.angle, self._rot.origin = self.sudut, (self.center_x, self.top - self.height * .08)

    def mulai(self):
        an = Animation(sudut=-9, d=.1, t='in_out_sine') + Animation(sudut=9, d=.19, t='in_out_sine') + \
            Animation(sudut=0, d=.1, t='in_out_sine')
        an.repeat = True
        an.start(self)
        self._an = an

    def henti(self):
        if getattr(self, '_an', None):
            self._an.cancel(self)
        self.sudut = 0


class LayarDering(Screen):
    """Layar penuh saat alarm berbunyi: Matikan (lewat tantangan) atau Tunda (jatah terbatas).

    Antarmuka untuk widget tantangan: atur_judul, salah, selesai, efek, ganti, jembatan."""

    def __init__(self, app, **kw):
        super().__init__(name='dering', **kw)
        self.app = app
        self.jembatan = app.jembatan
        with self.canvas.before:
            Color(rgba=C['mengkudu'])
            self._bg = Rectangle()
        self.bind(pos=self._latar, size=self._latar)
        pita_tumpal(self, C['kunyit'], dp(12), atas=True)
        self._ev, self.widget, self._respons = [], None, 0

    def _latar(self, *a):
        self._bg.pos, self._bg.size = self.pos, self.size

    # ---------- siklus ----------
    def mulai(self, alarm, uji=False, entri=None):
        app = self.app
        self.alarm, self.uji, self.entri = alarm, uji, entri or {}
        self.sesi = app.ctl.mulai_dering(alarm, uji=uji, entri=entri)
        # siapa yang memutar suara: layanan latar (Android, alarm sungguhan) atau aplikasi sendiri
        self.suara_lokal = uji or not self.jembatan.layanan_aktif
        self._bangun()
        self.t0 = time.time()
        if self.suara_lokal:
            app.pemutar.putar(alarm.sound, alarm.vol / 100)
            if alarm.naik:            # volume naik bertahap (bisa dimatikan di Ubah alarm)
                self._jadwal(self._naikkan_volume, .5, True)
            if alarm.vib:
                self.jembatan.getar()
                self._jadwal(lambda dt: self.jembatan.getar(), 1.5, True)
        self.jembatan.mode_dering(True)
        if alarm.speak:
            self._jadwal(lambda dt: self._bacakan(), 1.5)
            self._jadwal(lambda dt: self._bacakan(), 25, True)
        self._jadwal(lambda dt: self._jam(), 1, True)

    def _jadwal(self, f, t, ulang=False):
        self._ev.append((Clock.schedule_interval if ulang else Clock.schedule_once)(f, t))

    def _naikkan_volume(self, dt):
        v0 = self.alarm.vol / 100
        self.app.pemutar.atur_volume(min(1, v0 + (1 - v0) * min((time.time() - self.t0) / 25, 1)))

    def _bacakan(self):
        a = self.alarm
        self.jembatan.bicara('Bangun! %s. %s' % (a.label or '', a.note or ''))

    def _jam(self):
        self.l_jam.text = datetime.now().strftime('%H:%M')

    def on_touch_down(self, touch):
        # ada sentuhan = ada respons: jangan tunda otomatis selagi pengguna mengerjakan tantangan
        if time.time() - self._respons > 5:
            self._respons = time.time()
            self.app.ctl.respons()
        return super().on_touch_down(touch)

    # ---------- tampilan ----------
    def _bangun(self):
        self.clear_widgets()
        a, e = self.alarm, self.entri
        putih = C['putih']
        sv = ScrollView(bar_width=0, effect_cls='ScrollEffect')
        isi = Kolom(padding=(SP['xl'], dp(34), SP['xl'], dp(28)), spacing=SP['sm'])
        self.gun = Goyang(source=maskot('panik', kunci_topi(a.sound)), size_hint=(None, None),
                          size=(dp(132), dp(132)), pos_hint={'center_x': .5})
        if not self.app.ctl.atur.get('kurangi_animasi'):
            self.gun.mulai()
        isi.add_widget(self.gun)
        isi.add_widget(Teks(a.label or 'Waktunya bangun', sp(18), C['kunyit_s'], font=FONT_DISP, tebal=True, rata='center'))
        self.l_jam = Teks(datetime.now().strftime('%H:%M'), sp(92), putih, font=FONT_DISP, rata='center')
        isi.add_widget(self.l_jam)
        ket = 'Uji alarm' if self.uji else a.note
        if ket:
            isi.add_widget(Teks(ket, 'kecil', (1, 1, 1, .85), rata='center'))
        info = 'Belum jawab "masih bangun?"' if e.get('cek') else \
            ('Ulang %d/%d' % (e['ke'] - 1, a.tunda_maks) if e.get('ke', 1) > 1 else '')
        if info:
            chip = Permukaan(otomatis=True, size_hint_x=None, warna=(0, 0, 0, .16), radius=dp(14), padding=(dp(12), dp(4)),
                             pos_hint={'center_x': .5})
            t = Teks(info, 'kecil', C['putih'], tebal=True, size_hint_x=None)
            t.bind(texture_size=lambda w, ts: setattr(chip, 'width', ts[0] + dp(24)))
            chip.add_widget(t)
            isi.add_widget(chip)
        isi.add_widget(Celah(SP['lg']))
        # aksi: Matikan (membuka tantangan) dan Tunda (dengan sisa jatah)
        self.aksi = Kolom(spacing=SP['md'])
        b = Tombol('Matikan', 'putih', tinggi=dp(62), ukuran='judul', radius=R['lg'])
        b.bind(on_release=lambda *x: self._mulai_tantangan())
        self.aksi.add_widget(b)
        sisa = self.app.ctl.sisa_tunda()
        if sisa > 0:
            titik = '●' * sisa + '○' * (a.tunda_maks - sisa)
            t = Tombol('Tunda %d mnt   %s' % (a.tunda_menit, titik), 'kaca', tinggi=dp(56), radius=R['lg'])
            t.bind(on_release=lambda *x: self._tunda())
            self.aksi.add_widget(t)
        elif a.tunda_maks:
            self.aksi.add_widget(Teks('Jatah tunda habis', 'kecil', (1, 1, 1, .85), rata='center'))
        isi.add_widget(self.aksi)
        # tantangan (muncul setelah Matikan)
        self.kartu = Kartu(warna=C['paper'], garis=(0, 0, 0, 0), radius=R['xl'], padding=(SP['xl'], SP['xl']),
                           spacing=SP['md'])
        self.l_judul = Teks('', 'judul', C['ink'], font=FONT_DISP, tebal=True)
        self.l_tingkat = Teks('', 'mini', C['ink_muted'])
        self.wadah = Kolom(spacing=0)
        for w in (self.l_judul, self.l_tingkat, self.wadah):
            self.kartu.add_widget(w)
        self.b_darurat = Tombol('Mode darurat', 'teks', ikon='perisai', ukuran='kecil')
        self.b_darurat.label.color = self.b_darurat.ikon.color = (1, 1, 1, .9)
        self.b_darurat.opacity, self.b_darurat.disabled = 0, True
        self.b_darurat.bind(on_release=lambda *x: ModalDarurat(self).open())
        self._isi = isi
        sv.add_widget(isi)
        self.add_widget(sv)

    def _mulai_tantangan(self):
        isi = self._isi
        isi.remove_widget(self.aksi)
        self.kartu.opacity, self.kartu.y = 0, self.kartu.y
        isi.add_widget(self.kartu)
        isi.add_widget(self.b_darurat)
        Animation(opacity=1, d=.28, t='out_cubic').start(self.kartu)
        self._jadwal(lambda dt: self._tampil_darurat(), DETIK_DARURAT_UJI if self.uji else DETIK_DARURAT)
        self._pasang_tantangan(self.sesi.pilihan.jenis if self.sesi.pilihan.grup == 'umum' else None)

    def _tunda(self):
        t = self.app.ctl.tunda()
        if t is None:
            self._bangun()          # jatah sudah habis (mis. diubah oleh layanan): tampilkan ulang
            return
        self._bersihkan()
        self.app.setelah_tunda(t, self.uji)

    def _pasang_tantangan(self, jenis_umum=None):
        if self.widget:
            self.widget.berhenti()
        self.wadah.clear_widgets()
        p, t = self.sesi.pilihan, self.sesi.tingkat
        if jenis_umum and jenis_umum != p.jenis:       # ganti, mis. goyang -> ketuk (tetap tantangan umum)
            from ..core.challenges import Pilihan
            p = Pilihan('umum', jenis_umum)
        self.l_tingkat.text = 'Tingkat %s%s' % (TINGKAT[t], ' · disesuaikan otomatis' if self.sesi.disesuaikan else '')
        self.widget = tantangan.buat(self, p, t)
        self.wadah.add_widget(self.widget)

    def _tampil_darurat(self):
        self.b_darurat.disabled = False
        Animation(opacity=1, d=.3).start(self.b_darurat)

    # ---------- antarmuka untuk widget tantangan ----------
    def atur_judul(self, t):
        self.l_judul.text = t

    def salah(self):
        self.app.ctl.catat_salah()

    def efek(self, nama, volume=.8):
        self.app.pemutar.efek(nama, volume)

    def ganti(self, jenis):
        """Dipakai bila sensor tidak tersedia: tetap di tantangan UMUM (tidak pernah ke budaya)."""
        self._pasang_tantangan(jenis)

    def _bersihkan(self):
        for e in self._ev:
            e.cancel()
        self._ev = []
        if getattr(self, 'gun', None):
            self.gun.henti()
        if self.widget:
            self.widget.berhenti()
            self.widget = None
        self.app.pemutar.hentikan()
        self.jembatan.henti_getar()
        self.jembatan.henti_bicara()
        self.jembatan.mode_dering(False)

    def berakhir_dari_luar(self):
        """Mesin/layanan menghentikan dering ini (tunda otomatis atau terlewat)."""
        self._bersihkan()
        self.app.ctl.sesi = None
        self.app.kembali()

    def selesai(self, hasil='selesai'):
        if not self.app.ctl.sesi:
            return
        self._bersihkan()
        self.app.ctl.selesai_dering(hasil)
        self.app.selesai_dering(self.alarm, self.uji, hasil)


class KartuFyi(ButtonBehavior, Kartu):
    def __init__(self, e, **kw):
        from .layar import KIC
        super().__init__(orientation='horizontal', spacing=SP['md'], padding=(SP['md'], SP['md']), **kw)
        kotak = Permukaan(size_hint=(None, None), size=(dp(56), dp(56)), warna=C['kunyit_s'], radius=dp(18),
                          pos_hint={'center_y': .5})
        kotak.add_widget(Ikon(KIC[e['k']], C['kunyit_d'], dp(28), pos_hint={'center_y': .5, 'center_x': .5}))
        self.add_widget(kotak)
        kol = Kolom(spacing=dp(1), pos_hint={'center_y': .5})
        kol.add_widget(Teks('FYI', 'mini', C['kunyit_d'], tebal=True))
        kol.add_widget(Teks(e['n'], 'h2', font=FONT_DISP, tebal=True))
        kol.add_widget(Teks(e['d'], 'mini', C['muted']))
        self.add_widget(kol)
        self.add_widget(Ikon('next', C['nila'], dp(20), pos_hint={'center_y': .5}))


HARI_PENDEK = 'SSRKJSM'          # Senin..Minggu


class KartuMinggu(Kartu):
    """'Hari ke-N bangun bareng!' + tujuh titik Senin..Minggu (centang = bangun tepat waktu)."""

    def __init__(self, tm, **kw):
        super().__init__(padding=(SP['lg'], SP['md']), spacing=dp(10), **kw)
        self.add_widget(Teks('Hari ke-%d bangun bareng!' % tm['hitungan'], 'judul', font=FONT_DISP, tebal=True,
                             rata='center'))
        baris = BoxLayout(size_hint_y=None, height=dp(52))
        hari_ini = datetime.now().weekday()
        for i, keadaan in enumerate(tm['minggu']):
            kol = BoxLayout(orientation='vertical', spacing=dp(4))
            titik = Permukaan(size_hint=(None, None), size=(dp(30), dp(30)), radius=dp(15), pos_hint={'center_x': .5},
                              warna=C['kunyit'] if keadaan == 'bangun' else C['s2'],
                              garis=C['nila'] if i == hari_ini else (0, 0, 0, 0))
            if keadaan == 'bangun':
                titik.tebal, titik.bayangan = dp(3), C['kunyit_dd']
                titik.padding = dp(7)
                titik.add_widget(Ikon('check', C['text'], dp(16)))
            kol.add_widget(titik)
            kol.add_widget(Teks(HARI_PENDEK[i], 'mini', C['muted'], tebal=True, rata='center'))
            baris.add_widget(kol)
        self.add_widget(baris)


class Taburan(Widget):
    """Segitiga tumpal warna-warni di sekitar Si Genta (hanya pada hari tonggak). Tidak menangkap sentuhan."""

    TITIK = ((.16, .78, -20, 'kunyit'), (.82, .80, 25, 'mengkudu'), (.10, .64, 40, 'nila'), (.88, .66, -30, 'daun'),
             (.26, .88, 10, 'nila'), (.74, .90, -15, 'kunyit'), (.50, .94, 0, 'mengkudu'))

    def __init__(self, **kw):
        super().__init__(**kw)
        self._seg = []
        with self.canvas:
            for _ in self.TITIK:
                c = Color()
                self._seg.append((c, Triangle()))
        self.bind(pos=self._atur, size=self._atur)
        Clock.schedule_once(lambda dt: Animation(opacity=0, d=.6).start(self), 3)

    def _atur(self, *a):
        s = dp(8)
        for (c, t), (fx, fy, sudut, warna) in zip(self._seg, self.TITIK):
            c.rgba = C[warna]
            x, y = self.x + self.width * fx, self.y + self.height * fy
            dx = s * (1 if sudut >= 0 else -1) * .3
            t.points = (x - s, y - s * .6, x + s, y - s * .6 + dx, x, y + s)


class SelamatPagi(Screen):
    """Sesudah alarm dimatikan: sapaan daerah dari nada alarm + satu kartu FYI budaya. Tidak memicu apa pun."""

    def __init__(self, app, **kw):
        super().__init__(name='pagi', **kw)
        self.app = app
        from .kenalan import pemandangan_atas
        from .widgets import latar_tenun
        latar_tenun(self)
        self.langit = pemandangan_atas(self)     # pemandangan pagi di belakang gelembung sapaan

    def siapkan(self, alarm):
        from ..core import catalog, culture
        app = self.app
        self.clear_widgets()
        # nada daerah -> provinsi nada itu; nada umum -> provinsi asal pengguna (bila sudah dipilih)
        from ..core import provinsi
        asal = provinsi.by_id(app.ctl.atur['provinsi'])
        kunci = alarm.sound if provinsi.dari_nada(alarm.sound) or not asal else asal['nada']
        sapa, arti, eid = catalog.sapaan_nada(kunci, datetime.now().hour)
        e = culture.by_id(eid) if eid else None
        e = e or culture.budaya_hari_ini()
        sv = ScrollView(bar_width=0, effect_cls='ScrollEffect')
        isi = Kolom(padding=(SP['xl'], dp(44), SP['xl'], dp(28)), spacing=SP['md'])
        # gelembung sapaan di atas Si Genta yang memakai aksesori daerah nada alarm
        gel = Kartu(radius=R['xl'], padding=(SP['xl'], SP['md']), size_hint_x=None, width=dp(280),
                    pos_hint={'center_x': .5})
        gel.add_widget(Teks(sapa, sp(28), C['nila'], font=FONT_DISP, tebal=True, rata='center'))
        isi.add_widget(G.pop(gel, dari=.7))                       # gelembung sapaan memantul masuk
        tm = app.ctl.teman()
        gun = Image(source=maskot('ceria' if tm['hitungan'] >= 3 else 'senang', kunci), size_hint=(None, None),
                    size=(dp(150), dp(150)), pos_hint={'center_x': .5})
        isi.add_widget(G.melayang(G.pop(gun, tunda=.12)))
        chip = Permukaan(otomatis=True, size_hint_x=None, width=dp(150), warna=C['kunyit_s'], radius=dp(14),
                         padding=(dp(12), dp(4)), pos_hint={'center_x': .5})
        chip.add_widget(Teks(arti, 'mini', C['kunyit_d'], tebal=True, rata='center'))
        isi.add_widget(G.masuk(chip, tunda=.3))
        pita = Widget(size_hint=(None, None), size=(dp(160), dp(10)), pos_hint={'center_x': .5})
        pita_tumpal(pita, C['kunyit'], dp(10))
        isi.add_widget(Celah(dp(4)))
        isi.add_widget(pita)
        isi.add_widget(Celah(dp(4)))
        if tm['hitungan']:                                          # Si Genta teman bangun: hari ke-N + minggu ini
            isi.add_widget(G.masuk(KartuMinggu(tm), tunda=.36))
        k = KartuFyi(e)
        k.bind(on_release=lambda *a: (app.buka_tab('budaya'), app.buka('detail', eid=e['id'])))
        isi.add_widget(G.masuk(k, tunda=.42))                     # kartu FYI menyusul belakangan
        if app.ctl.status().get('cek_bangun'):
            isi.add_widget(Teks('Cek bangun %d mnt lagi' % app.ctl.atur['cek_bangun_menit'], 'kecil', C['nila'],
                                tebal=True, rata='center'))
        isi.add_widget(Celah(SP['lg']))
        ok = Tombol('Mulai hari!', 'primer', tinggi=dp(56))
        ok.bind(on_release=lambda *a: app.buka_tab('alarm'))
        isi.add_widget(ok)
        sv.add_widget(isi)
        self.add_widget(sv)
        if tm['tonggak']:                                           # hari ke-3, 7, 14, 30: taburan tumpal
            self.add_widget(G.pop(Taburan(), dari=.85, tunda=.2))
        app.jembatan.bicara(sapa)


class ModalDarurat(ModalView):
    """Lembar bawah mode darurat: tahan 5 detik, lalu ketik DARURAT. Jatah 2x per 7 hari."""

    def __init__(self, layar, **kw):
        super().__init__(size_hint=(1, None), pos_hint={'y': 0}, background='', background_color=(0, 0, 0, 0),
                         overlay_color=(.17, .11, .08, .45), auto_dismiss=False, **kw)
        self.layar = layar
        sisa = layar.app.ctl.sisa_darurat(uji=layar.uji)
        k = Kartu(warna=C['s1'], garis=(0, 0, 0, 0), radius=R['xl'], spacing=SP['md'], padding=(SP['xl'], SP['xl']))
        k.add_widget(Teks('Mode darurat', 'h2', font=FONT_DISP, tebal=True))
        if sisa <= 0:
            k.add_widget(Teks('Jatah darurat minggu ini sudah habis. Selesaikan tantangannya, kamu pasti bisa.',
                              'kecil', C['muted']))
        else:
            k.add_widget(Teks('Untuk keadaan ketika HP harus segera dipakai. Sisa jatah minggu ini: %dx.' % sisa,
                              'kecil', C['muted']))
            self.bilah = Bilah(tinggi=dp(8), isi=C['red'], latar=C['s3'])
            k.add_widget(self.bilah)
            self.tahan = Tombol('Tahan 5 detik', 'bahaya_penuh', tinggi=dp(56))
            self.tahan.bind(on_press=self._mulai, on_release=self._lepas)
            k.add_widget(self.tahan)
            self.kata = Isian('', 'Lalu ketik: DARURAT', maks=10)
            self.kata.disabled = True
            self.kata.input.bind(text=self._cek)
            k.add_widget(self.kata)
            self.ok = Tombol('Matikan alarm', 'primer')
            self.ok.disabled = True
            self.ok.bind(on_release=lambda *a: self._matikan())
            k.add_widget(self.ok)
        b = Tombol('Kembali ke tantangan', 'sekunder')
        b.bind(on_release=lambda *a: self._tutup())
        k.add_widget(b)
        self.add_widget(k)
        k.bind(height=lambda *a: setattr(self, 'height', k.height))
        self._h, self._ev, self._siap = 0, None, False

    def _mulai(self, *_):
        if self._siap:
            return
        self._h = 0
        self._ev = Clock.schedule_interval(self._isi, .1)

    def _isi(self, dt):
        self._h += .1
        self.bilah.atur(self._h / 5, animasi=False)
        if self._h >= 5:
            self._ev.cancel()
            self._siap = True
            self.tahan.teks = 'Selesai. Ketik kata di bawah'
            self.tahan.disabled = True
            self.kata.disabled = False
            self.kata.input.focus = True
            return False

    def _lepas(self, *_):
        if self._ev:
            self._ev.cancel()
        if not self._siap:
            self._h = 0
            self.bilah.atur(0)

    def _cek(self, w, t):
        self.ok.disabled = not (self._siap and t.strip().upper() == 'DARURAT')

    def _matikan(self):
        self.dismiss()
        self.layar.selesai('darurat')

    def _tutup(self):
        self._lepas()
        self.dismiss()


class PengingatAgenda(ModalView):
    """Pengingat agenda yang diulang sampai dikonfirmasi."""

    def __init__(self, app, item, **kw):
        super().__init__(size_hint=(.92, None), pos_hint={'top': .96}, background='',
                         background_color=(0, 0, 0, 0), overlay_color=(.16, .1, .06, .4), auto_dismiss=False, **kw)
        self.app, self.item = app, item
        k = Kartu(radius=R['xl'], warna=C['paper'], garis=(0, 0, 0, 0), spacing=SP['md'])
        k.add_widget(Teks('PENGINGAT · ' + item['time'], 'mini', C['ink_muted'], tebal=True))
        k.add_widget(Teks(item['text'], 'h2', C['ink'], font=FONT_DISP, tebal=True))
        b = Tombol('Oke', 'tinta', ikon='check')
        b.bind(on_release=lambda *a: self.konfirmasi())
        k.add_widget(b)
        self.add_widget(k)
        k.bind(height=lambda *a: setattr(self, 'height', k.height))
        self._ev = Clock.schedule_interval(lambda dt: self.ingatkan(), max(15, item.get('rep', 30)))
        self.ingatkan()

    def ingatkan(self):
        app = self.app
        if app.ctl.sesi:          # alarm sedang berbunyi: jangan menumpuk suara
            return
        if not app.jembatan.layanan_aktif:
            app.pemutar.pratinjau(self.item.get('snd', 'chime'), self.item.get('vol', 60) / 100, 4)
        if self.item.get('speak', True):
            Clock.schedule_once(lambda dt: app.jembatan.bicara('Pengingat. ' + self.item['text']), 1.2)

    def konfirmasi(self):
        self._ev.cancel()
        self.app.pemutar.hentikan()
        self.app.jembatan.henti_bicara()
        self.app.ctl.agenda_selesai(self.item['k'])
        self.dismiss()
