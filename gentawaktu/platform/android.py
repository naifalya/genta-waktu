"""Implementasi Android memakai pyjnius dan plyer.

Setiap panggilan dibungkus try/except: perbedaan versi Android tidak boleh membuat aplikasi tertutup.
"""
from jnius import autoclass

from .base import Jembatan

PAKET = 'id.genta.gentawaktu'
KELAS_LAYANAN = PAKET + '.ServiceGenta'

PythonActivity = autoclass('org.kivy.android.PythonActivity')
Context = autoclass('android.content.Context')
Intent = autoclass('android.content.Intent')
Build = autoclass('android.os.Build$VERSION')


def _log(*a):
    print('[genta]', *a)


class JembatanAndroid(Jembatan):
    nama = 'android'

    def __init__(self):
        # Di APK, suara alarm sungguhan SELALU dipegang layanan latar (service/main.py). Ditandai aktif sejak
        # awal supaya aplikasi tidak ikut memutar suara sendiri (dulu: dering dobel bila layar dering muncul
        # sebelum layanan sempat dinyalakan). Bila layanan gagal dimulai, mulai_layanan() menurunkannya.
        self.layanan_aktif = True
        self.act = PythonActivity.mActivity
        self.sdk = Build.SDK_INT
        self._tts = None
        self._sensor = False
        try:
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            self._tts = TextToSpeech(self.act, None)
        except Exception as e:
            _log('TTS tidak tersedia', e)

    # ---------- izin ----------
    def minta_izin(self):
        try:
            from android.permissions import request_permissions
            izin = ['android.permission.VIBRATE']
            if self.sdk >= 33:
                izin.append('android.permission.POST_NOTIFICATIONS')
            request_permissions(izin)
        except Exception as e:
            _log('izin', e)
        if 31 <= self.sdk < 33:   # API 33+ memakai USE_EXACT_ALARM (otomatis untuk aplikasi alarm)
            try:
                am = self.act.getSystemService(Context.ALARM_SERVICE)
                if not am.canScheduleExactAlarms():
                    Settings = autoclass('android.provider.Settings')
                    self.act.startActivity(Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM))
            except Exception as e:
                _log('izin alarm tepat', e)

    # ---------- getar ----------
    def getar(self, pola=(0.6, 0.2, 0.6)):
        try:
            from plyer import vibrator
            vibrator.pattern([0] + list(pola))
        except Exception as e:
            _log('getar', e)

    def henti_getar(self):
        try:
            from plyer import vibrator
            vibrator.cancel()
        except Exception:
            pass

    # ---------- suara bicara (Bahasa Indonesia) ----------
    def bicara(self, teks):
        if not self._tts:
            return
        try:
            Locale = autoclass('java.util.Locale')
            self._tts.setLanguage(Locale('id', 'ID'))
            self._tts.setSpeechRate(0.95)
            self._tts.speak(teks, 0, None, 'genta')    # 0 = QUEUE_FLUSH
        except Exception as e:
            _log('tts', e)

    def henti_bicara(self):
        try:
            if self._tts:
                self._tts.stop()
        except Exception:
            pass

    def notifikasi(self, judul, isi, kanal='genta_agenda'):
        """Notifikasi sistem (tampil di luar aplikasi, bisa diketuk untuk membuka aplikasi).

        Memakai NotificationManager langsung (android_util), bukan plyer: plyer memakai kanal tanpa prioritas
        dan sering tidak muncul di Android 13+.
        """
        try:
            from .android_util import notifikasi_biasa
            self._nid = getattr(self, '_nid', 5000) % 5100 + 1
            notifikasi_biasa(self.act, self._nid, judul, isi, kanal=kanal)
        except Exception as e:
            _log('notifikasi', e)

    # ---------- sensor gerak ----------
    def akselerometer_mulai(self):
        try:
            from plyer import accelerometer
            accelerometer.enable()
            self._sensor = True
        except Exception as e:
            _log('sensor', e)
            self._sensor = False
        return self._sensor

    def akselerometer(self):
        if not self._sensor:
            return None
        try:
            from plyer import accelerometer
            v = accelerometer.acceleration
            if v and v[0] is not None:
                return v
        except Exception:
            pass
        return None

    def akselerometer_henti(self):
        if self._sensor:
            try:
                from plyer import accelerometer
                accelerometer.disable()
            except Exception:
                pass
        self._sensor = False

    # ---------- layar saat berdering ----------
    def mode_dering(self, aktif):
        try:
            from android.runnable import run_on_ui_thread
        except Exception:
            return

        @run_on_ui_thread
        def atur():
            try:
                WM = autoclass('android.view.WindowManager$LayoutParams')
                flags = (WM.FLAG_KEEP_SCREEN_ON | WM.FLAG_SHOW_WHEN_LOCKED |
                         WM.FLAG_TURN_SCREEN_ON | WM.FLAG_DISMISS_KEYGUARD)
                w = self.act.getWindow()
                if aktif:
                    w.addFlags(flags)
                else:
                    w.clearFlags(flags)
                if self.sdk >= 27:
                    self.act.setShowWhenLocked(bool(aktif))
                    self.act.setTurnScreenOn(bool(aktif))
            except Exception as e:
                _log('mode dering', e)
        atur()

    # ---------- layanan latar & jadwal bangun ----------
    def mulai_layanan(self):
        try:
            autoclass(KELAS_LAYANAN).start(self.act, '')
            self.layanan_aktif = True
        except Exception as e:
            _log('layanan gagal dimulai', e)
            self.layanan_aktif = False
        return self.layanan_aktif

    def jadwalkan_bangun(self, waktu):
        try:
            from .android_util import jadwalkan_bangun
            jadwalkan_bangun(self.act, waktu)
        except Exception as e:
            _log('jadwal bangun', e)

    # ---------- pemeriksaan keandalan ----------
    def periksa_keandalan(self):
        out = []

        def cek(kunci, judul, fungsi, ket_no):
            try:
                ok = fungsi()
            except Exception as e:
                _log('keandalan', kunci, e)
                return
            if ok is None:
                return
            out.append((kunci, judul, 'ok' if ok else 'no', 'Siap' if ok else ket_no))

        act, sdk = self.act, self.sdk
        cek('notifikasi', 'Notifikasi',
            lambda: act.getSystemService(Context.NOTIFICATION_SERVICE).areNotificationsEnabled() if sdk >= 24 else True,
            'Mati: alarm terlewat tidak akan terlihat')
        cek('alarm_tepat', 'Alarm tepat waktu',
            lambda: act.getSystemService(Context.ALARM_SERVICE).canScheduleExactAlarms() if sdk >= 31 else True,
            'Ditolak: alarm bisa terlambat')
        cek('layar_penuh', 'Tampil di layar kunci',
            lambda: act.getSystemService(Context.NOTIFICATION_SERVICE).canUseFullScreenIntent() if sdk >= 34 else True,
            'Ditolak: alarm hanya muncul sebagai notifikasi')
        cek('baterai', 'Optimasi baterai',
            lambda: act.getSystemService(Context.POWER_SERVICE).isIgnoringBatteryOptimizations(PAKET),
            'Aktif: sistem bisa menghentikan alarm')

        def volume():
            am = act.getSystemService(Context.AUDIO_SERVICE)
            return am.getStreamVolume(autoclass('android.media.AudioManager').STREAM_ALARM) > 0
        cek('volume', 'Volume alarm', volume, 'Nol: alarm tidak bersuara')
        return out

    def buka_pengaturan(self, kunci):
        try:
            Settings = autoclass('android.provider.Settings')
            Uri = autoclass('android.net.Uri')
            paket = Uri.parse('package:' + PAKET)
            if kunci == 'notifikasi':
                it = Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                it.putExtra(Settings.EXTRA_APP_PACKAGE, PAKET)
            elif kunci == 'alarm_tepat':
                it = Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, paket)
            elif kunci == 'layar_penuh':
                it = Intent('android.settings.MANAGE_APP_USE_FULL_SCREEN_INTENT', paket)
            elif kunci == 'baterai':
                it = Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)
            elif kunci == 'volume':
                it = Intent(Settings.ACTION_SOUND_SETTINGS)
            else:
                return
            self.act.startActivity(it)
        except Exception as e:
            # HP tertentu (mis. Realme/ColorOS) tidak punya halaman khusus itu: buka halaman info aplikasi saja
            _log('buka pengaturan', kunci, e)
            try:
                self.act.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, paket))
            except Exception as e2:
                _log('buka info aplikasi', e2)

    def buka_url(self, url):
        try:
            Uri = autoclass('android.net.Uri')
            it = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            self.act.startActivity(it)
        except Exception as e:
            _log('buka url', e)
            super().buka_url(url)
