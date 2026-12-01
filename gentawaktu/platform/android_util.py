"""Utilitas Android yang dipakai bersama oleh aplikasi dan layanan latar (via pyjnius)."""
import time

from jnius import autoclass

PAKET = 'id.genta.gentawaktu'
Context = autoclass('android.content.Context')
Intent = autoclass('android.content.Intent')
PendingIntent = autoclass('android.app.PendingIntent')
PythonActivity = autoclass('org.kivy.android.PythonActivity')
SDK = autoclass('android.os.Build$VERSION').SDK_INT


def _flag():
    return PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE


def intent_aplikasi(ctx, aksi='.BUKA'):
    it = Intent(ctx, PythonActivity)
    it.setAction(PAKET + aksi)
    it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP)
    return it


def jadwalkan_bangun(ctx, waktu):
    """Pasang jam alarm sistem (setAlarmClock): membangunkan perangkat & membuka aplikasi tepat waktu.

    setAlarmClock adalah jenis alarm paling andal di Android: tetap berjalan dalam mode Doze
    dan menampilkan ikon jam alarm di bilah status. Panggil dengan waktu=None untuk membatalkan.
    """
    am = ctx.getSystemService(Context.ALARM_SERVICE)
    pi = PendingIntent.getActivity(ctx, 7001, intent_aplikasi(ctx, '.ALARM'), _flag())
    if waktu is None:
        am.cancel(pi)
        return
    ms = int(time.mktime(waktu.timetuple()) * 1000)
    Info = autoclass('android.app.AlarmManager$AlarmClockInfo')
    am.setAlarmClock(Info(ms, pi), pi)


def notifikasi_layar_penuh(ctx, nid, judul, isi, kanal='genta_dering'):
    """Notifikasi prioritas tinggi + full-screen intent agar layar alarm muncul walau HP terkunci."""
    NotificationManager = autoclass('android.app.NotificationManager')
    NotificationChannel = autoclass('android.app.NotificationChannel')
    Builder = autoclass('android.app.Notification$Builder')
    Notification = autoclass('android.app.Notification')
    nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE)
    ch = NotificationChannel(kanal, 'Alarm berdering', NotificationManager.IMPORTANCE_HIGH)
    ch.setSound(None, None)               # suara diputar sendiri dengan atribut ALARM
    ch.enableVibration(False)
    nm.createNotificationChannel(ch)
    pi = PendingIntent.getActivity(ctx, 7002, intent_aplikasi(ctx, '.DERING'), _flag())
    b = Builder(ctx, kanal)
    b.setSmallIcon(ctx.getApplicationInfo().icon)
    b.setContentTitle(judul)
    b.setContentText(isi)
    b.setCategory(Notification.CATEGORY_ALARM)
    b.setOngoing(True)
    b.setContentIntent(pi)
    b.setFullScreenIntent(pi, True)
    nm.notify(nid, b.build())


KANAL = {
    'genta_agenda': ('Pengingat agenda', 'HIGH'),
    'genta_info': ('Alarm: mendatang, ditunda, terlewat', 'DEFAULT'),
    'genta_cek': ('Cek bangun', 'HIGH'),
}


def notifikasi_biasa(ctx, nid, judul, isi, kanal='genta_agenda', tetap=False, aksi='.BUKA'):
    """Notifikasi biasa. tetap=True: tidak hilang saat diketuk/diusap (dipakai untuk alarm terlewat sampai dilihat).
    Mengetuk notifikasi membuka aplikasi; tombol aksinya (Lewati sekali, Ya aku bangun) ada di dalam aplikasi."""
    NotificationManager = autoclass('android.app.NotificationManager')
    NotificationChannel = autoclass('android.app.NotificationChannel')
    Builder = autoclass('android.app.Notification$Builder')
    BigText = autoclass('android.app.Notification$BigTextStyle')
    nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE)
    nama, penting = KANAL.get(kanal, KANAL['genta_info'])
    nm.createNotificationChannel(NotificationChannel(kanal, nama, getattr(NotificationManager, 'IMPORTANCE_' + penting)))
    pi = PendingIntent.getActivity(ctx, 7003 + nid % 97, intent_aplikasi(ctx, aksi), _flag())
    b = Builder(ctx, kanal)
    b.setSmallIcon(ctx.getApplicationInfo().icon)
    b.setContentTitle(judul)
    b.setContentText(isi)
    b.setStyle(BigText().bigText(isi))
    b.setAutoCancel(not tetap)
    b.setOngoing(tetap)
    b.setContentIntent(pi)
    nm.notify(nid, b.build())


def batal_notifikasi(ctx, nid):
    ctx.getSystemService(Context.NOTIFICATION_SERVICE).cancel(nid)
