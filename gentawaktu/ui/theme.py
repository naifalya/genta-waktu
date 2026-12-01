"""Token desain Genta Waktu: "Pewarna Alam Ceria".

Warna diambil dari pewarna alam tenun & batik Nusantara, dan setiap warna punya satu fungsi:
- nila (indigo)      : aksi utama dan elemen aktif (tombol, saklar, tab terpilih, tautan)
- kunyit (kuning)    : sorotan dan ornamen (angka alarm berikutnya, pita tumpal, label FYI)
- mengkudu (merah)   : hal mendesak (layar dering, alarm terlewat, hapus)
- daun (hijau)       : hanya untuk status berhasil
- soga & mori        : teks (cokelat soga) di atas latar kain mori (krem)
Ornamen: pita tumpal/pucuk rebung, gunungan wayang, sulur. Bukan pola batik penuh.
Maskot: Si Genta (tools/maskot.py), aksesori kepalanya mengikuti daerah nada alarm.
Huruf: Poppins (angka & judul, ceria dan membulat) + Inter (teks).
Token ini sama dengan variabel CSS di web/genta-waktu.html.
"""
import os

from kivy.core.text import LabelBase
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex as hx

ASSETS = os.path.join(os.path.dirname(__file__), '..', 'assets')
FONTS = os.path.join(ASSETS, 'fonts')
ICONS = os.path.join(ASSETS, 'icons')
IMAGES = os.path.join(ASSETS, 'images')


def _a(hexa, alfa):
    c = hx(hexa)
    return (c[0], c[1], c[2], alfa)


C = {
    'bg': hx('#FFF7EC'),          # mori
    's1': hx('#FFFFFF'),
    's2': hx('#FBEEDB'),
    's3': hx('#F2DFC2'),
    'line': _a('#2A1B10', .10),
    'text': hx('#2A1B10'),        # soga
    'muted': hx('#76604B'),
    'faint': hx('#A08670'),
    'nila': hx('#2C46A8'),
    'nila_d': hx('#1C2F78'),
    'nila_s': hx('#E4EAFA'),
    'kunyit': hx('#FFB81C'),
    'kunyit_d': hx('#8C5E00'),
    'kunyit_dd': hx('#D99100'),
    'kunyit_s': hx('#FFF0C7'),
    'mengkudu': hx('#C8361F'),
    'mengkudu_d': hx('#962611'),
    'mengkudu_s': hx('#FDE3DD'),
    'daun': hx('#178A57'),
    'daun_s': hx('#DDF3E7'),
    'putih': hx('#FFFFFF'),
    # peran (nama lama tetap dipakai modul UI): "gold" = aksi utama = nila
    'gold': hx('#2C46A8'),
    'gold_hi': hx('#2C46A8'),
    'gold_d': hx('#1C2F78'),
    'gold_soft': hx('#E4EAFA'),
    'on_gold': hx('#FFFFFF'),
    'red': hx('#C8361F'),
    'red_d': hx('#962611'),
    'paper': hx('#FFFFFF'),
    'paper2': hx('#FBEEDB'),
    'ink': hx('#2A1B10'),
    'ink_muted': hx('#76604B'),
    'success': hx('#178A57'),
    'danger': hx('#C8361F'),
}
# nama lama yang masih dipakai modul tantangan
C.update({'surface': C['s1'], 'surface2': C['s2'], 'surface3': C['s3'], 'primary': C['gold'],
          'ring_mid': C['gold_d'], 'bayang': (0, 0, 0, 0)})

# warna pad tantangan memori (bernomor juga, tidak hanya warna): empat pewarna alam
MEMORI = [hx('#C8361F'), hx('#178A57'), hx('#2C46A8'), hx('#FFB81C')]

# gerak: masuk melambat (decelerate), keluar mempercepat, tekan memantul; durasi pendek
GERAK = {'masuk': 'out_cubic', 'keluar': 'in_cubic', 'pantul': 'out_back', 'cepat': .15, 'sedang': .25, 'lambat': .3}

R = {'sm': dp(12), 'md': dp(16), 'lg': dp(20), 'xl': dp(24), 'pill': dp(999)}
SP = {'xs': dp(4), 'sm': dp(8), 'md': dp(12), 'lg': dp(16), 'xl': dp(20), 'xxl': dp(28)}
TOUCH = dp(48)

FONT_BODY, FONT_MED, FONT_DISP, FONT_LIGHT = 'GentaBody', 'GentaMed', 'GentaDisp', 'GentaDisp'
T = {'jam': 36, 'h1': 30, 'h2': 20, 'judul': 17, 'isi': 16, 'kecil': 14, 'mini': 12.5}


def daftar_font():
    f = lambda n: os.path.join(FONTS, n)
    LabelBase.register(FONT_BODY, f('Inter-Regular.otf'), fn_bold=f('Inter-SemiBold.otf'))
    LabelBase.register(FONT_MED, f('Inter-Medium.otf'), fn_bold=f('Inter-SemiBold.otf'))
    LabelBase.register(FONT_DISP, f('Poppins-Medium.ttf'), fn_bold=f('Poppins-Bold.ttf'))


def ikon(nama):
    return os.path.join(ICONS, nama + '.png')


def gambar(nama):
    return os.path.join(IMAGES, nama)


def fs(nama):
    return sp(T[nama])


def maskot(suasana='senang', nada=''):
    """Gambar Si Genta. Topinya mengikuti provinsi pemilik nada (38 provinsi); nada umum = tanpa topi."""
    from ..core import provinsi
    p = provinsi.dari_nada(nada) or provinsi.by_id(nada)
    bentuk = p['topi']['bentuk'] if p else 'polos'
    return os.path.join(ASSETS, 'images', 'maskot', '%s_%s.png' % (suasana, bentuk))


def kunci_topi(nada):
    """Topi Si Genta: ikut nada daerah alarm; bila nadanya umum (atau tidak ada alarm), ikut provinsi asal."""
    from kivy.app import App

    from ..core import provinsi
    if provinsi.dari_nada(nada):
        return nada
    ctl = getattr(App.get_running_app(), 'ctl', None)
    return ctl.atur.get('provinsi', '') if ctl else ''


def nada_daerah(daerah):
    """Kunci nada provinsi asal materi budaya (Si Genta ikut berpakaian daerah itu), atau '' bila lintas daerah."""
    from ..core import provinsi
    p = provinsi.dari_teks(daerah)
    return p['nada'] if p else ''


def waktu_langit(jam, ikut_jam=True):
    """Suasana pemandangan tab Alarm: 'pagi' (04-10), 'siang' (10-18), 'malam'. Tanpa 'ikut jam' selalu pagi."""
    if not ikut_jam:
        return 'pagi'
    return 'pagi' if 4 <= jam < 10 else 'siang' if 10 <= jam < 18 else 'malam'


# warna siluet rumah adat di pemandangan, per suasana (sama dengan tools/pemandangan.py)
WARNA_RUMAH = {'pagi': hx('#7A3B2E'), 'siang': hx('#3D2A24'), 'malam': hx('#0E1636')}


def gambar_langit(suasana, provinsi_id=''):
    """(gambar dasar, gambar rumah atau None). Tanpa provinsi: pemandangan lintas daerah (4 rumah adat)."""
    from ..core import provinsi
    p = provinsi.by_id(provinsi_id)
    if not p:
        return gambar('langit_%s.png' % suasana), None
    return gambar('langit_%s_dasar.png' % suasana), gambar(os.path.join('rumah', p['rumah_bentuk'] + '.png'))
