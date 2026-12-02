"""Tab Pengingat dan halaman Ubah pengingat."""
from datetime import date, datetime, timedelta

from kivy.metrics import dp, sp
from kivy.uix.stacklayout import StackLayout

from ..core import catalog
from ..core.models import HARI
from .halaman import (
    BULAN,
    Halaman,
    kosong,
)
from .theme import FONT_DISP, C
from .widgets import (
    BarisDaftar,
    Cip,
    Isian,
    KepalaHalaman,
    Kolom,
    KotakDaftar,
    PengaturJam,
    Segmen,
    Seksi,
    Teks,
    TombolTambah,
    baris_saklar,
)


# ================================================================ TAB PENGINGAT
class TabIngat(Halaman):
    tab = 'ingat'

    def anak_masuk(self):
        return list(reversed(self.isi.children))[1:]      # semua kecuali baris judul

    def __init__(self, app, **kw):
        super().__init__(app, name='ingat', **kw)
        sv, self.isi = self.gulir()
        self.akar.add_widget(sv)

    def segarkan(self):
        i = self.isi
        i.clear_widgets()
        tambah = TombolTambah('Tambah pengingat')
        tambah.bind(on_release=lambda *a: self.app.buka('ubah_ingat', agenda=None))
        i.add_widget(self.kepala_tab('Pengingat', tambah))
        ds = date.today().isoformat()
        ag = sorted(self.app.ctl.agenda, key=lambda g: ((g.date or '0') + g.time))
        aktif = [g for g in ag if not (g.date and g.date < ds)]
        if not aktif:
            i.add_widget(kosong(None, 'Belum ada pengingat', 'Ketuk + di atas.'))
            return
        for judul, f in (('Hari ini', lambda g: not g.date or g.date == ds), ('Mendatang', lambda g: g.date and g.date > ds)):
            it = [g for g in aktif if f(g)]
            if not it:
                continue
            i.add_widget(Seksi(judul))
            kd = KotakDaftar()
            for g in it:
                # jam besar di baris sendiri, acara + hari di bawahnya (seperti baris alarm)
                ket = '%s · %s' % (g.text or 'Pengingat', 'Setiap hari' if not g.date else self._tgl(g.date))
                b = BarisDaftar(g.time, ket)
                b.judul.font_name, b.judul.font_size, b.judul.line_height = FONT_DISP, sp(26), 1.0
                b.bind(on_release=lambda w, g=g: self.app.buka('ubah_ingat', agenda=g))
                kd.tambah(b)
            i.add_widget(kd)

    @staticmethod
    def _tgl(s):
        d = datetime.strptime(s, '%Y-%m-%d')
        return '%s, %d %s' % (HARI[(d.weekday() + 1) % 7], d.day, BULAN[d.month - 1])


# ================================================================ HALAMAN: UBAH PENGINGAT
class UbahIngat(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='ubah_ingat', **kw)
        self.g = None

    def siapkan(self, agenda=None):
        from ..core.models import Agenda
        self.baru = agenda is None
        self.g = self.app.ctl.agenda_baru() if agenda is None else Agenda.from_dict(agenda.to_dict())
        self.manual = not self.baru
        g = self.g
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Pengingat baru' if self.baru else 'Ubah pengingat', 'Batal', self.app.kembali,
                                           'Simpan', self.simpan))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        self.jam = PengaturJam(g.time, saat_ubah=lambda v: setattr(g, 'time', v))
        isi.add_widget(self.jam)
        self.f_teks = Isian(g.text, 'Ada acara apa? Misal: rapat tim', maks=80)
        self.f_teks.input.bind(text=self._teks)
        isi.add_widget(self.f_teks)
        self.saran = Teks('', 'mini', C['faint'])
        isi.add_widget(self.saran)
        isi.add_widget(Seksi('Kapan'))
        st = StackLayout(size_hint_y=None, spacing=dp(8))
        st.bind(minimum_height=st.setter('height'))
        self._cip = {}
        mode = '' if not g.date else ('h' if g.date == date.today().isoformat() else 'l')
        for k, v in (('', 'Setiap hari'), ('h', 'Hari ini'), ('b', 'Besok'), ('l', 'Tanggal…')):
            c = Cip(v, k == mode)
            c.bind(on_release=lambda w, k=k: self._kapan(k))
            self._cip[k] = c
            st.add_widget(c)
        isi.add_widget(st)
        self.f_tgl = Isian(g.date or date.today().isoformat(), 'TTTT-BB-HH', maks=10)
        self.wadah_tgl = Kolom(spacing=0)
        isi.add_widget(self.wadah_tgl)
        self.mode = mode
        if mode == 'l':
            self.wadah_tgl.add_widget(self.f_tgl)
        kd = KotakDaftar()
        self.r_nada = kd.tambah(BarisDaftar('Nada', ikon='nada', nilai=''))
        self.r_nada.bind(on_release=lambda *x: self._buka_nada())
        kd.tambah(baris_saklar('Bacakan acaranya', g.speak, lambda v: setattr(g, 'speak', v), 'suara'))
        isi.add_widget(kd)
        isi.add_widget(Seksi('Ulangi tiap'))
        self.seg = Segmen([(15, '15 detik'), (30, '30 detik'), (60, '1 menit')], g.rep, lambda v: setattr(g, 'rep', v))
        isi.add_widget(self.seg)
        if not self.baru:
            kh = KotakDaftar()
            h = kh.tambah(BarisDaftar('Hapus pengingat', kanan=None, warna_judul=C['red'], rata='center'))
            h.bind(on_release=lambda *x: self._hapus())
            isi.add_widget(kh)
        self.segarkan()

    def segarkan(self):
        if self.g:
            self.r_nada.nilai.text = catalog.nama_nada(self.g.snd)

    def _buka_nada(self):
        self.manual = True
        self.app.buka('nada', obj=self.g, ks='snd', kv='vol')

    def _teks(self, w, t):
        self.g.text = t
        if self.manual:
            return
        r = catalog.saran_agenda(t)
        if r:
            self.g.snd, self.g.vol, self.g.rep = r['s'], r['v'], r['r']
            self.seg.pilih(r['r'], panggil=False)
            self.saran.text = 'Nada disesuaikan: ' + r['t']
            self.segarkan()

    def _kapan(self, k):
        for kk, c in self._cip.items():
            c.aktif = kk == k
        self.mode = k
        self.wadah_tgl.clear_widgets()
        hari = date.today()
        if k == 'l':
            self.wadah_tgl.add_widget(self.f_tgl)
        self.g.date = {'': '', 'h': hari.isoformat(), 'b': (hari + timedelta(days=1)).isoformat()}.get(k, self.g.date)

    def _hapus(self):
        self.app.ctl.hapus_agenda(self.g.id)
        self.app.toast('Pengingat dihapus')
        self.app.kembali()

    def simpan(self):
        g = self.g
        g.text = g.text.strip()
        if not g.text:
            self.app.toast('Isi dulu nama acaranya')
            self.f_teks.input.focus = True
            return
        if self.mode == 'l':
            try:
                datetime.strptime(self.f_tgl.teks.strip(), '%Y-%m-%d')
            except ValueError:
                self.app.toast('Format tanggal: TTTT-BB-HH')
                return
            g.date = self.f_tgl.teks.strip()
        g.time = self.jam.nilai
        self.app.ctl.simpan_agenda(g)
        self.app.kembali()
        self.app.toast('Pengingat tersimpan')
