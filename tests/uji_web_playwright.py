"""Uji versi web Genta Waktu (Playwright): 6 skenario budaya + skenario alarm S1–S8 + perilaku aplikasi.

Jalankan:  python tests/uji_web_playwright.py
Opsional:  CHROME=/jalur/ke/chrome  (kosong = Chromium bawaan Playwright)
"""
import datetime
import json
import os
import sys

from playwright.sync_api import sync_playwright

URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'web', 'genta-waktu.html'))
CHROME = os.environ.get('CHROME')
hasil = []


_BD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gentawaktu', 'core', 'data',
                                  'budaya.json'), encoding='utf-8'))['entri']
JAWAB = {'soal': {e['q'][0]: e['q'][1] for e in _BD}, 'pulau': {e['n']: e['p'] for e in _BD}}

def cek(nama, ok, info=''):
    hasil.append((nama, bool(ok)))
    print(('LULUS ' if ok else 'GAGAL ') + nama + (' | ' + str(info) if info else ''))


def buka(ctx, store=None, clock=None):
    p = ctx.new_page()
    p.on('pageerror', lambda e: print('JS ERROR:', e))
    if clock:
        p.clock.install(time=clock)
    if store is not None:
        p.add_init_script('localStorage.setItem("genta-waktu", %s)' % json.dumps(json.dumps(store)))
    p.goto(URL)
    p.click('#open')
    return p


def editor_baru(p, ch=None, kat=None, dif=None):
    p.click('#fabAl'); p.wait_for_timeout(350)
    if ch:
        p.click('#rCh'); p.wait_for_timeout(350)
        p.click('#pCh .row[data-k="%s"]' % ch)
        if kat:
            p.select_option('#chKat', kat)
        if dif is not None:
            p.click('#chDif button[data-v="%d"]' % dif)
        p.click('#pCh [data-back]'); p.wait_for_timeout(350)


def uji_tantangan(p):
    """Uji alarm dari editor lalu tekan Matikan agar tantangan tampil."""
    p.click('#alTest'); p.wait_for_timeout(300)
    p.click('#rStop'); p.wait_for_timeout(300)


def selesaikan_pepatah(p):
    teks = p.evaluate("document.querySelector('#cBody div').textContent")
    p.fill('#ty', teks)


def st(p):
    return p.evaluate('window.__gentaWaktu.status()')


def maju(p, detik):
    """Majukan jam halaman; timer berjalan per detik."""
    p.clock.run_for(int(detik * 1000))


def berdering(p):
    return p.evaluate("document.querySelector('#ring').classList.contains('on')")


ALARM = lambda **kw: dict(dict(id=1, time='06:00', label='x', days=[1], sound='chime', vol=15, ch='math', bcat='semua',
                               adapt=True, dif=1, note='', speak=False, vib=False, on=True,
                               tunda_menit=5, tunda_maks=3, cek_bangun=False, lewati=''), **kw)
WIB = datetime.timezone(datetime.timedelta(hours=7))
JAM = lambda h, m, d=0: datetime.datetime(2026, 12, 2, h, m, d, tzinfo=WIB)   # Rabu 2 Des 2026
TANPA_NOTIF = {'mendatang': 0}

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Jakarta', locale='id-ID')

    # 1. Acak tidak pernah menghasilkan tantangan budaya
    p = buka(ctx)
    r = p.evaluate("""()=>{const T=window.__gentaWaktu,c={};for(let i=0;i<3000;i++){const x=T.pilihTantangan({ch:'mix'});c[x.key]=(c[x.key]||0)+1}
      return {c,antrean:T.antreanUmum()}}""")
    cek('Acak (3000x): hanya tantangan umum', all(k.startswith('umum:') for k in r['c']) and 'budaya' not in r['antrean'], r['c'])
    p.close()
    budaya = 0
    for _ in range(10):
        p = buka(ctx)
        editor_baru(p, 'mix')
        uji_tantangan(p)
        if p.query_selector('#bq') or 'Nusantara' in p.inner_text('#cTitle'):
            budaya += 1
        p.close()
    cek('Acak lewat UI (10x): tidak ada kuis budaya', budaya == 0)

    # 2. Matematika tetap matematika
    p = buka(ctx)
    editor_baru(p, 'math')
    uji_tantangan(p)
    p.fill('#ans', '-99999'); p.click('#ok'); p.wait_for_timeout(2500)
    cek('Matematika: tetap soal matematika setelah salah', p.query_selector('#q') and not p.query_selector('#bq'))
    p.close()

    # 3. Membaca info budaya (FYI, tab Budaya, kategori, detail) tidak memulai alarm/tantangan
    p = buka(ctx)
    SIMPAN = "(()=>{const d=JSON.parse(localStorage.getItem('genta-waktu'));delete d.st;return JSON.stringify(d)})()"
    awal = p.evaluate(SIMPAN)
    p.click('#fyi .t'); p.wait_for_timeout(400)
    fyi_ok = p.evaluate('window.__gentaWaktu.halaman()') == ['pDet']
    p.go_back(); p.wait_for_timeout(400)
    p.click('.tabbar button[data-t="budaya"]'); p.wait_for_timeout(250)
    p.click('#bdGrid .tile[data-k="tari"]'); p.wait_for_timeout(400)
    n_tari = p.locator('#katList .item').count()
    p.click('#katList .item >> nth=0'); p.wait_for_timeout(400)
    cek('Baca budaya: tidak memicu alarm/tantangan', fyi_ok and n_tari == 3 and not berdering(p)
        and not p.evaluate('window.__gentaWaktu.isRinging()') and p.evaluate(SIMPAN) == awal and p.evaluate('window.__gentaWaktu.status().dering') is None,
        {'tari': n_tari})
    p.close()

    # 4. Tanpa tantangan budaya aktif: semua info tetap terbaca
    p = buka(ctx, {'alarms': [ALARM()], 'agenda': []})
    p.click('.tabbar button[data-t="budaya"]'); p.wait_for_timeout(250)
    tiles = p.locator('#bdGrid .tile').count()
    p.fill('#bdQ', 'papua'); p.wait_for_timeout(150)
    cari = p.locator('#bdRes .item').count()
    cek('Tanpa alarm budaya: info tetap terbaca', tiles == 8 and cari >= 2, {'kategori': tiles, 'papua': cari})
    p.close()

    # 5. Tantangan budaya dipilih manual: berjalan sampai selesai, sesuai kategori
    p = buka(ctx)
    editor_baru(p, 'budaya', 'musik', 0)
    nilai = p.inner_text('#vCh')
    uji_tantangan(p)
    judul, soal = p.inner_text('#cTitle'), []
    for _ in range(12):
        if not berdering(p):
            break
        q = p.evaluate("""(J)=>{const q=document.querySelector('#bq').textContent;
          const b=[...document.querySelectorAll('#bo button')];
          let a=J.soal[q]||null;
          for(const n in J.pulau){if(q.startsWith(n+' berasal dari wilayah'))a=J.pulau[n]}
          const t=b.find(x=>x.textContent===a);if(t)t.click();return q+' => '+a}""", JAWAB)
        soal.append(q)
        p.wait_for_timeout(1100)
    cek('Budaya manual: kuis selesai, kategori musik', 'Alat Musik' in judul and not berdering(p) and len(soal) == 3
        and 'Kuis budaya' in nilai, soal)
    p.close()

    # 6. Antrean budaya & umum tidak bercampur + migrasi data lama
    p = buka(ctx)
    r = p.evaluate("""()=>{const T=window.__gentaWaktu;let b=0,u=0;
      for(let i=0;i<1000;i++){const x=T.pilihTantangan({ch:'budaya',bcat:'tari'});if(x.grup==='budaya'&&x.kat==='tari')b++}
      for(const c of ['shake','math','tap','type','dance','memory','mix'])for(let i=0;i<200;i++)if(T.pilihTantangan({ch:c}).grup!=='umum')u++;
      return {b,u,irisan:T.TANTANGAN_UMUM.filter(x=>T.TANTANGAN_BUDAYA.includes(x))}}""")
    cek('Antrean budaya & umum tidak bercampur', r['b'] == 1000 and r['u'] == 0 and r['irisan'] == [], r)
    p.close()
    p = buka(ctx, {'alarms': [ALARM(ch='kuis_alat_musik', bcat='xx')], 'agenda': []})
    cek('Data lama: jenis tak dikenal -> Matematika', 'Matematika' in p.inner_text('#alList .arow .ch'))
    p.close()

    # 7. Kesulitan adaptif: alarm budaya sungguhan, cepat tanpa salah -> naik; riwayat umum tak tersentuh
    wib = datetime.timezone(datetime.timedelta(hours=7))
    p = buka(ctx, {'alarms': [ALARM(id=5, time='06:00', days=[], ch='budaya', bcat='kuliner', dif=0)], 'agenda': []},
             clock=datetime.datetime(2026, 12, 2, 5, 59, 57, tzinfo=wib))
    p.clock.run_for(5000)
    bunyi = berdering(p)
    p.click('#rStop'); p.clock.run_for(400)
    kunci = {'Rendang': 'Sumatra', 'Papeda': 'Maluku & Papua', 'Gudeg': 'Jawa'}
    for _ in range(10):
        if not berdering(p):
            break
        p.evaluate("""(k)=>{const q=document.querySelector('#bq').textContent;let a=null;
          for(const n in k){if(q.startsWith(n+' berasal dari wilayah'))a=k[n]}
          const b=[...document.querySelectorAll('#bo button')];
          if(!a){const f=['Minangkabau','Sagu','Nangka muda'];const t=b.find(x=>f.includes(x.textContent));if(t)a=t.textContent}
          const t=b.find(x=>x.textContent===a);if(t)t.click()}""", kunci)
        p.clock.run_for(1500)
    adapt = p.evaluate("JSON.parse(localStorage.getItem('genta-waktu')).adapt")
    cek('Adaptif: budaya naik, umum tidak terpengaruh', bunyi and adapt.get('budaya:kuis') == 1
        and not any(k.startswith('umum:') for k in adapt), adapt)
    p.close()

    # 8. Perilaku aplikasi: tanpa gulir halaman, tombol kembali, kembali saat berdering
    p = buka(ctx)
    gulir_dok = p.evaluate('document.scrollingElement.scrollHeight <= innerHeight + 1')
    p.click('#alList .arow'); p.wait_for_timeout(350)
    p.click('#rCh'); p.wait_for_timeout(350)
    tumpuk = p.evaluate('window.__gentaWaktu.halaman()')
    p.go_back(); p.wait_for_timeout(350)
    p.go_back(); p.wait_for_timeout(350)
    kosong = p.evaluate('window.__gentaWaktu.halaman()')
    cek('Aplikasi: tanpa halaman panjang & kembali menutup layar', gulir_dok and tumpuk == ['pAl', 'pCh'] and kosong == [],
        {'tumpukan': tumpuk})
    p.click('#alList .arow'); p.wait_for_timeout(350)
    p.click('#alTest'); p.wait_for_timeout(400)
    p.go_back(); p.wait_for_timeout(400)
    cek('Saat berdering, tombol kembali tidak mematikan alarm', berdering(p))
    p.close()

    # 9. FYI budaya bisa disembunyikan untuk hari ini
    p = buka(ctx)
    p.click('#fyi .x'); p.wait_for_timeout(200)
    p.reload(); p.click('#open'); p.wait_for_timeout(200)
    cek('FYI budaya: bisa disembunyikan hari ini', p.evaluate("document.querySelector('#fyi').hidden"))
    p.close()

    # ================= SKENARIO ALARM (docs/RISET.md) =================
    def sesi(alarms, jam, atur=None, st0=None):
        d = {'alarms': alarms, 'agenda': [], 'atur': dict(TANPA_NOTIF, **(atur or {}))}
        if st0:
            d['st'] = st0
        return buka(ctx, d, clock=jam)

    # S1: Tunda -> berbunyi lagi setelah jeda, sisa berkurang
    p = sesi([ALARM(days=[3])], JAM(5, 59, 58))
    maju(p, 3)
    a = berdering(p) and 'sisa 3 kali' in p.inner_html('#rTundaN')
    p.click('#rTunda'); maju(p, 1)
    b = not berdering(p) and len(st(p)['tertunda']) == 1 and '06:05' in p.inner_text('#next')
    maju(p, 5 * 60)
    c = berdering(p) and 'Ulang 1/3' in p.inner_text('#rInfo') and 'sisa 2 kali' in p.inner_html('#rTundaN')
    cek('S1 Tunda: berbunyi lagi 06:05, sisa tunda berkurang', a and b and c, {'a': a, 'b': b, 'c': c})
    p.close()

    # S1b: jatah tunda habis -> hanya Matikan
    p = sesi([ALARM(days=[3], tunda_maks=1)], JAM(5, 59, 58))
    maju(p, 3); p.click('#rTunda'); maju(p, 5 * 60 + 1)
    cek('S1 Jatah tunda habis: tombol Tunda hilang', berdering(p) and p.is_hidden('#rTunda') and p.is_visible('#rHabis'))
    p.close()

    # S2+S3: tidak ada respons -> tunda otomatis 2x -> terlewat (06:00, 06:06, 06:12)
    p = sesi([ALARM(days=[3], tunda_maks=2, label='Bangun pagi')], JAM(5, 59, 58), {'bunyi_maks': 1})
    maju(p, 3)
    maju(p, 61)
    oto = (not berdering(p)) and p.is_visible('#nt-td1') and '06:06' in p.inner_text('#nt-td1') and '1/2' in p.inner_text('#nt-td1')
    maju(p, 5 * 60)
    ke2 = berdering(p)
    maju(p, 61 + 5 * 60 + 61)
    s_ = st(p)
    lw = s_['terlewat'][-1] if s_['terlewat'] else {}
    p.wait_for_timeout(50)
    cek('S2 Tanpa respons: ditunda otomatis + notifikasi', oto and ke2)
    cek('S3 Terlewat setelah 3x dibangunkan: notifikasi menetap + spanduk',
        not berdering(p) and lw.get('dicoba') == ['06:00', '06:06', '06:12'] and lw.get('alasan') == 'tidak_ada_respons'
        and p.is_visible('#nt-lewat') and 'terlewat' in p.inner_text('#bans .ban.red'), lw)
    maju(p, 20)
    tetap = p.is_visible('#nt-lewat')
    p.click('#bans .ban.red [data-a=lihat]'); p.wait_for_timeout(350)
    cek('S3 Riwayat terlewat bisa dibuka; notifikasi tidak hilang sendiri',
        tetap and p.evaluate('window.__gentaWaktu.halaman()') == ['pLewat'] and 'Bangun pagi' in p.inner_text('#lwList')
        and not p.query_selector('#bans .ban.red'))
    p.close()

    # S4: tab/HP mati melewati jadwal -> terlewat "tidak sempat berbunyi"
    lalu = JAM(5, 0).timestamp()
    p = sesi([ALARM(days=[3])], JAM(7, 0), st0={'terakhir_aktif': lalu, 'fired': []})
    maju(p, 1)
    lw = st(p)['terlewat']
    cek('S4 HP mati: ditandai tidak sempat berbunyi', len(lw) == 1 and lw[0]['alasan'] == 'tidak_sempat' and lw[0]['jam'] == '06:00'
        and 'Tidak sempat' in p.inner_text('#bans'), lw)
    p.close()

    # S5: notifikasi alarm mendatang -> Lewati sekali; jadwal berulang tetap aktif
    p = sesi([ALARM(days=[0, 1, 2, 3, 4, 5, 6])], JAM(5, 35), {'mendatang': 30})
    maju(p, 1); a = p.is_visible('#nt-m1')
    maju(p, 5 * 60); a = a or p.is_visible('#nt-m1')
    p.click('#nt-m1 >> text=Lewati sekali'); p.wait_for_timeout(100)
    lencana = p.locator('#alList .skip').count() == 1
    maju(p, 26 * 60)
    al = p.evaluate('window.__gentaWaktu.alarms()')[0]
    cek('S5 Lewati sekali dari notifikasi mendatang', a and lencana and not berdering(p) and al['on'] and al['lewati'] == ''
        and 'Kam 06:00' in p.inner_text('#next'), {'notif': a, 'lencana': lencana, 'next': p.inner_text('#next')})
    p.close()

    # S6: dua alarm pada menit yang sama -> antre; S7 cek bangun; Selamat Pagi
    p = sesi([ALARM(id=1, days=[3], ch='type', sound='gamelan', cek_bangun=True, label='Satu'),
              ALARM(id=2, days=[3], ch='type', label='Dua')], JAM(5, 59, 58), {'cek_bangun_menit': 2})
    maju(p, 3)
    antre = berdering(p) and p.text_content('#rLabel') == 'Satu' and len(st(p)['antrean']) == 1
    p.click('#rStop'); maju(p, 0.4)
    selesaikan_pepatah(p); maju(p, 1.5)
    kedua = berdering(p) and p.text_content('#rLabel') == 'Dua'
    pagi, fyi = p.inner_text('#pgSapa'), p.inner_text('#pgFyi')
    p.click('#rStop'); maju(p, 0.4); selesaikan_pepatah(p); maju(p, 1.5)
    cek('S6 Dua alarm menit sama: berbunyi bergantian', antre and kedua)
    cek('Selamat Pagi: sapaan daerah dari nada + kartu FYI', pagi == 'Sugeng enjing!' and 'FYI' in fyi and 'Joglo' in fyi, pagi)
    p.click('#pgOk')
    maju(p, 2 * 60 + 1)
    tanya = p.is_visible('#nt-cek')
    maju(p, 61)
    lagi = berdering(p) and 'masih bangun' in p.inner_text('#rInfo') and p.is_hidden('#rTunda')
    cek('S7 Cek bangun: tidak dijawab -> berdering lagi tanpa tunda', tanya and lagi, {'tanya': tanya})
    p.close()
    p = sesi([ALARM(days=[3], ch='type', cek_bangun=True)], JAM(5, 59, 58), {'cek_bangun_menit': 2})
    maju(p, 3); p.click('#rStop'); maju(p, 0.4); selesaikan_pepatah(p); maju(p, 1.5); p.click('#pgOk')
    maju(p, 2 * 60 + 1); p.click('#nt-cek >> text=Ya, aku bangun'); maju(p, 90)
    cek('S7 Cek bangun dijawab: tidak berdering lagi', not berdering(p) and st(p)['cek_bangun'] is None)
    p.close()

    # S8 + S10: mode uji tidak mengubah status mesin
    p = sesi([ALARM(days=[3])], JAM(9, 0))
    sebelum = st(p); sebelum.pop('terakhir_aktif', None)
    p.click('#alList .arow'); p.wait_for_timeout(350); p.click('#alTest'); p.wait_for_timeout(200)
    p.click('#rTunda'); maju(p, 1)
    sesudah = st(p); sesudah.pop('terakhir_aktif', None)
    cek('S10 Mode uji: Tunda tidak menjadwalkan apa pun', not berdering(p) and sebelum['tertunda'] == sesudah['tertunda'] == []
        and sesudah['terlewat'] == [])
    p.close()

    # Aplikasi: pengaturan & editor bangunkan ulang adalah layar terpisah
    p = buka(ctx)
    p.click('#gear'); p.wait_for_timeout(350)
    a = p.evaluate('window.__gentaWaktu.halaman()') == ['pSet'] and p.locator('#stCekList .row').count() == 4
    p.go_back(); p.wait_for_timeout(350)
    p.click('#fabAl'); p.wait_for_timeout(350); p.click('#rUlang'); p.wait_for_timeout(350)
    p.click('#tdKali button[data-v="2"]'); p.click('#tdJeda button[data-v="10"]')
    expl = p.evaluate("[...document.querySelectorAll('#tdExpl .tl span')].map(x=>x.textContent).join(' → ')")
    p.click('#pTunda [data-back]'); p.wait_for_timeout(350)
    cek('Pengaturan & Bangunkan ulang: layar terpisah, penjelasan jadwal', a and '06:00 → 06:15 → 06:30 → terlewat' in expl
        and p.inner_text('#vTunda') == '10 mnt · 2×', expl)
    p.close()

    # 38 provinsi: pilih provinsi asal -> rumah adat di langit, topi, nada alarm baru, daftar nada per pulau
    p = buka(ctx, clock=JAM(7, 0))
    p.click('#gear'); p.wait_for_timeout(350)
    p.click('#stProv'); p.wait_for_timeout(350)
    jumlah = p.locator('#pvList .row').count()
    p.click('#pvList .row[data-p="sulsel"]'); p.wait_for_timeout(350)
    nama = p.inner_text('#stProvN')
    p.go_back(); p.wait_for_timeout(350)
    rumah = p.locator('#langit .rumah svg').count() == 1
    p.click('#fabAl'); p.wait_for_timeout(350)
    nada = p.inner_text('#vNada')
    p.click('#rNada'); p.wait_for_timeout(350)
    seksi = p.evaluate("[...document.querySelectorAll('#nList .sec')].map(x=>x.textContent)")
    n_daerah = p.locator('#nList .row .gi').count()
    cek('38 provinsi: pilih asal, rumah adat, nada alarm baru, nada per pulau',
        jumlah == 38 and nama == 'Sulawesi Selatan' and rumah and 'Sulawesi Selatan' in nada
        and seksi[0] == 'Dari provinsimu' and n_daerah == 39, {'n': jumlah, 'nada': nada, 'seksi': seksi[:3], 'daerah': n_daerah})
    p.close()
    br.close()

gagal = [h for h in hasil if not h[1]]
print('\n%d/%d lulus' % (len(hasil) - len(gagal), len(hasil)))
sys.exit(1 if gagal else 0)
