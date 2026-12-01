"""Perhitungan jadwal alarm dan agenda (dipakai aplikasi dan layanan latar)."""
from datetime import datetime, timedelta

from .models import hari_js


def _jam(t):
    h, m = t.split(':')
    return int(h), int(m)


def _dilewati(alarm, t):
    return bool(alarm.lewati) and alarm.lewati == t.strftime('%Y-%m-%d %H:%M')


def pemicu_berikutnya(alarm, now, abaikan_lewati=False):
    """Waktu bunyi berikutnya (datetime) untuk alarm, atau None. Kemunculan yang dilewati diloncati."""
    h, m = _jam(alarm.time)
    for k in range(15):
        d = now + timedelta(days=k)
        t = d.replace(hour=h, minute=m, second=0, microsecond=0)
        if t <= now:
            continue
        if alarm.days and hari_js(t) not in alarm.days:
            continue
        if not abaikan_lewati and _dilewati(alarm, t):
            if not alarm.days:       # alarm sekali yang dilewati: tidak ada kemunculan lain
                return None
            continue
        return t
    return None


def pemicu_antara(alarm, awal, akhir):
    """Semua jadwal alarm dengan awal < t <= akhir (untuk mendeteksi alarm yang tidak sempat berbunyi)."""
    out, t = [], awal
    for _ in range(50):
        t = pemicu_berikutnya(alarm, t)
        if t is None or t > akhir:
            break
        out.append(t)
    return out


def alarm_berikutnya(alarms, now):
    best = None
    for a in alarms:
        if not a.on:
            continue
        t = pemicu_berikutnya(a, now)
        if t and (best is None or t < best[0]):
            best = (t, a)
    return best


def teks_hitung_mundur(target, now):
    menit = max(0, round((target - now).total_seconds() / 60))
    j, m = divmod(menit, 60)
    if j >= 24:
        h, j = divmod(j, 24)
        return '%d hari %d jam lagi' % (h, j)
    if j:
        return '%d jam %d menit lagi' % (j, m)
    return '%d menit lagi' % m if m else 'kurang dari 1 menit lagi'


def kunci_alarm(a, now):
    return 'a%s-%s' % (a.id, now.strftime('%Y-%m-%d %H:%M'))


def kunci_agenda(g, now):
    return 'g%s-%s' % (g.id, now.strftime('%Y-%m-%d %H:%M'))


def alarm_jatuh_tempo(alarms, now, sudah):
    """Alarm yang harus berbunyi pada menit `now` dan belum pernah dibunyikan (kunci di `sudah`)."""
    hm = now.strftime('%H:%M')
    out = []
    for a in alarms:
        if a.on and a.time == hm and (not a.days or hari_js(now) in a.days) and kunci_alarm(a, now) not in sudah \
                and not _dilewati(a, now):
            out.append(a)
    return out


def agenda_jatuh_tempo(agenda, now, sudah):
    hm, ds = now.strftime('%H:%M'), now.strftime('%Y-%m-%d')
    return [g for g in agenda if g.time == hm and (not g.date or g.date == ds) and kunci_agenda(g, now) not in sudah]


def bersihkan_kunci(sudah, now, jam=48):
    """Buang kunci 'sudah dibunyikan' yang lebih tua dari `jam` jam."""
    batas = now - timedelta(hours=jam)
    out = set()
    for k in sudah:
        try:
            t = datetime.strptime(k.split('-', 1)[1], '%Y-%m-%d %H:%M')
        except (IndexError, ValueError):
            continue
        if t >= batas:
            out.add(k)
    return out
