"""Penyimpanan JSON yang aman (tulis atomik) dan lokasi data lintas perangkat."""
import json
import os
import sys
import tempfile
import threading
import time
from contextlib import contextmanager

NAMA_DATA = 'genta-waktu.json'
NAMA_STATUS = 'status-dering.json'
NAMA_LAYANAN = 'detak-layanan.json'   # ditulis HANYA oleh layanan latar (tidak berebut dengan aplikasi)
BATAS_DETAK = 25                       # layanan tidur paling lama 20 detik; lebih dari ini = dibekukan


def folder_data():
    """Folder data privat aplikasi.

    - Android: ANDROID_PRIVATE (sama untuk aplikasi dan layanan latar).
    - Desktop: ~/.local/share/genta-waktu (Linux), %APPDATA%\\GentaWaktu (Windows),
      ~/Library/Application Support/GentaWaktu (macOS).
    - Dapat ditimpa dengan variabel lingkungan GENTA_DATA_DIR (berguna untuk pengujian).
    """
    p = os.environ.get('GENTA_DATA_DIR') or os.environ.get('ANDROID_PRIVATE')
    if not p:
        if sys.platform.startswith('win'):
            p = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'GentaWaktu')
        elif sys.platform == 'darwin':
            p = os.path.expanduser('~/Library/Application Support/GentaWaktu')
        else:
            p = os.path.join(os.environ.get('XDG_DATA_HOME', os.path.expanduser('~/.local/share')), 'genta-waktu')
    os.makedirs(p, exist_ok=True)
    return p


def baca_json(path, default):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def tulis_json(path, data):
    d = os.path.dirname(path) or '.'
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.tmp-', suffix='.json')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


class Store:
    """Data pengguna (alarm, agenda, adaptif, jatah darurat) + status dering bersama."""

    def __init__(self, folder=None):
        self.folder = folder or folder_data()
        os.makedirs(self.folder, exist_ok=True)   # berkas kunci dibuat di sini sebelum data pertama ditulis
        self.path = os.path.join(self.folder, NAMA_DATA)
        self.status_path = os.path.join(self.folder, NAMA_STATUS)
        self._mtime = None                 # waktu ubah berkas data saat terakhir dibaca/ditulis proses ini
        self._lokal = threading.local()

    @contextmanager
    def kunci(self):
        """Kunci antar-proses untuk "baca, ubah, simpan" berkas data & status.

        Aplikasi dan layanan latar menulis berkas yang sama. Tanpa kunci, yang satu bisa menyimpan versi
        lama dan menimpa perubahan yang lain (mis. dering yang sudah dimatikan hidup lagi).
        Boleh bersarang di proses yang sama.
        """
        n = getattr(self._lokal, 'n', 0)
        if n:                               # sudah memegang kunci (pemanggilan bersarang)
            self._lokal.n = n + 1
            try:
                yield
            finally:
                self._lokal.n = n
            return
        try:
            import fcntl
        except ImportError:                 # shortcut: Windows tanpa fcntl tidak dikunci; desktop hanya 1 proses
            fcntl = None
        with open(os.path.join(self.folder, '.kunci'), 'a') as f:
            if fcntl:
                fcntl.flock(f, fcntl.LOCK_EX)
            self._lokal.n = 1
            try:
                yield
            finally:
                self._lokal.n = 0
                if fcntl:
                    fcntl.flock(f, fcntl.LOCK_UN)

    def _waktu_ubah(self):
        try:
            return os.stat(self.path).st_mtime_ns
        except OSError:
            return None

    def muat(self):
        self._mtime = self._waktu_ubah()
        return baca_json(self.path, None)

    def simpan(self, data):
        with self.kunci():
            tulis_json(self.path, data)
            self._mtime = self._waktu_ubah()

    def diubah_luar(self):
        """True bila berkas data diubah proses lain sejak terakhir kita baca/tulis."""
        return self._waktu_ubah() != self._mtime

    def status(self):
        return baca_json(self.status_path, {}) or {}

    def simpan_status(self, st):
        tulis_json(self.status_path, st)

    # ---------- detak jantung layanan latar ----------
    def detak_layanan(self, bunyi=None):
        """Dipanggil layanan setiap putaran. bunyi = identitas dering yang SEDANG diputar layanan (atau None)."""
        tulis_json(os.path.join(self.folder, NAMA_LAYANAN), {'detak': time.time(), 'bunyi': bunyi})

    def layanan(self):
        """(hidup, bunyi): hidup = layanan berdetak dalam BATAS_DETAK detik terakhir."""
        d = baca_json(os.path.join(self.folder, NAMA_LAYANAN), {}) or {}
        hidup = time.time() - float(d.get('detak') or 0) < BATAS_DETAK
        return hidup, (d.get('bunyi') if hidup else None)
