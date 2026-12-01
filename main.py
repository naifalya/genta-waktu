"""Titik masuk Genta Waktu (dipakai Buildozer untuk APK, dan untuk menjalankan di desktop).

Desktop:  python main.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Di laptop: jendela berbentuk HP (tegak). Di Android ukuran layar diatur sistem.
if 'ANDROID_ARGUMENT' not in os.environ:
    from kivy.config import Config  # noqa: E402
    Config.set('graphics', 'width', os.environ.get('GENTA_LEBAR', '360'))
    Config.set('graphics', 'height', os.environ.get('GENTA_TINGGI', '660'))

from gentawaktu.app import GentaWaktuApp  # noqa: E402

if __name__ == '__main__':
    GentaWaktuApp().run()
