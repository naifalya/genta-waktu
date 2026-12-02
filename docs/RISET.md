# Riset & Spesifikasi Genta Waktu v3

Dokumen ini menjawab masukan tim:
1. Warna tidak konsisten.
2. "Nusantara" tidak sama dengan batik.
3. Desain belum menggambarkan literasi budaya.
4. Aplikasi terasa seperti satu halaman web panjang.
5. Fitur dasar alarm belum lengkap (mis. "dibangunkan 3 kali lalu terlewat").

---

## 1. Fitur dasar aplikasi alarm (pembanding)

| Fitur | Ditemukan di | Keputusan Genta Waktu |
|---|---|---|
| Tunda (snooze), default 10 menit, panjangnya bisa diubah | Google Clock ([dukungan Google](https://support.google.com/android/answer/2840926)) | Ada, diatur per alarm |
| Tunda dengan **jeda 3/5/10/15/30 menit** dan **ulang 1/2/3/5/10 kali** | Samsung Clock ([Samsung](https://www.samsung.com/hk_en/support/mobile-devices/how-do-i-set-remove-and-edit-alarms-on-my-samsung-galaxy-note-10-1-and-8-0)) | Jeda 3/5/10/15 menit, ulang 1/2/3/5 kali. Default **5 menit × 3 kali** |
| Bila tidak disentuh, alarm otomatis tertunda dan berbunyi lagi sebanyak jumlah ulang | Samsung ([komunitas Samsung](https://us.community.samsung.com/t5/A-Series-Other-Mobile/Alarm-duration-customization/m-p/3521782)) | Ya. Inilah skenario "dibangunkan 3 kali" |
| "Alarm automatically silenced": notifikasi saat alarm berhenti sendiri setelah durasi tertentu | Google Clock ([Android Authority](https://androidauthority.com/google-pixel-alarm-bug-3728689)) | **Bunyi maksimal** 1/3/5/10 menit per dering, lalu tertunda otomatis |
| Notifikasi **alarm terlewat** | Google Clock | Ya: notifikasi yang menetap + spanduk di tab Alarm + riwayat 7 hari |
| Notifikasi **alarm mendatang** dengan tombol lewati, kira-kira 1–2 jam sebelumnya | Google Clock ([ASUS ZenTalk](https://zentalk.asus.com/en/discussion/9888/feature-request-dismiss-upcoming-alarms)) | 30 menit sebelumnya (bisa diubah atau dimatikan), dengan tombol **Lewati sekali** |
| Lewati satu kemunculan tanpa mematikan jadwal | Permintaan pengguna ([Android Central](https://forums.androidcentral.com/threads/clock.873771)) | **Lewati sekali**, dari kartu alarm atau notifikasi |
| Peringatan saat DND, getar mati, atau penghemat baterai mengganggu alarm | Google Clock ([dukungan Google](https://support.google.com/android/answer/2840926?hl=en-en)) | **Pemeriksaan keandalan** di Pengaturan + spanduk peringatan |
| Misi untuk mematikan alarm, anti-snooze, **Cek bangun** | Alarmy ([Bustle](https://www.bustle.com/wellness/alarmy-app-review-sleep-hack)) | Tantangan wajib untuk *Matikan*. Tunda boleh tanpa tantangan, tetapi dibatasi. **Cek bangun** opsional |
| Volume naik bertahap | Umum | Ada (25 detik) |

## 2. Skenario yang harus ditangani

| # | Skenario | Perilaku |
|---|---|---|
| S1 | Pengguna menekan **Tunda** | Berbunyi lagi setelah jeda. Sisa tunda berkurang. Setelah jatah habis, tombol Tunda hilang dan hanya **Matikan (tantangan)** yang tersisa |
| S2 | Pengguna **tidak merespons** | Setelah *bunyi maksimal*, alarm tertunda otomatis (dihitung sebagai satu kali bangunkan ulang) dan muncul notifikasi "Berbunyi lagi pukul 06:10 (2 dari 3)" |
| S3 | Tidak merespons sampai **bangunkan ulang terakhir** | Berhenti. Status **Terlewat**. Muncul notifikasi menetap "Alarm 06:00 terlewat: tidak ada respons setelah 3 kali dibangunkan" + spanduk di tab Alarm + riwayat. Alarm sekali-saja dinonaktifkan |
| S4 | HP mati, aplikasi dihentikan sistem, atau baterai habis saat jadwal | Saat aplikasi/layanan hidup lagi, jadwal yang lewat (≤ 12 jam) tanpa catatan berbunyi ditandai **Terlewat (tidak sempat berbunyi)** |
| S5 | Bangun sebelum alarm | Notifikasi *alarm mendatang* → **Lewati sekali**. Jadwal berulang tetap aktif |
| S6 | Dua alarm pada menit yang sama, atau alarm baru jatuh tempo saat alarm lain berdering | Masuk **antrean** dan berbunyi setelah alarm pertama selesai |
| S7 | Mematikan alarm lalu tidur lagi | **Cek bangun** (opsional): 3 menit setelah dimatikan muncul "Masih bangun?". Bila tidak dijawab dalam 60 detik, alarm berdering lagi |
| S8 | HP harus segera dipakai | **Mode darurat** (langsung tersedia, tahan 2 detik; jatah per 7 hari bisa diatur, bawaan 2×). Tidak dihitung terlewat |
| S9 | Izin/sistem menghalangi (notifikasi mati, alarm tepat ditolak, layar penuh ditolak di Android 14, optimasi baterai, volume alarm 0) | **Pemeriksaan keandalan** menampilkan butir yang bermasalah dan tombol menuju pengaturannya |
| S10 | Mode uji | Tidak memengaruhi tunda, terlewat, adaptif, maupun jatah darurat |

Mengapa S9 penting: aplikasi alarm termasuk yang paling sering dimatikan oleh penghemat baterai pabrikan ([dontkillmyapp.com](https://dontkillmyapp.com/problem)). Di Xiaomi, pengguna perlu mengaktifkan *Autostart* dan memilih *No restrictions* ([dontkillmyapp – Xiaomi](https://dontkillmyapp.com/xiaomi)). Di Android 14, izin layar penuh hanya diberikan untuk aplikasi panggilan & alarm, dan bisa dicek lewat `canUseFullScreenIntent()` ([AOSP](https://source.android.com/docs/core/permissions/fsi-limits)).

## 3. Arsitektur informasi (bukan satu halaman panjang)

```
Tab bawah:  [ Alarm ]  [ Pengingat ]  [ Budaya ]
             │             │              └─ Jelajah → Detail materi
             │             └─ Daftar pengingat → Ubah pengingat
             └─ Ringkasan alarm berikutnya + spanduk (terlewat/peringatan)
                Daftar alarm → Ubah alarm (lembar penuh)
                ⚙ Pengaturan → Pemeriksaan keandalan
Layar khusus: Dering (layar penuh) → Selamat Pagi (sapaan daerah + FYI budaya)
```

- **Alarm adalah fungsi utama.** Tab Alarm menjadi layar pertama dan hanya berisi alarm.
- **Budaya Hari Ini hanya "FYI":** satu baris kecil di dasar tab Alarm, dan satu kartu di layar *Selamat Pagi* setelah alarm dimatikan. Kartu ini muncul pada saat yang wajar (sesudah bangun), tidak mengganggu, dan tidak memicu apa pun.
- **Jembatan alarm → budaya:** nada daerah membawa asal daerahnya (Gamelan · Jawa-Bali). Layar Selamat Pagi menyapa dalam bahasa daerah nada itu ("Sugeng enjing", "Wilujeng enjing", "Salamaik pagi"). Dari situ FYI budaya mengalir secara alami.

## 4. Sistem desain: "Pewarna Alam" (versi akhir: "Pewarna Alam Ceria", lihat DESAIN.md)

**Masalah lama:** terlalu banyak warna dengan makna yang berbeda di tiap layar. Motif juga hanya kawung (batik Jawa).

**Palet** diambil dari pewarna alam yang dipakai turun-temurun pada tenun ikat dan batik di berbagai daerah: akar mengkudu untuk merah, nila/tarum (*Indigofera tinctoria*) untuk biru, kunyit untuk kuning ([Mongabay](https://mongabay.co.id/2015/01/05/mereka-yang-setia-berkarya-dengan-serat-dan-warna-alami/amp/); [Mongabay – tarum](https://mongabay.co.id/2023/08/03/tarum-pewarna-indigo-alami-sejak-dulu-kala-dari-indonesia/)). Soga juga termasuk pewarna alam tradisional ([Neliti](https://media.neliti.com/media/publications/28966-ID-tingkat-pemanfaatan-tumbuhan-penghasil-warna-pada-usaha-tenun-ikat-di-kabupaten.pdf)).

| Peran (aturan: warna = fungsi, bukan fitur) | Pewarna | Hex |
|---|---|---|
| Aksi utama, tautan, elemen aktif (alarm **dan** budaya) | Nila / tarum | `#23346B` |
| Sorotan: jam berikutnya, Si Genta, tanda fokus | Kunyit | `#E3A21A` |
| Mendesak: berdering, terlewat, hapus | Mengkudu | `#A63A2B` |
| Teks | Soga tua | `#2B1D14` / redup `#6B5646` |
| Latar | Kain mori | `#F6F1E7`, permukaan `#FFFDF8` |
| Berhasil | Daun | `#2F7D4F` (hanya umpan balik benar) |

**Ornamen:** *tumpal / pucuk rebung*, motif segitiga yang dianggap ada di seluruh Indonesia sejak budaya Dongson dan melambangkan kekuatan yang tumbuh dari dalam ([Tenun Tradisional Minangkabau](https://id.wikisource.org/wiki/Halaman:Tenun_Tradisional_Minangkabau.pdf/20)). Motif ini muncul di batik, songket, dan tenun ([Akurat](https://akurat.co/lifestyle/807703/mengenal-ragam-hias-nusantara-jenis-dan-makna-filosofis-di-baliknya)). Maknanya cocok untuk aplikasi "bangun & bertumbuh". Pemakaiannya hemat: pita tumpal tipis di kepala layar, pita kemajuan tantangan, dan pemisah di layar Selamat Pagi.

**Ikon kategori budaya** berupa garis sederhana (gong, penari, aksara, mangkuk, atap, gulungan, gasing, tenun), bukan emoji.

## 5. Gerak (natural, tidak berlebihan)

Mengikuti Material 3:
- Elemen yang masuk memakai kurva *decelerate* (`cubic-bezier(0.05, 0.7, 0.1, 1)`); elemen yang keluar memakai *accelerate* (`cubic-bezier(0.3, 0, 0.8, 0.15)`) ([Camoa – motion tokens](https://camoa.github.io/dev-guides/css/css-craft/motion-design-tokens)).
- Durasi dari 50 ms sampai 1000 ms ([Skill Wiki](https://skill-wiki.github.io/atom/android-compose/rule-motion-easing-tokens)).

| Gerak | Durasi |
|---|---|
| Tekan tombol (skala 0,97) | 100 ms |
| Pindah tab (cross-fade) | 150 ms |
| Buka layar (geser 24 dp + pudar) | 280 ms masuk / 200 ms keluar |
| Lembar bawah naik | 300 ms |
| Item daftar muncul (naik 8 dp, maks. 6 item, jeda 25 ms) | 220 ms |
| Si Genta | Diam saat menunggu, bergoyang hanya saat berdering |

Opsi **Kurangi animasi** di Pengaturan mematikan semua gerak dekoratif.
