"""Layar pembuka: layar muat (sebentar) dan perkenalan 3 langkah yang hanya muncul sekali.

Alur:  muat (±1 detik)  ->  kenalan (jika belum pernah)  ->  tab Alarm
Langkah perkenalan:
  1. "Halo, aku Si Genta!"
  2. "Pilih nada, aku ganti gaya" (empat topi daerah)
  3. Izin supaya alarm pasti berbunyi (notifikasi, alarm tepat waktu, layar kunci, baterai)
"""
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen

from . import gerak as G
from .theme import FONT_DISP, SP, C, gambar, maskot
from .widgets import Celah, Kolom, KotakDaftar, Permukaan, Teks, Tombol, latar_tenun


def pemandangan_atas(layar):
    """Gambar pemandangan pagi di bagian atas layar (dipakai layar muat & perkenalan)."""
    with layar.canvas.before:
        warna = Color(1, 1, 1, 1)
        r = Rectangle(source=gambar('langit_pagi.png'))

    def atur(*a):
        lebar = layar.width
        tinggi = lebar * 914 / 1080
        r.size = (lebar, tinggi)
        r.pos = (layar.x, layar.top - tinggi)
    layar.bind(pos=atur, size=atur)
    atur()
    return warna          # ubah warna.a ke 0 untuk menyembunyikan


class LayarMuat(Screen):
    """Tampil kurang dari satu detik saat aplikasi dibuka, sambil data dan layanan disiapkan."""

    def __init__(self, app, **kw):
        super().__init__(name='muat', **kw)
        self.app = app
        latar_tenun(self)
        pemandangan_atas(self)
        isi = Kolom(spacing=dp(6), size_hint=(1, None), pos_hint={'center_x': .5, 'y': .12})
        self.gun = Image(source=maskot('tidur'), size_hint=(None, None), size=(dp(120), dp(120)),
                         pos_hint={'center_x': .5})
        isi.add_widget(G.melayang(self.gun, jarak=dp(3), periode=1.6))
        isi.add_widget(Teks('Genta Waktu', sp(30), font=FONT_DISP, tebal=True, rata='center'))
        self.bar = Permukaan(size_hint=(None, None), size=(dp(140), dp(10)), warna=C['s2'], radius=dp(5),
                             pos_hint={'center_x': .5})
        self.isi_bar = Permukaan(size_hint=(None, None), size=(0, dp(10)), warna=C['nila'], radius=dp(5))
        self.bar.add_widget(self.isi_bar)
        isi.add_widget(Celah(dp(8)))
        isi.add_widget(self.bar)
        isi.add_widget(Teks('Menyiapkan alarm', 'kecil', C['muted'], rata='center'))
        wadah = FloatLayout()
        wadah.add_widget(isi)
        self.add_widget(wadah)

    def on_enter(self, *a):
        G.pop(self.gun, dari=.8)
        Animation(width=dp(140), d=.8, t='out_cubic').start(self.isi_bar)


class Kenalan(Screen):
    """Perkenalan 3 langkah. Setelah selesai, pengaturan 'kenalan' disimpan agar tidak muncul lagi."""

    LANGKAH = 3

    def __init__(self, app, **kw):
        super().__init__(name='kenalan', **kw)
        self.app = app
        self.langkah = 0
        self._arah = 0
        latar_tenun(self)
        self.langit = pemandangan_atas(self)

    def on_pre_enter(self, *a):
        self._arah = 0
        self.tampilkan()

    # ---------- tampilan tiap langkah ----------
    def tampilkan(self):
        self.clear_widgets()
        self.langit.a = 1 if self.langkah == 0 else 0
        isi = Kolom(spacing=SP['md'], padding=(SP['xl'], 0, SP['xl'], dp(28)), size_hint=(1, None), pos_hint={'x': 0, 'y': 0})
        if self.langkah == 0:
            isi.add_widget(self._genta(maskot('senang'), dp(140)))
            isi.add_widget(Teks('Halo, aku Si Genta!', sp(26), font=FONT_DISP, tebal=True, rata='center'))
            isi.add_widget(Teks('Aku bantu kamu bangun tepat waktu.', 'isi', C['muted'], rata='center'))
        elif self.langkah == 1:
            # "Kamu dari mana?": provinsi asal menentukan topi, sapaan pagi, rumah adat, dan nada alarm baru
            from ..core import provinsi
            asal = provinsi.by_id(self.app.ctl.atur['provinsi'])
            if asal:
                isi.add_widget(self._genta(maskot('senang', asal['id']), dp(120)))
            else:
                topi = BoxLayout(size_hint=(None, None), size=(dp(300), dp(84)), pos_hint={'center_x': .5})
                for i, pid in enumerate(('aceh', 'jateng', 'bali', 'papua')):     # topi muncul satu per satu
                    topi.add_widget(G.pop(Image(source=maskot('senang', pid), size_hint_x=.25), tunda=.12 + i * .08))
                isi.add_widget(topi)
            isi.add_widget(Teks('Kamu dari mana?', sp(24), font=FONT_DISP, tebal=True, rata='center'))
            isi.add_widget(Teks('Topi, sapaan pagi, dan rumah adat ikut provinsimu.', 'isi', C['muted'], rata='center'))
            pilih = Tombol(asal['nama'] if asal else 'Pilih provinsi', 'garis', tinggi=dp(48))
            pilih.bind(on_release=lambda *a: self.app.buka('provinsi'))
            isi.add_widget(pilih)
            isi.pos_hint = {'x': 0, 'center_y': .5}
        else:
            asal = self.app.ctl.atur['provinsi']
            isi.add_widget(self._genta(maskot('senang', asal), dp(96)))
            isi.add_widget(Teks('Biar aku pasti berbunyi', sp(22), font=FONT_DISP, tebal=True, rata='center'))
            isi.add_widget(self._daftar_izin())
            isi.pos_hint = {'x': 0, 'center_y': .5}
        isi.add_widget(self._titik())
        teks = 'Selesai' if self.langkah == self.LANGKAH - 1 else 'Lanjut'
        b = Tombol(teks, 'primer', tinggi=dp(54))
        b.bind(on_release=lambda *a: self.lanjut())
        isi.add_widget(b)
        if self.langkah == self.LANGKAH - 1:
            n = Tombol('Nanti saja', 'teks', tinggi=dp(44))
            n.bind(on_release=lambda *a: self.selesai())
            isi.add_widget(n)
        wadah = FloatLayout()
        wadah.add_widget(isi)
        # ganti langkah: isi masuk dari kanan (maju) / kiri (mundur); pertama kali: muncul dari bawah
        if self._arah:
            G.geser_masuk(isi, self._arah)
        elif self._arah == 0:
            G.masuk(isi)
        self._arah = None
        self.add_widget(wadah)

    @staticmethod
    def _genta(sumber, ukuran):
        """Si Genta di perkenalan: muncul memantul, lalu naik-turun pelan."""
        img = Image(source=sumber, size_hint=(None, None), size=(ukuran, ukuran), pos_hint={'center_x': .5})
        return G.melayang(G.pop(img, tunda=.12))

    def _titik(self):
        """Penanda langkah: titik, yang aktif lebih panjang dan berwarna nila."""
        baris = BoxLayout(size_hint=(None, None), height=dp(8), spacing=dp(6), pos_hint={'center_x': .5})
        lebar = 0
        for n in range(self.LANGKAH):
            aktif = n == self.langkah
            w = dp(22) if aktif else dp(8)
            titik = Permukaan(size_hint=(None, None), size=(w, dp(8)), radius=dp(4),
                              warna=C['nila'] if aktif else C['s3'])
            if aktif and G.gerak_aktif():                      # titik aktif memanjang
                titik.width = dp(8)
                Animation(width=w, d=.3, t='out_cubic').start(titik)
            baris.add_widget(titik)
            lebar += w + dp(6)
        baris.width = lebar
        return baris

    def _daftar_izin(self):
        kd = KotakDaftar()
        for kunci, judul, status, ket in self.app.keandalan(segar=True):
            baris = BoxLayout(size_hint_y=None, height=dp(72 if ket else 56), padding=(SP['lg'], 0), spacing=SP['md'])
            teks = Kolom(spacing=dp(2), pos_hint={'center_y': .5})      # judul + keterangan singkat
            teks.add_widget(Teks(judul, 'isi', tebal=True))
            if ket:
                teks.add_widget(Teks(ket, 'mini', C['muted'], baris=2))
            baris.add_widget(teks)
            if status == 'no':
                b = Tombol('Izinkan', 'primer', padat=True, tinggi=dp(36), ukuran='kecil', pos_hint={'center_y': .5})
                b.bind(on_release=lambda *a, k=kunci: self._perbaiki(k))
                baris.add_widget(b)
            else:
                lab = 'Siap' if status == 'ok' else 'Info'
                baris.add_widget(Teks(lab, 'mini', C['daun'] if status == 'ok' else C['muted'], tebal=True,
                                      size_hint_x=None, width=dp(40), pos_hint={'center_y': .5}))
            kd.tambah(baris)
        return kd

    def _perbaiki(self, kunci):
        # Notifikasi juga lewat halaman pengaturan: Android berhenti menampilkan dialog izin setelah ditolak 2x
        self.app.jembatan.buka_pengaturan(kunci)
        Clock.schedule_once(lambda dt: self.tampilkan(), 2)   # periksa ulang setelah pengguna kembali

    # ---------- navigasi ----------
    def lanjut(self):
        if self.langkah < self.LANGKAH - 1:
            self.langkah += 1
            self._arah = 1
            self.tampilkan()
        else:
            self.selesai()

    def selesai(self):
        self.app.ctl.ubah_pengaturan(kenalan=True)
        self.app.jembatan.minta_izin()
        self.app.buka_tab('alarm')

