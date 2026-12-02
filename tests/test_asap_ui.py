"""Uji asap (smoke test) seluruh layar Kivy memakai Kivy palsu (tests/kivy_palsu.py).

Yang diperiksa:
1. Semua layar bisa dibangun dan dibuka tanpa galat.
2. Setiap tombol di setiap layar bisa ditekan tanpa galat (ditekan satu per satu dari keadaan awal layar).
3. Semua gambar yang dirujuk widget benar-benar ada di folder assets.

Jalankan:  python -m pytest tests/test_asap_ui.py -q
"""

import os
import sys
import tempfile
import traceback

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import kivy_palsu  # noqa: E402

kivy_palsu.pasang()
if not getattr(sys.modules['kivy'], 'PALSU', False):   # Kivy asli terpasang dan sudah dimuat: lewati
    pytest.skip('Kivy asli sudah dimuat', allow_module_level=True)

from kivy.metrics import dp  # noqa: E402

from gentawaktu.core.models import Agenda, Alarm  # noqa: E402

Clock = kivy_palsu.Clock


def app_baru(provinsi='', kenalan=True):
    os.environ['GENTA_DATA_DIR'] = tempfile.mkdtemp()
    from gentawaktu.app import GentaWaktuApp
    app = GentaWaktuApp()
    app.build()
    app.ctl.ubah_pengaturan(kenalan=kenalan, provinsi=provinsi)
    Clock.jalankan()
    return app


def tombol(akar):
    """Semua widget yang bisa ditekan (punya on_release) di bawah akar."""
    return [w for w in akar.walk() if isinstance(w, kivy_palsu.ButtonBehavior)
            and w.__dict__.get('_ikatan', {}).get('on_release')]


def gambar_hilang(akar):
    return sorted({w.source for w in akar.walk()
                   if isinstance(w, kivy_palsu.Image) and w.source and not os.path.exists(w.source)})


def contoh_alarm(app):
    a = app.ctl.alarm_baru()
    a.time = '06:30'
    app.ctl.simpan_alarm(a)
    return a


# keadaan layar yang diuji: (nama, fungsi untuk membukanya)
def _keadaan():
    def tab(n):
        return lambda app: app.buka_tab(n)

    def buka(n, **d):
        return lambda app: app.buka(n, **{k: (v(app) if callable(v) else v) for k, v in d.items()})

    def dering(app):
        app.dering(contoh_alarm(app), uji=True)

    def pagi(app):
        app.layar['pagi'].siapkan(contoh_alarm(app))
        app.sm.current = 'pagi'

    def kenalan(langkah):
        def f(app):
            app.sm.current = 'kenalan'
            app.layar['kenalan'].langkah = langkah
            app.layar['kenalan'].tampilkan()
        return f

    return [
        ('muat', lambda app: setattr(app.sm, 'current', 'muat')),
        ('kenalan-1', kenalan(0)), ('kenalan-2', kenalan(1)), ('kenalan-3', kenalan(2)),
        ('alarm', tab('alarm')), ('ingat', tab('ingat')), ('budaya', tab('budaya')),
        ('ubah_alarm baru', buka('ubah_alarm', alarm=None)),
        ('ubah_alarm lama', buka('ubah_alarm', alarm=contoh_alarm)),
        ('cara', buka('cara', alarm=contoh_alarm)),
        ('tunda', buka('tunda', alarm=contoh_alarm)),
        ('nada', buka('nada', obj=lambda app: Alarm(id=1), ks='sound', kv='vol')),
        ('ubah_ingat', buka('ubah_ingat', agenda=None)),
        ('kategori', buka('kategori', kat=next(iter(__import__('gentawaktu.core.culture', fromlist=['x']).KATEGORI)))),
        ('detail', buka('detail', eid='gamelan')),
        ('pengaturan', buka('pengaturan')), ('provinsi', buka('provinsi')),
        ('tentang', buka('tentang')), ('terlewat', buka('terlewat')),
        ('dering', dering), ('pagi', pagi),
    ]


KEADAAN = _keadaan()


@pytest.mark.parametrize('provinsi', ['', 'sulsel'])
@pytest.mark.parametrize('nama,buka', KEADAAN, ids=[k[0] for k in KEADAAN])
def test_layar_dan_semua_tombol(nama, buka, provinsi):
    app = app_baru(provinsi)
    buka(app)
    Clock.jalankan()
    layar = app.sm.current_screen
    assert gambar_hilang(app.akar) == [], 'gambar tidak ditemukan'
    jumlah = len(tombol(layar))
    galat = []
    for i in range(jumlah):
        app = app_baru(provinsi)
        buka(app)
        Clock.jalankan()
        daftar = tombol(app.sm.current_screen)
        if i >= len(daftar):
            break
        try:
            daftar[i].tekan()
            Clock.jalankan()
        except Exception:
            galat.append('tombol #%d: %s' % (i, traceback.format_exc(limit=-3)))
    assert not galat, '\n'.join(galat)


def test_pilih_provinsi_mengubah_semua():
    """Memilih provinsi asal: pengaturan tersimpan, alarm baru memakai nada daerahnya, sapaan ikut."""
    app = app_baru()
    app.buka('pengaturan')
    app.buka('provinsi')
    baris = [b for b in tombol(app.sm.current_screen) if getattr(b, 'judul', None) and b.judul.text == 'Bali']
    assert baris, 'baris Bali tidak ada'
    baris[0].tekan()
    assert app.ctl.atur['provinsi'] == 'bali'
    assert app.sm.current == 'pengaturan'
    assert app.ctl.alarm_baru().sound == 'bali'
    a = Alarm(id=9, sound='lembut')
    app.layar['pagi'].siapkan(a)        # nada umum -> sapaan provinsi asal
    teks = [w.text for w in app.layar['pagi'].walk() if isinstance(w, kivy_palsu.Label)]
    assert any('Bali' in t for t in teks)


def test_agenda_bisa_dibuat():
    app = app_baru()
    app.buka('ubah_ingat', agenda=Agenda(id=1, text='Kuliah'))
    Clock.jalankan()
    assert app.sm.current == 'ubah_ingat'


def test_bilah_tab_tersembunyi_tidak_menelan_sentuhan():
    """Regresi: bilah tab yang disembunyikan (layar perkenalan) dulu menghalangi tombol Lanjut."""
    import types
    app = app_baru(kenalan=False)
    app.nav.x, app.nav.y, app.nav.width = 0, 0, 400
    sentuh = types.SimpleNamespace(pos=(200, 20), x=200, y=20)
    app.nav.tampil(False)
    assert app.nav.on_touch_down(sentuh) is False
    app.nav.tampil(True)
    assert app.nav.opacity == 1


def test_ketuk_si_genta_dan_selamat_pagi_dengan_hitungan():
    """Level 2: ketuk Si Genta di kartu -> gelembung kata; Selamat Pagi menampilkan hari ke-N + taburan."""
    import types
    from datetime import date, timedelta
    app = app_baru('bali')
    hari = [(date.today() - timedelta(days=i)).isoformat() for i in range(3)]
    app.ctl.riwayat = {h: 'bangun' for h in hari}          # 3 hari berturut-turut = tonggak
    app.buka_tab('alarm')
    kartu = [w for w in app.sm.current_screen.walk() if w.__dict__.get('_ikatan', {}).get('on_touch_down')]
    assert kartu, 'kartu dengan Si Genta yang bisa diketuk tidak ada'
    k = kartu[0]
    for f in k._ikatan['pos']:
        f(k)                                               # hitung posisi Si Genta
    sentuh = types.SimpleNamespace(x=k.right - dp(60), y=k.top - dp(60), pos=(k.right - dp(60), k.top - dp(60)))
    assert k._ikatan['on_touch_down'][0](k, sentuh) is True
    from gentawaktu.ui.layar import Gelembung
    assert any(isinstance(w, Gelembung) for w in app.sm.current_screen.walk())
    teks = [w.text for w in app.sm.current_screen.walk() if isinstance(w, kivy_palsu.Label)]
    assert 'Bangun bareng 3 hari' in teks
    app.layar['pagi'].siapkan(Alarm(id=1, sound='bali'))
    from gentawaktu.ui.dering import KartuMinggu, Taburan
    pagi = list(app.layar['pagi'].walk())
    assert any(isinstance(w, KartuMinggu) for w in pagi) and any(isinstance(w, Taburan) for w in pagi)
    assert any(getattr(w, 'source', '').endswith('ceria_udeng.png') for w in pagi)


def _app_saat_layanan_berdering():
    """Meniru HP: layanan latar sudah membunyikan alarm, lalu aplikasi baru dibuka (proses baru)."""
    import time as _t

    from gentawaktu.core.storage import Store
    folder = tempfile.mkdtemp()
    os.environ['GENTA_DATA_DIR'] = folder
    from gentawaktu.core.controller import Controller
    c = Controller(Store(folder))
    c.ubah_pengaturan(kenalan=True)
    a = c.alarms[0]
    a.on = True
    c.simpan()
    st = c.store.status()
    st['dering'] = {'alarm_id': a.id, 'key': '%d@2026-12-02 06:17' % a.id, 'ke': 1, 'tunda': 0,
                    'mulai': _t.time(), 'mulai_asli': _t.time(), 'jadwal': '2026-12-02 06:17', 'dicoba': []}
    c.store.simpan_status(st)
    from gentawaktu.app import GentaWaktuApp
    app = GentaWaktuApp()
    app.build()                 # Kivy palsu: detak pertama berjalan di sini, SEBELUM _mulai (seperti HP lambat)
    Clock.jalankan()            # _mulai berjalan
    return app


def test_alarm_dari_layanan_langsung_tampil_saat_aplikasi_dibuka():
    """Regresi (HP sungguhan): suara berbunyi tetapi layar tantangan tidak muncul saat aplikasi dibuka."""
    app = _app_saat_layanan_berdering()
    assert app.sm.current == 'dering'
    assert app.ctl.sesi is not None and not app.ctl.sesi.uji


def test_layar_dering_kembali_bila_tertimpa():
    """Selama berdering, layar lain tidak boleh menutupi tantangan: detak berikutnya mengembalikannya."""
    app = _app_saat_layanan_berdering()
    sesi = app.ctl.sesi
    app.buka_tab('alarm')                    # misal ada navigasi lain yang menimpa
    assert app.sm.current == 'alarm'
    app._detak(0)
    assert app.sm.current == 'dering' and app.ctl.sesi is sesi     # tantangan yang sama, tidak diulang


def test_roda_jam_bisa_digeser_di_dalam_halaman_bergulir():
    """Regresi (HP): menggeser roda jam malah menggulir halaman, jadi jam hanya bisa diubah dengan diketuk."""
    import types

    from gentawaktu.ui.widgets import GulirAman, RodaAngka
    app = app_baru()
    app.buka('ubah_alarm', alarm=None)
    Clock.jalankan()
    sv = [w for w in app.sm.current_screen.walk() if isinstance(w, GulirAman)][0]
    roda = [w for w in sv.walk() if isinstance(w, RodaAngka)][0]
    roda.x, roda.y, roda.width, roda.height = 50, 300, dp(96), dp(240)
    sv.x, sv.y, sv.width, sv.height = 0, 0, 400, 800
    sv.do_scroll_y = True
    def sentuhan(x, y):
        return types.SimpleNamespace(pos=(x, y), x=x, y=y, dx=0, dy=0, ud={}, grab_current=None,
                                     grab=lambda w: None, ungrab=lambda w: None)
    di_roda = sentuhan(roda.center_x, roda.center_y)
    sv.on_touch_down(di_roda)
    assert sv.do_scroll_y is False            # selama jari di roda, halaman tidak ikut bergulir
    sv.on_touch_up(di_roda)
    assert sv.do_scroll_y is True             # setelah jari diangkat, halaman bisa digulir lagi
    di_luar = sentuhan(380, 20)
    sv.on_touch_down(di_luar)
    assert sv.do_scroll_y is True             # sentuhan di luar roda tetap menggulir halaman


@pytest.mark.parametrize('jenis', ['math', 'tap', 'shake', 'type', 'memory', 'mix'])
@pytest.mark.parametrize('dering', ['biasa', 'tunda_habis', 'cek_bangun'])
def test_setiap_tantangan_di_setiap_jenis_dering(jenis, dering):
    """Regresi (HP): aplikasi keluar sendiri saat tantangan dibuka. Penyebab: 'Ingat urutan' memakai
    self.pos sebagai penghitung (di Kivy, pos = posisi widget). Sekarang setiap tantangan dicoba di
    dering biasa, dering setelah jatah tunda habis, dan dering 'masih bangun?'."""
    import time as _t

    from gentawaktu.core.controller import Controller
    from gentawaktu.core.storage import Store
    folder = tempfile.mkdtemp()
    os.environ['GENTA_DATA_DIR'] = folder
    c = Controller(Store(folder))
    c.ubah_pengaturan(kenalan=True)
    a = c.alarms[0]
    a.on, a.ch, a.tunda_maks = True, jenis, 2
    c.simpan()
    d = {'alarm_id': a.id, 'key': '1@2026-12-02 06:40', 'ke': 1, 'tunda': 0, 'mulai': _t.time(),
         'mulai_asli': _t.time(), 'jadwal': '2026-12-02 06:40', 'dicoba': []}
    if dering == 'tunda_habis':
        d.update(ke=3, tunda=2)
    elif dering == 'cek_bangun':
        d.update(key=d['key'] + '-cek', cek=True, tunda=2)
    st = c.store.status()
    st['dering'] = d
    c.store.simpan_status(st)
    from gentawaktu.app import GentaWaktuApp
    app = GentaWaktuApp()
    app.build()
    Clock.jalankan()
    assert app.sm.current == 'dering'
    layar = app.layar['dering']
    layar._mulai_tantangan()
    for _ in range(4):                     # jalankan detak & semua jadwal tantangan (memutar urutan, dll.)
        app._detak(0)
        Clock.jalankan()
    assert app.sm.current == 'dering'      # tidak keluar / berpindah sendiri
    layar.selesai()
    Clock.jalankan()
    assert app.sm.current == 'pagi' and app.ctl.status().get('dering') is None


def test_mode_darurat_langsung_tersedia_dan_jatah_bisa_diatur():
    """Darurat bisa dipakai sejak detik pertama; jumlah jatahnya mengikuti Pengaturan."""
    app = app_baru()
    a = contoh_alarm(app)
    app.dering(a)
    Clock.jalankan()
    layar = app.layar['dering']
    teks = [w.label.text for w in tombol(layar) if hasattr(w, 'label')]
    assert any('Mode darurat' in t for t in teks)               # tampil sebelum tantangan dibuka
    app.ctl.ubah_pengaturan(jatah_darurat=5)
    assert app.ctl.sisa_darurat() == 5
    app.ctl.ubah_pengaturan(jatah_darurat=7)                    # nilai tak valid -> bawaan
    assert app.ctl.jatah_darurat() == 2


def test_pengingat_jatah_darurat_habis():
    """Jatah habis: diingatkan sekali per hari saat aplikasi dibuka, dan ada catatan di halaman Ubah alarm."""
    import time as _t
    app = app_baru()
    app.ctl.darurat = [_t.time() - 60, _t.time() - 30]          # 2 dari 2 sudah dipakai
    assert app.ctl.sisa_darurat() == 0 and app.ctl.darurat_pulih() is not None
    app.ingatkan_darurat()
    assert 'darurat' in app.notif
    app.tutup_kabar('darurat', cepat=True)
    app.ingatkan_darurat()                                    # hari yang sama: tidak diulang
    assert 'darurat' not in app.notif
    app.buka('ubah_alarm', alarm=None)
    Clock.jalankan()
    teks = ' '.join(w.text for w in app.sm.current_screen.walk() if isinstance(w, kivy_palsu.Label))
    assert 'Jatah darurat lagi habis' in teks


def test_kotak_ketik_mudah_difokus_dan_tidak_digulir():
    """Regresi (HP): setelah keluar dari kotak ketik, harus mengetuk berkali-kali agar keyboard muncul lagi."""
    import types

    from gentawaktu.ui.tantangan import KotakKetik
    from gentawaktu.ui.widgets import GulirAman
    app = app_baru()
    a = contoh_alarm(app)
    a.ch = 'type'
    app.dering(a)
    Clock.jalankan()
    app.layar['dering']._mulai_tantangan()
    Clock.jalankan()
    kotak = [w for w in app.sm.current_screen.walk() if isinstance(w, KotakKetik)][0]
    sv = [w for w in app.sm.current_screen.walk() if isinstance(w, GulirAman)][0]
    kotak.x, kotak.y, kotak.width, kotak.height = 20, 300, 300, 60
    sv.x, sv.y, sv.width, sv.height, sv.do_scroll_y = 0, 0, 400, 800, True
    pinggir = types.SimpleNamespace(pos=(25, 305), x=25, y=305, ud={})   # pojok kotak, jauh dari teks
    assert sv._di_atas_roda(pinggir)                                     # halaman tidak mencuri ketukan
    kotak.ti.focus = False
    assert kotak.on_touch_down(pinggir) is True and kotak.ti.focus is True
    assert kotak.ti.multiline is True                                    # pepatah panjang terbungkus


def test_pengingat_berbunyi_walau_layanan_latar_aktif():
    """Regresi (HP): pengingat yang muncul saat aplikasi terbuka tidak bersuara (suara diserahkan ke layanan)."""
    from gentawaktu.ui.dering import PengingatAgenda
    app = app_baru()
    app.jembatan.layanan_aktif = True
    diputar = []
    app.pemutar.pratinjau = lambda kunci, vol, detik=5, selesai=None: diputar.append(kunci)
    PengingatAgenda(app, {'k': 'a1', 'time': '12:00', 'text': 'Makan siang', 'snd': 'chime', 'vol': 60,
                          'rep': 30, 'speak': False})
    assert diputar and set(diputar) == {'chime'}      # bersuara (dulu: tidak sama sekali)


def test_suara_alarm_tidak_sunyi_dan_tidak_dobel():
    """Layanan beku -> aplikasi membunyikan sendiri; layanan hidup/menyusul -> aplikasi diam (tidak dobel)."""
    app = app_baru()
    app.jembatan.layanan_aktif = True
    a = contoh_alarm(app)
    diputar = []
    app.pemutar.putar = lambda kunci, vol: diputar.append(kunci)
    app.pemutar.hentikan = lambda: diputar.append('henti')
    entri = {'key': '1@2026-12-02 06:30', 'ke': 1, 'alarm_id': a.id}
    app.dering(a, entri=entri)                    # belum ada detak layanan = layanan beku
    layar = app.layar['dering']
    assert layar.suara_lokal and a.sound in diputar
    app.ctl.store.detak_layanan(bunyi='1@2026-12-02 06:30#1')   # layanan bangun & ikut berbunyi
    layar.serah_ke_layanan()
    assert not layar.suara_lokal and diputar[-1] == 'henti'
    layar._bersihkan()
    app.ctl.sesi = None
    diputar.clear()
    app.ctl.store.detak_layanan()                 # layanan hidup sejak awal
    app.dering(a, entri=dict(entri, key='1@2026-12-03 06:30'))
    assert not app.layar['dering'].suara_lokal and a.sound not in diputar


def test_kartu_alarm_dekat_rapi():
    """Regresi (HP): alarm < 1 menit lagi + lencana + Lewati sekali membuat kartu memanjang & berantakan."""
    from datetime import datetime, timedelta

    from gentawaktu.ui.widgets import Tombol
    app = app_baru()
    a = app.ctl.alarm_baru()
    # menit berikutnya = selalu 1-60 detik lagi (dulu +50 detik dibulatkan bisa jatuh di menit yang sudah lewat)
    a.time, a.days, a.on = (datetime.now() + timedelta(minutes=1)).strftime('%H:%M'), list(range(7)), True
    app.ctl.simpan_alarm(a)
    app.ctl.riwayat = {datetime.now().date().isoformat(): 'bangun'}
    app.buka_tab('alarm')
    Clock.jalankan()
    layar = app.sm.current_screen
    teks = [w.text for w in layar.walk() if isinstance(w, kivy_palsu.Label)]
    assert 'Bangun bareng 1 hari' in teks
    assert any(t in ('sebentar lagi', '1 menit') for t in teks)          # tidak lagi "kurang dari 1 menit"
    lewati = [w for w in layar.walk() if isinstance(w, Tombol) and w.label.text == 'Lewati sekali']
    assert lewati
    from gentawaktu.ui.layar import Lencana
    lc = [w for w in layar.walk() if isinstance(w, Lencana)][0]
    assert lc.parent is lewati[0].parent                                   # satu baris, bukan dua baris terpisah
    lc.tekan()
    assert app.sm.current == 'terlewat'                                    # lencana membuka pantauan hari


def test_tumpal_jumlah_segitiga_bulat():
    from gentawaktu.ui.widgets import pita_tumpal
    w = kivy_palsu.Widget()
    w.x, w.y, w.width, w.height = 0, 0, 347, 100
    r = pita_tumpal(w, (1, 1, 1, 1), 10)
    assert r.size[0] == 340 and r.pos[0] == 3.5                            # 17 segitiga utuh, ditengahkan


def test_si_genta_tetap_ada_di_kartu_sesudah_alarm():
    """Regresi (HP): sesudah 1 alarm (ada lencana, alarm berikutnya masih jauh) Si Genta hilang dari kartu."""
    from datetime import datetime

    from gentawaktu.ui.dering import Goyang
    app = app_baru('sumbar')
    a = app.ctl.alarms[0]
    a.on = True
    app.ctl.simpan()
    app.ctl.riwayat = {datetime.now().date().isoformat(): 'bangun'}
    app.buka_tab('alarm')
    Clock.jalankan()
    kartu_genta = [w for w in app.sm.current_screen.walk() if isinstance(w, Goyang)]
    assert len(kartu_genta) == 1
    assert os.path.exists(kartu_genta[0].source) and kartu_genta[0].source.endswith('.png')
    assert kartu_genta[0].parent is not None and kartu_genta[0].opacity == 1


def test_atur_jatah_langsung_ke_bagian_mode_darurat(monkeypatch):
    """Tombol 'Atur jatah' di pengingat membuka Pengaturan tepat di bagian Mode darurat, bukan di atas."""
    import time as _t

    from gentawaktu.ui.widgets import GulirAman, Tombol
    tujuan = []
    monkeypatch.setattr(GulirAman, 'scroll_to', lambda self, w, **kw: tujuan.append(w.text), raising=False)
    app = app_baru()
    app.ctl.darurat = [_t.time() - 60, _t.time() - 30]
    app.ingatkan_darurat()
    teks = ' '.join(w.text for w in app.notif['darurat'].walk() if isinstance(w, kivy_palsu.Label))
    assert 'Jatah darurat sudah habis' in teks and 'Balik lagi' in teks
    [b for b in app.notif['darurat'].walk() if isinstance(b, Tombol) and b.label.text == 'Atur jatah'][0].tekan()
    Clock.jalankan()
    assert app.sm.current == 'pengaturan' and tujuan == ['MODE DARURAT']


def test_volume_100_tersimpan_dan_dipakai_saat_berbunyi():
    """Laporan HP: volume diatur 100 tapi dering terasa tetap 15%."""
    app = app_baru()
    a = app.ctl.alarm_baru()
    app.ctl.simpan_alarm(a)
    app.buka('ubah_alarm', alarm=app.ctl.alarms[0])
    ua = app.layar['ubah_alarm']
    app.buka('nada', obj=ua.a, ks='sound', kv='vol')
    app.layar['nada']._vol(100)
    app.kembali()
    ua.simpan()
    assert app.ctl.alarms[0].vol == 100
    putar = []
    app.pemutar.putar = lambda k, v: putar.append(v)
    app.dering(app.ctl.alarms[0], uji=True)
    assert putar == [1.0]
