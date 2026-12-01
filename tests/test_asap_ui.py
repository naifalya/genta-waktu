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
