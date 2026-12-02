"""Uji logika inti Genta Waktu (tanpa Kivy). Jalankan: python -m pytest -q"""
import ast
import os
import random
from collections import Counter
from datetime import date, datetime

import pytest

from gentawaktu.core import challenges, culture, scheduler
from gentawaktu.core.challenges import TANTANGAN_BUDAYA, TANTANGAN_UMUM, pilih_tantangan
from gentawaktu.core.controller import Controller
from gentawaktu.core.models import Agenda, Alarm
from gentawaktu.core.quiz import KuisBudaya
from gentawaktu.core.storage import Store

PKG = os.path.join(os.path.dirname(__file__), '..', 'gentawaktu')


@pytest.fixture
def ctl(tmp_path):
    return Controller(Store(str(tmp_path)), rng=random.Random(7))


# ---- D1: memilih tantangan acak tidak boleh menghasilkan tantangan budaya
def test_acak_hanya_umum():
    rng = random.Random(1)
    a = Alarm(id=1, ch='mix')
    c = Counter(pilih_tantangan(a, rng).key for _ in range(5000))
    assert set(c) == {'umum:' + k for k in TANTANGAN_UMUM}
    assert 'budaya' not in challenges.antrean_acak()


def test_acak_lewat_controller_tidak_pernah_budaya(ctl):
    a = ctl.simpan_alarm(Alarm(id=5, ch='mix'))
    for _ in range(500):
        s = ctl.mulai_dering(a, uji=True)
        assert s.pilihan.grup == 'umum' and s.pilihan.jenis in TANTANGAN_UMUM
        ctl.selesai_dering()


# ---- D2: memilih matematika tidak boleh berpindah ke kuis budaya
def test_matematika_tetap_matematika(ctl):
    a = ctl.simpan_alarm(Alarm(id=6, ch='math'))
    for _ in range(200):
        s = ctl.mulai_dering(a, uji=True)
        ctl.catat_salah()
        assert s.pilihan.key == 'umum:math'
        ctl.selesai_dering()


# ---- D3: membuka info budaya tidak memulai alarm/tantangan (modul budaya tak tahu-menahu soal alarm)
def test_modul_budaya_terisolasi():
    src = open(os.path.join(PKG, 'core', 'culture.py'), encoding='utf-8').read()
    imports = [n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.Import, ast.ImportFrom))]
    names = {getattr(n, 'module', None) or n.names[0].name for n in imports}
    assert names <= {'json', 'os', 'datetime'}


def test_baca_budaya_tidak_membuat_sesi(ctl, tmp_path):
    sebelum = open(ctl.store.path, encoding='utf-8').read()
    ctl.budaya_hari_ini(); ctl.tahukah_hari_ini()
    for e in culture.saring(kat='tari'):
        culture.by_id(e['id'])
    assert ctl.sesi is None
    assert open(ctl.store.path, encoding='utf-8').read() == sebelum
    assert not os.path.exists(ctl.store.status_path)


# ---- D4: tanpa tantangan budaya, info tetap dapat dibaca
def test_info_tanpa_alarm_budaya(ctl):
    assert all(a.ch != 'budaya' for a in ctl.alarms)
    assert len(culture.saring()) == len(culture.ENTRI) == 53
    assert len(culture.saring(cari='papua')) >= 2
    assert set(culture.wilayah_terisi()) >= {'Sumatra', 'Jawa', 'Kalimantan', 'Sulawesi', 'Maluku & Papua'}


# ---- D5: memilih tantangan budaya manual -> kuis berjalan, sesuai kategori
def test_budaya_manual(ctl):
    a = ctl.simpan_alarm(Alarm(id=7, ch='budaya', bcat='musik', dif=0))
    s = ctl.mulai_dering(a, uji=True)
    assert s.pilihan.grup == 'budaya' and s.pilihan.kat == 'musik'
    k = KuisBudaya(s.tingkat, s.pilihan.kat, random.Random(3))
    for _ in range(50):
        q = k.soal()
        assert q['entri']['k'] == 'musik'
        assert q['benar'] in q['opsi'] and len(set(q['opsi'])) == len(q['opsi']) == 3


@pytest.mark.parametrize('tingkat,n', [(0, 3), (1, 4), (2, 4)])
def test_kuis_jumlah_opsi(tingkat, n):
    k = KuisBudaya(tingkat, 'semua', random.Random(tingkat))
    for _ in range(100):
        q = k.soal()
        assert len(q['opsi']) == n and q['benar'] in q['opsi']
        if tingkat == 2:
            assert q['tipe'] == 'fakta'


# ---- D6: antrean mode budaya dan umum tidak bercampur
def test_antrean_tidak_bercampur():
    assert not set(TANTANGAN_UMUM) & set(TANTANGAN_BUDAYA)
    rng = random.Random(2)
    for ch in list(TANTANGAN_UMUM) + ['mix']:
        assert all(pilih_tantangan(Alarm(id=1, ch=ch), rng).grup == 'umum' for _ in range(200))
    assert all(pilih_tantangan(Alarm(id=1, ch='budaya', bcat='tari'), rng).key == 'budaya:kuis' for _ in range(200))


# ---- kesulitan adaptif: berlaku untuk budaya, riwayat terpisah dari umum
def test_adaptif_terpisah(ctl):
    a = ctl.simpan_alarm(Alarm(id=8, ch='budaya', dif=0, days=[1]))
    s = ctl.mulai_dering(a)            # bukan uji
    assert s.tingkat == 0
    ctl.selesai_dering('selesai')      # cepat & tanpa salah
    assert ctl.adapt == {'budaya:kuis': 1}
    assert ctl.mulai_dering(a).tingkat == 1
    ctl.catat_salah(); ctl.catat_salah(); ctl.catat_salah()
    ctl.selesai_dering()
    assert ctl.adapt['budaya:kuis'] == 0
    m = ctl.simpan_alarm(Alarm(id=9, ch='math', dif=1, days=[1]))
    assert ctl.mulai_dering(m).tingkat == 1
    ctl.selesai_dering('darurat')
    assert ctl.adapt['umum:math'] == -1 and ctl.adapt['budaya:kuis'] == 0


def test_adaptif_bisa_dimatikan_dan_uji_tidak_dicatat(ctl):
    a = ctl.simpan_alarm(Alarm(id=10, ch='math', adapt=False, dif=2))
    ctl.mulai_dering(a); ctl.selesai_dering()
    ctl.mulai_dering(ctl.simpan_alarm(Alarm(id=11, ch='tap')), uji=True); ctl.selesai_dering()
    assert ctl.adapt == {}


# ---- migrasi data lama, penyimpanan, jadwal
def test_migrasi_jenis_tak_dikenal(tmp_path):
    st = Store(str(tmp_path))
    st.simpan({'alarms': [{'id': 1, 'time': '6:5', 'ch': 'kuis_alat_musik', 'bcat': 'xx', 'dif': 9, 'days': [1, 9]}], 'agenda': []})
    c = Controller(st)
    a = c.alarms[0]
    assert (a.ch, a.bcat, a.dif, a.time, a.days) == ('math', 'semua', 2, '06:05', [1])


def test_alarm_sekali_mati_setelah_selesai(ctl):
    a = ctl.simpan_alarm(Alarm(id=12, days=[], on=True))
    ctl.mulai_dering(a, entri={'key': 'x'}); ctl.selesai_dering()
    assert not next(x for x in ctl.alarms if x.id == 12).on


def test_jadwal_dan_tick(ctl):
    ctl.alarms = []
    ctl.simpan_alarm(Alarm(id=20, time='07:00', days=[3], on=True))   # Rabu
    now = datetime(2026, 12, 1, 22, 0)                                   # Selasa
    t, x = ctl.berikutnya(now)
    assert t == datetime(2026, 12, 2, 7, 0) and x.id == 20
    assert scheduler.teks_hitung_mundur(t, now) == '9 jam 0 menit lagi'
    ev = ctl.tick(datetime(2026, 12, 2, 7, 0, 2))
    assert [e[0] for e in ev] == ['alarm']
    assert ctl.tick(datetime(2026, 12, 2, 7, 0, 30)) == []               # tidak berbunyi dua kali


def test_agenda_tick(ctl):
    ctl.simpan_agenda(Agenda(id=30, time='12:00', date='2026-12-02', text='Rapat'))
    ev = ctl.tick(datetime(2026, 12, 2, 12, 0, 1))
    assert any(e[0] == 'agenda' and e[1]['text'] == 'Rapat' for e in ev)
    assert not any(e[0] == 'agenda' and e[1]['text'] == 'Rapat' for e in ctl.tick(datetime(2026, 12, 3, 12, 0, 1)))


def test_darurat_kuota(ctl):
    a = ctl.simpan_alarm(Alarm(id=40))
    for _ in range(2):
        ctl.mulai_dering(a); ctl.selesai_dering('darurat')
    assert ctl.sisa_darurat() == 0 and ctl.sisa_darurat(uji=True) == 2


# ---- budaya hari ini & tahukah kamu
def test_budaya_harian_dan_sumber():
    d = date(2026, 12, 1)
    b, t = culture.budaya_hari_ini(d), culture.tahukah_hari_ini(d)
    assert t is not b and t['s']['u'].startswith('https://')
    assert culture.budaya_hari_ini(date(2026, 12, 2)) is not b
    for e in culture.ENTRI:
        assert e['k'] in culture.KATEGORI and e['p'] in culture.PULAU and len(e['q']) == 5
        assert len(e['r']) <= 130


def test_soal_matematika_benar():
    rng = random.Random(4)
    for t in range(3):
        for _ in range(50):
            q, ans = challenges.soal_matematika(t, rng)
            assert eval(q.replace('= ?', '').replace('×', '*').replace('−', '-')) == ans


# ---- koordinasi dengan layanan latar lewat berkas status bersama
def test_dering_dari_layanan_diambil_dan_dibersihkan(ctl):
    a = ctl.simpan_alarm(Alarm(id=50, time='05:00', days=[1]))
    t = datetime(2026, 12, 1, 9, 0)
    d = {'alarm_id': 50, 'key': 'a50-x', 'ke': 1, 'tunda': 0, 'mulai': t.timestamp(), 'mulai_asli': t.timestamp()}
    ctl.store.simpan_status({'fired': [], 'dering': d})
    ev = ctl.tick(t)
    assert [(e[0], e[1].id, e[2]['key']) for e in ev] == [('alarm', 50, 'a50-x')]
    assert ctl.tick(datetime(2026, 12, 1, 9, 0, 5)) == []        # tidak diulang
    ctl.mulai_dering(a, entri=d); ctl.selesai_dering()
    assert ctl.store.status()['dering'] is None                   # layanan akan berhenti berbunyi


def test_agenda_dikonfirmasi_hilang_dari_status(ctl):
    ctl.simpan_agenda(Agenda(id=60, time='08:00', text='Obat'))
    (_, it), = [e for e in ctl.tick(datetime(2026, 12, 1, 8, 0, 1)) if e[0] == 'agenda']
    ctl.agenda_selesai(it['k'])
    assert ctl.store.status()['agenda'] == []


def test_sapaan_nada_menjembatani_alarm_ke_budaya():
    from gentawaktu.core import catalog, culture
    assert catalog.sapaan_nada('gamelan', 6)[0] == 'Sugeng enjing!'
    assert catalog.sapaan_nada('angklung', 6)[0] == 'Wilujeng enjing!'
    assert catalog.sapaan_nada('gamelan', 20)[0] == 'Sugeng dalu!'
    assert catalog.sapaan_nada('gamelan', 13)[0] == 'Sugeng siang!'
    assert catalog.sapaan_nada('gamelan', 2)[0] == 'Sugeng dalu!'            # dini hari = malam
    assert catalog.sapaan_nada('sumut', 16)[0] == 'Horas!'                  # salam sepanjang hari
    assert catalog.sapaan_nada('aceh', 13) [:2] == ('Selamat siang!', 'Kalau pagi: Seulamat beungoh!')
    from gentawaktu.core import provinsi
    for p in provinsi.SEMUA:
        assert culture.by_id(p['budaya']) is not None, p['id']


def test_38_provinsi_lengkap():
    from gentawaktu.core import catalog, provinsi
    assert len(provinsi.SEMUA) == 38
    for p in provinsi.SEMUA:
        assert p['nada'] in catalog.NADA and catalog.NADA[p['nada']][1] == 'daerah'
        assert provinsi.dari_nada(p['nada']) is p
        assert p['sapaan']['t'] and p['rumah'] and p['musik']['n'] and p['topi']['bentuk']
    assert provinsi.dari_teks('Lembah Baliem, Papua Pegunungan')['id'] == 'papuapegunungan'
    assert provinsi.dari_teks('Melayu, Kepulauan Riau')['id'] == 'kepri'
    assert provinsi.dari_teks('Seluruh Indonesia') is None
    assert sum(len(x[1]) for x in provinsi.per_pulau()) == 38


def test_ikuti_gerakan_dihapus_dan_alarm_lama_diganti():
    from gentawaktu.core.challenges import TANTANGAN_UMUM
    from gentawaktu.core.models import Alarm
    assert 'dance' not in TANTANGAN_UMUM
    assert Alarm.from_dict({'id': 1, 'ch': 'dance'}).ch == 'shake'


def _tambah_bersamaan(folder, pakai_kunci):
    """Dua 'program' (Store sendiri-sendiri, seperti aplikasi & layanan) menambah angka yang sama 200x."""
    import threading
    import time as _t
    from contextlib import nullcontext

    from gentawaktu.core.storage import Store

    def kerja():
        s = Store(folder)
        for _ in range(200):
            with (s.kunci() if pakai_kunci else nullcontext()):
                st = s.status()
                _t.sleep(0.0005)                # beri kesempatan program lain menyela di tengah
                st['n'] = st.get('n', 0) + 1
                s.simpan_status(st)
    t = [threading.Thread(target=kerja) for _ in range(2)]
    for x in t:
        x.start()
    for x in t:
        x.join()
    return Store(folder).status()['n']


def test_aplikasi_dan_layanan_tidak_saling_timpa(tmp_path):
    """Audit #1/#2: tanpa kunci ada perubahan yang hilang; dengan kunci semua 400 tercatat."""
    import sys
    if sys.platform.startswith('win'):
        return                                  # Windows: tanpa fcntl (hanya satu proses di desktop)
    assert _tambah_bersamaan(str(tmp_path / 'tanpa'), False) < 400       # membuktikan masalahnya nyata
    assert _tambah_bersamaan(str(tmp_path / 'dengan'), True) == 400


def test_aplikasi_memuat_ulang_alarm_yang_diubah_layanan(tmp_path):
    """Audit #4: layanan mematikan alarm sekali-pakai; aplikasi tidak boleh menghidupkannya lagi."""
    from gentawaktu.core.controller import Controller
    from gentawaktu.core.storage import Store
    c = Controller(Store(str(tmp_path)))
    c.alarms[0].on = True
    c.simpan()
    import time as _t
    _t.sleep(0.01)
    layanan = Store(str(tmp_path))              # program lain
    with layanan.kunci():
        d = layanan.muat()
        d['alarms'][0]['on'] = False
        layanan.simpan(d)
    c.tick()
    assert c.alarms[0].on is False
    c.ubah_pengaturan(langit=False)             # simpan berikutnya dari aplikasi tidak menghidupkannya lagi
    assert Store(str(tmp_path)).muat()['alarms'][0]['on'] is False
