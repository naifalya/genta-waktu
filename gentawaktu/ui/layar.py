"""Daftar isi layar Genta Waktu. Isinya ada di file per kelompok halaman:

  halaman.py     dasar bersama: kelas Halaman, teks bantu (hari, hitung mundur, alasan terlewat)
  tab_alarm.py   Tab Alarm: pemandangan + rumah adat, kartu "Bangun dalam" + Si Genta, daftar alarm
  tab_ingat.py   Tab Pengingat + Ubah pengingat
  tab_budaya.py  Tab Budaya (bacaan saja, tidak pernah memicu alarm): kategori, daftar, detail
  ubah_alarm.py  Ubah alarm + Bangunkan ulang (tunda), Cara mematikan, Nada
  pengaturan.py  Pengaturan, Provinsi asal, Tentang, Riwayat alarm
  nav.py         bilah tab bawah

Layar saat alarm berbunyi dan Selamat Pagi ada di dering.py; perkenalan di kenalan.py.
"""
from .halaman import KIC, Halaman, dalam, teks_alasan  # noqa: F401
from .nav import NavBawah  # noqa: F401
from .pengaturan import Pengaturan, PilihProvinsi, Tentang, Terlewat  # noqa: F401
from .tab_alarm import Gelembung, Lencana, TabAlarm  # noqa: F401
from .tab_budaya import Detail, Kategori, TabBudaya  # noqa: F401
from .tab_ingat import TabIngat, UbahIngat  # noqa: F401
from .ubah_alarm import BangunkanUlang, CaraMematikan, Nada, UbahAlarm  # noqa: F401
