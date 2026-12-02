"""Halaman Ubah alarm dan turunannya: Bangunkan ulang (tunda), Cara mematikan, Nada."""
from datetime import datetime, timedelta

from kivy.graphics import Color, Ellipse, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.stacklayout import StackLayout
from kivy.uix.widget import Widget

from ..core import catalog, culture, provinsi, scheduler
from ..core.challenges import TANTANGAN_UMUM, TINGKAT
from ..core.models import HARI, URUTAN_HARI, Alarm
from .halaman import (
    CH,
    CHI,
    HARI1,
    KPENDEK,
    Halaman,
    dalam,
    kapan,
    teks_ch,
    teks_hari,
)
from .theme import FONT_DISP, SP, TOUCH, C, R, maskot
from .widgets import (
    BarisDaftar,
    Celah,
    Cip,
    Ikon,
    Isian,
    Kartu,
    KepalaHalaman,
    KotakDaftar,
    PengaturJam,
    Permukaan,
    Segmen,
    Seksi,
    Teks,
    baris_saklar,
)


# ================================================================ komponen khusus
class Penggeser(Widget):
    nilai = NumericProperty(50)

    def __init__(self, nilai=50, minimum=10, maksimum=100, saat_ubah=None, **kw):
        super().__init__(size_hint_y=None, height=TOUCH, **kw)
        self.minimum, self.maksimum, self.saat_ubah = minimum, maksimum, saat_ubah
        with self.canvas:
            Color(rgba=C['s3'])
            self._bg = RoundedRectangle(radius=[dp(3)])
            Color(rgba=C['gold'])
            self._isi = RoundedRectangle(radius=[dp(3)])
            Color(rgba=C['gold_hi'])
            self._knop = Ellipse()
        self.bind(pos=self._gambar, size=self._gambar, nilai=self._gambar)
        self.nilai = nilai

    def _t(self):
        return (self.nilai - self.minimum) / float(self.maksimum - self.minimum)

    def _gambar(self, *a):
        k = dp(24)
        x0, w, y = self.x + k / 2, self.width - k, self.center_y - dp(3)
        self._bg.pos, self._bg.size = (x0, y), (w, dp(6))
        self._isi.pos, self._isi.size = (x0, y), (w * self._t(), dp(6))
        self._knop.pos, self._knop.size = (x0 + w * self._t() - k / 2, self.center_y - k / 2), (k, k)

    def _set(self, x):
        k = dp(24)
        t = max(0, min(1, (x - self.x - k / 2) / max(1, self.width - k)))
        self.nilai = int(round(self.minimum + t * (self.maksimum - self.minimum)))
        if self.saat_ubah:
            self.saat_ubah(self.nilai)

    def on_touch_down(self, t):
        if self.collide_point(*t.pos):
            t.grab(self)
            self._set(t.x)
            return True
        return super().on_touch_down(t)

    def on_touch_move(self, t):
        if t.grab_current is self:
            self._set(t.x)
            return True
        return super().on_touch_move(t)

    def on_touch_up(self, t):
        if t.grab_current is self:
            t.ungrab(self)
            return True
        return super().on_touch_up(t)


# ================================================================ HALAMAN: UBAH ALARM
class UbahAlarm(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='ubah_alarm', **kw)
        self.a = None

    def siapkan(self, alarm=None):
        self.baru = alarm is None
        self.a = self.app.ctl.alarm_baru() if alarm is None else Alarm.from_dict(alarm.to_dict())
        self.asli = None if alarm is None else (alarm.time, list(alarm.days), alarm.lewati)
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Alarm baru' if self.baru else 'Ubah alarm', 'Batal', self.app.kembali,
                                           'Simpan', self.simpan))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        a = self.a
        self.jam = PengaturJam(a.time, saat_ubah=self._waktu)
        isi.add_widget(self.jam)
        self.hint = Teks('', 'kecil', C['muted'], rata='center')
        isi.add_widget(self.hint)
        if self.app.ctl.sisa_darurat() <= 0:       # saat mengatur alarm: ingatkan bahwa jatah darurat habis
            pulih = self.app.ctl.darurat_pulih()
            pv = Permukaan(otomatis=True, warna=C['mengkudu_s'], radius=R['md'], padding=(SP['md'], SP['sm']))
            pv.add_widget(Teks('Jatah darurat lagi habis%s. Pilih tantangan yang masih bisa kamu kerjakan '
                               'pas baru bangun.' % (' (balik lagi %s)' % kapan(pulih) if pulih else ''),
                               'kecil', C['mengkudu_d'], tebal=True))
            isi.add_widget(pv)
        hari = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(4))
        self._cip = {}
        for d in URUTAN_HARI:
            c = Cip(HARI1[d], d in a.days, bulat=True)
            c.bind(on_release=lambda w, d=d: self._hari(d))
            self._cip[d] = c
            hari.add_widget(c)
            hari.add_widget(Widget()) if d != 0 else None
        isi.add_widget(hari)
        isi.add_widget(Celah(dp(4)))
        nama = Isian(a.label, 'Nama alarm (opsional)', maks=40)
        nama.input.bind(text=lambda w, t: setattr(a, 'label', t))
        isi.add_widget(nama)
        kd = KotakDaftar()
        self.r_nada = kd.tambah(BarisDaftar('Nada', ikon='nada', nilai=''))
        self.r_nada.bind(on_release=lambda *x: self.app.buka('nada', obj=a, ks='sound', kv='vol'))
        self.r_ch = kd.tambah(BarisDaftar('Cara mematikan', ikon='perisai', nilai=''))
        self.r_ch.bind(on_release=lambda *x: self.app.buka('cara', alarm=a))
        self.r_ulang = kd.tambah(BarisDaftar('Bangunkan ulang', ikon='ulang', nilai=''))
        self.r_ulang.bind(on_release=lambda *x: self.app.buka('tunda', alarm=a))
        kd.tambah(baris_saklar('Cek bangun', a.cek_bangun, lambda v: setattr(a, 'cek_bangun', v), 'cek'))
        kd.tambah(baris_saklar('Getar', a.vib, lambda v: setattr(a, 'vib', v), 'getar'))
        kd.tambah(baris_saklar('Volume naik bertahap', a.naik, lambda v: setattr(a, 'naik', v), 'suara'))
        kd.tambah(baris_saklar('Bacakan nama alarm', a.speak, lambda v: setattr(a, 'speak', v), 'suara'))
        isi.add_widget(kd)
        kd2 = KotakDaftar()
        self.r_lewati = None
        if not self.baru and a.on:
            self.r_lewati = kd2.tambah(BarisDaftar('Lewati sekali', ket=' ', ikon='lewati', kanan=None))
            self.r_lewati.bind(on_release=lambda *x: self._lewati())
        uji = kd2.tambah(BarisDaftar('Uji alarm sekarang', kanan=None, warna_judul=C['gold_hi'], rata='center'))
        uji.bind(on_release=lambda *x: self._uji())
        if not self.baru:
            h = kd2.tambah(BarisDaftar('Hapus alarm', kanan=None, warna_judul=C['red'], rata='center'))
            h.bind(on_release=lambda *x: self._hapus())
        isi.add_widget(kd2)
        self.segarkan()

    def segarkan(self):
        if not self.a:
            return
        self.r_nada.nilai.text = catalog.nama_nada(self.a.sound)
        self.r_ch.nilai.text = '%s · %s' % (teks_ch(self.a), TINGKAT[self.a.dif])
        self.r_ulang.nilai.text = '%d mnt · %d×' % (self.a.tunda_menit, self.a.tunda_maks) if self.a.tunda_maks else 'Mati'
        self._waktu(self.jam.nilai)
        self._isi_lewati()

    def _isi_lewati(self):
        r = self.r_lewati
        if not r:
            return
        t = scheduler.pemicu_berikutnya(self.a, datetime.now(), abaikan_lewati=True)
        if not t:
            r.opacity, r.disabled = .4, True
            return
        r.opacity, r.disabled = 1, False
        on = self.a.lewati == t.strftime('%Y-%m-%d %H:%M')
        hari = '%s %s' % (HARI[(t.weekday() + 1) % 7], t.strftime('%H:%M'))
        r.judul.text = 'Batalkan lewati' if on else 'Lewati sekali'
        r.judul.color = C['kunyit_d'] if on else C['text']
        if r.ket is not None:
            r.ket.text = hari

    def _lewati(self):
        t = scheduler.pemicu_berikutnya(self.a, datetime.now(), abaikan_lewati=True)
        if t:
            k = t.strftime('%Y-%m-%d %H:%M')
            self.a.lewati = '' if self.a.lewati == k else k
            self._isi_lewati()

    def _waktu(self, v):
        self.a.time = v
        t = scheduler.pemicu_berikutnya(self.a, datetime.now())
        self.hint.text = ('Berbunyi dalam %s · %s' % (dalam(t), teks_hari(self.a.days))) if t else ''
        if hasattr(self, 'r_lewati'):
            self._isi_lewati()

    def _hari(self, d):
        c = self._cip[d]
        c.aktif = not c.aktif
        self.a.days = [x for x in URUTAN_HARI if self._cip[x].aktif]
        self._waktu(self.a.time)

    def _uji(self):
        self.app.dering(Alarm.from_dict(self.a.to_dict()), uji=True)

    def _hapus(self):
        self.app.ctl.hapus_alarm(self.a.id)
        self.app.jadwalkan()
        self.app.toast('Alarm dihapus')
        self.app.kembali()

    def simpan(self):
        self.a.on = True
        self.a.label = self.a.label.strip()
        if self.asli and (self.asli[0], self.asli[1]) != (self.a.time, self.a.days) and self.a.lewati == self.asli[2]:
            self.a.lewati = ''          # jadwal berubah: lewati lama tidak berlaku lagi
        self.app.ctl.simpan_alarm(self.a)
        self.app.jadwalkan()
        t = scheduler.pemicu_berikutnya(self.a, datetime.now())
        self.app.kembali()
        if t:
            self.app.toast('Alarm berbunyi dalam ' + dalam(t))


class BangunkanUlang(Halaman):
    """Jeda & jumlah bangunkan ulang. Penjelasan menampilkan jadwal nyata sampai 'terlewat' (S1–S3)."""

    def __init__(self, app, **kw):
        super().__init__(app, name='tunda', **kw)

    def siapkan(self, alarm):
        self.a = alarm
        self._bangun()

    def _chip(self, isi, judul, nilai, kunci, label):
        isi.add_widget(Seksi(judul))
        st = StackLayout(size_hint_y=None, spacing=dp(8))
        st.bind(minimum_height=st.setter('height'))
        for v in nilai:
            c = Cip(label(v), getattr(self.a, kunci) == v)
            c.bind(on_release=lambda w, v=v: (setattr(self.a, kunci, v), self._bangun()))
            st.add_widget(c)
        isi.add_widget(st)

    def _bangun(self):
        a = self.a
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Bangunkan ulang', 'Alarm', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        self._chip(isi, 'Jeda', (3, 5, 10, 15), 'tunda_menit', lambda v: '%d menit' % v)
        isi.add_widget(Celah(dp(6)))
        self._chip(isi, 'Berapa kali', (0, 1, 2, 3, 5), 'tunda_maks', lambda v: '%d kali' % v if v else 'Tidak')
        bunyi = self.app.ctl.atur['bunyi_maks']
        h, m = map(int, a.time.split(':'))
        t = datetime(2000, 1, 1, h, m)
        urut = [t.strftime('%H:%M')]
        for _ in range(a.tunda_maks):
            t += timedelta(minutes=bunyi + a.tunda_menit)
            urut.append(t.strftime('%H:%M'))
        k = Kartu(spacing=dp(10))
        k.add_widget(Teks('KALAU TAK ADA RESPONS', 'mini', C['muted'], tebal=True))
        tl = StackLayout(size_hint_y=None, spacing=dp(6))
        tl.bind(minimum_height=tl.setter('height'))
        for n, jam in enumerate(urut + ['terlewat']):
            akhir = jam == 'terlewat'
            latar = C['mengkudu_s'] if akhir else (C['nila'] if n == 0 else C['nila_s'])
            tinta = C['mengkudu'] if akhir else (C['putih'] if n == 0 else C['nila'])
            p = Permukaan(size_hint=(None, None), height=dp(32), warna=latar, radius=dp(16), padding=(dp(10), 0))
            lb = Teks(jam, 'kecil', tinta, font=FONT_DISP, tebal=True, size_hint_x=None)
            lb.bind(texture_size=lambda w, t, p=p: setattr(p, 'width', t[0] + dp(20)))
            p.add_widget(lb)
            tl.add_widget(p)
        k.add_widget(tl)
        isi.add_widget(Celah(dp(10)))
        isi.add_widget(k)


class CaraMematikan(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='cara', **kw)

    def siapkan(self, alarm):
        self.a = alarm
        self._bangun()

    def _bangun(self):
        a = self.a
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Cara mematikan', 'Alarm', self.app.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        isi.add_widget(Seksi('Tantangan umum'))
        kd = KotakDaftar()
        for k in TANTANGAN_UMUM + ('mix',):
            r = kd.tambah(BarisDaftar(CH[k][0], CH[k][1], CHI[k], kanan='check', terpilih=a.ch == k))
            r.bind(on_release=lambda w, k=k: self._pilih(k))
        isi.add_widget(kd)
        isi.add_widget(Teks('Acak hanya memilih dari tantangan umum.', 'mini', C['faint']))
        isi.add_widget(Celah(SP['sm']))
        isi.add_widget(Seksi('Tantangan budaya · opsional'))
        kb = KotakDaftar()
        r = kb.tambah(BarisDaftar(CH['budaya'][0], CH['budaya'][1], 'budaya', kanan='check', terpilih=a.ch == 'budaya'))
        r.bind(on_release=lambda *x: self._pilih('budaya'))
        isi.add_widget(kb)
        if a.ch == 'budaya':
            isi.add_widget(Teks('Kategori kuis', 'kecil', C['muted'], tebal=True))
            st = StackLayout(size_hint_y=None, spacing=dp(8))
            st.bind(minimum_height=st.setter('height'))
            for k, v in [('semua', 'Semua')] + [(k, KPENDEK[k]) for k in culture.KATEGORI]:
                c = Cip(v, a.bcat == k)
                c.bind(on_release=lambda w, k=k: self._kat(k))
                st.add_widget(c)
            isi.add_widget(st)
        isi.add_widget(Teks('Kuis budaya hanya berjalan di alarm yang kamu atur ke sini. Tidak pernah ikut mode acak.',
                            'mini', C['faint']))
        isi.add_widget(Celah(SP['sm']))
        isi.add_widget(Seksi('Tingkat kesulitan'))
        isi.add_widget(Segmen([(i, TINGKAT[i]) for i in range(3)], a.dif, lambda v: setattr(a, 'dif', v)))
        ka = KotakDaftar()
        ka.tambah(baris_saklar('Kesulitan adaptif', a.adapt, lambda v: setattr(a, 'adapt', v),
                               ket='Naik jika cepat tanpa salah, turun jika kesulitan.'))
        isi.add_widget(ka)

    def _pilih(self, k):
        self.a.ch = k
        self._bangun()

    def _kat(self, k):
        self.a.bcat = k
        self._bangun()


class Nada(Halaman):
    def __init__(self, app, **kw):
        super().__init__(app, name='nada', **kw)

    def siapkan(self, obj, ks, kv):
        self.obj, self.ks, self.kv = obj, ks, kv
        self._bangun()

    def _bangun(self):
        o = self.obj
        self.akar.clear_widgets()
        self.akar.add_widget(KepalaHalaman('Nada', 'Kembali', self.kembali))
        sv, isi = self.gulir(dp(40))
        self.akar.add_widget(sv)
        isi.add_widget(Seksi('Volume awal'))
        kv = Kartu(padding=(SP['lg'], dp(4)))
        kv.add_widget(Penggeser(getattr(o, self.kv), 10, 100, saat_ubah=self._vol))
        isi.add_widget(kv)
        self.l_vol = Teks('', 'mini', C['faint'])
        isi.add_widget(self.l_vol)
        self._vol(getattr(o, self.kv))
        kini = getattr(o, self.ks)
        asal = provinsi.by_id(self.app.ctl.atur['provinsi'])
        kelompok = []                                   # [(judul seksi, [kunci nada...]), ...]
        if asal:
            kelompok.append(('Dari provinsimu', [asal['nada']]))
        for grup, label in catalog.GRUP_NADA:
            if grup == 'daerah':                        # 38 nada daerah dikelompokkan per pulau
                for pulau, daftar in provinsi.per_pulau():
                    kelompok.append(('Nada daerah · ' + pulau, [p['nada'] for p in daftar]))
            else:
                kelompok.append((label, [k for k, v in catalog.NADA.items() if v[1] == grup]))
        for judul, kunci in kelompok:
            isi.add_widget(Celah(SP['sm']))
            isi.add_widget(Seksi(judul))
            kd = KotakDaftar()
            for k in kunci:
                r = kd.tambah(BarisDaftar(catalog.NADA[k][0], kanan='check', terpilih=kini == k))
                gbr = maskot('senang', k) if catalog.NADA[k][1] == 'daerah' else None
                if gbr:   # nada daerah: Si Genta bertopi daerahnya
                    r.add_widget(Image(source=gbr, size_hint=(None, None), size=(dp(36), dp(36)),
                                       pos_hint={'center_y': .5}), index=len(r.children))
                else:
                    r.add_widget(Ikon('play', C['gold'], dp(22), pos_hint={'center_y': .5}), index=len(r.children))
                r.bind(on_release=lambda w, k=k: self._pilih(k))
            isi.add_widget(kd)
        isi.add_widget(Teks(catalog.CATATAN_NADA, 'mini', C['faint']))

    def _vol(self, v):
        setattr(self.obj, self.kv, v)
        self.l_vol.text = '%d%%%s' % (v, ' · naik perlahan ke 100%% dalam 25 detik' if self.ks == 'sound' and getattr(self.obj, 'naik', False) else '')

    def _pilih(self, k):
        setattr(self.obj, self.ks, k)
        self.app.pemutar.pratinjau(k, getattr(self.obj, self.kv) / 100, 4)
        y = self.akar.children[0].scroll_y
        self._bangun()
        self.akar.children[0].scroll_y = y

    def kembali(self):
        self.app.pemutar.hentikan()
        self.app.kembali()
