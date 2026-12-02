# Panduan Genta Waktu untuk Pemula

Panduan ini mengantar kamu dari nol sampai aplikasi terpasang di HP Android, lalu menjelaskan cara mempresentasikan kodenya. Ikuti urutannya. Tidak perlu memasang Android Studio.

| Bagian | Hasil | Waktu |
|---|---|---|
| A. Jalankan di laptop | Aplikasi tampil di jendela laptop | ±15 menit |
| B. Buat APK lewat GitHub | File `.apk` siap dipasang | ±10 menit kerja + 20–40 menit menunggu |
| C. Pasang di HP | Alarm berbunyi sungguhan | ±10 menit |
| D. Presentasi | Alur demo + cara menjelaskan kode | — |

---

## A. Menjalankan di laptop

### A1. Pasang Python (sekali saja)

1. Buka https://www.python.org/downloads/ dan unduh **Python 3.11** atau **3.12** (Kivy paling stabil di versi ini).
2. **Windows:** saat pemasangan, centang **"Add python.exe to PATH"** di layar pertama, lalu klik *Install Now*.
3. Cek: buka **Command Prompt** (Windows) atau **Terminal** (macOS/Linux), ketik:
   ```
   python --version
   ```
   Harus muncul `Python 3.11.x` atau `3.12.x`. Di macOS/Linux, kalau tidak muncul, pakai `python3` sebagai ganti `python` di semua perintah berikut.

### A2. Buka folder proyek

1. Ekstrak `genta-waktu.zip`, misalnya ke `Documents/genta-waktu`.
2. Di terminal, masuk ke folder itu:
   ```
   cd Documents/genta-waktu
   ```
   (Tips Windows: buka foldernya di File Explorer, klik kolom alamat, ketik `cmd`, lalu Enter. Terminal langsung terbuka di folder itu.)

### A3. Pasang Kivy dan jalankan

```
python -m venv .venv
```
Lalu aktifkan lingkungannya:
- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

Tanda berhasil: muncul `(.venv)` di awal baris terminal. Lanjutkan:
```
pip install -r requirements.txt
python main.py
```

Jendela Genta Waktu terbuka: layar muat, lalu perkenalan 3 langkah (Halo → pilih provinsi asal → izin). Di laptop, izin Android ditampilkan sebagai "Info"; itu normal.

> Lain kali cukup: masuk folder → aktifkan `.venv` → `python main.py`.

### A4. Jalankan uji otomatis (bagus untuk presentasi)

```
pip install -r requirements-dev.txt
python -m pytest -q
```
Hasil yang diharapkan: `123 passed`. Uji ini memeriksa mesin alarm (tunda, terlewat, antrean, dst.), aturan budaya, 38 provinsi, dan menekan setiap tombol di setiap layar.

### Kalau ada masalah

| Gejala | Solusi |
|---|---|
| `python` tidak dikenali | Pasang ulang Python dan centang "Add to PATH", atau pakai `py` (Windows) / `python3` (macOS). |
| `pip install` gagal di Kivy | Pastikan Python 3.11/3.12, lalu `python -m pip install --upgrade pip` dan ulangi. |
| Jendela hitam / galat OpenGL di Windows | Perbarui driver grafis, atau jalankan `set KIVY_GL_BACKEND=angle_sdl2` sebelum `python main.py`. |
| Mau mengulang perkenalan | Hapus folder data: `%APPDATA%\GentaWaktu` (Windows) atau `~/.local/share/genta-waktu` (Linux). |

---

## B. Membuat APK lewat GitHub (tanpa memasang apa pun)

Proyek ini sudah berisi resep build otomatis (`.github/workflows/build-apk.yml`). GitHub yang akan merakit APK di servernya.

### B1. Siapkan akun dan aplikasi

1. Daftar akun gratis di https://github.com.
2. Pasang **GitHub Desktop**: https://desktop.github.com, lalu masuk dengan akun tadi.
   *Kenapa bukan unggah lewat browser?* Proyek ini punya ±350 file, sedangkan unggah lewat browser dibatasi 100 file sekali unggah, dan folder `.github` (berawalan titik) sering tidak ikut terunggah.

### B2. Unggah proyek

1. Di GitHub Desktop: **File → Add local repository…** → pilih folder `genta-waktu`.
2. Muncul tulisan *"This directory does not appear to be a Git repository"* → klik **create a repository**, lalu **Create repository**.
3. Klik **Publish repository** (pojok kanan atas). Boleh centang *Keep this code private*. Klik **Publish**.

### B3. Jalankan build

1. Buka repositorimu di github.com → tab **Actions**.
2. Kalau diminta, klik **I understand my workflows, go ahead and enable them**.
3. Pilih **Build APK Genta Waktu** di kiri → **Run workflow** → **Run workflow** (tombol hijau).
4. Tunggu. Ada dua tahap: **uji** (±1 menit, menjalankan 123 uji) lalu **apk** (build pertama 20–40 menit; berikutnya lebih cepat karena tersimpan di cache).
5. Setelah tanda centang hijau, klik nama build-nya → gulir ke bawah ke **Artifacts** → unduh **genta-waktu-apk** (berupa `.zip`).
6. Ekstrak zip itu. Isinya `gentawaktu-3.0.0-…-debug.apk`.

> Setiap kali kamu mengubah kode: di GitHub Desktop isi kolom *Summary*, klik **Commit to main**, lalu **Push origin**. Build baru berjalan otomatis.

**Kalau build gagal (silang merah):** klik build-nya → klik tahap yang merah → baca baris merah terakhir. Penyebab tersering adalah gangguan unduhan sementara; klik **Re-run all jobs** dulu sebelum mengubah apa pun.

---

## C. Memasang di HP Android

1. Kirim file `.apk` ke HP (kabel USB, Google Drive, atau WhatsApp ke diri sendiri).
2. Ketuk file APK di HP. Android akan bertanya soal **"Pasang aplikasi tidak dikenal"** → **Setelan** → izinkan untuk aplikasi yang kamu pakai membuka file (mis. File Manager/Drive) → kembali → **Pasang**.
3. Kalau muncul **Play Protect**, pilih **Pasang saja / Install anyway**. (APK debug buatan sendiri memang tidak ditandatangani Play Store.)
4. Buka Genta Waktu, ikuti perkenalan, dan di langkah 3 ketuk **Izinkan** pada semua baris:
   - **Notifikasi**: supaya alarm dan pengingat bisa tampil.
   - **Alarm tepat waktu**: Android membuka setelan *Alarm & pengingat*; nyalakan untuk Genta Waktu.
   - **Tampil di layar kunci**: supaya layar dering muncul walau HP terkunci.
   - **Optimasi baterai** → pilih **Tidak dibatasi / Unrestricted**.
   - **Volume alarm**: pastikan volume *Alarm* di HP tidak nol.
5. **HP Xiaomi, Oppo, Vivo, Realme, Infinix:** buka *Setelan → Aplikasi → Genta Waktu* lalu nyalakan **Mulai otomatis / Autostart**. Merek ini suka mematikan aplikasi di latar.
6. Uji: buat alarm 2 menit dari sekarang, kunci HP, tunggu. Atau buka alarm lalu ketuk **Uji alarm sekarang**.

Semua status izin bisa dicek kapan saja di **⚙ Pengaturan → Siap berbunyi?** (baris merah = belum diizinkan, ketuk untuk memperbaiki).

> Setelah HP dinyalakan ulang, buka aplikasi sekali agar jadwal alarm terpasang lagi (lihat README, bagian keterbatasan).

---

## D. Presentasi

### D1. Peta kode (tunjukkan ini dulu)

Kodenya dibagi tiga lapis. Inilah kalimat kuncinya: **logika tidak tahu soal tampilan.**

```
gentawaktu/
├── core/        ← OTAK: Python murni, tanpa Kivy. Bisa diuji tanpa layar.
│   ├── mesin.py        aturan alarm: tunda, tunda otomatis, terlewat, antrean, cek bangun
│   ├── controller.py   penghubung: simpan/ubah alarm, pengaturan, sesi dering
│   ├── provinsi.py     38 provinsi: topi, sapaan, nada
│   └── data/*.json     isi budaya & provinsi (bisa diedit tanpa menyentuh kode)
├── ui/          ← WAJAH: satu file per kelompok halaman (tab_alarm.py, ubah_alarm.py, pengaturan.py, …),
│                 dering.py (alarm berbunyi), tantangan.py, kenalan.py. Daftar isinya: layar.py
└── platform/    ← TANGAN: fitur khusus HP (getar, notifikasi, alarm sistem)
service/main.py  ← PENJAGA: layanan latar yang tetap jalan saat aplikasi ditutup
```

Kenapa dibagi begitu? `core/mesin.py` dipakai bersama oleh aplikasi **dan** layanan latar, jadi aturan alarm cuma ditulis sekali. Karena tidak bergantung pada Kivy, mesinnya bisa diuji otomatis (`tests/test_mesin.py`).

### D2. Alur demo yang disarankan (±5 menit)

1. **Buka aplikasi** → layar muat → perkenalan → pilih provinsi asal (mis. Sulawesi Selatan). Tunjukkan Si Genta berganti songkok recca.
2. **Tab Alarm**: rumah adat provinsi muncul di pemandangan; langit berubah pagi/siang/malam. **Ketuk Si Genta** di kartu: dia bergoyang dan bicara; wajahnya mengikuti kebiasaan bangunmu.
3. **Tambah alarm** → nada sudah otomatis nada daerah provinsi asal. Buka **Nada**: 38 nada daerah per pulau, Si Genta bertopi beda-beda.
4. **Matikan** → pilih tantangan, mis. *Ketik pepatah*. Tunjukkan bahwa kuis budaya **tidak pernah** masuk mode acak.
5. **Uji alarm sekarang** → layar dering → **Tunda** (jatah berkurang ●●○) → **Matikan** → selesaikan tantangan → **Selamat Pagi** dengan sapaan bahasa daerah + kartu FYI budaya.
6. **Tab Budaya**: 53 materi, cari, buka detail. Tegaskan: membaca budaya tidak pernah memicu alarm.
7. Tutup dengan `python -m pytest -q` → **123 passed**.

### D3. Pertanyaan yang mungkin muncul

**"Aplikasinya bisa online tidak? (seperti absensi kampus)"**
Genta Waktu sengaja dibuat **offline-first**. Alasannya: alarm harus tetap berbunyi saat tidak ada sinyal, kuota habis, atau mode pesawat; alarm yang bergantung pada server justru berisiko gagal membangunkan. Semua data (alarm, pengaturan, riwayat) disimpan di HP dalam file JSON (`core/storage.py`). Berbeda dengan absensi, aplikasi alarm tidak perlu membuktikan kehadiran ke pihak lain.
Kalau ingin dikembangkan, fitur online yang masuk akal adalah **sinkronisasi cadangan** (mis. Firebase/Supabase) untuk memindahkan alarm ke HP baru atau mengunduh materi budaya baru. Karena logika ada di `core/`, fitur itu cukup ditambahkan sebagai modul baru tanpa mengubah mesin alarm. Sebutkan ini sebagai *pengembangan selanjutnya*.

**"Kenapa Python, bukan Kotlin/Java?"**
Kivy memungkinkan satu kode Python berjalan di Android dan desktop. Bagian yang benar-benar butuh Android (alarm sistem, notifikasi layar penuh) dipanggil lewat `pyjnius` di `platform/android.py`.

**"Bagaimana alarm tetap bunyi walau aplikasi ditutup?"**
Dua lapis: `setAlarmClock` milik Android membangunkan HP tepat waktu, dan layanan latar (`service/main.py`) memutar nada serta menampilkan notifikasi layar penuh. Penjelasan lengkap ada di README bagian *Cara alarm bekerja di Android*.

**"Data budayanya dari mana?"**
Tunjukkan `provinsi.json` (kolom `sumber`) dan README bagian *Konten budaya & sumber*. Akui dengan jujur: sapaan lima provinsi ditandai belum pasti dan perlu dicek penutur asli.

**"Aplikasi dan layanan latar menulis file yang sama, apa tidak bentrok?"**
Tidak, karena ada **kunci file** (`core/storage.py`, `Store.kunci`). Sebelum membaca–mengubah–menyimpan, program memegang kunci; program lain menunggu. Tanpa kunci, alarm yang sudah dimatikan bisa "hidup lagi". Buktinya ada di `tests/test_inti.py`: tanpa kunci ada perubahan yang hilang, dengan kunci 400 dari 400 tercatat.

**"Bagaimana kalau dua alarm berbunyi bersamaan?"**
Masuk antrean dan berbunyi bergantian (skenario S6 di `docs/RISET.md`, diuji di `tests/test_mesin.py`).

### D4. Bahan laporan & PPT

- Tangkapan layar siap pakai: `docs/tangkapan/` (buat ulang dengan `python tools/tangkapan_web.py`).
- Alasan desain dan warna: `docs/DESAIN.md`.
- Riset fitur, skenario alarm S1–S10, dan sumber: `docs/RISET.md`.
- Versi web untuk demo cadangan bila HP bermasalah: buka `web/genta-waktu.html` di Chrome (tidak perlu internet). Sebut sebagai **prototipe desain**: beberapa fitur terbaru (Si Genta teman bangun, atur jatah darurat) hanya ada di APK.
