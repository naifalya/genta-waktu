"""Si Genta sebagai teman bangun (Level 2): hitungan hari bangun, suasana hati, dan kalimat saat diketuk.

Python murni tanpa Kivy, jadi bisa diuji. Prinsipnya: Si Genta "terurus" karena pengguna bangun.
Tidak ada tugas tambahan, tidak ada hukuman. Terlewat hanya membuatnya ngantuk dan hitungan mulai lagi.

Data riwayat: {'YYYY-MM-DD': 'bangun' | 'terlewat'} (disimpan oleh controller, 60 hari terakhir).
- Hari tanpa alarm tidak tercatat, jadi tidak memutus hitungan (mis. akhir pekan).
- Alarm uji dan mode darurat tidak menambah hitungan.
"""

from datetime import date, timedelta

TONGGAK = (3, 7, 14, 30)        # hari istimewa: Selamat Pagi menampilkan taburan tumpal


def hitungan(riwayat):
    """Jumlah hari 'bangun' berturut-turut, dihitung mundur dari hari terakhir yang tercatat."""
    n = 0
    for tgl in sorted(riwayat, reverse=True):
        if riwayat[tgl] != 'bangun':
            break
        n += 1
    return n


def baru_terlewat(riwayat):
    """True bila catatan terakhir adalah alarm terlewat."""
    return bool(riwayat) and riwayat[max(riwayat)] == 'terlewat'


def suasana(riwayat, jam):
    """Wajah Si Genta di kartu: tidur (malam), ngantuk, senang (1-2 hari), ceria (3+ hari)."""
    if jam >= 21 or jam < 4:
        return 'tidur'
    n = hitungan(riwayat)
    if n == 0 or baru_terlewat(riwayat):
        return 'ngantuk'
    return 'ceria' if n >= 3 else 'senang'


def minggu_ini(riwayat, hari_ini):
    """Tujuh keadaan Senin..Minggu minggu ini: 'bangun', 'terlewat', 'kosong', atau 'nanti' (belum terjadi)."""
    senin = hari_ini - timedelta(days=hari_ini.weekday())
    out = []
    for i in range(7):
        d = senin + timedelta(days=i)
        out.append(riwayat.get(d.isoformat()) or ('nanti' if d > hari_ini else 'kosong'))
    return out


def catat(riwayat, tgl, hasil, simpan_hari=60):
    """Catat hasil sebuah hari. 'bangun' selalu menang atas 'terlewat' pada hari yang sama."""
    k = tgl.isoformat() if isinstance(tgl, date) else tgl
    if hasil == 'bangun' or riwayat.get(k) != 'bangun':
        riwayat[k] = hasil
    batas = (date.fromisoformat(k) - timedelta(days=simpan_hari)).isoformat()
    for x in [x for x in riwayat if x < batas]:
        del riwayat[x]
    return riwayat


def lencana(riwayat):
    """Teks lencana kecil di kartu alarm, atau None."""
    n = hitungan(riwayat)
    if n:
        return 'Bangun bareng %d hari' % n
    if baru_terlewat(riwayat):
        return 'Mulai lagi besok'
    return None


SEMANGAT = {
    0: ['Besok kita bangun bareng, ya!', 'Aku siap membangunkanmu.', 'Jangan lupa nyalakan alarmnya!'],
    1: ['Bangun bareng %d hari. Awal yang bagus!', 'Besok lagi, ya!'],
    3: ['%d hari berturut-turut. Kita keren!', 'Sudah %d hari! Aku jadi semangat.'],
    7: ['Seminggu lebih bangun bareng. Hebat!', '%d hari! Kamu teman bangun terbaik.'],
}


def kalimat(riwayat, jam, prov=None, budaya=None, rng=None):
    """Satu kalimat pendek saat Si Genta diketuk: sapaan daerah, semangat, atau fakta budaya hari ini."""
    import random
    rng = rng or random
    n = hitungan(riwayat)
    pilihan = []
    tingkat = max(k for k in SEMANGAT if k <= max(n, 0))
    for t in SEMANGAT[tingkat]:
        pilihan.append(t % n if '%d' in t else t)
    if jam >= 21 or jam < 4:
        pilihan = ['Hoaam… sudah malam. Tidur, yuk!', 'Ssst, aku mau tidur dulu.']
    elif prov and prov['sapaan'].get('yakin', True) and prov['sapaan']['t'] != 'Selamat pagi!' and 4 <= jam < 11:
        pilihan.append('%s (%s)' % (prov['sapaan']['t'], prov['sapaan']['b']))
    if budaya and not (jam >= 21 or jam < 4):
        pilihan.append('Tahu %s? Cek tab Budaya!' % budaya['n'])
    return rng.choice(pilihan)
