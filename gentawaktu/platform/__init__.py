"""Jembatan platform: fitur perangkat (getar, suara bicara, sensor, layanan latar).

Aplikasi memanggil `ambil_jembatan()` dan tidak pernah memanggil API Android langsung,
sehingga kode yang sama berjalan di Android maupun desktop (Windows/macOS/Linux).
"""


def ambil_jembatan():
    try:
        from kivy.utils import platform
    except ImportError:
        platform = 'unknown'
    if platform == 'android':
        try:
            from .android import JembatanAndroid
            return JembatanAndroid()
        except Exception as e:  # jangan sampai aplikasi gagal dibuka karena satu fitur
            print('[genta] jembatan Android gagal, memakai mode dasar:', e)
    from .base import Jembatan
    return Jembatan()
