"""Layanan latar (foreground service) Genta Waktu untuk Android.

Tugas (memakai mesin yang sama dengan aplikasi: gentawaktu/core/mesin.py, skenario S1–S10):
1. Menjalankan mesin alarm walau aplikasi tertutup: jadwal, tunda, tunda otomatis, terlewat, antrean, cek bangun.
2. Membunyikan alarm dengan atribut ALARM (tetap terdengar di mode senyap), getar, dan
   menampilkan notifikasi layar penuh yang membuka layar tantangan.
3. Berhenti berbunyi ketika 'dering' di berkas status kosong/berganti (dimatikan, ditunda, terlewat).
4. Notifikasi: alarm mendatang, ditunda otomatis, terlewat (menetap), "masih bangun?".
5. Memasang ulang jam alarm sistem (setAlarmClock) untuk kejadian berikutnya (alarm atau tundaan).

Dideklarasikan di buildozer.spec:  services = Genta:service/main.py:foreground:sticky
"""
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jnius import autoclass  # noqa: E402

from gentawaktu.core import mesin, scheduler  # noqa: E402
from gentawaktu.core.catalog import berkas_nada  # noqa: E402
from gentawaktu.core.models import Agenda, Alarm, pengaturan_bersih  # noqa: E402
from gentawaktu.core.storage import Store  # noqa: E402
from gentawaktu.platform import android_util as au  # noqa: E402

SUARA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gentawaktu', 'assets', 'sounds')
NID_DERING, NID_AGENDA, NID_LEWAT, NID_CEK = 1001, 1002, 1003, 1004
NID_TUNDA, NID_MENDATANG = 2000, 3000          # + id alarm
BATAS_BERBUNYI = 30 * 60
HARI = ('Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min')          # pengaman: suara berhenti sendiri setelah 30 menit

svc = autoclass('org.kivy.android.PythonService').mService
Context = autoclass('android.content.Context')


def log(*a):
    print('[genta-layanan]', *a)


class Pengeras:
    """MediaPlayer dengan USAGE_ALARM (mengikuti volume alarm, bukan volume media)."""

    def __init__(self):
        self.mp = None

    def putar(self, berkas, volume, ulang=True):
        self.henti()
        try:
            MediaPlayer = autoclass('android.media.MediaPlayer')
            AA = autoclass('android.media.AudioAttributes')
            AAB = autoclass('android.media.AudioAttributes$Builder')
            attr = AAB().setUsage(AA.USAGE_ALARM).setContentType(AA.CONTENT_TYPE_SONIFICATION).build()
            mp = MediaPlayer()
            mp.setAudioAttributes(attr)
            mp.setDataSource(os.path.join(SUARA, berkas))
            mp.setLooping(ulang)
            mp.prepare()
            mp.setVolume(volume, volume)
            mp.start()
            self.mp = mp
        except Exception as e:
            log('suara gagal', e)

    def volume(self, v):
        try:
            if self.mp:
                self.mp.setVolume(v, v)
        except Exception:
            pass

    def henti(self):
        if self.mp:
            try:
                self.mp.stop()
                self.mp.release()
            except Exception:
                pass
        self.mp = None


class Getar:
    def __init__(self):
        self.v = None
        try:
            self.v = svc.getSystemService(Context.VIBRATOR_SERVICE)
        except Exception as e:
            log('getar tidak tersedia', e)

    def mulai(self):
        try:
            VE = autoclass('android.os.VibrationEffect')
            self.v.vibrate(VE.createWaveform([0, 600, 200, 600, 300], 0))
        except Exception as e:
            log('getar', e)

    def henti(self):
        try:
            if self.v:
                self.v.cancel()
        except Exception:
            pass


class KunciBangun:
    """PARTIAL_WAKE_LOCK hanya selama alarm berbunyi, agar CPU tidak tidur saat itu."""

    def __init__(self):
        self.wl = None

    def ambil(self):
        try:
            if not self.wl:
                PM = autoclass('android.os.PowerManager')
                self.wl = svc.getSystemService(Context.POWER_SERVICE).newWakeLock(PM.PARTIAL_WAKE_LOCK, 'genta:dering')
            if not self.wl.isHeld():
                self.wl.acquire(BATAS_BERBUNYI * 1000)
        except Exception as e:
            log('wakelock', e)

    def lepas(self):
        try:
            if self.wl and self.wl.isHeld():
                self.wl.release()
        except Exception:
            pass


def buka_aplikasi():
    try:
        svc.startActivity(au.intent_aplikasi(svc, '.DERING'))
    except Exception as e:      # Android 10+ bisa menolak; notifikasi layar penuh menjadi jalur utama
        log('buka aplikasi ditolak', e)


def teks_alasan(r):
    if r.get('alasan') == 'tidak_sempat':
        return 'Tidak sempat berbunyi. ' + mesin.penyebab_tidak_sempat(r)
    d = r.get('dicoba', [])
    return 'Tidak ada respons' + (' setelah dibangunkan %d kali (%s).' % (len(d), ', '.join(d)) if len(d) > 1 else '.')


def kabari(ev, pengeras_info):
    """Ubah kejadian mesin menjadi notifikasi sistem."""
    k = ev[0]
    if k == 'tunda_otomatis':
        a, t = ev[1], ev[2]
        jam = datetime.fromtimestamp(t['bunyi_pada']).strftime('%H:%M')
        au.notifikasi_biasa(svc, NID_TUNDA + a.id % 1000, 'Alarm %s ditunda otomatis' % a.time,
                            'Tidak ada respons. Berbunyi lagi pukul %s (bangunkan ulang %d dari %d).'
                            % (jam, t['tunda'], a.tunda_maks), kanal='genta_info')
    elif k == 'terlewat':
        a, r = ev[1], ev[2]
        au.notifikasi_biasa(svc, NID_LEWAT, 'Alarm %s terlewat' % r['jam'], '%s · %s' % (a.label or 'Alarm', teks_alasan(r)),
                            kanal='genta_info', tetap=True, aksi='.TERLEWAT')
    elif k == 'mendatang':
        a, t = ev[1], ev[2]
        au.notifikasi_biasa(svc, NID_MENDATANG + a.id % 1000, 'Alarm mendatang · %s' % a.time,
                            '%s berbunyi pukul %s. Buka untuk melewatinya sekali.' % (a.label or 'Alarm', t.strftime('%H:%M')),
                            kanal='genta_info')
    elif k == 'cek_bangun':
        a = ev[1]
        au.notifikasi_biasa(svc, NID_CEK, 'Masih bangun?', 'Ketuk dalam 60 detik, atau alarm %s berbunyi lagi.' % a.time,
                            kanal='genta_cek', tetap=True, aksi='.CEK')
        pengeras_info.putar(berkas_nada('chime'), .7, ulang=False)
    elif k == 'agenda':
        g = ev[1]
        au.notifikasi_biasa(svc, NID_AGENDA, 'Agenda jam ' + g['time'], g['text'])
        pengeras_info.putar(berkas_nada(g.get('snd') or 'chime'), (g.get('vol') or 60) / 100, ulang=False)


def main():
    store = Store()
    pengeras, info, getar, kunci = Pengeras(), Pengeras(), Getar(), KunciBangun()
    berbunyi = None            # {'id', 'mulai', 'vol0'}
    jadwal_terakhir = None
    log('mulai, data di', store.folder)
    teks_layanan = None
    while True:
        st = {}
        try:
            # Baca-ubah-simpan di bawah kunci yang sama dengan aplikasi (core/storage.py: Store.kunci),
            # dengan data yang dibaca segar, supaya tidak menimpa perubahan aplikasi.
            with store.kunci():
                data = store.muat() or {}
                alarms = [Alarm.from_dict(a) for a in data.get('alarms', [])]
                agenda = [Agenda.from_dict(g) for g in data.get('agenda', [])]
                atur = pengaturan_bersih(data.get('pengaturan', {}))
                now = datetime.now()
                st = store.status()
                sebelum = repr(st)
                ev = mesin.langkah(alarms, agenda, st, now, atur)
                ubah_alarm = False
                for e in ev:
                    if e[0] == 'nonaktif':
                        e[1].on = False
                        ubah_alarm = True
                for a in alarms:
                    ubah_alarm = mesin.bersihkan_lewati(a, now) or ubah_alarm
                if ubah_alarm:
                    data['alarms'] = [a.to_dict() for a in alarms]
                    store.simpan(data)
                if repr(st) != sebelum:
                    store.simpan_status(st)
            for e in ev:                       # notifikasi setelah kunci dilepas (panggilan Android bisa lambat)
                if e[0] not in ('nonaktif', 'dering'):
                    kabari(e, info if berbunyi is None else Pengeras())
            if not st.get('cek_bangun'):
                au.batal_notifikasi(svc, NID_CEK)
            if not mesin.terlewat_belum_dilihat(st):
                au.batal_notifikasi(svc, NID_LEWAT)

            # suara mengikuti 'dering' di status (kunci + bangunkan ulang ke-)
            d = st.get('dering')
            ident = '%s#%s' % (d['key'], d.get('ke', 1)) if d else None
            if d and (not berbunyi or berbunyi['id'] != ident):
                a = next((x for x in alarms if x.id == d.get('alarm_id')), None)
                if a:
                    kunci.ambil()
                    pengeras.putar(berkas_nada(a.sound), a.vol / 100)
                    if a.vib:
                        getar.mulai()
                    ke = d.get('ke', 1)
                    isi = ('Bangunkan ulang ke-%d dari %d. ' % (ke - 1, a.tunda_maks) if ke > 1 else '') + \
                        'Ketuk untuk Tunda atau Matikan.'
                    au.notifikasi_layar_penuh(svc, NID_DERING, a.label or 'Genta Waktu', isi)
                    buka_aplikasi()
                    berbunyi = {'id': ident, 'mulai': time.time(), 'vol0': a.vol / 100, 'naik': a.naik}
            elif berbunyi and not d:
                pengeras.henti()
                getar.henti()
                au.batal_notifikasi(svc, NID_DERING)
                kunci.lepas()
                berbunyi = None
            if berbunyi and berbunyi['naik']:
                lama = time.time() - berbunyi['mulai']
                v0 = berbunyi['vol0']
                pengeras.volume(min(1.0, v0 + (1 - v0) * min(lama / 25, 1)))
            if berbunyi:
                # pengaman; mesin biasanya sudah menunda atau mencatat terlewat
                if time.time() - berbunyi["mulai"] > BATAS_BERBUNYI:
                    pengeras.henti()
                    getar.henti()

            # bangunkan perangkat untuk kejadian berikutnya: alarm terjadwal atau tundaan
            calon = [datetime.fromtimestamp(t['bunyi_pada']) for t in st.get('tertunda', [])]
            nb = scheduler.alarm_berikutnya(alarms, now)
            if nb:
                calon.append(nb[0])
            t = min(calon) if calon else None
            if t != jadwal_terakhir:
                au.jadwalkan_bangun(svc, t)
                jadwal_terakhir = t
            # notifikasi layanan (wajib ada selama layanan berjalan): isinya alarm berikutnya, bisa diketuk
            teks = ('Alarm berikutnya %s %s.' % (HARI[nb[0].weekday()], nb[0].strftime('%H:%M'))
                    if nb else 'Tidak ada alarm aktif.')
            if teks != teks_layanan:
                try:
                    au.notifikasi_layanan(svc, teks)
                    teks_layanan = teks
                except Exception as e:
                    log('notifikasi layanan', e)
        except Exception as e:
            log('kesalahan putaran', e)
        try:                     # detak jantung: aplikasi tahu layanan hidup & dering mana yang sedang diputar
            store.detak_layanan(berbunyi['id'] if berbunyi else None)
        except Exception as e:
            log('detak', e)
        time.sleep(jeda_tidur(st, berbunyi))


def jeda_tidur(st, berbunyi):
    """1 detik saat berdering; selain itu tidur sampai kejadian berikutnya (maks 20 detik, pas di pergantian menit)."""
    if berbunyi or st.get('dering'):
        return 1
    now = time.time()
    tepi = [t['bunyi_pada'] for t in st.get('tertunda', [])]
    c = st.get('cek_bangun')
    if c:
        tepi.append(c['pada'] + (mesin.JAWAB_CEK if c.get('ditanya') else 0))
    n = datetime.now()
    tepi.append(now + 60 - n.second + 1)
    return max(1, min(20, min(tepi) - now))


if __name__ == '__main__':
    main()
