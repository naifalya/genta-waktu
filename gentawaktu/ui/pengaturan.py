"""Pengaturan, Provinsi asal, Tentang, dan Riwayat alarm (terlewat + kebiasaan bangun)."""

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.image import Image
from kivy.uix.stacklayout import StackLayout

from ..core import provinsi
from . import gerak as G
from .halaman import (
    BULAN,
    Halaman,
    kapan,
    kosong,
    teks_alasan,
)
from .theme import FONT_DISP, C, maskot
from .widgets import (
    BarisDaftar,
    Cip,
    KepalaHalaman,
    KotakDaftar,
    Seksi,
    Teks,
    baris_saklar,
)


class Pengaturan(Halaman):
    """Pengaturan global + Pemeriksaan keandalan (S9)."""

    def __init__(self, app, **kw):
        super().__init__(app, name='pengaturan', **kw)
        self.fokus = None

    def segarkan(self):
        app, atur = self.app, self.app.ctl.atur
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Pengaturan', 'Alarm', app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)

        def pilihan(judul, ket, kunci, nilai, label):
            isi.add_widget(Teks(judul, 'isi', tebal=True))
            if ket:
                isi.add_widget(Teks(ket, 'mini', C['muted']))
            st = StackLayout(size_hint_y=None, spacing=dp(8))
            st.bind(minimum_height=st.setter('height'))
            for v in nilai:
                c = Cip(label(v), atur[kunci] == v)
                c.bind(on_release=lambda w, v=v: (app.ctl.ubah_pengaturan(**{kunci: v}), self.segarkan()))
                st.add_widget(c)
            isi.add_widget(st)

        isi.add_widget(Seksi('Provinsi asal'))
        kp = KotakDaftar()
        asal = provinsi.by_id(atur['provinsi'])
        rp = kp.tambah(BarisDaftar(asal['nama'] if asal else 'Belum dipilih',
                                   'Topi Si Genta, sapaan pagi, rumah adat, nada alarm baru'))
        rp.add_widget(Image(source=maskot('senang', atur['provinsi']), size_hint=(None, None), size=(dp(44), dp(44)),
                            pos_hint={'center_y': .5}), index=len(rp.children))
        rp.bind(on_release=lambda *a: app.buka('provinsi'))
        isi.add_widget(kp)
        isi.add_widget(Seksi('Saat alarm berbunyi'))
        pilihan('Bunyi paling lama', None, 'bunyi_maks', (1, 3, 5, 10), lambda v: '%d menit' % v)
        pilihan('Cek bangun setelah', None, 'cek_bangun_menit', (2, 3, 5), lambda v: '%d menit' % v)
        seksi_darurat = Seksi('Mode darurat')
        isi.add_widget(seksi_darurat)
        sisa, pulih = app.ctl.sisa_darurat(), app.ctl.darurat_pulih()
        ket = 'Sisa %d' % sisa + (' · balik lagi %s' % kapan(pulih) if pulih else '')
        pilihan('Jatah per 7 hari', ket, 'jatah_darurat', (1, 2, 3, 5), lambda v: '%dx' % v)
        isi.add_widget(Seksi('Notifikasi'))
        pilihan('Ingatkan sebelum alarm', None, 'mendatang',
                (0, 15, 30, 60, 120), lambda v: 'Mati' if not v else ('%d menit' % v if v < 60 else '%d jam' % (v // 60)))
        # Riwayat SELALU bisa dibuka (juga saat kosong), bukan hanya lewat pemberitahuan terlewat
        isi.add_widget(Seksi('Riwayat'))
        kr = KotakDaftar()
        n = len(app.ctl.status().get('terlewat', []))
        r = kr.tambah(BarisDaftar('Riwayat alarm', ('%d terlewat · 7 hari terakhir' % n) if n else 'Terlewat & kebiasaan bangun'))
        r.bind(on_release=lambda *a: (app.ctl.tandai_terlewat_dilihat(), app.buka('terlewat')))
        isi.add_widget(kr)
        isi.add_widget(Seksi('Tampilan'))
        kd = KotakDaftar()
        kd.tambah(baris_saklar('Langit ikut jam', atur['langit'], lambda v: app.ctl.ubah_pengaturan(langit=v)))
        kd.tambah(baris_saklar('Kurangi animasi', atur['kurangi_animasi'],
                               lambda v: app.ctl.ubah_pengaturan(kurangi_animasi=v)))
        isi.add_widget(kd)
        isi.add_widget(Seksi('Siap berbunyi?'))
        kd2 = KotakDaftar()
        warna = {'ok': C['daun'], 'no': C['mengkudu'], 'info': C['muted']}
        for kunci, judul, status, ket in app.keandalan(segar=True):
            b = kd2.tambah(BarisDaftar(judul, ket, kanan='chev' if status == 'no' else None))
            b.judul.color = warna[status] if status == 'no' else C['text']
            if status == 'no':
                b.bind(on_release=lambda *a, k=kunci: app.jembatan.buka_pengaturan(k))
        isi.add_widget(kd2)
        isi.add_widget(Seksi('Lainnya'))
        kd3 = KotakDaftar()
        t = kd3.tambah(BarisDaftar('Tentang Genta Waktu'))
        t.bind(on_release=lambda *a: app.buka('tentang'))
        isi.add_widget(kd3)
        if getattr(self, 'fokus', None) == 'darurat':    # dibuka dari pengingat "jatah darurat habis"
            self.fokus = None
            Clock.schedule_once(lambda dt: sv.scroll_to(seksi_darurat, padding=dp(12), animate=False), 0)


class PilihProvinsi(Halaman):
    """Pilih provinsi asal: 38 provinsi dikelompokkan per pulau, masing-masing dengan topi Si Genta."""

    def __init__(self, app, **kw):
        super().__init__(app, name='provinsi', **kw)

    def segarkan(self):
        app = self.app
        kini = app.ctl.atur['provinsi']
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Provinsi asal', 'Kembali', app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        for pulau, daftar in provinsi.per_pulau():
            isi.add_widget(Seksi(pulau))
            kd = KotakDaftar()
            for p in daftar:
                r = kd.tambah(BarisDaftar(p['nama'], p['rumah'], kanan='check', terpilih=kini == p['id']))
                r.add_widget(Image(source=maskot('senang', p['id']), size_hint=(None, None), size=(dp(44), dp(44)),
                                   pos_hint={'center_y': .5}), index=len(r.children))
                r.bind(on_release=lambda w, pid=p['id']: self._pilih(pid))
            isi.add_widget(kd)
        sumber = ', '.join(v['t'].split(':')[0] for v in provinsi.SUMBER.values())
        isi.add_widget(Teks('Sumber data: ' + sumber, 'mini', C['faint']))

    def _pilih(self, pid):
        self.app.ctl.ubah_pengaturan(provinsi=pid)
        self.app.kembali()


class Tentang(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='tentang', **kw)

    def segarkan(self):
        from .. import __version__
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Tentang', 'Pengaturan', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        isi.add_widget(G.melayang(Image(source=maskot('senang', 'gamelan'), size_hint=(None, None), size=(dp(110), dp(110)),
                                        pos_hint={'center_x': .5})))
        isi.add_widget(Teks('Genta Waktu', 'h1', font=FONT_DISP, tebal=True, rata='center'))
        isi.add_widget(Teks('Versi ' + __version__, 'kecil', C['muted'], rata='center'))
        kd = KotakDaftar()
        kd.tambah(BarisDaftar('Sumber budaya', 'UNESCO · Badan Bahasa · Portal WBTb Indonesia', kanan=None))
        kd.tambah(BarisDaftar('Huruf', 'Poppins dan Inter (SIL Open Font License)', kanan=None))
        kd.tambah(BarisDaftar('Nada daerah', 'Sintesis orisinal, bukan rekaman instrumen', kanan=None))
        isi.add_widget(kd)


class Terlewat(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='terlewat', **kw)

    def segarkan(self):
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Riwayat alarm', 'Kembali', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        # kebiasaan bangun (Si Genta teman bangun): hitungan + 30 hari terakhir
        tm = self.app.ctl.teman()
        r30 = self.app.ctl.riwayat
        bangun = sum(1 for v in r30.values() if v == 'bangun')
        lewat = sum(1 for v in r30.values() if v == 'terlewat')
        isi.add_widget(Seksi('Kebiasaan bangun'))
        from .dering import KartuMinggu
        isi.add_widget(KartuMinggu(tm))             # titik Senin..Minggu, sama seperti di Selamat Pagi
        kb = KotakDaftar()
        kb.tambah(BarisDaftar('Bangun bareng %d hari berturut-turut' % tm['hitungan'] if tm['hitungan'] else 'Belum ada hitungan',
                              '%d hari bangun · %d hari terlewat (catatan 60 hari)' % (bangun, lewat), kanan=None))
        isi.add_widget(kb)
        isi.add_widget(Seksi('Terlewat · 7 hari terakhir'))
        rows = list(reversed(self.app.ctl.status().get('terlewat', [])))
        if not rows:
            isi.add_widget(kosong('senang', 'Bersih!', 'Tak ada alarm terlewat.'))
            return
        kd = KotakDaftar()
        for r in rows:
            tg = r['tanggal'].split('-')
            b = BarisDaftar('%s · %s' % (r['jam'], r['label']),
                            '%d %s · %s' % (int(tg[2]), BULAN[int(tg[1]) - 1], teks_alasan(r)), kanan=None)
            b.height = dp(76)
            kd.tambah(b)
        isi.add_widget(kd)
