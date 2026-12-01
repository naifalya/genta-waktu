"""Uji Si Genta teman bangun (Level 2): hitungan hari, suasana, lencana, dan pencatatan."""
from datetime import date, datetime

from gentawaktu.core import teman


def r(**hari):
    """r(d1='bangun', d2='terlewat') -> {'2026-12-01': 'bangun', '2026-12-02': 'terlewat'}"""
    return {'2026-12-%02d' % int(k[1:]): v for k, v in hari.items()}


def test_hitungan_berturut_dan_putus_karena_terlewat():
    assert teman.hitungan({}) == 0
    assert teman.hitungan(r(d1='bangun', d2='bangun', d3='bangun')) == 3
    assert teman.hitungan(r(d1='bangun', d2='terlewat', d3='bangun', d4='bangun')) == 2
    assert teman.hitungan(r(d1='bangun', d2='bangun', d3='terlewat')) == 0


def test_hari_tanpa_alarm_tidak_memutus():
    # Jumat bangun, Sabtu-Minggu tanpa alarm (tidak tercatat), Senin bangun = 2 hari
    assert teman.hitungan(r(d4='bangun', d7='bangun')) == 2


def test_suasana():
    assert teman.suasana(r(d1='bangun'), 23) == 'tidur'
    assert teman.suasana({}, 8) == 'ngantuk'
    assert teman.suasana(r(d1='bangun', d2='terlewat'), 8) == 'ngantuk'
    assert teman.suasana(r(d1='bangun', d2='bangun'), 8) == 'senang'
    assert teman.suasana(r(d1='bangun', d2='bangun', d3='bangun'), 8) == 'ceria'


def test_lencana_ramah():
    assert teman.lencana({}) is None
    assert teman.lencana(r(d1='bangun', d2='bangun')) == 'Bangun bareng 2 hari'
    assert teman.lencana(r(d1='bangun', d2='terlewat')) == 'Mulai lagi besok'


def test_catat_bangun_menang_dan_riwayat_dipangkas():
    x = {}
    teman.catat(x, date(2026, 12, 2), 'bangun')
    teman.catat(x, '2026-12-02', 'terlewat')          # alarm lain hari itu terlewat: tetap dihitung bangun
    assert x == {'2026-12-02': 'bangun'}
    teman.catat(x, date(2027, 3, 1), 'bangun')         # lebih dari 60 hari kemudian: catatan lama dibuang
    assert list(x) == ['2027-03-01']


def test_minggu_ini():
    m = teman.minggu_ini(r(d1='bangun', d2='terlewat'), date(2026, 12, 3))   # Kamis 3 Des 2026
    assert m[:3] == ['kosong', 'bangun', 'terlewat'] and m[3] == 'kosong' and m[4:] == ['nanti'] * 3


def test_controller_mencatat_bangun_tetapi_tidak_uji_atau_darurat(tmp_path):
    from gentawaktu.core.controller import Controller
    from gentawaktu.core.storage import Store
    c = Controller(Store(str(tmp_path)))
    a = c.alarms[0]
    now = datetime(2026, 12, 2, 6, 1)
    c.mulai_dering(a, uji=True)
    c.selesai_dering('selesai', now)
    assert c.teman(now)['hitungan'] == 0                # uji tidak dihitung
    c.mulai_dering(a)
    c.selesai_dering('darurat', now)
    assert c.teman(now)['hitungan'] == 0                # darurat tidak dihitung
    c.mulai_dering(a)
    c.selesai_dering('selesai', now)
    t = c.teman(now)
    assert t['hitungan'] == 1 and t['suasana'] == 'senang' and t['lencana'] == 'Bangun bareng 1 hari'
    assert Controller(Store(str(tmp_path))).riwayat == {'2026-12-02': 'bangun'}   # tersimpan
    assert isinstance(c.kalimat_teman(now), str)
