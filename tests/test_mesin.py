"""Uji skenario perilaku alarm S1–S10 (lihat docs/RISET.md)."""
import random
from datetime import datetime, timedelta

import pytest

from gentawaktu.core.controller import Controller
from gentawaktu.core.models import Alarm
from gentawaktu.core.storage import Store

T0 = datetime(2026, 12, 2, 6, 0, 0)      # Rabu


@pytest.fixture
def ctl(tmp_path):
    c = Controller(Store(str(tmp_path)), rng=random.Random(1))
    c.alarms, c.agenda = [], []
    c.simpan()
    return c


def jenis(ev):
    return [e[0] for e in ev]


def berdering(ctl, a, now):
    ev = ctl.tick(now)
    al = [e for e in ev if e[0] == 'alarm']
    assert al, ev
    ctl.mulai_dering(a, entri=al[0][2])
    return al[0][2]


def test_s1_tunda_manual_dibatasi(ctl):
    a = ctl.simpan_alarm(Alarm(id=1, time='06:00', days=[3], tunda_menit=5, tunda_maks=2))
    berdering(ctl, a, T0)
    assert ctl.sisa_tunda() == 2
    assert ctl.tunda(T0 + timedelta(seconds=30)) == T0 + timedelta(minutes=5, seconds=30)
    berdering(ctl, a, T0 + timedelta(minutes=5, seconds=31))
    assert ctl.sisa_tunda() == 1
    ctl.tunda(T0 + timedelta(minutes=6))
    e = berdering(ctl, a, T0 + timedelta(minutes=11, seconds=1))
    assert e['ke'] == 3 and ctl.sisa_tunda() == 0
    assert ctl.tunda(T0 + timedelta(minutes=12)) is None      # jatah habis: hanya tantangan
    ctl.selesai_dering()
    assert ctl.status()['dering'] is None and ctl.status()['tertunda'] == []


def test_s2_s3_tidak_merespons_dibangunkan_3_kali_lalu_terlewat(ctl):
    """Skenario tim: tidak bangun -> dibangunkan 3 kali (dering awal + 2 kali ulang otomatis) -> terlewat."""
    ctl.simpan_alarm(Alarm(id=2, time='06:00', days=[3], tunda_menit=5, tunda_maks=2))
    ctl.ubah_pengaturan(bunyi_maks=1)
    ev = ctl.tick(T0)
    assert jenis(ev) == ['alarm']
    t = T0
    tertunda = []
    for _ in range(12 * 60):                 # simulasikan 12 menit, tiap detik tidak ada respons
        t += timedelta(seconds=1)
        for e in ctl.tick(t):
            if e[0] == 'tunda_otomatis':
                tertunda.append(datetime.fromtimestamp(e[2]['bunyi_pada']).strftime('%H:%M'))
            if e[0] == 'terlewat':
                terlewat = e[2]
    assert tertunda == ['06:06', '06:12']
    t2 = t
    for _ in range(3 * 60):
        t2 += timedelta(seconds=1)
        for e in ctl.tick(t2):
            if e[0] == 'terlewat':
                terlewat = e[2]
    assert terlewat['alasan'] == 'tidak_ada_respons'
    assert terlewat['dicoba'] == ['06:00', '06:06', '06:12']
    assert ctl.terlewat_baru() and ctl.status()['dering'] is None
    ctl.tandai_terlewat_dilihat()
    assert ctl.terlewat_baru() == []


def test_s3_alarm_sekali_terlewat_dinonaktifkan(ctl):
    ctl.simpan_alarm(Alarm(id=3, time='06:00', days=[], tunda_maks=0))
    ctl.ubah_pengaturan(bunyi_maks=1)
    ctl.tick(T0)
    ev = ctl.tick(T0 + timedelta(minutes=1, seconds=1))
    assert 'terlewat' in jenis(ev)
    assert ctl.alarm(3).on is False


def test_s4_hp_mati_saat_jadwal(ctl):
    ctl.simpan_alarm(Alarm(id=4, time='06:00', days=[3]))
    ctl.tick(T0 - timedelta(hours=7))              # terakhir aktif 23:00
    ev = ctl.tick(T0 + timedelta(hours=1))        # hidup lagi 07:00
    (r,) = [e[2] for e in ev if e[0] == 'terlewat']
    assert r['alasan'] == 'tidak_sempat' and r['jam'] == '06:00'


def test_s5_lewati_sekali_tidak_mematikan_jadwal(ctl):
    a = ctl.simpan_alarm(Alarm(id=5, time='06:00', days=[1, 2, 3, 4, 5]))
    t = ctl.lewati_sekali(5, T0 - timedelta(hours=1))
    assert t == T0 and a.lewati == '2026-12-02 06:00'
    assert ctl.berikutnya(T0 - timedelta(hours=1))[0] == T0 + timedelta(days=1)
    assert 'alarm' not in jenis(ctl.tick(T0))
    ctl.tick(T0 + timedelta(minutes=2))
    assert a.lewati == '' and a.on                 # dibersihkan otomatis, jadwal tetap aktif


def test_s5_notifikasi_mendatang_sekali(ctl):
    ctl.simpan_alarm(Alarm(id=6, time='06:00', days=[3]))
    assert 'mendatang' not in jenis(ctl.tick(T0 - timedelta(minutes=31)))
    assert 'mendatang' in jenis(ctl.tick(T0 - timedelta(minutes=29)))
    assert 'mendatang' not in jenis(ctl.tick(T0 - timedelta(minutes=28)))
    ctl.ubah_pengaturan(mendatang=0)
    assert ctl.atur['mendatang'] == 0


def test_s6_dua_alarm_menit_sama_diantrekan(ctl):
    ctl.simpan_alarm(Alarm(id=7, time='06:00', days=[3], label='A'))
    ctl.simpan_alarm(Alarm(id=8, time='06:00', days=[3], label='B'))
    ev = ctl.tick(T0)
    assert jenis(ev) == ['alarm'] and len(ctl.status()['antrean']) == 1
    ctl.mulai_dering(ev[0][1], entri=ev[0][2])
    ctl.selesai_dering(now=T0 + timedelta(seconds=20))
    ev2 = ctl.tick(T0 + timedelta(seconds=21))
    assert [e[1].label for e in ev2 if e[0] == 'alarm'] == ['B']


def test_s7_cek_bangun(ctl):
    a = ctl.simpan_alarm(Alarm(id=9, time='06:00', days=[3], cek_bangun=True))
    berdering(ctl, a, T0)
    ctl.selesai_dering(now=T0 + timedelta(seconds=30))
    assert 'cek_bangun' in jenis(ctl.tick(T0 + timedelta(minutes=3, seconds=31)))
    ev = ctl.tick(T0 + timedelta(minutes=4, seconds=32))     # tidak dijawab 60 detik
    (e,) = [e for e in ev if e[0] == 'alarm']
    assert e[2]['key'].endswith('-cek') and e[2]['tunda'] == a.tunda_maks   # tanpa tunda lagi


def test_s7_cek_bangun_dijawab(ctl):
    a = ctl.simpan_alarm(Alarm(id=10, time='06:00', days=[3], cek_bangun=True))
    berdering(ctl, a, T0)
    ctl.selesai_dering(now=T0)
    ctl.tick(T0 + timedelta(minutes=3, seconds=1))
    ctl.jawab_cek_bangun()
    assert 'alarm' not in jenis(ctl.tick(T0 + timedelta(minutes=5)))


def test_s8_darurat_tidak_dihitung_terlewat(ctl):
    a = ctl.simpan_alarm(Alarm(id=11, time='06:00', days=[3], cek_bangun=True))
    berdering(ctl, a, T0)
    ctl.selesai_dering('darurat', now=T0)
    assert ctl.status()['dering'] is None and ctl.status().get('cek_bangun') is None
    assert ctl.terlewat_baru() == [] and ctl.sisa_darurat() == 1


def test_s10_mode_uji_tidak_menyentuh_status(ctl):
    a = ctl.simpan_alarm(Alarm(id=12, time='06:00', days=[3]))
    ctl.mulai_dering(a, uji=True)
    assert ctl.sisa_tunda() == a.tunda_maks
    ctl.tunda()
    ctl.mulai_dering(a, uji=True)
    ctl.selesai_dering('darurat')
    assert ctl.status() == {} and ctl.sisa_darurat() == 2 and ctl.adapt == {}


def test_mematikan_alarm_membatalkan_tundaan(ctl):
    a = ctl.simpan_alarm(Alarm(id=13, time='06:00', days=[3]))
    berdering(ctl, a, T0)
    ctl.tunda(T0)
    ctl.set_aktif(13, False)
    ctl.tick(T0 + timedelta(minutes=1))
    assert ctl.status()['tertunda'] == []
    assert 'alarm' not in jenis(ctl.tick(T0 + timedelta(minutes=6)))


def test_dering_dihentikan_layanan_terdeteksi_ui(ctl):
    a = ctl.simpan_alarm(Alarm(id=14, time='06:00', days=[3]))
    berdering(ctl, a, T0)
    st = ctl.status()
    st['dering'] = None                         # layanan latar menunda otomatis
    ctl.store.simpan_status(st)
    assert ('dering_berakhir', ctl.sesi.key) in ctl.tick(T0 + timedelta(seconds=5))


def test_respons_menunda_tunda_otomatis(ctl):
    """Sedang mengerjakan tantangan (ada sentuhan) => tidak dianggap 'tidak ada respons'."""
    ctl.ubah_pengaturan(bunyi_maks=1)
    a = ctl.simpan_alarm(Alarm(id=1, time='06:00', days=[3], tunda_maks=3))
    berdering(ctl, a, T0)
    ctl.respons(T0 + timedelta(seconds=50))
    ev = ctl.tick(T0 + timedelta(seconds=70))
    assert 'tunda_otomatis' not in jenis(ev)
    ev = ctl.tick(T0 + timedelta(seconds=111))
    assert 'tunda_otomatis' in jenis(ev)


def test_terlewat_bedakan_hp_mati_dan_aplikasi_dibekukan(monkeypatch):
    """Regresi (HP): membuka aplikasi lain lalu alarm terlewat dilaporkan 'HP mati', padahal HP menyala."""
    from datetime import datetime

    from gentawaktu.core import mesin
    from gentawaktu.core.models import PENGATURAN_AWAL, Alarm
    a = Alarm(id=1, time='06:30', days=[0, 1, 2, 3, 4, 5, 6], on=True)
    atur = dict(PENGATURAN_AWAL)
    for nyala_baru, harap in (('boot-A', False), ('boot-B', True)):
        monkeypatch.setattr(mesin, 'id_nyala', lambda: nyala_baru)
        st = {'terakhir_aktif': datetime(2026, 12, 2, 6, 0).timestamp(), 'id_nyala': 'boot-A'}
        ev = mesin.langkah([a], [], st, datetime(2026, 12, 2, 6, 45), atur)
        r = [e[2] for e in ev if e[0] == 'terlewat'][0]
        assert r['hp_mati'] is harap
    assert 'dibekukan' in mesin.penyebab_tidak_sempat({'hp_mati': False})
    assert 'HP mati' in mesin.penyebab_tidak_sempat({'hp_mati': True})
