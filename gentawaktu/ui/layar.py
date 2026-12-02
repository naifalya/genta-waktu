"""Layar Genta Waktu.

Struktur (setara versi web):
  Tab:      Alarm · Pengingat · Budaya
  Halaman:  ubah_alarm → cara (Cara mematikan) / nada / tunda (Bangunkan ulang)
            pengaturan → terlewat (riwayat)
            ubah_ingat → nada
            kategori → detail
Budaya Hari Ini muncul di tab Alarm hanya sebagai satu baris "FYI" di dasar daftar, dan sebagai kartu
di layar Selamat Pagi sesudah alarm dimatikan.
"""
from datetime import date, datetime, timedelta

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, PopMatrix, PushMatrix, Rectangle, Rotate, RoundedRectangle, Triangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen
from kivy.uix.stacklayout import StackLayout
from kivy.uix.widget import Widget

from ..core import catalog, culture, provinsi, scheduler
from ..core.challenges import TANTANGAN_UMUM, TINGKAT
from ..core.models import HARI, URUTAN_HARI, Alarm
from . import gerak as G
from .theme import FONT_DISP, SP, TOUCH, WARNA_RUMAH, C, R, gambar_langit, kunci_topi, maskot, nada_daerah, waktu_langit
from .widgets import (
    BarisDaftar,
    Celah,
    Cip,
    GulirAman,
    Ikon,
    Isian,
    Kartu,
    KepalaHalaman,
    Kolom,
    KotakDaftar,
    PengaturJam,
    Permukaan,
    Saklar,
    Sebaris,
    Segmen,
    Seksi,
    Spanduk,
    Teks,
    Tombol,
    TombolIkon,
    TombolTambah,
    baris_saklar,
    gelap,
    latar_tenun,
    pita_tumpal,
)

HARI1 = ['M', 'S', 'S', 'R', 'K', 'J', 'S']
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
CH = {'shake': ('Goyang HP', 'Goyangkan HP sampai penuh'), 'math': ('Matematika', 'Jawab beberapa soal hitungan'),
      'tap': ('Ketuk cepat', 'Ketuk terus tanpa jeda'), 'type': ('Ketik pepatah', 'Ketik ulang pepatah Nusantara'),
      'memory': ('Ingat urutan', 'Ulangi urutan nada & warna'),
      'mix': ('Acak', 'Pilih otomatis dari tantangan umum'), 'budaya': ('Kuis Budaya Nusantara', 'Jawab kuis seputar budaya')}
CHI = {'shake': 'ch_shake', 'math': 'ch_math', 'tap': 'ch_tap', 'type': 'ch_type',
       'memory': 'ch_memory', 'mix': 'ch_mix', 'budaya': 'budaya'}
KIC = {k: 'k_' + k for k in ('musik', 'tari', 'bahasa', 'kuliner', 'rumah', 'cerita', 'main', 'lain')}
KPENDEK = {'musik': 'Alat musik', 'tari': 'Tarian', 'bahasa': 'Bahasa', 'kuliner': 'Kuliner', 'rumah': 'Rumah adat',
           'cerita': 'Cerita rakyat', 'main': 'Permainan', 'lain': 'Kriya'}


def teks_ch(a):
    if a.ch == 'budaya':
        return 'Kuis budaya' + ('' if a.bcat == 'semua' else ' · ' + culture.KATEGORI[a.bcat])
    return CH[a.ch][0]


def teks_hari(days):
    if not days:
        return 'Sekali'
    if len(days) == 7:
        return 'Setiap hari'
    if sorted(days) == [1, 2, 3, 4, 5]:
        return 'Hari kerja'
    if sorted(days) == [0, 6]:
        return 'Akhir pekan'
    return ', '.join(HARI[d] for d in URUTAN_HARI if d in days)


def dalam(t, now=None):
    now = now or datetime.now()
    m = max(0, round((t - now).total_seconds() / 60))
    j, m = divmod(m, 60)
    if j >= 24:
        return '%d hari %d jam' % divmod(j, 24)
    return ('%d jam %d menit' % (j, m)) if j else ('%d menit' % m if m else 'kurang dari 1 menit')


def teks_lewati(x):
    t = datetime.strptime(x, '%Y-%m-%d %H:%M')
    return '%s %s' % (HARI[(t.weekday() + 1) % 7], x[-5:])


def teks_alasan(r, singkat=False):
    d = r.get('dicoba', [])
    if r.get('alasan') == 'tidak_sempat':
        from ..core.mesin import penyebab_tidak_sempat
        return ('Tidak sempat berbunyi · ' if singkat else 'Tidak sempat berbunyi. ') + penyebab_tidak_sempat(r, singkat)
    if singkat:
        return 'Dibangunkan %d×, tak ada respons' % len(d) if len(d) > 1 else 'Tak ada respons'
    return 'Tak ada respons · ' + ' · '.join(d)


def _esc(s):
    from kivy.utils import escape_markup
    return escape_markup(s)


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


def kosong(suasana, judul, ket):
    """Keadaan kosong dengan Si Genta (suasana: 'tidur'/'senang', atau None tanpa maskot)."""
    k = Kolom(spacing=dp(6), padding=(0, dp(36)))
    if suasana:
        k.add_widget(G.melayang(Image(source=maskot(suasana), size_hint=(None, None), size=(dp(110), dp(110)),
                                      pos_hint={'center_x': .5})))
    k.add_widget(Teks(judul, 'h2', font=FONT_DISP, tebal=True, rata='center'))
    k.add_widget(Teks(ket, 'kecil', C['muted'], rata='center'))
    return k


# ================================================================ dasar
class Halaman(Screen):
    tab = None

    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        latar_tenun(self)                       # kain mori + pola tenun samar
        self.akar = BoxLayout(orientation='vertical')
        self.add_widget(self.akar)

    def gulir(self, bawah=dp(120), atas=SP['sm']):
        sv = GulirAman(bar_width=0, effect_cls='ScrollEffect')     # roda jam tetap bisa digeser
        isi = Kolom(padding=(SP['xl'], atas, SP['xl'], bawah), spacing=SP['md'])
        sv.add_widget(isi)
        return sv, isi

    def judul_tab(self, judul, ket=None, warna=None):
        k = Kolom(spacing=dp(4), padding=(dp(2), dp(18), 0, dp(6)))
        k.add_widget(Teks(judul, 'h1', warna or C['text'], font=FONT_DISP, tebal=True))
        if ket:
            k.add_widget(Teks(ket, 'kecil', C['muted']))
        return k

    def kepala_tab(self, judul, *tombol, warna=None):
        """Baris judul tab + tombol di kanan (mis. + dan ⚙)."""
        b = BoxLayout(size_hint_y=None, height=dp(76), spacing=dp(6))
        b.add_widget(self.judul_tab(judul, warna=warna))
        for t in tombol:
            t.pos_hint = {'center_y': .45}
            b.add_widget(t)
        return b

    def fab(self, saat_tekan, label):
        b = TombolIkon('plus', C['on_gold'], latar=C['gold'], ukuran=dp(58), ukuran_ikon=dp(26), label=label, radius=dp(20))
        b.pos_hint = {'right': .95}
        b.y = dp(86)
        b.bind(on_release=lambda *a: saat_tekan())
        self.add_widget(b)
        return b

    def on_pre_enter(self, *a):
        self.segarkan()
        if self.tab:                       # tab utama: isi muncul bergantian dari atas (±0,3 detik)
            G.masuk_berurutan(self.anak_masuk())

    def anak_masuk(self):
        """Widget yang dianimasikan masuk saat tab dibuka (diisi oleh tiap tab)."""
        return []

    def segarkan(self):
        pass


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
            pv.add_widget(Teks('Jatah mode darurat habis%s. Pilih tantangan yang sanggup kamu selesaikan.'
                               % (' sampai %s' % pulih.strftime('%d/%m %H:%M') if pulih else ''),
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


class Pengaturan(Halaman):
    """Pengaturan global + Pemeriksaan keandalan (S9)."""

    def __init__(self, app, **kw):
        super().__init__(app, name='pengaturan', **kw)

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
        isi.add_widget(Seksi('Mode darurat'))
        sisa, pulih = app.ctl.sisa_darurat(), app.ctl.darurat_pulih()
        ket = 'Sisa sekarang: %d' % sisa + (' · pulih %s' % pulih.strftime('%d/%m %H:%M') if pulih else '')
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
        self.l_vol.text = '%d%%%s' % (v, ' · naik perlahan ke 100%% dalam 25 detik' if self.ks == 'sound' else '')

    def _pilih(self, k):
        setattr(self.obj, self.ks, k)
        self.app.pemutar.pratinjau(k, getattr(self.obj, self.kv) / 100, 4)
        y = self.akar.children[0].scroll_y
        self._bangun()
        self.akar.children[0].scroll_y = y

    def kembali(self):
        self.app.pemutar.hentikan()
        self.app.kembali()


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


# ================================================================ NAVIGASI BAWAH
class ItemNav(ButtonBehavior, BoxLayout):
    def __init__(self, kunci, ikon, label, **kw):
        super().__init__(orientation='vertical', padding=(0, dp(8), 0, dp(8)), spacing=dp(4), **kw)
        self.kunci = kunci
        self.pil = Permukaan(size_hint=(None, None), size=(dp(56), dp(30)), radius=dp(15), pos_hint={'center_x': .5})
        self.pil.add_widget(Widget())
        kol = BoxLayout(orientation='vertical')
        kol.add_widget(Widget())
        self.ik = Ikon(ikon, C['faint'], dp(22), pos_hint={'center_x': .5})
        kol.add_widget(self.ik)
        kol.add_widget(Widget())
        self.pil.add_widget(kol)
        self.pil.add_widget(Widget())
        self.lbl = Teks(label, 'mini', C['faint'], rata='center')
        self.add_widget(self.pil)
        self.add_widget(self.lbl)

    def aktif(self, on):
        self.ik.color = self.lbl.color = C['nila'] if on else C['faint']
        self.lbl.bold = on
        self.pil.warna = C['gold_soft'] if on else (0, 0, 0, 0)


class NavBawah(Permukaan):
    ITEM = [('alarm', 'alarm', 'Alarm'), ('ingat', 'ingat', 'Pengingat'), ('budaya', 'budaya', 'Budaya')]

    def __init__(self, app, **kw):
        super().__init__(orientation='horizontal', size_hint=(None, None), height=dp(68), warna=C['s1'], radius=0, **kw)
        with self.canvas.after:
            Color(rgba=C['line'])
            self._garis = Rectangle()
        self.bind(pos=lambda *a: self._g(), size=lambda *a: self._g())
        self.item = {}
        for k, ik, lb in self.ITEM:
            it = ItemNav(k, ik, lb)
            it.bind(on_release=lambda w, k=k: app.buka_tab(k))
            self.item[k] = it
            self.add_widget(it)

    def _g(self):
        self._garis.pos, self._garis.size = (self.x, self.top - 1), (self.width, 1)

    def tandai(self, kunci):
        for k, it in self.item.items():
            it.aktif(k == kunci)

    def tampil(self, ya):
        # Catatan: JANGAN memakai self.disabled untuk menyembunyikan. Di Kivy, widget disabled tetap
        # "menelan" sentuhan di areanya, sehingga tombol di bawahnya (mis. Lanjut) tidak bisa ditekan.
        self.terlihat = ya
        Animation.cancel_all(self)
        Animation(opacity=1 if ya else 0, d=.12).start(self)

    def on_touch_down(self, t):
        return super().on_touch_down(t) if getattr(self, 'terlihat', True) else False

    def on_touch_move(self, t):
        return super().on_touch_move(t) if getattr(self, 'terlihat', True) else False

    def on_touch_up(self, t):
        return super().on_touch_up(t) if getattr(self, 'terlihat', True) else False
