"""Aplikasi Kivy Genta Waktu: tiga tab (Alarm, Pengingat, Budaya) + tumpukan halaman + layar dering penuh."""
from datetime import date, datetime

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import FadeTransition, NoTransition, ScreenManager, SlideTransition

from . import APP_NAME
from .audio import Pemutar
from .core.controller import Controller
from .core.storage import Store, baca_json, tulis_json
from .platform import ambil_jembatan
from .ui import theme
from .ui.dering import LayarDering, PengingatAgenda, SelamatPagi
from .ui.kenalan import Kenalan, LayarMuat
from .ui.layar import (
    BangunkanUlang,
    CaraMematikan,
    Detail,
    Kategori,
    Nada,
    NavBawah,
    Pengaturan,
    PilihProvinsi,
    TabAlarm,
    TabBudaya,
    TabIngat,
    Tentang,
    Terlewat,
    UbahAlarm,
    UbahIngat,
)
from .ui.theme import SP, C, R
from .ui.widgets import Permukaan, Teks, Tombol

TAB = ('alarm', 'ingat', 'budaya')


class GentaWaktuApp(App):
    title = APP_NAME

    def build(self):
        self.icon = theme.gambar('icon.png')
        theme.daftar_font()
        Window.clearcolor = C['bg']
        Window.softinput_mode = 'below_target'
        self.jembatan = ambil_jembatan()
        self.pemutar = Pemutar()
        self.store = Store()
        self.ctl = Controller(self.store)
        self.riwayat = []

        root = FloatLayout()
        self.sm = ScreenManager(transition=FadeTransition(duration=.12))
        self.layar = {}
        # layar pertama yang ditambahkan = layar yang tampil saat aplikasi dibuka (layar muat)
        for cls in (LayarMuat, Kenalan, TabAlarm, TabIngat, TabBudaya, UbahAlarm, CaraMematikan, Nada, UbahIngat,
                    Kategori, Detail, BangunkanUlang, Pengaturan, PilihProvinsi, Tentang, Terlewat):
            s = cls(self)
            self.layar[s.name] = s
            self.sm.add_widget(s)
        for s in (LayarDering(self), SelamatPagi(self)):
            self.layar[s.name] = s
            self.sm.add_widget(s)
        self._kandal = None
        self.notif = {}
        root.add_widget(self.sm)
        self.nav = NavBawah(self)
        root.add_widget(self.nav)
        Window.bind(size=self._atur_nav)
        self._atur_nav()
        self.nav.tandai('alarm')
        self.nav.tampil(False)              # bilah tab disembunyikan di layar muat & perkenalan
        self.akar = root
        self._siap = False                  # detak baru boleh menampilkan dering setelah _mulai selesai
        Clock.schedule_interval(self._detak, 1)
        Clock.schedule_once(self._mulai, .9)
        Window.bind(on_keyboard=self._tombol)
        return root

    def _atur_nav(self, *a):
        self.nav.width, self.nav.x, self.nav.y = Window.width, 0, 0

    def _mulai(self, dt):
        """Dipanggil sekali setelah layar muat tampil."""
        self._siap = True
        self.jembatan.mulai_layanan()
        self.jadwalkan()
        if self.ctl.atur['kenalan']:
            self.jembatan.minta_izin()
            self.buka_tab('alarm')
            self.ingatkan_darurat()
        else:                               # pertama kali dibuka: perkenalan 3 langkah
            self.sm.transition = self._transisi('pudar')
            self.sm.current = 'kenalan'
        self._detak(0)

    def ingatkan_darurat(self):
        """Jatah mode darurat habis: ingatkan SEKALI per hari saat aplikasi dibuka (bukan saat berdering)."""
        if self.ctl.sisa_darurat() > 0 or self.sm.current in ('dering', 'pagi'):
            return
        p = baca_json(self._pref(), {})
        if p.get('ingat_darurat') == date.today().isoformat():
            return
        p['ingat_darurat'] = date.today().isoformat()
        tulis_json(self._pref(), p)
        pulih = self.ctl.darurat_pulih()
        from .ui.halaman import kapan
        self.kabar('darurat', 'Jatah darurat sudah habis',
                   ('Balik lagi %s. ' % kapan(pulih) if pulih else '') + 'Kalau perlu, tambah jatahnya di Pengaturan.',
                   tetap=True, aksi=[('Atur jatah', lambda: self.buka('pengaturan', fokus='darurat')), ('Oke', lambda: None)])

    def keandalan(self, segar=False):
        if segar or self._kandal is None:
            try:
                self._kandal = self.jembatan.periksa_keandalan()
            except Exception:
                self._kandal = []
        return self._kandal

    def jadwalkan(self):
        nb = self.ctl.berikutnya()
        self.jembatan.jadwalkan_bangun(nb[0] if nb else None)

    # ---------- FYI budaya (disembunyikan per hari) ----------
    def _pref(self):
        import os
        return os.path.join(self.store.folder, 'preferensi.json')

    def fyi_tampil(self):
        return baca_json(self._pref(), {}).get('fyi_tutup') != date.today().isoformat()

    def sembunyikan_fyi(self):
        p = baca_json(self._pref(), {})
        p['fyi_tutup'] = date.today().isoformat()
        tulis_json(self._pref(), p)

    # ---------- detak & kejadian (lihat core/mesin.py, skenario S1–S10) ----------
    def _detak(self, dt):
        # PENTING: sebelum _mulai berjalan, jangan memproses kejadian. Dulu, di HP yang lambat, detak pertama
        # sempat menampilkan layar dering, lalu _mulai langsung menimpanya dengan tab Alarm. Suara tetap
        # berbunyi tetapi layar tantangan hilang.
        if not self._siap:
            return
        now = datetime.now()
        if self.sm.current == 'alarm' and now.second == 0:
            self.layar['alarm'].detak()
        ubah = False
        for ev in self.ctl.tick(now):
            k = ev[0]
            if k == 'alarm':
                if not self.ctl.sesi or self.ctl.sesi.uji:
                    self.dering(ev[1], entri=ev[2])
            elif k == 'dering_berakhir':
                if self.sm.current == 'dering':
                    self.layar['dering'].berakhir_dari_luar()
            elif k == 'tunda_otomatis':
                a, t = ev[1], ev[2]
                jam = datetime.fromtimestamp(t['bunyi_pada']).strftime('%H:%M')
                self.kabar('td%d' % a.id, '%s ditunda otomatis' % a.time,
                           'Bunyi lagi %s · %d/%d' % (jam, t['tunda'], a.tunda_maks))
                ubah = True
            elif k == 'terlewat':
                a, r = ev[1], ev[2]
                from .ui.layar import teks_alasan
                judul, isi = '%s terlewat' % r['jam'], '%s · %s' % (a.label or 'Alarm', teks_alasan(r, True))
                self.kabar('lewat', judul, isi, merah=True, tetap=True,
                           aksi=[('Lihat', lambda: (self.ctl.tandai_terlewat_dilihat(), self.buka_tab('alarm'),
                                                    self.buka('terlewat'))),
                                 ('Oke', lambda: (self.ctl.tandai_terlewat_dilihat(), self._segarkan_tab()))])
                ubah = True
            elif k == 'mendatang':
                from .ui.layar import dalam
                a, t = ev[1], ev[2]
                self.kabar('m%d' % a.id, '%s · %s lagi' % (t.strftime('%H:%M'), dalam(t)), a.label or 'Alarm', tetap=True,
                           aksi=[('Lewati sekali', lambda a=a: self._lewati(a)), ('Tutup', lambda: None)])
            elif k == 'cek_bangun':
                a = ev[1]
                self.pemutar.pratinjau('chime', .6, 2.5)
                self.kabar('cek', 'Masih bangun?', 'Jawab dalam 60 detik',
                           tetap=True, aksi=[('Ya, aku bangun', lambda: (self.ctl.jawab_cek_bangun(),
                                                                         self.toast('Mantap!')))])
            elif k == 'agenda':
                PengingatAgenda(self, ev[1]).open()
                self.jembatan.notifikasi('Pengingat ' + ev[1]['time'], ev[1]['text'])
        # "masih bangun?" yang ditanyakan oleh layanan latar saat aplikasi tertutup: tampilkan juga di sini
        c = self.ctl.status().get('cek_bangun')
        if c and c.get('ditanya') and 'cek' not in self.notif:
            self.kabar('cek', 'Masih bangun?', 'Jawab sekarang', tetap=True,
                       aksi=[('Ya, aku bangun', lambda: (self.ctl.jawab_cek_bangun(),
                                                         self.toast('Mantap!')))])
        elif not c and 'cek' in self.notif:
            self.tutup_kabar('cek')
        self._pastikan_layar_dering()
        if ubah:
            self.jadwalkan()
            self._segarkan_tab()

    def _pastikan_layar_dering(self):
        """Jaring pengaman: selama alarm sungguhan berbunyi, layar tantangan HARUS tampil.

        Apa pun penyebabnya (layar lain menimpa, aplikasi dibuka dari notifikasi, dll.), setiap detik
        dicek: bila status bersama menyatakan ada dering tetapi layar dering tidak tampil, tampilkan lagi.
        """
        if self.sm.current in ('dering', 'pagi'):
            return
        d = self.ctl.status().get('dering')
        if not d or d.get('uji'):
            return
        s = self.ctl.sesi
        if s and not s.uji and s.key == d.get('key'):
            # sesi masih berjalan, hanya layarnya tertimpa: kembali ke layar dering tanpa mengulang tantangan
            for k in list(self.notif):
                self.tutup_kabar(k, cepat=True)
            self.nav.tampil(False)
            self.sm.transition = self._transisi('pudar')
            self.sm.current = 'dering'
            return
        if s and s.uji:                     # uji alarm sedang tampil: digantikan alarm sungguhan
            s = None
        if not s:
            a = self.ctl.alarm(d['alarm_id'])
            if a:
                self.dering(a, entri=d)

    def _segarkan_tab(self):
        if self.sm.current in TAB:
            self.layar[self.sm.current].segarkan()

    def _lewati(self, a):
        t = self.ctl.lewati_sekali(a.id)
        self.jadwalkan()
        self._segarkan_tab()
        if t:
            self.toast('%s dilewati sekali' % a.time)

    def dering(self, alarm, uji=False, entri=None):
        if self.ctl.sesi and not (self.ctl.sesi.uji and not uji):
            return
        if self.sm.current == 'dering':          # uji alarm digantikan alarm sungguhan
            self.layar['dering'].berakhir_dari_luar()
        for k in ('m%d' % alarm.id, 'cek'):
            self.tutup_kabar(k)
        if self.sm.current != 'dering':
            self.riwayat.append(self.sm.current)
        self.nav.tampil(False)
        self.sm.transition = self._transisi('pudar')
        self.sm.current = 'dering'
        self.layar['dering'].mulai(alarm, uji=uji, entri=entri)

    def setelah_tunda(self, t, uji):
        self.kembali()
        self.toast('Uji: tunda berfungsi' if uji else 'Ditunda sampai %s' % t.strftime('%H:%M'))
        self.jadwalkan()
        self._segarkan_tab()

    def selesai_dering(self, alarm, uji, hasil='selesai'):
        self.jadwalkan()
        if uji or hasil == 'darurat':
            self.kembali()
            self.toast('Uji berhasil!' if uji else 'Dimatikan (mode darurat)')
            return
        self.layar['pagi'].siapkan(alarm)
        self.sm.transition = self._transisi('pudar')
        self.sm.current = 'pagi'
        self.nav.tampil(False)

    # ---------- navigasi ----------
    def _transisi(self, jenis):
        """Gerak alami & singkat: masuk 250 ms melambat, kembali 200 ms; pudar 150 ms. Bisa dimatikan."""
        if self.ctl.atur.get('kurangi_animasi'):
            return NoTransition()
        if jenis == 'maju':
            return SlideTransition(direction='left', duration=.25)
        if jenis == 'mundur':
            return SlideTransition(direction='right', duration=.2)
        return FadeTransition(duration=.15)

    def buka_tab(self, nama):
        self.riwayat = []
        self.sm.transition = self._transisi('pudar')
        self.sm.current = nama
        self.nav.tandai(nama)
        self.nav.tampil(True)

    def buka(self, nama, **data):
        s = self.layar[nama]
        if nama == 'ubah_alarm':
            s.siapkan(data.get('alarm'))
        elif nama in ('cara', 'tunda'):
            s.siapkan(data['alarm'])
        elif nama == 'nada':
            s.siapkan(data['obj'], data['ks'], data['kv'])
        elif nama == 'ubah_ingat':
            s.siapkan(data.get('agenda'))
        elif nama == 'kategori':
            s.siapkan(data['kat'])
        elif nama == 'detail':
            s.siapkan(data['eid'])
        elif nama == 'pengaturan':
            s.fokus = data.get('fokus')        # 'darurat': langsung gulir ke bagian Mode darurat
        self.riwayat.append(self.sm.current)
        self.sm.transition = self._transisi('maju')
        self.sm.current = nama
        self.nav.tampil(nama in TAB)

    def kembali(self):
        tujuan = self.riwayat.pop() if self.riwayat else 'alarm'
        if tujuan in ('dering', 'pagi'):
            tujuan = 'alarm'
        self.sm.transition = self._transisi('mundur' if self.sm.current not in ('dering', 'pagi') else 'pudar')
        self.sm.current = tujuan
        if tujuan in TAB:
            self.nav.tandai(tujuan)
        self.nav.tampil(tujuan in TAB)

    def _tombol(self, window, key, *a):
        if key != 27:              # 27 = tombol kembali Android / Esc
            return False
        if self.sm.current == 'dering':
            return True            # alarm tidak bisa dilewati dengan tombol kembali
        if self.riwayat:
            if self.sm.current == 'nada':
                self.pemutar.hentikan()
            self.kembali()
            return True
        if self.sm.current != 'alarm':
            self.buka_tab('alarm')
            return True
        return False

    # ---------- kabar: kartu notifikasi di atas layar (meniru notifikasi Android) ----------
    def kabar(self, kunci, judul, isi, aksi=None, merah=False, tetap=False):
        self.tutup_kabar(kunci, cepat=True)
        if not self.jembatan.layanan_aktif or merah:
            self.jembatan.notifikasi(judul, isi, kanal='genta_info')
        p = Permukaan(orientation='vertical', size_hint=(None, None), warna=C['s1'], radius=R['lg'],
                      padding=(SP['lg'], SP['md'], SP['lg'], SP['sm']), spacing=dp(2))
        p.width = min(Window.width - dp(20), dp(460))
        p.add_widget(Teks(judul, 'isi', C['mengkudu'] if merah else C['text'], tebal=True))
        p.add_widget(Teks(isi, 'kecil', C['muted']))
        from kivy.uix.boxlayout import BoxLayout
        baris = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        for teks, cb in (aksi or [('Tutup', lambda: None)]):
            b = Tombol(teks, 'teks', padat=True, tinggi=dp(44), ukuran='kecil', padding=(dp(4), 0))
            b.bind(on_release=lambda *x, cb=cb: (self.tutup_kabar(kunci), cb()))
            baris.add_widget(b)
        p.add_widget(baris)
        p.bind(minimum_height=p.setter('height'))
        p.x = (Window.width - p.width) / 2
        self.akar.add_widget(p)
        self.notif[kunci] = p

        def letak(*a):
            p.top = Window.height - dp(10) - sum(q.height + dp(8) for k, q in self.notif.items()
                                                  if list(self.notif).index(k) < list(self.notif).index(kunci))
        # Posisi selalu dihitung dari tinggi akhir banner. Di HP, teks selesai diatur SETELAH banner tampil,
        # sehingga banner memanjang; karena itu animasi masuk TIDAK boleh mengubah p.y (dulu bagian atas
        # banner terdorong keluar layar). Animasi memakai geser kanvas (gerak.py) yang tidak mengubah posisi.
        p.bind(height=letak)
        Window.bind(height=letak)
        p._letak = letak
        letak()
        from .ui import gerak as G
        if G.gerak_aktif():
            g = G.gerak(p)
            p.opacity, g.dy = 0, dp(14)
            Animation(opacity=1, d=.22).start(p)
            Animation(dy=0, d=.28, t='out_cubic').start(g)
        if not tetap:
            from kivy.clock import Clock as K
            K.schedule_once(lambda dt: self.tutup_kabar(kunci), 9)

    def tutup_kabar(self, kunci, cepat=False):
        p = self.notif.pop(kunci, None)
        if p is None:
            return
        Window.unbind(height=p._letak)
        if cepat or self.ctl.atur.get('kurangi_animasi'):
            self.akar.remove_widget(p)
            return
        an = Animation(opacity=0, d=.2, t='in_cubic')
        an.bind(on_complete=lambda *a: self.akar.remove_widget(p))
        an.start(p)

    # ---------- toast (snackbar) ----------
    def toast(self, teks):
        p = Permukaan(orientation='vertical', size_hint=(None, None), warna=C['text'], radius=R['md'],
                      padding=(SP['lg'], SP['md']))
        p.width = min(Window.width - dp(32), dp(440))
        t = Teks(teks, 'kecil', C['putih'], tebal=True)
        p.add_widget(t)
        t.bind(height=lambda *a: setattr(p, 'height', t.height + SP['md'] * 2))
        p.x, p.y, p.opacity = (Window.width - p.width) / 2, dp(84), 0
        self.akar.add_widget(p)
        anim = Animation(opacity=1, d=.18) + Animation(d=3) + Animation(opacity=0, d=.25)
        anim.bind(on_complete=lambda *a: self.akar.remove_widget(p))
        anim.start(p)

    def on_pause(self):
        return True

    def on_resume(self):
        self._detak(0)
        self.ingatkan_darurat()
        self._kandal = None          # izin/baterai bisa berubah saat aplikasi di latar
        cur = self.layar.get(self.sm.current)
        if cur is not None and self.sm.current in TAB:
            cur.segarkan()
