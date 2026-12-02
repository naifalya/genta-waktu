[app]

# Identitas aplikasi
title = Genta Waktu
package.name = gentawaktu
package.domain = id.genta
version = 3.0.0

# Sumber yang dibundel ke APK
source.dir = .
source.include_exts = py,png,jpg,ogg,wav,otf,ttf,json
source.exclude_dirs = tests,tools,web,bin,.buildozer,.github,LICENSES,__pycache__,java
source.exclude_patterns = README.md,requirements*.txt,pytest.ini

# Python + pustaka. 'android' menyediakan android.permissions & android.runnable
requirements = python3,kivy,plyer==2.1.0,pyjnius,android

# Tampilan
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/gentawaktu/assets/images/icon.png
presplash.filename = %(source.dir)s/gentawaktu/assets/images/presplash.png
android.presplash_color = #2C46A8

# Layanan latar: mendeteksi & membunyikan alarm walau aplikasi ditutup
services = Genta:service/main.py:foreground:sticky

# Izin
# - USE_EXACT_ALARM  : Android 13+ (aplikasi jam alarm), otomatis diberikan
# - SCHEDULE_EXACT_ALARM : Android 12 (API 31-32)
# - USE_FULL_SCREEN_INTENT : layar alarm muncul di atas layar kunci
android.permissions = VIBRATE, WAKE_LOCK, FOREGROUND_SERVICE, POST_NOTIFICATIONS, USE_FULL_SCREEN_INTENT, USE_EXACT_ALARM, (name=android.permission.SCHEDULE_EXACT_ALARM;maxSdkVersion=32)

# Target API 33 (Android 13). Lihat README bagian "Target Android 14" sebelum menaikkannya.
android.api = 33
android.minapi = 26
android.accept_sdk_license = True
android.archs = arm64-v8a

# Kunci versi toolchain agar build stabil (lihat .github/workflows/build-apk.yml)
p4a.branch = v2024.01.21
android.ndk = 25b

# Activity sendiri (java/): tampil di atas layar kunci saat alarm berbunyi
android.add_src = java
android.entrypoint = id.genta.gentawaktu.GentaActivity
# Keduanya wajib dipakai bersama untuk Activity sendiri (lihat default.spec Buildozer)
android.activity_class_name = id.genta.gentawaktu.GentaActivity
android.allow_backup = True
android.debug_artifact = apk
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
