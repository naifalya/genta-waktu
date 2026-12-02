"""Bangun ulang aset aplikasi Kivy dari sumber SVG di tools/ikon.py.

Menghasilkan:
- gentawaktu/assets/icons/<nama>.png   ikon garis putih (diwarnai saat runtime)
- gentawaktu/assets/images/maskot/<suasana>_<nada|polos>.png   Si Genta (tools/maskot.py)
- gentawaktu/assets/images/genta.png, gunungan.png, sulur.png, tumpal.png
- gentawaktu/assets/images/icon.png (ikon aplikasi: Si Genta di atas nila) dan presplash.png

Kebutuhan: rsvg-convert (paket librsvg2-bin) dan Pillow.
Jalankan:  python tools/generate_assets.py
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import maskot  # noqa: E402
import pemandangan  # noqa: E402
from ikon import GENTA, GUNUNGAN, IKON, SULUR, svg_ikon  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..', 'gentawaktu', 'assets')
ICONS, IMAGES, FONTS = (os.path.join(ROOT, d) for d in ('icons', 'images', 'fonts'))
# Pewarna Alam: nila (latar ikon), kunyit (genta), mori (latar presplash)
NILA, MORI, EMAS = (44, 70, 168), (255, 247, 236), '#FFB81C'
MASKOT = os.path.join(IMAGES, 'maskot')


def render(svg, out, w, h=None):
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as f:
        f.write(svg)
    try:
        subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h or w), f.name, '-o', out], check=True)
    finally:
        os.unlink(f.name)


def ikon_aplikasi(path, size=512):
    tmp = path + '.genta.png'
    render(maskot.svg('senang'), tmp, int(size * .72))
    bg = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    m = Image.new('L', (size, size), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size, size], int(size * .23), fill=255)
    bg.paste(Image.new('RGBA', (size, size), NILA + (255,)), (0, 0), m)
    g = Image.open(tmp)
    bg.alpha_composite(g, ((size - g.width) // 2, (size - g.height) // 2))
    bg.save(path)
    os.unlink(tmp)


def tumpal(path):
    """Pita tumpal (deret segitiga, pucuk rebung) putih; diulang horizontal sebagai tekstur."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="16"><path d="M0 16 16 0 32 16z" fill="#FFFFFF"/></svg>')
    render(svg, path, 32, 16)


def presplash(path):
    """Layar pembuka: tenun samar, pita tumpal, Si Genta besar, nama, tagline, dan 4 Si Genta bertopi daerah."""
    from PIL import ImageDraw, ImageFont
    w, h = 1080, 1920
    bg = Image.new('RGBA', (w, h), NILA + (255,))
    tenun = Image.open(os.path.join(IMAGES, 'tenun.png')).convert('RGBA')
    pola = Image.new('RGBA', tenun.size, (255, 255, 255, 0))
    pola.putalpha(tenun.getchannel('A').point(lambda a: a * 18 // 100))     # tenun putih ~18% (samar)
    for x in range(0, w, pola.width):
        for y in range(0, h, pola.height):
            bg.alpha_composite(pola, (x, y))
    pita = Image.open(os.path.join(IMAGES, 'tumpal.png')).convert('RGBA').resize((64, 32), Image.NEAREST)
    kunyit = Image.new('RGBA', pita.size, (255, 184, 28, 255))
    kunyit.putalpha(pita.getchannel('A'))
    for x in range(0, w, pita.width):                       # pucuk rebung di atas (terbalik) dan bawah
        bg.alpha_composite(kunyit.transpose(Image.FLIP_TOP_BOTTOM), (x, 0))
        bg.alpha_composite(kunyit, (x, h - pita.height))

    def genta(suasana, kunci, ukuran, xy):
        tmp = path + '.%s.png' % kunci
        render(maskot.svg(suasana, kunci), tmp, ukuran)
        bg.alpha_composite(Image.open(tmp).convert('RGBA'), xy)
        os.unlink(tmp)

    genta('senang', '', 460, ((w - 460) // 2, 470))
    d = ImageDraw.Draw(bg)
    judul = ImageFont.truetype(os.path.join(FONTS, 'Poppins-Bold.ttf'), 112)
    isi = ImageFont.truetype(os.path.join(FONTS, 'Inter-Medium.otf'), 42)
    d.text((w / 2, 1040), 'Genta Waktu', font=judul, fill=(255, 184, 28), anchor='mm')
    d.text((w / 2, 1130), 'Bangun bareng budaya Nusantara', font=isi, fill=(255, 247, 236, 220), anchor='mm')
    for i, prov in enumerate(('aceh', 'jateng', 'bali', 'papua')):            # topi dari barat ke timur
        genta('senang', prov, 170, (int(w / 2 - 2 * 190 + i * 190 + 10), 1260))
    bg.convert('RGB').save(path)


def main():
    import shutil
    shutil.rmtree(MASKOT, ignore_errors=True)
    for d in (ICONS, IMAGES, FONTS, MASKOT):
        os.makedirs(d, exist_ok=True)
    for nama in IKON:
        render(svg_ikon(nama, '#FFFFFF', 1.75, 96), os.path.join(ICONS, nama + '.png'), 96)
    render(GENTA.format(emas=EMAS, kilau='#F6E3B4'), os.path.join(IMAGES, 'genta.png'), 256)
    # putih agar bisa diwarnai di Kivy (Image.color): kunyit di kartu nila, nila di layar Selamat Pagi
    render(GUNUNGAN.format(warna='#FFFFFF', tebal=2.2), os.path.join(IMAGES, 'gunungan.png'), 320)
    render(SULUR.format(warna='#FFFFFF'), os.path.join(IMAGES, 'sulur.png'), 192)
    tumpal(os.path.join(IMAGES, 'tumpal.png'))
    # pemandangan kepala tab Alarm (langit ikut jam) dan tekstur tenun untuk latar layar lain
    for w in ('pagi', 'siang', 'malam'):
        render(pemandangan.pemandangan(w), os.path.join(IMAGES, 'langit_%s.png' % w), 1080, 914)
        # tanpa rumah: dipakai bila provinsi asal sudah dipilih (rumahnya ditumpuk terpisah)
        render(pemandangan.pemandangan(w, tanpa_rumah=True), os.path.join(IMAGES, 'langit_%s_dasar.png' % w), 1080, 914)
    os.makedirs(os.path.join(IMAGES, 'rumah'), exist_ok=True)
    for bentuk in pemandangan.RUMAH:   # siluet putih, diwarnai di Kivy sesuai waktu (Image/Color)
        render(pemandangan.lapisan_rumah(bentuk), os.path.join(IMAGES, 'rumah', bentuk + '.png'), 1080, 914)
    tenun = ('<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28"><g fill="none" stroke="#2C46A8" stroke-opacity=".07" '
             'stroke-width="1.2"><path d="M14 2 26 14 14 26 2 14Z"/><path d="M14 8 20 14 14 20 8 14Z"/></g>'
             '<circle cx="14" cy="14" r="1.4" fill="#FFB81C" fill-opacity=".45"/><circle cx="0" cy="0" r="1.2" fill="#C8361F" '
             'fill-opacity=".25"/><circle cx="28" cy="28" r="1.2" fill="#C8361F" fill-opacity=".25"/>'
             '<circle cx="28" cy="0" r="1.2" fill="#C8361F" fill-opacity=".25"/><circle cx="0" cy="28" r="1.2" fill="#C8361F" fill-opacity=".25"/></svg>')
    render(tenun, os.path.join(IMAGES, 'tenun.png'), 84, 84)
    ikon_aplikasi(os.path.join(IMAGES, 'icon.png'))
    presplash(os.path.join(IMAGES, 'presplash.png'))
    n = 0
    for su in ('tidur', 'ngantuk', 'senang', 'ceria', 'panik'):
        for bentuk in [''] + list(maskot.AKSESORI):      # 38 topi adat + polos
            render(maskot.svg(su, bentuk), os.path.join(MASKOT, '%s_%s.png' % (su, bentuk or 'polos')), 240)
            n += 1
    print('Selesai:', len(IKON), 'ikon +', n, 'maskot + gambar')


if __name__ == '__main__':
    main()
