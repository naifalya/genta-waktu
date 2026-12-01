"""Katalog nada dering, rekomendasi, sapaan, dan teks kecil lain (tanpa ketergantungan UI)."""
import random
import re

# kunci -> (nama, grup, berkas)
NADA = {
    'gamelan': ('Gamelan Pagi (Jawa-Bali)', 'daerah', 'gamelan.ogg'),
    'angklung': ('Angklung Riang (Sunda)', 'daerah', 'angklung.ogg'),
    'talempong': ('Talempong (Minang)', 'daerah', 'talempong.ogg'),
    'suling': ('Suling Timur', 'daerah', 'suling.ogg'),
    'chime': ('Dentang lembut', 'lembut', 'chime.wav'),
    'pop': ('Pop ceria', 'lembut', 'pop.wav'),
    'harp': ('Harpa tenang', 'lembut', 'harp.wav'),
    'siren': ('Sirene polisi', 'keras', 'siren.wav'),
    'beep': ('Bip jam digital', 'keras', 'beep.wav'),
    'horn': ('Klakson ganda', 'keras', 'horn.wav'),
    'buzzer': ('Buzzer kasar', 'keras', 'buzzer.wav'),
    'bell': ('Lonceng berisik', 'keras', 'bell.wav'),
    'melody': ('Melodi ceria', 'keras', 'melody.wav'),
    'rocket': ('Alarm darurat', 'keras', 'rocket.wav'),
}
GRUP_NADA = [('daerah', 'Nada daerah'), ('lembut', 'Nada lembut'), ('keras', 'Alarm keras')]


def _nada_provinsi():
    """Tambahkan nada daerah 38 provinsi (nama = alat musik + provinsi). Empat nada lama tetap dipakai."""
    from . import provinsi
    for p in provinsi.SEMUA:
        nama = '%s (%s)' % (p['musik']['n'], p['nama'])
        if p['nada'] in NADA:
            NADA[p['nada']] = (nama, 'daerah', NADA[p['nada']][2])
        else:
            NADA[p['nada']] = (nama, 'daerah', p['nada'] + '.ogg')


_nada_provinsi()


def nama_nada(k):
    return NADA.get(k, NADA['siren'])[0]


def berkas_nada(k):
    return NADA.get(k, NADA['siren'])[2]


# Rekomendasi alarm (hanya tantangan umum; budaya dipilih manual lewat menunya sendiri)
REKOMENDASI_ALARM = [
    {'t': 'Mudah bangun', 'd': 'Gamelan lembut, volume naik perlahan. Matikan dengan mengetik pepatah.', 's': 'gamelan', 'v': 15, 'c': 'type', 'f': 0},
    {'t': 'Bangun semangat', 'd': 'Angklung ceria. Matikan dengan mengikuti gerakan.', 's': 'angklung', 'v': 30, 'c': 'dance', 'f': 1},
    {'t': 'Agak susah bangun', 'd': 'Talempong nyaring. Matikan dengan menggoyangkan HP.', 's': 'talempong', 'v': 40, 'c': 'shake', 'f': 1},
    {'t': 'Susah sekali bangun', 'd': 'Alarm darurat yang keras. Tantangan umum acak, tingkat sulit.', 's': 'rocket', 'v': 70, 'c': 'mix', 'f': 2},
]

REKOMENDASI_AGENDA = [
    {'t': 'Santai', 'd': 'Makan, minum, istirahat. Dentang lembut.', 's': 'chime', 'v': 40, 'r': 30, 'w': r'makan|minum|istirahat|rehat|snack|tidur'},
    {'t': 'Fokus kerja', 'd': 'Rapat dan pekerjaan. Harpa tenang.', 's': 'harp', 'v': 55, 'r': 30, 'w': r'rapat|meeting|kerja|kantor|presentasi|klien'},
    {'t': 'Belajar', 'd': 'Kuliah, ujian, les. Suling yang adem.', 's': 'suling', 'v': 55, 'r': 30, 'w': r'kuliah|belajar|ujian|sekolah|les|tugas|kelas'},
    {'t': 'Olahraga', 'd': 'Gym, lari, futsal. Angklung ceria.', 's': 'angklung', 'v': 70, 'r': 30, 'w': r'olahraga|gym|lari|jogging|futsal|renang|yoga|senam'},
    {'t': 'Penting sekali', 'd': 'Deadline, obat, tagihan. Nyaring dan lebih sering.', 's': 'talempong', 'v': 90, 'r': 15, 'w': r'deadline|obat|dokter|bayar|tagihan|penting|wawancara|interview|kereta|pesawat'},
]


def saran_agenda(teks):
    for r in REKOMENDASI_AGENDA:
        if re.search(r['w'], teks or '', re.I):
            return r
    return None


SAPAAN_PAGI = [('Sugeng enjing!', 'Jawa'), ('Wilujeng enjing!', 'Sunda'), ('Rahajeng semeng!', 'Bali'),
               ('Salamaik pagi!', 'Minang'), ('Horas, selamat pagi!', 'Batak'), ('Selamat pagi, Indonesia!', 'Nusantara')]


# Jembatan alarm -> budaya: nada daerah menentukan sapaan di layar Selamat Pagi dan kartu FYI-nya.
# Datanya ada di provinsi.py (38 provinsi); fungsi ini dipertahankan agar pemanggil lama tetap jalan.
def sapaan_nada(nada, jam):
    """(sapaan, keterangan, id_budaya atau None) untuk layar Selamat Pagi."""
    from . import provinsi
    return provinsi.sapaan(nada, jam)


def sapaan(jam, rng=None):
    r = rng or random
    if 4 <= jam < 11:
        s, asal = r.choice(SAPAAN_PAGI)
        return s, asal
    if jam < 15:
        return 'Selamat siang!', ''
    if jam < 18:
        return 'Selamat sore!', ''
    return 'Selamat malam!', ''


TAGLINE = ['Bunyikan genta, mulai harimu', 'Kasur boleh nyaman, cita-cita menunggu',
           'Satu dentang, satu langkah', 'Bangun tepat waktu, hari jadi milikmu',
           'Mager boleh, telat jangan', 'Selimutnya ditinggal dulu']


def suasana(detik_lagi):
    """Teks status genta menurut sisa waktu ke alarm berikutnya."""
    if detik_lagi is None:
        return 'Belum ada alarm aktif. Genta sedang diam.'
    if detik_lagi < 600:
        return 'Genta siap berdentang sebentar lagi.'
    if detik_lagi < 3600:
        return 'Kurang dari satu jam lagi. Siapkan dirimu.'
    return 'Genta beristirahat. Tidur yang nyenyak.'


CATATAN_NADA = ('Nada daerah dibuat orisinal lewat sintesis (bergaya gamelan, angklung, talempong, '
                'dan suling), bukan rekaman instrumen asli.')
