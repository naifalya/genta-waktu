# Genta Waktu

Aplikasi **alarm** Android berbasis **Python (Kivy)**. Alarm hanya bisa dimatikan setelah tantangan bangun selesai. Desainnya **"Pewarna Alam Ceria"**: maskot **Si Genta** yang memakai penutup kepala adat **38 provinsi** sesuai nada alarm (mis. meukeutop Aceh, blangkon Jawa, udeng Bali, songkok recca Bugis, mahkota bulu Papua), tombol tebal yang memantul, dan warna dari pewarna alam tenun dan batik (nila, kunyit, mengkudu, soga di atas kain mori) dengan aturan *satu warna = satu fungsi*.

Struktur aplikasinya punya tiga tab: **Alarm · Pengingat · Budaya**, halaman bertumpuk yang ditutup dengan tombol Kembali, serta layar penuh **Dering** dan **Selamat Pagi**. Fungsi utamanya alarm; budaya hadir lewat Si Genta dan sebagai *FYI*: Pengguna memilih **provinsi asal**; topi Si Genta, sapaan pagi, rumah adat di pemandangan kepala tab Alarm, dan nada alarm baru ikut provinsi itu. Setelah kamu bangun, Si Genta menyapa dalam bahasa daerah lalu menampilkan satu kartu budaya. Lihat `docs/DESAIN.md` dan riset fitur di `docs/RISET.md`.

![Ringkasan tampilan](docs/tangkapan/ringkasan.png)

Kode yang sama berjalan di **Android (APK)** dan di **desktop** (Windows, macOS, Linux), jadi tidak bergantung pada satu perangkat atau tab browser.

## Fitur

- **Alarm** berulang per hari atau sekali saja. Pilihannya: 48 nada (**38 nada daerah**, satu per provinsi, dikelompokkan per pulau, dan 10 nada sintetis), volume yang naik bertahap, getar, dan keterangan yang dibacakan dalam bahasa Indonesia.
- **Perilaku alarm yang lengkap** (skenario S1–S10 di `docs/RISET.md`):
  - **Tunda** dengan jeda 3/5/10/15 menit dan jatah 0–5 kali per alarm (bawaan 5 menit × 3). Jatah habis = hanya Matikan.
  - **Tidak ada respons**: setelah *bunyi paling lama* (1/3/5/10 menit) alarm ditunda otomatis dan muncul notifikasi "berbunyi lagi pukul 06:10 (2 dari 3)".
  - **Terlewat**: setelah bangunkan ulang terakhir, alarm berhenti, muncul notifikasi menetap, spanduk di tab Alarm, dan riwayat 7 hari. Jadwal yang lewat saat HP mati atau saat aplikasi dibekukan penghemat baterai juga dicatat ("tidak sempat berbunyi"), dan penyebabnya dibedakan lewat ID nyala HP. Riwayat (termasuk kebiasaan bangun minggu ini) bisa dibuka kapan saja di **Pengaturan → Riwayat alarm** atau dengan mengetuk lencana "Bangun bareng N hari".
  - **Alarm mendatang** (bawaan 30 menit sebelumnya) dengan **Lewati sekali**; jadwal berulang tetap aktif.
  - **Antrean** bila dua alarm berbunyi bersamaan, dan **Cek bangun** opsional ("Masih bangun?" lalu berdering lagi bila tidak dijawab).
  - **Pemeriksaan keandalan**: izin notifikasi, alarm tepat waktu, layar penuh, optimasi baterai, dan volume alarm.
- **Tantangan Umum** (bisa dipilih manual atau lewat *mode acak*): goyang HP, soal matematika, ketuk cepat, ketik pepatah, dan ingat urutan nada & warna.
- **Tantangan Budaya Nusantara** (opsional, *hanya* lewat pilihan manual): kuis 8 kategori budaya.
- **Kesulitan adaptif**: tingkat naik atau turun satu langkah sesuai hasil. Riwayat tantangan umum dan budaya disimpan terpisah.
- **Mode darurat**: tersedia sejak alarm mulai berbunyi (mis. atasan menelepon). Tahan tombol 2 detik, alarm langsung mati tanpa tantangan. Jatahnya bisa diatur di Pengaturan (1, 2, 3, atau 5 kali per 7 hari; bawaan 2). Bila jatah habis, aplikasi mengingatkan saat dibuka dan saat mengatur alarm.
- **Agenda** dengan pengingat berulang sampai dikonfirmasi, beserta saran nada otomatis dari isi acaranya.
- **Si Genta teman bangun**: wajah Si Genta di kartu alarm mengikuti kebiasaan bangunmu (tidur, ngantuk, senang, ceria), dengan lencana "Bangun bareng N hari". Ketuk Si Genta: dia bergoyang dan mengucapkan satu kalimat pendek. Selamat Pagi menampilkan hari ke-N + titik minggu ini, dan taburan tumpal pada hari ke-3, 7, 14, 30. Tanpa tugas tambahan dan tanpa hukuman: terlewat hanya membuatnya ngantuk (`core/teman.py`).
- **38 provinsi**: pilih provinsi asal saat perkenalan atau di Pengaturan. Data tiap provinsi: rumah adat, alat musik, pakaian adat, penutup kepala, sapaan pagi (`gentawaktu/core/data/provinsi.json`).
- **Tab Budaya**: 53 materi dalam 8 kategori (setiap provinsi terwakili minimal satu), pencarian, dan *Tahukah kamu?* yang bersumber resmi (UNESCO, Badan Bahasa).
- **FYI budaya**: layar *Selamat Pagi* sesudah alarm dimatikan (sapaan daerah sesuai nada + satu kartu budaya), dan satu baris di dasar tab Alarm yang bisa ditutup untuk hari ini.

### Aturan pemisahan budaya (wajib)

| Fungsi | Cara dibuka | Memicu alarm/tantangan? |
|---|---|---|
| Informasi budaya (kategori, detail) | Kapan saja dari tab **Budaya** | Tidak |
| Budaya Hari Ini (FYI) | Satu baris di dasar tab Alarm (bisa ditutup) dan kartu di layar Selamat Pagi | Tidak |
| Tantangan budaya | Hanya bila sebuah alarm diatur ke **Budaya Nusantara** | Hanya saat alarm itu berbunyi |

Mode acak hanya mengambil dari `TANTANGAN_UMUM` (`gentawaktu/core/challenges.py`). Kuis budaya tidak terdaftar di sana. Aturan ini dijaga oleh uji otomatis.

## Struktur proyek

```
genta-waktu/
├── main.py                     # titik masuk (desktop & APK)
├── buildozer.spec              # konfigurasi build APK
├── requirements.txt            # dependensi desktop
├── service/main.py             # layanan latar Android: menjalankan mesin alarm, suara, notifikasi
├── gentawaktu/
│   ├── app.py                  # aplikasi Kivy: navigasi, detak, toast
│   ├── audio.py                # pemutar nada (OGG/WAV)
│   ├── core/                   # LOGIKA MURNI (tanpa Kivy), dipakai app & layanan
│   │   ├── mesin.py            # MESIN ALARM: tunda, tunda otomatis, terlewat, antrean, cek bangun, mendatang
│   │   ├── controller.py       # alarm/agenda, pengaturan, sesi dering, adaptif (memakai mesin.py)
│   │   ├── challenges.py       # registri tantangan UMUM vs BUDAYA, pemilih, adaptif
│   │   ├── culture.py          # data Jelajah Budaya (baca saja)
│   │   ├── quiz.py             # pembuat soal kuis budaya
│   │   ├── scheduler.py        # perhitungan jadwal
│   │   ├── models.py           # Alarm, Agenda, migrasi data lama
│   │   ├── storage.py          # JSON atomik + folder data lintas OS
│   │   ├── catalog.py          # nada, rekomendasi, sapaan
│   │   ├── teman.py            # Si Genta teman bangun: hitungan hari, suasana hati, kalimat saat diketuk
│   │   ├── provinsi.py         # 38 provinsi: cari per id/nada/teks, sapaan pagi, kelompok per pulau
│   │   └── data/               # budaya.json, provinsi.json, pepatah.json
│   ├── platform/               # jembatan perangkat
│   │   ├── base.py             # desktop (cadangan aman)
│   │   ├── android.py          # getar, TTS id-ID, sensor, layar kunci, pemeriksaan keandalan (pyjnius/plyer)
│   │   └── android_util.py     # setAlarmClock, notifikasi layar penuh
│   ├── ui/
│   │   ├── theme.py            # token desain "Pewarna Alam Ceria" (nila, kunyit, mengkudu, soga, mori; Poppins + Inter)
│   │   ├── widgets.py          # daftar berkelompok, kepala halaman, roda jam, saklar, segmen
│   │   ├── layar.py            # daftar isi halaman (isinya di file-file di bawah)
│   │   ├── halaman.py          # dasar bersama: kelas Halaman, teks bantu
│   │   ├── tab_alarm.py        # Tab Alarm: pemandangan, kartu Si Genta, daftar alarm
│   │   ├── tab_ingat.py        # Tab Pengingat + Ubah pengingat
│   │   ├── tab_budaya.py       # Tab Budaya: kategori, daftar, detail
│   │   ├── ubah_alarm.py       # Ubah alarm, Bangunkan ulang, Cara mematikan, Nada
│   │   ├── pengaturan.py       # Pengaturan, Provinsi asal, Tentang, Riwayat alarm
│   │   ├── nav.py              # bilah tab bawah
│   │   ├── kenalan.py          # layar muat + perkenalan 3 langkah (Halo, provinsi asal, izin)
│   │   ├── dering.py           # layar dering (Tunda/Matikan), mode darurat, Selamat Pagi, pengingat agenda
│   │   └── tantangan.py        # 6 tantangan umum + kuis budaya
│   └── assets/                 # fonts (OFL), icons, images, sounds
├── tests/test_inti.py          # uji pytest logika inti + 38 provinsi
├── tests/test_mesin.py         # uji pytest skenario alarm S1–S10
├── tests/test_asap_ui.py       # uji asap SEMUA layar Kivy + setiap tombolnya (memakai tests/kivy_palsu.py)
├── tests/uji_web_playwright.py # 26 uji versi web: skenario budaya, alarm, perilaku aplikasi, 38 provinsi
├── tools/                      # sumber SVG (ikon, maskot, pemandangan), data provinsi, generator aset & nada
├── web/genta-waktu.html        # PROTOTIPE DESAIN (satu berkas). Produk utamanya adalah APK.
├── docs/                       # DESAIN.md, RISET.md (fitur & skenario alarm, sumber), tangkapan layar
└── .github/workflows/build-apk.yml   # build APK otomatis di GitHub Actions
```

## Menjalankan di desktop

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Data tersimpan di `~/.local/share/genta-waktu` (Linux), `%APPDATA%\GentaWaktu` (Windows), atau `~/Library/Application Support/GentaWaktu` (macOS). Lokasinya bisa diganti dengan variabel `GENTA_DATA_DIR`.

Di desktop tidak ada sensor gerak. Tantangan goyang menerima **geseran kursor/jari yang kuat** di dalam kotak, atau bisa diganti ke ketuk cepat.

## Menguji

```bash
pip install -r requirements-dev.txt
python -m pytest -q                         # 123 uji: logika inti, mesin alarm, uji asap semua layar Kivy
python tests/uji_web_playwright.py          # opsional: uji versi web (perlu playwright)
```

## Membuat APK

### Cara 1: GitHub Actions (tanpa memasang apa pun)

1. Unggah folder ini ke repositori GitHub.
2. Buka tab **Actions**, pilih **Build APK Genta Waktu**, lalu klik **Run workflow**.
3. Setelah selesai (build pertama sekitar 20–40 menit), unduh APK dari bagian **Artifacts**.

### Cara 2: Linux / WSL2 (Ubuntu 22.04)

```bash
sudo apt install -y git zip unzip openjdk-17-jdk autoconf automake libtool pkg-config \
  zlib1g-dev libncurses-dev cmake libffi-dev libssl-dev
pip install "buildozer==1.5.0" "cython<3.0" setuptools
buildozer -v android debug          # hasil: bin/gentawaktu-3.0.0-*-debug.apk
buildozer android deploy run logcat # pasang & jalankan di HP yang tersambung USB
```

Untuk rilis Play Store: `buildozer android release`, lalu tanda tangani dengan keystore milikmu.

## Cara alarm bekerja di Android

1. **Jam alarm sistem (`setAlarmClock`)** dipasang untuk kejadian berikutnya (alarm terjadwal atau tundaan). Jenis alarm ini tetap berjalan dalam mode Doze, membangunkan HP, dan membuka aplikasi tepat waktu.
2. **Layanan latar (foreground service)** menjalankan `core/mesin.py`, mesin yang sama dengan aplikasi. Saat alarm berbunyi, layanan memutar nada dengan atribut *ALARM* (tetap terdengar di mode senyap), menggetarkan HP, dan menampilkan **notifikasi layar penuh**. Layanan juga mengirim notifikasi alarm mendatang, ditunda otomatis, terlewat (menetap sampai dilihat), dan "Masih bangun?".
3. Aplikasi menampilkan layar dering: **Tunda** (memakai jatah) atau **Matikan** (lewat tantangan). Sentuhan di layar dering dihitung sebagai respons, jadi alarm tidak ditunda otomatis selagi kamu mengerjakan tantangan.

Aplikasi dan layanan berkoordinasi lewat berkas `status-dering.json` di folder data privat. Tombol di notifikasi (mis. *Lewati sekali*, *Ya, aku bangun*) dibuka lewat aplikasi: mengetuk notifikasi membuka aplikasi, dan tombolnya ada di kartu alarm berikutnya / kartu "Masih bangun?".

Izin yang dipakai: `VIBRATE`, `WAKE_LOCK`, `FOREGROUND_SERVICE`, `POST_NOTIFICATIONS`, `USE_FULL_SCREEN_INTENT`, `USE_EXACT_ALARM` (Android 13+), dan `SCHEDULE_EXACT_ALARM` (Android 12).

## Status pengujian & keterbatasan (penting dibaca)

- ✅ **Logika inti** lulus uji pytest: keenam skenario budaya, skenario alarm S1–S10 (tunda dibatasi, tunda otomatis 3× lalu terlewat, HP mati, lewati sekali, antrean, cek bangun, darurat, mode uji), adaptif, migrasi data lama, jadwal, agenda.
- ✅ **Antarmuka Kivy** lulus uji asap: ke-21 keadaan layar dibangun, lalu setiap tombol di tiap layar ditekan satu per satu (dengan dan tanpa provinsi asal), dan semua gambar yang dirujuk ada. Uji ini memakai Kivy tiruan (`tests/kivy_palsu.py`), jadi memastikan *kode berjalan*, bukan *tampilannya*.
- ✅ **Versi web** lulus 26 uji Playwright di Chrome dengan jam yang dimajukan, termasuk skenario alarm yang sama dan perilaku aplikasi (halaman bertumpuk, Kembali menutup halaman, Kembali diabaikan saat berdering). Versi web memakai port JavaScript dari `core/mesin.py`. **Catatan:** web adalah prototipe desain dan tidak lagi diperbarui fiturnya. Fitur setelah tes HP (Si Genta teman bangun, atur jatah darurat, riwayat kebiasaan bangun, kunci file aplikasi–layanan) hanya ada di APK.
- ✅ Seluruh kode Python lolos pemeriksaan statis (ruff: tidak ada nama tak terdefinisi atau impor rusak).
- ⚠️ **Kivy asli dan APK belum dijalankan atau di-build** di lingkungan tempat proyek ini dibuat, karena Kivy dan Android SDK tidak bisa dipasang di sana. Kodenya sudah lulus uji asap dan ruff, tetapi tata letak dan animasinya belum dilihat langsung di layar Kivy. Jalankan dulu `python main.py` di desktop, lalu build APK lewat GitHub Actions, dan uji di HP sungguhan sebelum dirilis.
- ⚠️ Perilaku latar Android berbeda-beda antarmerek (mis. Xiaomi, Oppo, Vivo membatasi aplikasi latar). Minta pengguna mengizinkan "Mulai otomatis" dan mematikan optimasi baterai untuk Genta Waktu.
- ⚠️ **Setelah HP dinyalakan ulang**, buka aplikasi sekali agar layanan dan jadwal alarm terpasang kembali. Dukungan `BOOT_COMPLETED` membutuhkan *BroadcastReceiver* Java tambahan, dan itu belum disertakan.
- ⚠️ **Target Android 14 (API 34)**: layanan latar wajib mendeklarasikan `foregroundServiceType`. Karena itu proyek ini memakai `android.api = 33`. APK tetap bisa dipasang di Android 14/15. Untuk Play Store yang mewajibkan API 34+, tambahkan tipe layanan sesuai versi python-for-android yang dipakai.
- Tantangan *Ikuti gerakan* dihapus setelah diuji di HP: gerakan badan tidak bisa dibaca dengan andal. Alarm lama yang memakainya otomatis diganti *Goyang HP*.

Panduan langkah demi langkah untuk pemula (menjalankan di laptop, membuat APK lewat GitHub, memasang di HP, dan menjelaskan kode saat presentasi) ada di **`PANDUAN.md`**.

## Konten budaya & sumber

**Data 38 provinsi** (`tools/data_provinsi.py` → `provinsi.json`) dikumpulkan dari: Telkomsel *38 Keanekaragaman Rumah Adat di Indonesia* (rumah adat), detikJogja *Daftar Alat Musik Tradisional 38 Provinsi* (alat musik), Fortune IDN *Daftar Pakaian Adat Indonesia* (pakaian & penutup kepala), serta artikel bahasa daerah (Grid/Adjar, detik, Wiwara, buku UNG untuk Gorontalo) untuk sapaan. Sapaan yang belum pasti ditandai `yakin: false` dan **wajib dicek penutur asli**: Sumatera Barat, Bengkulu, Lampung, Nusa Tenggara Barat, Sulawesi Utara. Untuk 18 provinsi yang sapaan daerahnya tidak ditemukan sumbernya, Si Genta memakai "Selamat pagi!" (Bahasa Indonesia) daripada mengarang. Gambar topi dan rumah adat adalah ilustrasi sederhana bergaya maskot, bukan reproduksi detail.

Fakta *Tahukah Kamu?* hanya diambil dari sumber yang bisa diperiksa: halaman daftar Warisan Budaya Takbenda UNESCO dan Peta Bahasa Badan Bahasa. Materi lain (kuliner, rumah adat, cerita rakyat, permainan) ditulis dari pengetahuan umum dan diarahkan ke Portal Warisan Budaya Takbenda Indonesia untuk bacaan lanjutan. **Sebaiknya tinjau ulang seluruh teks bersama orang yang memahami budayanya sebelum rilis.**

## Mengubah aset

```bash
python tools/data_provinsi.py     # tulis provinsi.json + materi budaya baru ke budaya.json
python tools/generate_assets.py   # ikon, 195 gambar Si Genta (5 suasana × 39 gaya), pemandangan, rumah adat
                                  # (butuh rsvg-convert dan Pillow)
python tools/generate_sounds.py   # nada sintetis WAV (pustaka standar saja)
python tools/nada_daerah.py       # 34 nada daerah OGG + MP3 web (butuh numpy dan ffmpeg)
python tools/sinkron_web.py       # salin data, topi, pemandangan, dan nada ke web/genta-waktu.html
python tools/tangkapan_web.py     # buat ulang tangkapan layar di docs/tangkapan (butuh playwright)
```

## Lisensi pihak ketiga

Font Poppins dan Inter berlisensi SIL Open Font License 1.1 (lihat `LICENSES/`). Nada daerah dibuat lewat sintesis orisinal, bukan rekaman instrumen asli.
