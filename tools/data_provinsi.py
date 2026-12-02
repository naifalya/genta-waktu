"""Sumber data 38 provinsi Genta Waktu. Jalankan file ini untuk membuat:
  gentawaktu/core/data/provinsi.json   (dipakai aplikasi Kivy, layanan, dan versi web)
  dan menambahkan materi budaya baru ke gentawaktu/core/data/budaya.json

Sumber yang dipakai (diperiksa Desember 2026):
  [R] Rumah adat 38 provinsi : Telkomsel, "38 Keanekaragaman Rumah Adat di Indonesia"
  [M] Alat musik 38 provinsi : detikJogja, "Daftar Alat Musik Tradisional 38 Provinsi di Indonesia" (3 Feb 2025)
  [P] Pakaian adat 38 provinsi: Fortune IDN, "Daftar Pakaian Adat Indonesia, Terlengkap!"
  [S] Sapaan pagi            : Grid Kids/Adjar "Ucapan Selamat Pagi dalam Berbagai Bahasa Daerah";
                               Gorontalo: M. Karmin Baruadi, "Percakapan Bahasa Gorontalo" (UNG);
                               Jawa: Harimurti Kridalaksana, "Wiwara" (dikutip detikJateng)
Sapaan yang tidak punya sumber jelas TIDAK dikarang: dipakai "Selamat pagi!" (Bahasa Indonesia),
dan sapaan bersumber lemah diberi yakin=False supaya ditinjau penutur aslinya sebelum rilis.

Kunci 'nada': empat provinsi memakai nada lama (gamelan, angklung, talempong, suling);
provinsi lain memakai id provinsinya sebagai kunci nada.
'bunyi' = keluarga suara untuk nada sintetis (lihat tools/generate_sounds.py).
'topi'  = bentuk aksesori kepala Si Genta (lihat tools/maskot.py).
"""
import json
import os

SUMBER = {
    'R': {'t': 'Telkomsel: 38 Keanekaragaman Rumah Adat di Indonesia',
          'u': 'https://www.telkomsel.com/jelajah/jelajah-nusantara/38-keanekaragaman-rumah-adat-di-indonesia'},
    'M': {'t': 'detikJogja: Daftar Alat Musik Tradisional 38 Provinsi',
          'u': 'https://www.detik.com/jogja/budaya/d-7761408/daftar-alat-musik-tradisional-38-provinsi-di-indonesia-dan-cara-memainkannya'},
    'P': {'t': 'Fortune IDN: Daftar Pakaian Adat Indonesia',
          'u': 'https://www.fortuneidn.com/news/daftar-pakaian-adat-indonesia-terlengkap-00-fykp7-n7gt20'},
}

ID_SAPA = ('Selamat pagi!', 'Bahasa Indonesia', True)

# Sapaan siang, sore, malam per bahasa, hanya yang ada sumbernya (Jawa: IDN Times & UW-Madison LCTL;
# Sunda: Akurat.co; Bali: Kamus Bali-Indonesia Balai Bahasa Bali via Wiktionary). Bahasa lain: tidak dikarang.
WAKTU = {
    'Selamat pagi!': ('Selamat siang!', 'Selamat sore!', 'Selamat malam!'),
    'Sugeng enjing!': ('Sugeng siang!', 'Sugeng sonten!', 'Sugeng dalu!'),
    'Wilujeng enjing!': ('Wilujeng siang!', 'Wilujeng sonten!', 'Wilujeng wengi!'),
    'Rahajeng semeng!': ('Rahajeng tengai!', 'Rahajeng sanja!', 'Rahajeng wengi!'),
}
SEPANJANG_HARI = {'Horas!', 'Amole!', 'Lawobok!'}     # salam yang dipakai kapan saja, bukan khusus pagi

# id, nama, pulau, rumah, alat musik (cara), pakaian, topi (nama, bentuk), sapaan (teks, bahasa, yakin), nada, bunyi, budaya
P = [
    # ---------------- Sumatra
    ('aceh', 'Aceh', 'Sumatra', 'Krong Bade', ('Serune Kalee', 'ditiup'), 'Ulee Balang',
     ('Meukeutop', 'meukeutop'), ('Seulamat beungoh!', 'Bahasa Aceh', True), 'aceh', 'serunai', 'saman'),
    ('sumut', 'Sumatera Utara', 'Sumatra', 'Bolon', ('Gordang Sambilan', 'dipukul'), 'Ulos',
     ('Tali-tali ulos', 'ulos'), ('Horas!', 'Salam Batak', True), 'sumut', 'gendang', 'toba'),
    ('sumbar', 'Sumatera Barat', 'Sumatra', 'Gadang', ('Talempong', 'dipukul'), 'Bundo Kanduang',
     ('Tengkuluk tanduk', 'tengkuluk'), ('Salamaik pagi!', 'Bahasa Minang', False), 'talempong', 'gong', 'gadang'),
    ('riau', 'Riau', 'Sumatra', 'Selaso Jatuh Kembar', ('Gambus', 'dipetik'), 'Teluk Belanga',
     ('Tanjak', 'tanjak'), ('Selamat pagi!', 'Bahasa Melayu', True), 'riau', 'gambus', 'selaso'),
    ('kepri', 'Kepulauan Riau', 'Sumatra', 'Atap Limas Potong', ('Gendang Panjang', 'dipukul'), 'Teluk Belanga',
     ('Tanjak', 'tanjak2'), ('Selamat pagi!', 'Bahasa Melayu', True), 'kepri', 'gendang', 'telukbelanga'),
    ('jambi', 'Jambi', 'Sumatra', 'Panggung Kajang Leko', ('Kelintang Kayu', 'dipukul'), 'Baju Kurung Tanggung',
     ('Lacak', 'lacak'), ('Selamat pagi!', 'Bahasa Melayu', True), 'jambi', 'kayu', 'kajangleko'),
    ('bengkulu', 'Bengkulu', 'Sumatra', 'Bubungan Lima', ('Dol', 'dipukul'), 'Rejang Lebong',
     ('Destar', 'destar'), ('Pueng tu pagi!', 'Bahasa daerah Bengkulu', False), 'bengkulu', 'gendang', 'bubunganlima'),
    ('sumsel', 'Sumatera Selatan', 'Sumatra', 'Limas', ('Akordeon', 'dipompa dan ditekan'), 'Aesan Gede',
     ('Mahkota Aesan Gede', 'mahkota'), ID_SAPA, 'sumsel', 'akordeon', 'limas'),
    ('lampung', 'Lampung', 'Sumatra', 'Nuwo Sesat', ('Gamolan', 'dipukul'), 'Tulang Bawang',
     ('Siger', 'siger'), ('Selamat tukuk!', 'Bahasa Lampung', False), 'lampung', 'bambu', 'siger'),
    ('babel', 'Kepulauan Bangka Belitung', 'Sumatra', 'Rakit', ('Dambus', 'dipetik'), 'Paksian',
     ('Mahkota Paksian', 'paksian'), ('Selamat pagi!', 'Bahasa Melayu', True), 'babel', 'gambus', 'dambus'),
    # ---------------- Jawa
    ('banten', 'Banten', 'Jawa', 'Baduy', ('Rampak Bedug', 'dipukul'), 'Baju Pangsi',
     ('Iket Pangsi', 'iket_hitam'), ('Wilujeng enjing!', 'Bahasa Sunda', True), 'banten', 'gendang', 'baduy'),
    ('jakarta', 'DKI Jakarta', 'Jawa', 'Kebaya', ('Tanjidor', 'ditiup dan dipukul'), 'Sadariah',
     ('Peci', 'peci'), ID_SAPA, 'jakarta', 'tanjidor', 'tanjidor'),
    ('jabar', 'Jawa Barat', 'Jawa', 'Kasepuhan', ('Angklung', 'digoyang'), 'Kebaya Sunda',
     ('Iket Sunda', 'iket'), ('Wilujeng enjing!', 'Bahasa Sunda', True), 'angklung', 'bambu', 'angklung'),
    ('jateng', 'Jawa Tengah', 'Jawa', 'Joglo', ('Gamelan Jawa', 'dipukul'), 'Jawi Jangkep',
     ('Blangkon Surakarta', 'blangkon_solo'), ('Sugeng enjing!', 'Bahasa Jawa', True), 'gamelan', 'gong', 'joglo'),
    ('diy', 'DI Yogyakarta', 'Jawa', 'Joglo', ('Rebab', 'digesek'), 'Kesatrian Ageng',
     ('Blangkon Yogyakarta', 'blangkon'), ('Sugeng enjing!', 'Bahasa Jawa', True), 'diy', 'rebab', 'gudeg'),
    ('jatim', 'Jawa Timur', 'Jawa', 'Joglo', ('Bonang', 'dipukul'), 'Pesa\'an',
     ('Odheng', 'odheng'), ('Sugeng enjing!', 'Bahasa Jawa', True), 'jatim', 'gong', 'reog'),
    # ---------------- Bali & Nusa Tenggara
    ('bali', 'Bali', 'Bali & Nusa Tenggara', 'Gapura Candi Bentar', ('Rindik', 'dipukul'), 'Payas Agung',
     ('Udeng', 'udeng'), ('Rahajeng semeng!', 'Bahasa Bali', True), 'bali', 'bambu', 'rindik'),
    ('ntb', 'Nusa Tenggara Barat', 'Bali & Nusa Tenggara', 'Dalam Loka', ('Gendang Beleq', 'dipukul'), 'Pegon',
     ('Sapuq', 'sapuq'), ('Selamat kelemak!', 'Bahasa Sasak', False), 'ntb', 'gendang', 'gendangbeleq'),
    ('ntt', 'Nusa Tenggara Timur', 'Bali & Nusa Tenggara', 'Musalaki', ('Sasando', 'dipetik'), 'Baju Adat Sabu',
     ('Ti\'i Langga', 'tiilangga'), ID_SAPA, 'ntt', 'sasando', 'sasando'),
    # ---------------- Kalimantan
    ('kalbar', 'Kalimantan Barat', 'Kalimantan', 'Panjang', ('Sampe', 'dipetik'), 'King Baba',
     ('Tengkulas bulu', 'dayak_bulu'), ID_SAPA, 'kalbar', 'sampe', 'rumahpanjang'),
    ('kalteng', 'Kalimantan Tengah', 'Kalimantan', 'Betang', ('Garantung', 'dipukul'), 'Upak Nyamu',
     ('Lawung', 'dayak_lawung'), ('Salamat hanjewu!', 'Bahasa Dayak Ngaju', True), 'kalteng', 'gong', 'betang'),
    ('kalsel', 'Kalimantan Selatan', 'Kalimantan', 'Bubungan Tinggi', ('Panting', 'dipetik'), 'Babaju Kun Galung Pacinan',
     ('Laung', 'laung'), ('Selamat bisukan!', 'Bahasa Banjar', True), 'kalsel', 'gambus', 'bubungantinggi'),
    ('kaltim', 'Kalimantan Timur', 'Kalimantan', 'Lamin', ('Sampe', 'dipetik'), 'Kustin',
     ('Topi bulu enggang', 'dayak_enggang'), ID_SAPA, 'kaltim', 'sampe', 'lamin'),
    ('kaltara', 'Kalimantan Utara', 'Kalimantan', 'Baloy', ('Jatung Utang', 'dipukul'), 'Ta\'a dan Sapei Sapaq',
     ('Ikat manik', 'dayak_manik'), ID_SAPA, 'kaltara', 'kayu', 'baloy'),
    # ---------------- Sulawesi
    ('gorontalo', 'Gorontalo', 'Sulawesi', 'Dulohupa', ('Polopalo', 'dipukul'), 'Biliu dan Makuta',
     ('Makuta', 'makuta'), ('Paladu u dumodupo!', 'Bahasa Gorontalo', True), 'gorontalo', 'kayu', 'dulohupa'),
    ('sulbar', 'Sulawesi Barat', 'Sulawesi', 'Boyang', ('Kecapi', 'dipetik'), 'Pattuqduq Towaine',
     ('Passapu', 'passapu'), ID_SAPA, 'sulbar', 'kecapi', 'boyang'),
    ('sulteng', 'Sulawesi Tengah', 'Sulawesi', 'Souraja', ('Ganda', 'dipukul'), 'Baju Nggembe',
     ('Siga', 'siga'), ID_SAPA, 'sulteng', 'gendang', 'souraja'),
    ('sulut', 'Sulawesi Utara', 'Sulawesi', 'Walewangko', ('Kolintang', 'dipukul'), 'Laku Tepu',
     ('Porong', 'porong'), ('Slamat pagi!', 'Bahasa Manado', False), 'sulut', 'kayu', 'kolintang'),
    ('sultra', 'Sulawesi Tenggara', 'Sulawesi', 'Buton', ('Gambus', 'dipetik'), 'Kinawo dan Babu Nggawi',
     ('Kampurui', 'kampurui'), ID_SAPA, 'sultra', 'gambus', 'buton'),
    ('sulsel', 'Sulawesi Selatan', 'Sulawesi', 'Tongkonan', ('Kecapi', 'dipetik'), 'Baju Bodo',
     ('Songkok Recca', 'songkok'), ('Salama\' bari\' basaa\'!', 'Bahasa Bugis-Makassar', True), 'sulsel', 'kecapi',
     'tongkonan'),
    # ---------------- Maluku & Papua
    ('maluku', 'Maluku', 'Maluku & Papua', 'Baileo', ('Tifa Totobuang', 'dipukul'), 'Cele',
     ('Kain Berang Cakalele', 'berang'), ('Salamat pagi!', 'Bahasa Ambon', True), 'maluku', 'tifa', 'papeda'),
    ('malut', 'Maluku Utara', 'Maluku & Papua', 'Sasadu', ('Korno', 'ditiup'), 'Manteren Lamo',
     ('Destar Manteren', 'destar_malut'), ID_SAPA, 'malut', 'triton', 'sasadu'),
    ('papua', 'Papua', 'Maluku & Papua', 'Kariwari', ('Tifa', 'dipukul'), 'Koteka atau Holim',
     ('Mahkota bulu', 'bulu'), ID_SAPA, 'suling', 'suling', 'noken'),
    ('papuabarat', 'Papua Barat', 'Maluku & Papua', 'Mod Aki Aksa (Kaki Seribu)', ('Guoto', 'dipetik'), 'Ewer',
     ('Mahkota bulu', 'bulu_barat'), ID_SAPA, 'papuabarat', 'sampe', 'kakiseribu'),
    ('papuaselatan', 'Papua Selatan', 'Maluku & Papua', 'Jew', ('Tifa', 'dipukul'), 'Pummi',
     ('Mahkota bulu', 'bulu_selatan'), ID_SAPA, 'papuaselatan', 'tifa', 'jew'),
    ('papuatengah', 'Papua Tengah', 'Maluku & Papua', 'Karapao', ('Pikon', 'ditiup'), 'Koteka atau Holim',
     ('Mahkota bulu', 'bulu_tengah'), ('Amole!', 'Bahasa Damal', True), 'papuatengah', 'pikon', 'pikon'),
    ('papuapegunungan', 'Papua Pegunungan', 'Maluku & Papua', 'Honai', ('Pikon', 'ditiup'), 'Koteka atau Holim',
     ('Mahkota bulu', 'bulu_gunung'), ID_SAPA, 'papuapegunungan', 'pikon', 'honai'),
    ('papuabaratdaya', 'Papua Barat Daya', 'Maluku & Papua', 'Kaki Seribu', ('Triton', 'ditiup'), 'Topi Kasuari',
     ('Topi Kasuari', 'kasuari'), ('Lawobok!', 'Bahasa Moi', True), 'papuabaratdaya', 'triton', 'triton'),
]

# Materi budaya baru: satu untuk tiap provinsi yang sebelumnya belum punya. Tanpa "Tahukah kamu?" (f),
# karena fakta khusus wajib bersumber spesifik; sumber umum dicantumkan di 's'.
BARU = [
    ('selaso', 'rumah', 'Sumatra', 'Rumah Selaso Jatuh Kembar', 'Melayu, Riau', 'R',
     'Rumah panggung Melayu dengan dua selasar di sisinya.',
     ['Selaso Jatuh Kembar adalah rumah adat Melayu Riau. "Selaso" berarti selasar, dan rumah ini punya dua selasar '
      'yang lantainya lebih rendah dari ruang tengah.',
      'Rumah ini biasa dipakai untuk pertemuan dan musyawarah, bukan sekadar tempat tinggal.']),
    ('telukbelanga', 'lain', 'Sumatra', 'Baju Teluk Belanga', 'Melayu, Riau dan Kepulauan Riau', 'P',
     'Baju kurung Melayu untuk laki-laki dengan leher bulat tanpa kerah.',
     ['Teluk Belanga adalah baju kurung laki-laki Melayu. Lehernya bulat tanpa kerah tegak.',
      'Biasanya dipakai bersama celana panjang, kain samping songket di pinggang, dan tanjak di kepala.']),
    ('kajangleko', 'rumah', 'Sumatra', 'Rumah Panggung Kajang Leko', 'Melayu, Jambi', 'R',
     'Rumah panggung Melayu Jambi dengan atap melengkung seperti perahu.',
     ['Kajang Leko adalah rumah panggung masyarakat Melayu Jambi. Tiangnya tinggi sehingga kolong rumah aman dari '
      'banjir dan binatang.',
      'Ujung bubungan atapnya melengkung ke atas, menyerupai bentuk perahu.']),
    ('bubunganlima', 'rumah', 'Sumatra', 'Rumah Bubungan Lima', 'Bengkulu', 'R',
     'Rumah panggung Bengkulu beratap limas.',
     ['Bubungan Lima adalah rumah adat Bengkulu. Namanya berasal dari bentuk atapnya yang berbentuk limas.',
      'Rumah ini berpanggung, dibangun dari kayu, dan bagian bawahnya terbuka.']),
    ('limas', 'rumah', 'Sumatra', 'Rumah Limas', 'Palembang, Sumatera Selatan', 'R',
     'Rumah panggung beratap limas dengan lantai bertingkat-tingkat.',
     ['Rumah Limas adalah rumah adat Sumatera Selatan. Atapnya berbentuk limas.',
      'Lantai di dalamnya dibuat bertingkat-tingkat. Dalam tradisi, tingkatan lantai ini berkaitan dengan kedudukan '
      'orang yang duduk di sana saat acara adat.']),
    ('siger', 'lain', 'Sumatra', 'Siger', 'Lampung', 'P',
     'Mahkota emas pengantin perempuan Lampung yang bercabang.',
     ['Siger adalah mahkota berwarna emas yang dipakai pengantin perempuan Lampung. Bentuknya bercabang-cabang.',
      'Siger menjadi lambang Provinsi Lampung dan bentuknya dipakai pada Menara Siger di Bakauheni.']),
    ('dambus', 'musik', 'Sumatra', 'Dambus', 'Bangka Belitung', 'M',
     'Alat musik petik Melayu Bangka, kepalanya berukir hewan.',
     ['Dambus adalah alat musik petik masyarakat Melayu di Bangka Belitung, sekerabat dengan gambus.',
      'Dambus mengiringi lagu dan tari Melayu. Ujung kepalanya sering diukir menyerupai kepala hewan.']),
    ('baduy', 'rumah', 'Jawa', 'Rumah Adat Baduy', 'Lebak, Banten', 'R',
     'Rumah panggung dari bambu, kayu, dan ijuk milik masyarakat Baduy.',
     ['Masyarakat Baduy di Lebak, Banten, membangun rumah dari bahan alam: bambu, kayu, dan atap ijuk atau daun.',
      'Rumahnya berpanggung, sederhana, dan dibangun bergotong royong, sesuai adat yang menjaga keselarasan dengan alam.']),
    ('tanjidor', 'musik', 'Jawa', 'Tanjidor', 'Betawi, DKI Jakarta', 'M',
     'Ansambel musik tiup dan pukul khas Betawi.',
     ['Tanjidor adalah kesenian musik Betawi yang memakai alat tiup seperti klarinet, terompet, dan trombon, '
      'ditambah tambur atau genderang.',
      'Tanjidor sering dimainkan sambil berjalan dalam arak-arakan dan perayaan.']),
    ('joglo', 'rumah', 'Jawa', 'Rumah Joglo', 'Jawa Tengah, Yogyakarta, dan Jawa Timur', 'R',
     'Rumah Jawa dengan atap tinggi di tengah yang ditopang empat tiang utama.',
     ['Joglo adalah rumah adat Jawa. Atap bagian tengahnya menjulang paling tinggi.',
      'Atap tengah itu ditopang empat tiang utama yang disebut saka guru. Bagian depannya, pendapa, terbuka untuk '
      'menerima tamu.']),
    ('rindik', 'musik', 'Bali & Nusa Tenggara', 'Rindik', 'Bali', 'M',
     'Alat musik bilah bambu Bali yang dipukul.',
     ['Rindik adalah alat musik Bali dari bilah-bilah bambu yang disusun dan dipukul dengan pemukul kayu.',
      'Bunyinya lembut sehingga sering terdengar sebagai musik penyambut tamu atau pengiring acara.']),
    ('gendangbeleq', 'musik', 'Bali & Nusa Tenggara', 'Gendang Beleq', 'Sasak, Lombok, Nusa Tenggara Barat', 'M',
     'Gendang besar Sasak yang dimainkan sambil berjalan.',
     ['"Beleq" dalam bahasa Sasak berarti besar. Gendang Beleq adalah gendang berukuran besar dari Lombok.',
      'Gendang ini dimainkan beramai-ramai sambil berdiri dan berjalan, misalnya dalam arak-arakan adat.']),
    ('rumahpanjang', 'rumah', 'Kalimantan', 'Rumah Panjang', 'Dayak, Kalimantan Barat', 'R',
     'Rumah panggung yang sangat panjang, dihuni banyak keluarga Dayak.',
     ['Rumah Panjang adalah rumah adat masyarakat Dayak di Kalimantan Barat. Bentuknya memanjang dan berpanggung tinggi.',
      'Satu rumah dihuni banyak keluarga yang masing-masing punya bilik, dengan ruang bersama di bagian depan.']),
    ('bubungantinggi', 'rumah', 'Kalimantan', 'Rumah Bubungan Tinggi', 'Banjar, Kalimantan Selatan', 'R',
     'Rumah Banjar dengan atap sangat curam yang menjulang.',
     ['Bubungan Tinggi adalah rumah adat Banjar di Kalimantan Selatan.',
      'Cirinya atap yang sangat curam dan tinggi di bagian tengah. Rumahnya berpanggung karena banyak dibangun di '
      'tanah rawa dan tepi sungai.']),
    ('lamin', 'rumah', 'Kalimantan', 'Rumah Lamin', 'Dayak, Kalimantan Timur', 'R',
     'Rumah panjang Dayak Kalimantan Timur yang berhias ukiran.',
     ['Lamin adalah rumah panjang masyarakat Dayak di Kalimantan Timur. Satu lamin bisa dihuni beberapa keluarga.',
      'Dinding dan tiangnya dihias ukiran dan lukisan bermotif khas Dayak.']),
    ('baloy', 'rumah', 'Kalimantan', 'Rumah Baloy', 'Tidung, Kalimantan Utara', 'R',
     'Rumah adat suku Tidung dari Kalimantan Utara.',
     ['Baloy adalah rumah adat suku Tidung di Kalimantan Utara. Rumah ini berpanggung dan dibuat dari kayu.',
      'Baloy dipakai untuk kegiatan adat, misalnya musyawarah dan menyelesaikan perkara.']),
    ('dulohupa', 'rumah', 'Sulawesi', 'Rumah Dulohupa', 'Gorontalo', 'R',
     'Rumah panggung Gorontalo untuk musyawarah adat.',
     ['Dulohupa adalah rumah adat Gorontalo. Bentuknya rumah panggung dari kayu.',
      'Dulohupa dipakai sebagai tempat musyawarah adat, bukan sekadar tempat tinggal.']),
    ('boyang', 'rumah', 'Sulawesi', 'Rumah Boyang', 'Mandar, Sulawesi Barat', 'R',
     'Rumah panggung suku Mandar.',
     ['Boyang adalah rumah adat suku Mandar di Sulawesi Barat. Rumahnya berpanggung dan berdinding kayu.',
      'Dalam adat Mandar dikenal Boyang Adaq untuk kaum bangsawan dan Boyang Beasa untuk masyarakat biasa.']),
    ('souraja', 'rumah', 'Sulawesi', 'Rumah Souraja', 'Kaili, Sulawesi Tengah', 'R',
     'Rumah adat Kaili yang dulu menjadi kediaman raja.',
     ['Souraja adalah rumah adat suku Kaili di Sulawesi Tengah. Dulu rumah ini menjadi kediaman raja dan keluarganya.',
      'Souraja berupa rumah panggung dari kayu dengan ukiran di beberapa bagiannya.']),
    ('buton', 'rumah', 'Sulawesi', 'Rumah Adat Buton', 'Buton, Sulawesi Tenggara', 'R',
     'Rumah panggung kayu masyarakat Buton.',
     ['Rumah adat Buton di Sulawesi Tenggara berupa rumah panggung dari kayu yang bertingkat.',
      'Dalam tradisi Buton, bagian-bagian rumah disambung dengan pasak kayu.']),
    ('sasadu', 'rumah', 'Maluku & Papua', 'Rumah Sasadu', 'Sahu, Halmahera, Maluku Utara', 'R',
     'Balai adat suku Sahu yang terbuka tanpa dinding.',
     ['Sasadu adalah rumah adat suku Sahu di Halmahera, Maluku Utara.',
      'Sasadu dipakai untuk pertemuan dan pesta adat. Bangunannya terbuka tanpa dinding sehingga siapa pun dapat '
      'masuk, melambangkan keterbukaan.']),
    ('kakiseribu', 'rumah', 'Maluku & Papua', 'Rumah Kaki Seribu', 'Arfak, Papua Barat', 'R',
     'Rumah panggung suku Arfak yang bertiang sangat banyak.',
     ['Rumah Kaki Seribu, atau Mod Aki Aksa, adalah rumah adat suku Arfak di Papua Barat.',
      'Rumah ini berdiri di atas banyak sekali tiang kayu kecil, sehingga disebut "kaki seribu".']),
    ('jew', 'rumah', 'Maluku & Papua', 'Rumah Jew', 'Asmat, Papua Selatan', 'R',
     'Rumah panjang suku Asmat untuk berkumpul dan bermusyawarah.',
     ['Jew adalah rumah panjang suku Asmat di Papua Selatan, didirikan di atas tiang kayu.',
      'Jew menjadi tempat berkumpul dan bermusyawarah, sekaligus tempat menyimpan benda-benda adat.']),
    ('pikon', 'musik', 'Maluku & Papua', 'Pikon', 'Pegunungan Papua', 'M',
     'Alat musik tiup kecil dari bambu khas pegunungan Papua.',
     ['Pikon adalah alat musik tiup dari bambu kecil yang dikenal di pegunungan Papua.',
      'Pikon dimainkan dengan menempelkannya di mulut sambil menarik talinya, sehingga lidah bambu bergetar dan '
      'berbunyi.']),
    ('triton', 'musik', 'Maluku & Papua', 'Triton', 'Pesisir Papua', 'M',
     'Alat musik tiup dari cangkang kerang laut.',
     ['Triton adalah alat musik tiup dari cangkang kerang besar yang dikenal di pesisir Papua.',
      'Bunyinya keras dan panjang, sehingga dulu dipakai untuk memanggil orang atau memberi tanda.']),
]

# Soal kuis "fakta" untuk materi baru: [pertanyaan, jawaban benar, pengecoh 1, 2, 3] (isi diambil dari teks materi)
SOAL = {
    'selaso': ['"Selaso" pada Rumah Selaso Jatuh Kembar berarti…', 'Selasar', 'Atap', 'Tiang', 'Dapur'],
    'telukbelanga': ['Ciri leher baju Teluk Belanga adalah…', 'Bulat tanpa kerah tegak', 'Berkerah tinggi',
                     'Berbentuk V lebar', 'Berkancing banyak'],
    'kajangleko': ['Ujung bubungan atap Kajang Leko melengkung menyerupai…', 'Perahu', 'Tanduk kerbau',
                   'Daun pisang', 'Payung'],
    'bubunganlima': ['Nama Rumah Bubungan Lima berasal dari bentuk…', 'Atapnya yang berbentuk limas',
                     'Lima pintunya', 'Lima kamarnya', 'Lima tiangnya'],
    'limas': ['Lantai di dalam Rumah Limas dibuat…', 'Bertingkat-tingkat', 'Dari batu', 'Di bawah tanah',
              'Melingkar'],
    'siger': ['Siger dipakai oleh…', 'Pengantin perempuan Lampung', 'Penari Saman', 'Raja Bali',
              'Prajurit Dayak'],
    'dambus': ['Cara memainkan dambus adalah…', 'Dipetik', 'Ditiup', 'Digesek', 'Digoyang'],
    'baduy': ['Rumah adat Baduy dibangun dari…', 'Bambu, kayu, dan ijuk', 'Batu bata dan semen',
              'Besi dan kaca', 'Tanah liat saja'],
    'tanjidor': ['Tanjidor adalah kesenian musik dari…', 'Betawi', 'Bugis', 'Minangkabau', 'Asmat'],
    'joglo': ['Empat tiang utama penopang atap joglo disebut…', 'Saka guru', 'Gonjong', 'Pendapa', 'Kolong'],
    'rindik': ['Rindik terbuat dari bilah…', 'Bambu', 'Logam', 'Kaca', 'Batu'],
    'gendangbeleq': ['"Beleq" dalam bahasa Sasak berarti…', 'Besar', 'Kecil', 'Merah', 'Tua'],
    'rumahpanjang': ['Satu Rumah Panjang Dayak dihuni oleh…', 'Banyak keluarga', 'Hanya kepala suku',
                     'Hanya tamu', 'Hanya anak muda'],
    'bubungantinggi': ['Rumah Bubungan Tinggi berpanggung karena banyak dibangun di…', 'Tanah rawa dan tepi sungai',
                       'Puncak gunung', 'Padang pasir', 'Gua batu'],
    'lamin': ['Dinding dan tiang Rumah Lamin biasanya dihias dengan…', 'Ukiran dan lukisan khas Dayak',
              'Keramik Tiongkok', 'Kaca patri', 'Batik tulis'],
    'baloy': ['Rumah Baloy adalah rumah adat suku…', 'Tidung', 'Toraja', 'Sasak', 'Asmat'],
    'dulohupa': ['Rumah Dulohupa dipakai sebagai tempat…', 'Musyawarah adat', 'Menyimpan padi',
                 'Berdagang', 'Menenun'],
    'boyang': ['Boyang Adaq dalam adat Mandar diperuntukkan bagi…', 'Kaum bangsawan', 'Para nelayan',
               'Anak-anak', 'Pedagang asing'],
    'souraja': ['Dulu Rumah Souraja menjadi kediaman…', 'Raja dan keluarganya', 'Para petani',
                'Pedagang', 'Prajurit'],
    'buton': ['Dalam tradisi Buton, bagian-bagian rumah adat disambung dengan…', 'Pasak kayu', 'Paku besi',
              'Lem', 'Semen'],
    'sasadu': ['Bangunan Sasadu terbuka tanpa dinding, melambangkan…', 'Keterbukaan', 'Kemewahan',
               'Kerahasiaan', 'Peperangan'],
    'kakiseribu': ['Rumah Kaki Seribu disebut begitu karena…', 'Berdiri di atas sangat banyak tiang kayu',
                   'Punya seribu pintu', 'Dibangun oleh seribu orang', 'Dihiasi seribu kaki hewan'],
    'jew': ['Rumah Jew adalah rumah panjang suku…', 'Asmat', 'Dani', 'Kaili', 'Banjar'],
    'pikon': ['Pikon dimainkan dengan cara…', 'Ditempel di mulut sambil menarik talinya', 'Dipukul dengan kayu',
              'Digesek dengan busur', 'Digoyang seperti angklung'],
    'triton': ['Alat musik triton terbuat dari…', 'Cangkang kerang laut', 'Bambu', 'Kulit kambing', 'Tempurung kelapa'],
}


# Bentuk siluet rumah adat di pemandangan tab Alarm (lihat tools/pemandangan.py). Satu bentuk dipakai
# beberapa provinsi yang rumah adatnya serupa (mis. rumah panggung beratap limas di banyak daerah Melayu).
RUMAH_BENTUK = {
    'aceh': 'panggung', 'sumut': 'bolon', 'sumbar': 'gonjong', 'riau': 'panggung', 'kepri': 'panggung',
    'jambi': 'panggung', 'bengkulu': 'panggung', 'sumsel': 'panggung', 'lampung': 'panggung', 'babel': 'panggung',
    'banten': 'sunda', 'jakarta': 'kebaya', 'jabar': 'sunda', 'jateng': 'joglo', 'diy': 'joglo', 'jatim': 'joglo',
    'bali': 'candi_bentar', 'ntb': 'panggung', 'ntt': 'musalaki', 'kalbar': 'panjang', 'kalteng': 'panjang',
    'kalsel': 'bubungan_tinggi', 'kaltim': 'panjang', 'kaltara': 'panggung', 'gorontalo': 'panggung',
    'sulbar': 'panggung', 'sulteng': 'panggung', 'sulut': 'panggung', 'sultra': 'panggung', 'sulsel': 'tongkonan',
    'maluku': 'baileo', 'malut': 'baileo', 'papua': 'kariwari', 'papuabarat': 'kaki_seribu', 'papuaselatan': 'panjang',
    'papuatengah': 'honai', 'papuapegunungan': 'honai', 'papuabaratdaya': 'kaki_seribu',
}


def main():
    root = os.path.join(os.path.dirname(__file__), '..', 'gentawaktu', 'core', 'data')
    out = []
    for (pid, nama, pulau, rumah, musik, pakaian, topi, sapa, nada, bunyi, budaya) in P:
        out.append({'id': pid, 'nama': nama, 'pulau': pulau, 'rumah': 'Rumah ' + rumah,
                    'musik': {'n': musik[0], 'cara': musik[1]}, 'pakaian': pakaian,
                    'topi': {'n': topi[0], 'bentuk': topi[1]},
                    'sapaan': dict({'t': sapa[0], 'b': sapa[1], 'yakin': sapa[2]},
                                   **dict(zip(('siang', 'sore', 'malam'), WAKTU.get(sapa[0], ()))),
                                   **({'semua': True} if sapa[0] in SEPANJANG_HARI else {})),
                    'nada': nada, 'bunyi': bunyi, 'budaya': budaya, 'rumah_bentuk': RUMAH_BENTUK[pid]})
    assert len(out) == 38 and len({p['id'] for p in out}) == 38
    data = {'sumber': SUMBER, 'provinsi': out}
    with open(os.path.join(root, 'provinsi.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    path = os.path.join(root, 'budaya.json')
    with open(path, encoding='utf-8') as f:
        b = json.load(f)
    ada = {e['id'] for e in b['entri']}
    for (eid, k, pulau, n, d, src, r, isi) in BARU:
        if eid in ada:
            for e in b['entri']:          # perbarui materi yang sudah ada (mis. setelah teks diperbaiki)
                if e['id'] == eid:
                    e.update({'k': k, 'p': pulau, 'n': n, 'd': d, 'r': r, 'i': isi, 'q': SOAL[eid], 's': SUMBER[src]})
            continue
        b['entri'].append({'id': eid, 'k': k, 'p': pulau, 'n': n, 'd': d, 'r': r, 'i': isi, 'q': SOAL[eid],
                           's': SUMBER[src]})
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    ids = {e['id'] for e in b['entri']}
    hilang = [p['id'] for p in out if p['budaya'] not in ids]
    assert not hilang, hilang
    print('38 provinsi,', len(b['entri']), 'materi budaya')


if __name__ == '__main__':
    main()
