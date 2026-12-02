"""Mesin status alarm (Python murni), dipakai bersama oleh aplikasi dan layanan latar Android.

Semua keadaan disimpan di dict `st` (berkas status-dering.json):
- fired       : kunci jadwal yang sudah ditangani (agar tidak berbunyi dua kali)
- dering      : alarm yang sedang berbunyi {alarm_id, key, ke, tunda, mulai, mulai_asli, dicoba}
- tertunda    : alarm yang ditunda dan akan berbunyi lagi {..., bunyi_pada}
- antrean     : alarm yang jatuh tempo saat alarm lain sedang berbunyi
- terlewat    : riwayat alarm terlewat (7 hari) {alarm_id, jam, tanggal, alasan, dicoba, ts, dilihat}
- cek_bangun  : {alarm_id, key, pada, ditanya}
- agenda      : pengingat agenda yang belum dikonfirmasi
- mendatang   : kunci notifikasi "alarm mendatang" yang sudah dikirim
- terakhir_aktif : stempel waktu putaran terakhir (untuk mendeteksi HP mati/aplikasi dihentikan)

`langkah()` menjalankan satu putaran dan mengembalikan daftar kejadian.
Skenario yang ditangani dijelaskan di docs/RISET.md (S1–S10).
"""
from datetime import datetime, timedelta

from . import scheduler

BATAS_OFFLINE = 12 * 3600       # jadwal terlewat saat HP mati hanya dilaporkan bila <= 12 jam lalu
SIMPAN_TERLEWAT = 7 * 86400
JAWAB_CEK = 60                  # detik untuk menjawab "masih bangun?"

ALASAN = {
    'tidak_ada_respons': 'tidak ada respons setelah dibangunkan',
    'tidak_sempat': 'tidak sempat berbunyi (HP mati atau aplikasi dihentikan sistem)',
}


def _ts(dt):
    return dt.timestamp()


def _dt(ts):
    return datetime.fromtimestamp(ts)


def _peta(alarms):
    return {a.id: a for a in alarms}


def _masuk(st, entri, ts, ev):
    """Mulai berdering, atau masuk antrean bila alarm lain sedang berbunyi (S6)."""
    if st.get('dering'):
        st.setdefault('antrean', []).append(entri)
        return
    entri = dict(entri)
    entri['mulai'] = ts
    entri['dicoba'] = list(entri.get('dicoba', [])) + [ts]
    st['dering'] = entri
    ev.append(('dering', entri))


def _antrean_lanjut(st, ts, ev):
    if not st.get('dering') and st.get('antrean'):
        _masuk(st, st['antrean'].pop(0), ts, ev)


def id_nyala():
    """ID unik yang berganti setiap kali HP dinyalakan (Linux/Android). None bila tidak tersedia (mis. Windows).

    Dipakai untuk membedakan alarm yang tidak sempat berbunyi karena HP MATI (ID berganti) dari karena
    aplikasi DIBEKUKAN sistem/penghemat baterai saat HP tetap menyala (ID sama).
    """
    try:
        with open('/proc/sys/kernel/random/boot_id') as f:
            return f.read().strip() or None
    except OSError:
        return None


def _catat_terlewat(st, a, entri, alasan, ts):
    jadwal = entri.get('jadwal') or _dt(entri.get('mulai_asli', ts)).strftime('%Y-%m-%d %H:%M')
    r = {'alarm_id': a.id, 'label': a.label or 'Alarm', 'jam': jadwal[-5:], 'tanggal': jadwal[:10],
         'alasan': alasan, 'dicoba': [_dt(x).strftime('%H:%M') for x in entri.get('dicoba', [])],
         'ts': ts, 'dilihat': False, 'key': entri.get('key', '')}
    st.setdefault('terlewat', []).append(r)
    return r


def penyebab_tidak_sempat(r, singkat=False):
    """Kalimat penyebab alarm 'tidak sempat berbunyi', jujur sesuai yang bisa diketahui."""
    if r.get('hp_mati') is True:
        return 'HP mati' if singkat else 'HP mati atau dinyalakan ulang saat jadwal alarm.'
    if r.get('hp_mati') is False:
        return 'Dibekukan sistem' if singkat else ('HP menyala, tetapi Genta Waktu dibekukan penghemat baterai. '
                                                   'Atur baterai ke "Tidak dibatasi" dan nyalakan Mulai otomatis.')
    return 'HP mati / dibekukan' if singkat else 'HP mati, atau Genta Waktu dibekukan penghemat baterai.'


def _tunda(st, a, ts, otomatis):
    d = st['dering']
    d = dict(d, tunda=d.get('tunda', 0) + 1, bunyi_pada=ts + a.tunda_menit * 60, otomatis=otomatis)
    d.pop('mulai', None)
    st.setdefault('tertunda', []).append(d)
    st['dering'] = None
    return d


def langkah(alarms, agenda, st, now, atur):
    """Satu putaran mesin. `atur` = pengaturan global (lihat models.PENGATURAN_AWAL)."""
    ev = []
    ts = _ts(now)
    peta = _peta(alarms)
    fired = set(st.get('fired', []))

    # S4: jadwal yang lewat saat HP mati / aplikasi dibekukan sistem
    akhir = st.get('terakhir_aktif')
    nyala_lama, nyala = st.get('id_nyala'), id_nyala()
    # True = HP sempat mati/nyala ulang, False = HP tetap menyala (aplikasi dibekukan), None = tidak diketahui
    hp_mati = (nyala_lama != nyala) if (nyala_lama and nyala) else None
    if nyala:
        st['id_nyala'] = nyala
    if akhir and ts - akhir > 90:
        for a in alarms:
            if not a.on:
                continue
            for t in scheduler.pemicu_antara(a, _dt(akhir), now - timedelta(seconds=60)):
                k = scheduler.kunci_alarm(a, t)
                if k in fired or ts - _ts(t) > BATAS_OFFLINE:
                    continue
                fired.add(k)
                r = _catat_terlewat(st, a, {'jadwal': t.strftime('%Y-%m-%d %H:%M'), 'key': k}, 'tidak_sempat', ts)
                r['hp_mati'] = hp_mati
                ev.append(('terlewat', a, r))
                if a.sekali:
                    ev.append(('nonaktif', a))
    st['terakhir_aktif'] = ts

    # alarm yang dimatikan/dihapus pengguna: batalkan tundaan & antreannya
    hidup = {a.id for a in alarms if a.on}
    st['tertunda'] = [t for t in st.get('tertunda', []) if t['alarm_id'] in hidup]
    st['antrean'] = [t for t in st.get('antrean', []) if t['alarm_id'] in hidup]

    # jadwal baru pada menit ini
    for a in scheduler.alarm_jatuh_tempo(alarms, now, fired):
        k = scheduler.kunci_alarm(a, now)
        fired.add(k)
        _masuk(st, {'alarm_id': a.id, 'key': k, 'jadwal': now.strftime('%Y-%m-%d %H:%M'), 'ke': 1,
                    'tunda': 0, 'mulai_asli': ts, 'dicoba': []}, ts, ev)

    # S1/S2: tundaan yang waktunya tiba
    sisa = []
    for t in st.get('tertunda', []):
        if t['bunyi_pada'] <= ts:
            t = dict(t, ke=t.get('ke', 1) + 1)
            t.pop('bunyi_pada', None)
            _masuk(st, t, ts, ev)
        else:
            sisa.append(t)
    st['tertunda'] = sisa

    # S2/S3: dering melewati batas bunyi maksimal
    d = st.get('dering')
    if d and not d.get('uji') and ts - d['mulai'] >= atur['bunyi_maks'] * 60:
        a = peta.get(d['alarm_id'])
        if a is None:
            st['dering'] = None
        elif d.get('tunda', 0) < a.tunda_maks:
            t = _tunda(st, a, ts, otomatis=True)
            ev.append(('tunda_otomatis', a, t))
        else:
            st['dering'] = None
            r = _catat_terlewat(st, a, d, 'tidak_ada_respons', ts)
            ev.append(('terlewat', a, r))
            if a.sekali:
                ev.append(('nonaktif', a))
        _antrean_lanjut(st, ts, ev)

    # S7: cek bangun
    c = st.get('cek_bangun')
    if c:
        a = peta.get(c['alarm_id'])
        if a is None:
            st['cek_bangun'] = None
        elif not c.get('ditanya') and ts >= c['pada']:
            c['ditanya'] = True
            ev.append(('cek_bangun', a, c))
        elif c.get('ditanya') and ts >= c['pada'] + JAWAB_CEK:
            st['cek_bangun'] = None
            _masuk(st, {'alarm_id': a.id, 'key': c['key'] + '-cek', 'jadwal': c.get('jadwal', ''), 'ke': 1,
                        'tunda': a.tunda_maks, 'mulai_asli': ts, 'dicoba': [], 'cek': True}, ts, ev)

    # agenda
    for g in scheduler.agenda_jatuh_tempo(agenda, now, fired):
        k = scheduler.kunci_agenda(g, now)
        fired.add(k)
        it = {'k': k, 'time': g.time, 'text': g.text, 'snd': g.snd, 'vol': g.vol, 'rep': g.rep, 'speak': g.speak}
        st.setdefault('agenda', []).append(it)
        ev.append(('agenda', it))

    # S5: notifikasi alarm mendatang (sekali per kemunculan)
    if atur.get('mendatang'):
        sudah = set(st.get('mendatang', []))
        for a in alarms:
            if not a.on:
                continue
            t = scheduler.pemicu_berikutnya(a, now)
            if t and 0 < (t - now).total_seconds() <= atur['mendatang'] * 60:
                k = 'm' + scheduler.kunci_alarm(a, t)
                if k not in sudah:
                    sudah.add(k)
                    ev.append(('mendatang', a, t))
        st['mendatang'] = sorted('m' + x for x in scheduler.bersihkan_kunci({x[1:] for x in sudah}, now))

    st['fired'] = sorted(scheduler.bersihkan_kunci(fired, now))
    st['terlewat'] = [r for r in st.get('terlewat', []) if ts - r['ts'] < SIMPAN_TERLEWAT]
    return ev


# ---------------------------------------------------------------- aksi pengguna
def tunda(st, alarms, now):
    """S1: tunda manual. Mengembalikan entri tundaan, atau None bila jatah tunda habis."""
    d = st.get('dering')
    a = _peta(alarms).get(d['alarm_id']) if d else None
    if not d or not a or d.get('tunda', 0) >= a.tunda_maks:
        return None
    t = _tunda(st, a, _ts(now), otomatis=False)
    _antrean_lanjut(st, _ts(now), [])
    return t


def sisa_tunda(st, alarm):
    d = st.get('dering')
    if not d or d.get('alarm_id') != alarm.id:
        return alarm.tunda_maks
    return max(0, alarm.tunda_maks - d.get('tunda', 0))


def matikan(st, alarms, now, hasil, cek_bangun_menit):
    """Tantangan selesai (atau mode darurat). Jadwalkan cek bangun bila diaktifkan (S7)."""
    d = st.get('dering')
    if not d:
        return
    a = _peta(alarms).get(d['alarm_id'])
    st['dering'] = None
    st['tertunda'] = [t for t in st.get('tertunda', []) if t.get('key') != d.get('key')]
    if a and a.cek_bangun and hasil == 'selesai' and not d.get('cek'):
        st['cek_bangun'] = {'alarm_id': a.id, 'key': d['key'], 'jadwal': d.get('jadwal', ''),
                            'pada': _ts(now) + cek_bangun_menit * 60, 'ditanya': False}
    _antrean_lanjut(st, _ts(now), [])


def respons(st, now):
    """Pengguna menyentuh layar dering: hitungan "bunyi paling lama" dimulai ulang (bukan "tidak ada respons")."""
    d = st.get('dering')
    if d:
        d['mulai'] = _ts(now)


def jawab_cek_bangun(st):
    st['cek_bangun'] = None


def lewati_sekali(alarm, now):
    """S5: lewati kemunculan berikutnya tanpa mematikan jadwal berulang."""
    t = scheduler.pemicu_berikutnya(alarm, now, abaikan_lewati=True)
    alarm.lewati = t.strftime('%Y-%m-%d %H:%M') if t else ''
    return t


def bersihkan_lewati(alarm, now):
    if alarm.lewati and alarm.lewati < now.strftime('%Y-%m-%d %H:%M'):
        alarm.lewati = ''
        return True
    return False


def terlewat_belum_dilihat(st):
    return [r for r in st.get('terlewat', []) if not r.get('dilihat')]


def tandai_dilihat(st):
    for r in st.get('terlewat', []):
        r['dilihat'] = True
