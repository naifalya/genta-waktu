"""Widget tantangan untuk mematikan alarm.

Dua kelompok terpisah:
- TANTANGAN_UMUM_UI  : goyang, matematika, ketuk, ketik pepatah, gerakan, memori (boleh mode acak)
- TANTANGAN_BUDAYA_UI: kuis budaya (hanya jika alarm diatur manual ke 'budaya')
Semua widget digambar di atas kartu terang (palet 'kertas') pada layar dering.
"""
import math
import time

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from ..core import challenges as ch
from ..core.quiz import KuisBudaya
from .theme import FONT_BODY, FONT_DISP, MEMORI, SP, C, R
from .widgets import Bilah, Ikon, Kolom, Permukaan, Teks, Tombol


def bilah_kertas():
    return Bilah(tinggi=dp(12), isi=C['ring_mid'], latar=(0, 0, 0, .08))


def isian_kertas(petunjuk='', numerik=False):
    kotak = Permukaan(size_hint_y=None, height=dp(60), warna=(1, 1, 1, 1), garis=(0, 0, 0, .16),
                      radius=R['sm'], padding=(dp(4), 0))
    ti = TextInput(hint_text=petunjuk, multiline=False, write_tab=False, background_normal='',
                   background_active='', background_color=(0, 0, 0, 0), foreground_color=C['ink'],
                   cursor_color=C['ring_mid'], hint_text_color=C['ink_muted'], font_name=FONT_BODY,
                   font_size=sp(22), halign='center', padding=[dp(12), dp(14)],
                   input_filter='int' if numerik else None, input_type='number' if numerik else 'text')
    ti.bind(focus=lambda w, f: setattr(kotak, 'garis', C['ring_mid'] if f else (0, 0, 0, .14)))
    kotak.add_widget(ti)
    return kotak, ti


class Opsi(ButtonBehavior, Permukaan):
    """Tombol jawaban kuis yang teksnya boleh lebih dari satu baris."""

    def __init__(self, teks, **kw):
        super().__init__(otomatis=True, orientation='vertical', padding=(dp(16), dp(14)),
                         warna=C['paper2'], bayangan=C['bayang'], angkat=dp(3), radius=R['md'], **kw)
        self.lbl = Teks(teks, 'isi', C['ink'], tebal=True)
        self.add_widget(self.lbl)
        self.bind(state=lambda *a: setattr(self, 'opacity', .8 if self.state == 'down' else 1))

    def tandai(self, benar):
        self.warna = C['success'] if benar else C['danger']
        self.lbl.color = (1, 1, 1, 1)


class Dasar(Kolom):
    judul = ''

    def __init__(self, host, tingkat, **kw):
        super().__init__(spacing=SP['md'], **kw)
        self.host, self.tingkat = host, tingkat
        self._ev = []
        self.host.atur_judul(self.judul)

    def jadwal(self, f, t, ulang=False):
        ev = (Clock.schedule_interval if ulang else Clock.schedule_once)(f, t)
        self._ev.append(ev)
        return ev

    def mulai(self):
        pass

    def berhenti(self):
        for e in self._ev:
            e.cancel()
        self._ev = []


# ------------------------------------------------------------------ umum
class Matematika(Dasar):
    judul = 'Jawab soalnya!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.total, self.benar = ch.TARGET['math'][tingkat], 0
        self.bilah = bilah_kertas()
        self.soal = Label(font_name=FONT_DISP, bold=True, font_size=sp(36), color=C['ink'],
                          size_hint_y=None, height=dp(64))
        self.kotak, self.input = isian_kertas('Jawaban', numerik=True)
        cek = Tombol('Periksa', 'tinta', tinggi=dp(54))
        cek.bind(on_release=lambda *a: self.periksa(True))
        self.input.bind(text=lambda *a: self.periksa(False), on_text_validate=lambda *a: self.periksa(True))
        for w in (self.bilah, self.soal, self.kotak, cek):
            self.add_widget(w)
        self.baru()

    def baru(self):
        self.soal.text, self.jawaban = ch.soal_matematika(self.tingkat)
        self.input.text = ''
        Clock.schedule_once(lambda dt: setattr(self.input, 'focus', True), .2)

    def periksa(self, paksa):
        try:
            v = int(self.input.text)
        except ValueError:
            v = None
        if v == self.jawaban:
            self.benar += 1
            self.bilah.atur(self.benar / self.total)
            self.host.efek('ok')
            if self.benar >= self.total:
                self.host.selesai()
            else:
                self.host.atur_judul('Benar! Lanjut!')
                self.baru()
        elif paksa:
            self.host.salah()
            self.host.atur_judul('Ups, soal baru!')
            self.baru()


class Ketuk(Dasar):
    judul = 'Ketuk terus, jangan berhenti!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.target, self.n, self._idle = ch.TARGET['tap'][tingkat], 0, None
        self.bilah = bilah_kertas()
        self.tombol = Tombol('KETUK!  0 / %d' % self.target, 'tinta', tinggi=dp(150), ukuran='judul',
                             radius=R['xl'])
        self.tombol.bind(on_press=self.ketuk)
        self.add_widget(self.bilah)
        self.add_widget(self.tombol)

    def ketuk(self, *_):
        self.n += 1
        self.tombol.teks = 'KETUK!  %d / %d' % (self.n, self.target)
        self.bilah.atur(self.n / self.target, animasi=False)
        if self._idle:
            self._idle.cancel()
        if self.n >= self.target:
            self.host.selesai()
            return
        self._idle = self.jadwal(self._kelamaan, 2)

    def _kelamaan(self, *_):
        self.n = 0
        self.host.salah()
        self.bilah.atur(0)
        self.tombol.teks = 'Terlalu lama! Ulangi  0 / %d' % self.target


class _BerbasisGerak(Dasar):
    """Dasar tantangan yang memakai sensor gerak, dengan cadangan geser jari/kursor."""

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.ada_sensor = host.jembatan.akselerometer_mulai()
        self.terbaca = False
        self._t_geser = 0
        self.area = Permukaan(orientation='vertical', size_hint_y=None, height=dp(150), warna=C['paper2'],
                              radius=R['lg'], padding=SP['lg'], spacing=SP['sm'])
        self.area.bind(on_touch_move=self._geser)
        self.status = Teks('Menunggu sensor gerak...', 'kecil', C['ink_muted'], rata='center')
        self.cadangan = BoxLayout(size_hint_y=None, height=0)
        self.jadwal(self._cek_sensor, 3.5)

    def _geser(self, w, touch):
        if not w.collide_point(*touch.pos):
            return
        t = time.time()
        if abs(touch.dx) > dp(18) and t - self._t_geser > .1:
            self._t_geser = t
            self.gerak(kuat=True)

    def baca(self):
        v = self.host.jembatan.akselerometer()
        if not v:
            return None
        self.terbaca = True
        return math.sqrt(sum(x * x for x in v))

    def _cek_sensor(self, *_):
        if self.terbaca:
            return
        self.status.text = 'Sensor gerak tidak terbaca. Geser jari kuat-kuat di kotak, atau ganti tantangan.'
        b = Tombol('Ganti ke ketuk cepat', 'tinta', tinggi=dp(48), ukuran='kecil')
        b.bind(on_release=lambda *a: self.host.ganti('tap'))
        self.cadangan.height = dp(48)
        self.cadangan.add_widget(b)

    def gerak(self, kuat):
        pass

    def berhenti(self):
        super().berhenti()
        self.host.jembatan.akselerometer_henti()


class Goyang(_BerbasisGerak):
    judul = 'Goyang sampai penuh!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.target, self.n, self._t = ch.TARGET['shake'][tingkat], 0, 0
        self.bilah = bilah_kertas()
        self.angka = Label(text='0 / %d' % self.target, font_name=FONT_DISP, bold=True, font_size=sp(40),
                           color=C['ink'])
        self.area.add_widget(self.angka)
        self.area.add_widget(self.status)
        for w in (self.bilah, self.area, self.cadangan):
            self.add_widget(w)
        self.jadwal(self._sensor, 1 / 30, ulang=True)

    def _sensor(self, *_):
        g = self.baca()
        if g is None:
            return
        if self.status.text.startswith('Menunggu'):
            self.status.text = 'Sensor aktif. Goyang terus!'
        if abs(g - 9.81) > 7 and time.time() - self._t > .22:
            self._t = time.time()
            self.gerak(True)

    def gerak(self, kuat):
        self.n += 1
        self.angka.text = '%d / %d' % (self.n, self.target)
        self.bilah.atur(self.n / self.target, animasi=False)
        if self.n >= self.target:
            self.host.selesai()


class Gerakan(_BerbasisGerak):
    judul = 'Ikuti gerakannya!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.langkah = ch.langkah_gerakan(tingkat)
        self.i, self.p, self._aktif = 0, 0.0, 0
        self.bilah = bilah_kertas()
        self.ikon = Ikon('ch_dance', C['ring_mid'], dp(46), pos_hint={'center_x': .5})
        self.teks = Teks('', 'h2', C['ink'], font=FONT_DISP, tebal=True, rata='center')
        self.urut = Teks('', 'kecil', C['ink_muted'], rata='center')
        self.area.add_widget(self.ikon)
        self.area.add_widget(self.teks)
        self.area.height = dp(170)
        for w in (self.bilah, self.area, self.urut, self.status, self.cadangan):
            self.add_widget(w)
        self.tampil()
        self.jadwal(self._langkah, .1, ulang=True)

    def tampil(self):
        self.teks.text = self.langkah[self.i]
        self.urut.text = 'Langkah %d dari %d' % (self.i + 1, len(self.langkah))
        self.bilah.atur(0, animasi=False)

    def gerak(self, kuat):
        self._aktif = time.time()

    def _langkah(self, *_):
        g = self.baca()
        if g is not None:
            if self.status.text.startswith('Menunggu'):
                self.status.text = 'Sensor aktif. Pegang HP sambil bergerak.'
            if abs(g - 9.81) > 3:
                self._aktif = time.time()
        aktif = time.time() - self._aktif < .35
        self.p = min(100, self.p + (3 if self.tingkat == 2 else 4)) if aktif else max(0, self.p - 1.5)
        self.bilah.atur(self.p / 100, animasi=False)
        self.ikon.opacity = 1 if aktif else .55
        if self.p >= 100:
            self.p, self.i = 0, self.i + 1
            if self.i >= len(self.langkah):
                self.host.selesai()
                return False
            self.host.efek('ok')
            self.tampil()


class KetikPepatah(Dasar):
    judul = 'Ketik pepatahnya!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        teks, arti = ch.pilih_pepatah(tingkat)
        self.target = ch.normalisasi_teks(teks)
        self.add_widget(Teks(teks, 'h2', C['ink'], font=FONT_DISP, tebal=True, rata='center'))
        self.add_widget(Teks(arti, 'kecil', C['ink_muted'], rata='center'))
        self.kotak, self.input = isian_kertas('Ketik di sini')
        self.input.font_size = sp(18)
        self.bilah = bilah_kertas()
        self.input.bind(text=self._ubah)
        self.add_widget(self.kotak)
        self.add_widget(self.bilah)
        Clock.schedule_once(lambda dt: setattr(self.input, 'focus', True), .3)

    def _ubah(self, w, t):
        v = ch.normalisasi_teks(t)
        k = 0
        while k < len(v) and k < len(self.target) and v[k] == self.target[k]:
            k += 1
        self.bilah.atur(k / len(self.target), animasi=False)
        if v == self.target:
            self.host.selesai()


class Pad(ButtonBehavior, Permukaan):
    def __init__(self, i, **kw):
        super().__init__(warna=MEMORI[i], radius=R['lg'], **kw)
        self.opacity = .45
        self.add_widget(Label(text=str(i + 1), font_name=FONT_DISP, bold=True, font_size=sp(26),
                              color=(1, 1, 1, .9)))


class Memori(Dasar):
    judul = 'Ingat urutannya!'

    def __init__(self, host, tingkat):
        super().__init__(host, tingkat)
        self.bilah = bilah_kertas()
        self.info = Teks('', 'isi', C['ink'], tebal=True, rata='center')
        grid = GridLayout(cols=2, spacing=SP['md'], size_hint_y=None, height=dp(230))
        self.pad = []
        for i in range(4):
            p = Pad(i)
            p.bind(on_release=lambda w, i=i: self.tekan(i))
            grid.add_widget(p)
            self.pad.append(p)
        for w in (self.bilah, self.info, grid):
            self.add_widget(w)
        self.sibuk = True
        self.jadwal(lambda dt: self.putar(), .4)

    def nyala(self, i):
        p = self.pad[i]
        p.opacity = 1
        self.host.efek('mem%d' % i, .7)
        Animation(opacity=.45, d=.35, t='in_quad').start(p)

    def putar(self):
        self.sibuk, self.pos = True, 0
        self.urut = ch.urutan_memori(self.tingkat)
        self.bilah.atur(0)
        self.info.text = 'Perhatikan urutannya...'
        for k, s in enumerate(self.urut):
            self.jadwal(lambda dt, s=s: self.nyala(s), .7 + k * .65)
        self.jadwal(lambda dt: self._giliran(), .7 + len(self.urut) * .65)

    def _giliran(self):
        self.sibuk = False
        self.info.text = 'Giliranmu: ulangi urutannya'

    def tekan(self, i):
        if self.sibuk:
            return
        self.nyala(i)
        if i == self.urut[self.pos]:
            self.pos += 1
            self.bilah.atur(self.pos / len(self.urut))
            if self.pos >= len(self.urut):
                self.sibuk = True
                self.jadwal(lambda dt: self.host.selesai(), .4)
        else:
            self.sibuk = True
            self.host.salah()
            self.info.text = 'Salah! Urutan baru akan dimainkan...'
            self.jadwal(lambda dt: self.putar(), 1.1)


# ------------------------------------------------------------------ budaya (pilihan manual saja)
class KuisBudayaUI(Dasar):
    def __init__(self, host, tingkat, kat='semua'):
        from ..core.culture import KATEGORI
        self.judul = 'Kuis Nusantara' + ('' if kat == 'semua' else ' · ' + KATEGORI[kat])
        super().__init__(host, tingkat)
        self.kuis = KuisBudaya(tingkat, kat)
        self.total, self.benar, self.kunci = ch.TARGET['budaya'][tingkat], 0, False
        self.bilah = bilah_kertas()
        self.sisa = Teks('', 'mini', C['ink_muted'], tebal=True)
        self.tanya = Teks('', 'judul', C['ink'], font=FONT_DISP, tebal=True)
        self.opsi = Kolom(spacing=SP['sm'])
        self.umpan = Teks('', 'kecil', C['ink_muted'])
        for w in (self.bilah, self.sisa, self.tanya, self.opsi, self.umpan):
            self.add_widget(w)
        self.soal()

    def soal(self, *_):
        q = self.kuis.soal()
        self.q, self.kunci = q, False
        self.sisa.text = 'JAWAB %d SOAL DENGAN BENAR · SUDAH %d' % (self.total, self.benar)
        self.tanya.text = q['tanya']
        self.umpan.text = ''
        self.opsi.clear_widgets()
        self.tombol = []
        for o in q['opsi']:
            b = Opsi(o)
            b.bind(on_release=lambda w, o=o: self.jawab(w, o))
            self.opsi.add_widget(b)
            self.tombol.append(b)

    def jawab(self, w, o):
        if self.kunci:
            return
        self.kunci = True
        e = self.q['entri']
        if o == self.q['benar']:
            w.tandai(True)
            self.benar += 1
            self.bilah.atur(self.benar / self.total)
            self.host.efek('ok')
            self.umpan.text = 'Benar! %s berasal dari %s.' % (e['n'], e['d'])
            if self.benar >= self.total:
                self.jadwal(lambda dt: self.host.selesai(), .8)
                return
            self.jadwal(self.soal, 1.0)
        else:
            w.tandai(False)
            for b in self.tombol:
                if b.lbl.text == self.q['benar']:
                    b.tandai(True)
            self.host.salah()
            self.host.efek('nope', .5)
            self.umpan.text = 'Belum tepat. Jawabannya: %s.' % self.q['benar']
            self.jadwal(self.soal, 1.9)


TANTANGAN_UMUM_UI = {'math': Matematika, 'tap': Ketuk, 'shake': Goyang, 'dance': Gerakan,
                     'type': KetikPepatah, 'memory': Memori}
TANTANGAN_BUDAYA_UI = {'kuis': KuisBudayaUI}
assert set(TANTANGAN_UMUM_UI) == set(ch.TANTANGAN_UMUM), 'UI tantangan umum harus sama dengan registri inti'


def buat(host, pilihan, tingkat):
    if pilihan.grup == 'budaya':
        return TANTANGAN_BUDAYA_UI[pilihan.jenis](host, tingkat, pilihan.kat)
    return TANTANGAN_UMUM_UI[pilihan.jenis](host, tingkat)
