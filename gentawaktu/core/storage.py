"""Penyimpanan JSON yang aman (tulis atomik) dan lokasi data lintas perangkat."""
import json
import os
import sys
import tempfile
import time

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
        self.path = os.path.join(self.folder, NAMA_DATA)
        self.status_path = os.path.join(self.folder, NAMA_STATUS)

    def muat(self):
        return baca_json(self.path, None)

    def simpan(self, data):
        tulis_json(self.path, data)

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
