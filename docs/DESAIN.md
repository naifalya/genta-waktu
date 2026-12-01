# Panduan Desain Genta Waktu: "Pewarna Alam Ceria"

Latar belakang, riset fitur alarm, dan sumbernya ada di `docs/RISET.md`. Dokumen ini adalah ringkasan untuk dipakai sehari-hari.

## Prinsip

1. **Alarm dulu.** Tab pertama hanya berisi alarm. Budaya hadir sebagai *FYI* di tempat yang wajar, bukan sebagai fitur yang bersaing.
2. **Warna = fungsi.** Satu warna, satu arti, di semua layar.
3. **Aplikasi, bukan halaman web.** Tiga tab di bawah, halaman bertumpuk yang ditutup dengan Kembali, layar dering dan Selamat Pagi sebagai layar penuh. Tidak ada satu halaman panjang yang digulir.
4. **Setiap fitur punya alasan.** Fitur alarm diambil dari aplikasi jam yang sudah teruji (Google Clock, Samsung Clock, Alarmy). Lihat tabel di RISET.md.
5. **Gerak secukupnya.** Gerak hanya untuk menunjukkan asal-tujuan layar dan hal yang mendesak.
6. **Ceria, bukan ramai.** Keceriaan datang dari Si Genta, tombol tebal yang memantul, dan warna pewarna alam yang cerah. Bukan dari banyak teks. Satu layar = satu judul pendek; tidak ada kalimat keterangan bila ikon, angka, atau maskot sudah menjelaskan.

## Si Genta (maskot) dan budaya

Si Genta adalah genta dengan wajah. Suasananya mengikuti keadaan alarm: **tidur** di kartu alarm berikutnya, **panik** bergoyang saat berdering, **senang** di layar Selamat Pagi.

Penutup kepalanya mengikuti **provinsi** pemilik nada alarm (38 provinsi, 38 gaya), jadi budaya terlihat tanpa perlu dibaca. Contoh:

| Provinsi | Penutup kepala | Nada |
|---|---|---|
| Aceh | Meukeutop | Serune Kalee |
| Jawa Tengah | Blangkon Surakarta | Gamelan Jawa |
| Jawa Barat | Iket Sunda | Angklung |
| Sumatera Barat | Tengkuluk tanduk | Talempong |
| Bali | Udeng | Rindik |
| Sulawesi Selatan | Songkok recca | Kecapi |
| Papua | Mahkota bulu | Tifa |

Daftar lengkapnya ada di `gentawaktu/core/data/provinsi.json` (kolom `topi`). Nada umum (lembut/keras) = Si Genta tanpa topi.

**Provinsi asal.** Dipilih saat perkenalan ("Kamu dari mana?") atau di Pengaturan. Pengaruhnya: rumah adat provinsi itu muncul di pemandangan kepala tab Alarm (siluet diwarnai sesuai pagi/siang/malam), alarm baru memakai nada daerahnya, dan sapaan Selamat Pagi memakai bahasanya bila nada alarm bukan nada daerah.

Di tab Budaya, Si Genta juga memakai aksesori daerah asal materi (mis. Rumah Gadang → tengkuluk Minang). Sumber gambarnya satu: `tools/maskot.py`.

## Jembatan alarm → budaya

| Saat | Yang tampil | Kenapa di sini |
|---|---|---|
| Memilih nada | Nada daerah membawa asal daerah: *Gamelan Pagi (Jawa-Bali)* | Budaya terasa sejak alarm diatur |
| Alarm berbunyi | Si Genta panik memakai aksesori daerah nadanya | Budaya terlihat sekilas, tanpa teks |
| Alarm dimatikan | Layar **Selamat Pagi**: Si Genta menyapa dalam bahasa daerah sesuai nada (*Sugeng enjing*, *Wilujeng enjing*, *Salamaik pagi*) di gelembung bicara + satu kartu FYI yang terkait (gamelan → Gamelan, talempong → Rumah Gadang) | Pengguna sudah bangun dan punya waktu sebentar |
| Tab Alarm | Satu baris FYI di **dasar** daftar, bisa ditutup untuk hari ini | Tidak mengganggu fungsi utama |
| Tab Budaya | Jelajah lengkap, pencarian, sumber | Untuk yang memang ingin membaca |

Tidak satu pun dari tampilan budaya memicu alarm atau tantangan.

## Warna

| Peran | Pewarna alam | Hex | Dipakai untuk |
|---|---|---|---|
| Aksi utama | Nila / tarum | `#2C46A8` | Tombol utama, saklar aktif, tab aktif, tautan, kartu alarm berikutnya |
| Sorotan & maskot | Kunyit | `#FFB81C` | Si Genta, angka "alarm berikutnya", pita tumpal, label FYI |
| Mendesak | Mengkudu | `#C8361F` | Layar dering, alarm terlewat, hapus |
| Berhasil | Daun | `#178A57` | Status "siap" dan jawaban benar |
| Teks | Soga | `#2A1B10`, redup `#76604B` | Semua teks |
| Latar | Mori | `#FFF7EC`, permukaan `#FFFFFF` | Latar dan kartu |

Ubin kategori budaya memakai warna muda keempat pewarna secara bergiliran sebagai identitas kategori.

Kontras (WCAG): soga di atas mori 15,7:1; putih di atas nila 8,2:1; putih di atas mengkudu 5,2:1; teks redup 5,6:1; kunyit di atas nila 4,8:1; teks kunyit tua `#8C5E00` di atas kunyit muda 5:1.

Token yang sama ada di `gentawaktu/ui/theme.py` (Kivy) dan `:root` di `web/genta-waktu.html`.

## Bentuk

- **Tombol tebal**: bayangan padat 4 px di bawah (warna lebih gelap dari tombolnya). Saat ditekan, bayangan turun ke 1 px lalu memantul kembali.
- **Chip pil** (radius penuh); chip terpilih berwarna nila dengan bayangan tebal kecil.
- **Kartu**: sudut 24–28 px, garis 2 px dan bayangan padat berwarna krem.

## Ornamen

- **Tumpal / pucuk rebung**: pita segitiga tipis di dasar kartu alarm berikutnya, di kepala layar dering, di atas tab bar (sangat samar), dan sebagai pemisah di layar Selamat Pagi. Motif ini ada di tenun, songket, dan batik di banyak daerah, bukan milik satu daerah.
- **Si Genta** dengan aksesori daerah (lihat di atas).
- Ikon garis sederhana, tanpa emoji.

## Tipografi

Poppins (angka jam dan judul: membulat dan ceria) dan Inter (teks). Teks isi minimal 14 sp; angka jam dering 92 sp.

## Gerak

| Gerak | Durasi | Kurva |
|---|---|---|
| Buka halaman (geser) | 250–280 ms | melambat (decelerate) |
| Tutup halaman | 200 ms | mempercepat (accelerate) |
| Pindah tab | 150 ms | pudar |
| Kartu notifikasi / spanduk masuk | 280–300 ms | melambat |
| Kartu tantangan muncul | 280 ms | melambat |
| Tekan tombol / chip | 250 ms | memantul (`cubic-bezier(.34,1.56,.64,1)`) |
| Si Genta tidur (bernapas) | 3,2 s, berulang | sinus |
| Si Genta panik (bergoyang ±9°) | 0,38 s, berulang, hanya saat berdering | sinus |
| Si Genta senang | 2 goyangan lalu diam | sinus |

**Kurangi animasi** (Pengaturan) mematikan semua gerak di atas, termasuk Si Genta.

## Teks

- Judul tantangan berupa ajakan pendek: *Ketik pepatahnya!*, *Goyang sampai penuh!*
- Status memakai angka, bukan kalimat: *Ditunda 1/3*, *Ulang 2/3*, *Tunda 5 mnt ●●○*.
- Penjelasan aturan bangunkan ulang ditampilkan sebagai garis waktu (06:00 – 06:10 – 06:20 – terlewat), bukan paragraf.
- Peringatan izin tidak memakai spanduk; ikon ⚙ diberi titik/warna merah, dan rinciannya ada di Pengaturan → *Siap berbunyi?*

## Struktur layar

```
Tab:   Alarm · Pengingat · Budaya
Alarm  → kartu berikutnya (+ "Lewati sekali" bila sudah dekat)
       → spanduk alarm terlewat (mengkudu), satu baris
       → daftar alarm → Ubah alarm → Nada / Cara mematikan / Bangunkan ulang
       → ⚙ Pengaturan → Riwayat terlewat, Siap berbunyi? (pemeriksaan keandalan)
       → FYI (satu baris)
Layar penuh: Dering (Matikan → tantangan, Tunda) → Selamat Pagi
Kartu notifikasi: alarm mendatang, ditunda otomatis, terlewat, "Masih bangun?"
```
