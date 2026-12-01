"""Buat ulang tangkapan layar di docs/tangkapan dari versi web (desain sama dengan aplikasi Kivy).

Butuh: pip install playwright pillow, lalu `playwright install chromium` (atau set CHROME=/path/ke/chrome).
Jalankan:  python tools/tangkapan_web.py
"""

import datetime
import json
import os

from PIL import Image
from playwright.sync_api import sync_playwright

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'file://' + os.path.join(AKAR, 'web', 'genta-waktu.html')
OUT = os.path.join(AKAR, 'docs', 'tangkapan')
WIB = datetime.timezone(datetime.timedelta(hours=7))
ALARM = dict(id=1, time='06:00', label='Kuliah pagi', days=[1, 2, 3, 4, 5], sound='sulsel', vol=15, ch='type',
             bcat='semua', adapt=True, dif=1, note='', speak=False, vib=False, on=True, tunda_menit=5, tunda_maks=3,
             cek_bangun=False, lewati='', naik=True)
AGENDA = [dict(id=1, time='09:00', date='', text='Kuliah Pemrograman Mobile', snd='suling', vol=55, rep=30, speak=True),
          dict(id=2, time='19:30', date='', text='Minum obat', snd='talempong', vol=90, rep=15, speak=True)]


def halaman(ctx, jam, menit=0, detik=0, provinsi='sulsel', alarm=None):
    p = ctx.new_page()
    p.clock.install(time=datetime.datetime(2026, 12, 2, jam, menit, detik, tzinfo=WIB))   # Rabu
    data = {'atur': {'provinsi': provinsi, 'mendatang': 0}, 'alarms': [alarm or ALARM], 'agenda': AGENDA}
    p.add_init_script('localStorage.setItem("genta-waktu", %s)' % json.dumps(json.dumps(data)))
    p.goto(URL)
    p.click('#open')
    p.wait_for_timeout(500)
    return p


def foto(p, nama):
    p.wait_for_timeout(450)
    p.screenshot(path=os.path.join(OUT, nama + '.png'))
    print('  ', nama)


def main():
    os.makedirs(OUT, exist_ok=True)
    chrome = os.environ.get('CHROME')
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=chrome, args=['--no-sandbox']) if chrome else pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                             timezone_id='Asia/Jakarta', locale='id-ID')
        p = halaman(ctx, 7)
        foto(p, '01-alarm')
        p.click('#alList .arow'); foto(p, '02-ubah-alarm')
        p.click('#rUlang'); foto(p, '03-bangunkan-ulang')
        p.go_back(); p.go_back(); p.wait_for_timeout(300)
        p.click('#gear'); foto(p, '04-pengaturan')
        p.click('#stProv'); foto(p, '04b-provinsi-asal')
        p.go_back(); p.go_back(); p.wait_for_timeout(300)
        p.click('#alList .arow'); p.wait_for_timeout(300); p.click('#rNada'); foto(p, '04c-nada-daerah')
        p.close()
        for jam, nama in ((13, '01b-alarm-siang'), (21, '01c-alarm-malam')):
            p = halaman(ctx, jam, provinsi='sumbar' if jam == 21 else 'papuapegunungan')
            foto(p, nama)
            p.close()
        # berdering -> tantangan -> Selamat Pagi
        p = halaman(ctx, 5, 59, 58)
        p.clock.run_for(3000)
        foto(p, '05-dering')
        p.click('#rStop'); p.clock.run_for(400)
        foto(p, '06-tantangan')
        p.fill('#ty', p.evaluate("document.querySelector('#cBody div').textContent"))
        p.clock.run_for(1500)
        foto(p, '07-selamat-pagi')
        p.close()
        p = halaman(ctx, 7)
        p.click('.tabbar [data-t="budaya"]'); foto(p, '08-budaya')
        p.click('#bdGrid .tile[data-k="rumah"]'); p.wait_for_timeout(300)
        p.click('#katList .item >> nth=0'); foto(p, '09-detail')
        p.close()
        p = halaman(ctx, 7)
        p.click('.tabbar [data-t="ingat"]'); foto(p, '10-pengingat')
        p.close()
        br.close()
    ringkasan()


def ringkasan():
    nama = ['01-alarm', '01c-alarm-malam', '04b-provinsi-asal', '05-dering', '07-selamat-pagi', '08-budaya']
    ims = [Image.open(os.path.join(OUT, n + '.png')).resize((390, 844)) for n in nama]
    o = Image.new('RGB', (len(ims) * 410 + 10, 864), '#FFF7EC')
    for i, im in enumerate(ims):
        o.paste(im, (10 + i * 410, 10))
    o.save(os.path.join(OUT, 'ringkasan.png'))
    print('   ringkasan')


if __name__ == '__main__':
    main()
