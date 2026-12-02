"""Jembatan dasar (desktop). Setiap fitur punya cadangan yang aman jika tidak tersedia."""
import webbrowser


class Jembatan:
    nama = 'desktop'
    #: True jika layanan latar yang memutar suara alarm sedang berjalan (khusus Android)
    layanan_aktif = False

    def minta_izin(self):
        pass

    def getar(self, pola=(0.6, 0.2, 0.6)):
        pass

    def henti_getar(self):
        pass

    def bicara(self, teks):
        try:
            from plyer import tts
            tts.speak(teks)
        except Exception:
            pass

    def henti_bicara(self):
        pass

    def notifikasi(self, judul, isi, kanal=None):
        try:
            from plyer import notification
            notification.notify(title=judul, message=isi, app_name='Genta Waktu', timeout=8)
        except Exception:
            pass

    # Sensor gerak: kembalikan (x, y, z) m/s² atau None jika tidak ada
    def akselerometer_mulai(self):
        return False

    def akselerometer(self):
        return None

    def akselerometer_henti(self):
        pass

    def mode_dering(self, aktif):
        """Nyalakan layar & tampilkan di atas layar kunci saat alarm berbunyi."""

    def mulai_layanan(self):
        return False

    def jadwalkan_bangun(self, waktu):
        """Jadwalkan perangkat bangun pada `waktu` (datetime) atau batalkan jika None."""

    def buka_url(self, url):
        webbrowser.open(url)

    # ---------- pemeriksaan keandalan (S9, docs/RISET.md) ----------
    def periksa_keandalan(self):
        """Daftar (kunci, judul, status, keterangan). status: 'ok' | 'no' | 'info'.

        Butir berstatus 'no' bisa diperbaiki lewat buka_pengaturan(kunci)."""
        return [('desktop', 'Versi desktop', 'info', 'Alarm hanya berbunyi selama aplikasi terbuka')]

    def buka_pengaturan(self, kunci):
        """Buka layar pengaturan sistem untuk memperbaiki butir keandalan."""
