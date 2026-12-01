"""Si Genta: maskot Genta Waktu. Satu sumber SVG untuk web (disalin ke JS) dan Kivy (dirender ke PNG).

Suasana hati: tidur (menunggu alarm), senang (sudah bangun), panik (berdering).
Aksesori kepala mengikuti provinsi nada alarm (38 provinsi, lihat core/data/provinsi.json),
jadi budaya terlihat tanpa perlu teks. Contoh: blangkon (Jawa Tengah), siger (Lampung),
ti'i langga (NTT), songkok recca (Sulawesi Selatan), topi kasuari (Papua Barat Daya).
"""
GARIS = '#2A1B10'

# bentuk dasar yang dipakai ulang
_TUDUNG = 'M34 51c0-16 11-27 26-27s26 11 26 27c-8-4-17-6-26-6s-18 2-26 6z'          # menutup kubah kepala
_IKAT = 'M33 49c18-8 36-8 54 0l-1 9c-17-6-35-6-52 0z'                                 # ikat kepala melingkar
_PECI = 'M36 50 38 30q22-6 44 0l2 20q-24-6-48 0z'                                      # peci / songkok


def _titik(warna, titik, r=1.8):
    return '<g fill="%s" stroke="none">%s</g>' % (warna, ''.join('<circle cx="%s" cy="%s" r="%s"/>' % (x, y, r) for x, y in titik))


def _bulu(x, y, tinggi, miring, isi, ujung=None):
    """Sehelai bulu (enggang, cenderawasih, kasuari) yang tegak dari titik (x, y)."""
    g = '<g transform="rotate(%s %s %s)">' % (miring, x, y)
    g += '<path d="M%s %s c-5-%s-3-%s %s-%s c5 %s 6 %s 0 %sz" fill="%s"/>' % (
        x - 2, y, tinggi * .45, tinggi * .8, 2, tinggi, tinggi * .25, tinggi * .6, tinggi, isi)
    if ujung:
        g += '<path d="M%s %s c1.5 %s 1.5 %s -.5 %s c-2 -%s -2 -%s .5 -%sz" fill="%s" stroke="none"/>' % (
            x, y - tinggi + 1, tinggi * .1, tinggi * .2, tinggi * .25, tinggi * .1, tinggi * .2, tinggi * .2, ujung)
    return g + '</g>'


AKSESORI = {
    # ---------------- Sumatra
    'meukeutop': ('<path d="M40 50C38 30 46 9 60 7c14 2 22 23 20 43-12-4-28-4-40 0z" fill="#C8361F"/>'
                  '<path d="M41 41q19-5 38 0" stroke="#FFB81C" stroke-width="5" fill="none"/>'
                  '<path d="M43 30q17-4 34 0" stroke="#178A57" stroke-width="5" fill="none"/>'
                  '<path d="M48 19q12-3 24 0" stroke="#2A1B10" stroke-width="4" fill="none"/>'
                  '<circle cx="60" cy="6" r="3.5" fill="#FFB81C"/>'),
    'ulos': ('<path d="%s" fill="#8E1B1B"/><path d="M84 48l9 9-7 3z" fill="#8E1B1B"/>' % _IKAT
             + '<path d="M38 51l4-3 4 3 4-3 4 3 4-3 4 3 4-3 4 3 4-3 4 3 4-3 4 3" fill="none" stroke="#fff" stroke-width="1.8"/>'),
    'tengkuluk': ('<path d="M35 46c-7-3-12-9-14-18 7 4 13 6 19 6zM85 46c7-3 12-9 14-18-7 4-13 6-19 6z" fill="#C8361F"/>'
                  '<path d="M33 52c0-15 12-25 27-25s27 10 27 25c-9-4-18-5-27-5s-18 1-27 5z" fill="#C8361F"/>'
                  '<path d="M36 45c15-5 33-5 48 0" fill="none" stroke="#FFB81C" stroke-width="3.5"/>'
                  '<g fill="#FFB81C" stroke="none"><path d="M60 31l3 5-3 5-3-5z"/></g>'),
    'tanjak': ('<path d="%s" fill="#A3122A"/><path d="M68 32 90 12l-4 30z" fill="#A3122A"/>' % _TUDUNG
               + '<path d="M36 46q24-7 48 0" fill="none" stroke="#FFB81C" stroke-width="3"/>' + _titik('#FFB81C', [(50, 36), (60, 32), (70, 36), (84, 24)])),
    'tanjak2': ('<path d="%s" fill="#0F6E6E"/><path d="M68 32 90 12l-4 30z" fill="#0F6E6E"/>' % _TUDUNG
                + '<path d="M36 46q24-7 48 0" fill="none" stroke="#FFB81C" stroke-width="3"/>' + _titik('#FFB81C', [(50, 36), (60, 32), (70, 36), (84, 24)])),
    'lacak': ('<path d="M34 51C34 40 40 27 60 23c14 0 24 8 26 28-16-5-36-5-52 0z" fill="#B0122B"/>'
              '<path d="M44 30 52 8l12 18z" fill="#B0122B"/><path d="M36 46q24-7 48 0" fill="none" stroke="#FFB81C" stroke-width="3"/>'
              + _titik('#FFB81C', [(52, 14), (56, 22)])),
    'destar': ('<path d="%s" fill="#6B3A1E"/>' % _TUDUNG
               + '<path d="M38 44l18-16M48 46l22-20M62 46l18-14" stroke="#FFB81C" stroke-width="2.5" fill="none"/>'
               + '<path d="M80 40l10 4-8 6z" fill="#6B3A1E"/>'),
    'mahkota': ('<path d="M36 50h48v-9H36z" fill="#FFB81C"/>'
                '<path d="M36 42 40 26l6 16 6-24 6 24 2-30 2 30 6-24 6 24 6-16 4 16z" fill="#FFB81C"/>'
                + _titik('#C8361F', [(48, 46), (60, 46), (72, 46), (60, 18)], 2.2)),
    'siger': ('<path d="M24 52q2-16 7-22 2 10 6 12 2-14 7-18 2 14 6 16 2-16 7-22 2 18 3 20 1-2 3-20 5 6 7 22 4-2 6-16 5 4 7 18 4-2 6-12 5 6 7 22z" fill="#FFB81C"/>'
              '<path d="M26 50q34-8 68 0" fill="none" stroke="#C88A00" stroke-width="3"/>' + _titik('#C8361F', [(44, 40), (60, 38), (76, 40)], 2)),
    'paksian': ('<path d="M36 50h48v-8H36z" fill="#FFB81C"/>'
                + _titik('#fff', [(42, 36), (51, 31), (60, 28), (69, 31), (78, 36)], 4.2)
                + _titik('#C8361F', [(42, 36), (51, 31), (60, 28), (69, 31), (78, 36)], 1.8)),
    # ---------------- Jawa
    'iket_hitam': ('<path d="%s" fill="#1F2A44"/><path d="M74 45l15-17 3 20z" fill="#1F2A44"/>' % _IKAT
                   + '<path d="M40 52l6-3M52 50l6-2M64 50l6 2M76 52l6 3" stroke="#fff" stroke-width="1.6" fill="none"/>'),
    'peci': ('<path d="%s" fill="#1B1B1B"/><path d="M44 31q16-4 32 0" stroke="#fff" stroke-opacity=".25" stroke-width="2" fill="none"/>' % _PECI),
    'iket': ('<path d="%s" fill="#2C46A8"/><path d="M74 45l15-17 3 20z" fill="#2C46A8"/>' % _IKAT
             + _titik('#fff', [(45, 50), (55, 48), (65, 48), (75, 50)], 1.6)),
    'blangkon_solo': ('<path d="%s" fill="#6B4226"/>' % _TUDUNG
                      + _titik('#FFB81C', [(47, 38), (60, 32), (73, 38), (53.5, 43), (66.5, 43)], 1.8)
                      + '<path d="M36 47q24-6 48 0" fill="none" stroke="#3D2414" stroke-width="2.5"/>'),
    'blangkon': ('<path d="%s" fill="#6B4226"/><ellipse cx="87" cy="47" rx="6.5" ry="5.5" fill="#6B4226"/>' % _TUDUNG
                 + _titik('#FFB81C', [(47, 38), (60, 32), (73, 38), (53.5, 43), (66.5, 43)], 2)),
    'odheng': ('<path d="%s" fill="#7A3B12"/><path d="M55 46 60 24l5 22z" fill="#7A3B12"/>' % _IKAT
               + _titik('#fff', [(42, 51), (50, 49), (70, 49), (78, 51)], 1.6)),
    # ---------------- Bali & Nusa Tenggara
    'udeng': ('<path d="%s" fill="#F4EFE6"/><path d="M53 47q7-26 14 0z" fill="#F4EFE6"/>' % _IKAT
              + _titik('#C88A00', [(42, 51), (50, 49), (70, 49), (78, 51)], 1.6)),
    'sapuq': ('<path d="%s" fill="#2A1B10"/><path d="M70 45l10-17 4 19z" fill="#2A1B10"/>' % _IKAT
              + '<path d="M36 53q24-8 48 0" stroke="#FFB81C" stroke-width="2.2" fill="none"/>'),
    'tiilangga': ('<path d="M20 52q40-18 80 0-40 10-80 0z" fill="#D9B26F"/><path d="M42 47q18-24 36 0z" fill="#D9B26F"/>'
                  '<path d="M57 33 60 1l3 32z" fill="#C9A15A"/>'
                  '<path d="M30 50q30-10 60 0M46 42q14-12 28 0" stroke="#A47A2E" stroke-width="1.6" fill="none"/>'),
    # ---------------- Kalimantan
    'dayak_bulu': ('<path d="%s" fill="#C8361F"/>' % _IKAT + _titik('#FFB81C', [(40, 52), (48, 49), (56, 48), (64, 48), (72, 49), (80, 52)], 1.8)
                   + _bulu(52, 44, 34, -14, '#fff', '#2A1B10') + _bulu(62, 43, 38, 8, '#fff', '#2A1B10')),
    'dayak_lawung': ('<path d="%s" fill="#FFB81C"/>' % _IKAT
                     + '<path d="M38 52l5-4 5 4 5-4 5 4 5-4 5 4 5-4 5 4 5-4 5 4" stroke="#2A1B10" stroke-width="1.8" fill="none"/>'
                     + _bulu(80, 46, 30, 18, '#fff', '#2A1B10')),
    'laung': ('<path d="%s" fill="#E8B730"/><path d="M40 36 30 20l14 8z" fill="#E8B730"/>' % _TUDUNG
              + '<path d="M36 47q24-6 48 0" fill="none" stroke="#178A57" stroke-width="2.5"/>'),
    'dayak_enggang': ('<path d="M30 52q0-24 30-26 30 2 30 26-30-8-60 0z" fill="#8A5A2B"/>'
                      '<path d="M34 46q26-8 52 0" stroke="#FFB81C" stroke-width="2.2" fill="none"/>'
                      + _bulu(50, 30, 30, -20, '#fff', '#2A1B10') + _bulu(60, 28, 34, 0, '#fff', '#2A1B10') + _bulu(70, 30, 30, 20, '#fff', '#2A1B10')),
    'dayak_manik': ('<path d="%s" fill="#2A1B10"/>' % _IKAT
                    + _titik('#FFB81C', [(40, 52), (52, 49), (64, 49), (76, 51)], 2) + _titik('#C8361F', [(46, 50), (58, 48), (70, 49)], 2)
                    + _titik('#fff', [(82, 53)], 2) + _bulu(78, 46, 26, 16, '#fff', '#2A1B10')),
    # ---------------- Sulawesi
    'makuta': ('<path d="%s" fill="#FFB81C"/>' % _TUDUNG
               + '<path d="M58 28c-8-14-2-26 4-26 4 8 3 18 0 26z" fill="#C8361F"/>' + _titik('#C8361F', [(48, 40), (72, 40)], 2.4)),
    'passapu': ('<path d="%s" fill="#7E1F2B"/><path d="M52 30 60 10l8 20z" fill="#7E1F2B"/>' % _TUDUNG
                + '<path d="M36 46q24-7 48 0" fill="none" stroke="#FFB81C" stroke-width="2"/>'),
    'siga': ('<path d="%s" fill="#5B2A86"/><path d="M82 42l11-6-3 12z" fill="#5B2A86"/>' % _TUDUNG
             + _titik('#FFB81C', [(48, 40), (60, 35), (72, 40)], 2)),
    'porong': ('<path d="%s" fill="#C8361F"/>' % _IKAT
               + '<path d="M36 52l6-5M46 50l6-5M56 49l6-5M66 49l6-5M76 50l6-5" stroke="#FFB81C" stroke-width="4" fill="none"/>'),
    'kampurui': ('<path d="%s" fill="#1F3A6E"/><path d="M54 30 60 12l6 18z" fill="#1F3A6E"/>' % _TUDUNG
                 + '<path d="M38 44q22-6 44 0M42 38q18-5 36 0" fill="none" stroke="#FFB81C" stroke-width="2"/>'),
    'songkok': ('<path d="%s" fill="#3A2A1A"/>' % _PECI
                + '<path d="M38 46q22-6 44 0M39 33q21-5 42 0" stroke="#FFB81C" stroke-width="2.6" fill="none"/>'
                + '<path d="M46 31v14M54 29v15M62 29v15M70 30v15M77 32v14" stroke="#FFB81C" stroke-width="1.4" fill="none"/>'),
    # ---------------- Maluku & Papua
    'berang': ('<path d="%s" fill="#C8361F"/><path d="M84 48l12 12-7 2zM82 52l6 16-6-1z" fill="#C8361F"/>' % _IKAT),
    'destar_malut': ('<path d="%s" fill="#1E5E3A"/>' % _TUDUNG
                     + '<path d="M38 45l18-15M50 46l22-18M64 46l16-12" stroke="#FFB81C" stroke-width="2.4" fill="none"/>'),
    'bulu': ('<path d="M47 36c-9-9-8-22-1-27 6 8 7 18 1 27z" fill="#178A57"/>'
             '<path d="M60 31c-6-11-4-24 0-29 5 6 7 17 0 29z" fill="#FFB81C"/>'
             '<path d="M73 36c9-9 8-22 1-27-6 8-7 18-1 27z" fill="#C8361F"/>'
             '<path d="M34 46c17-6 35-6 52 0v8c-17-6-35-6-52 0z" fill="#FFB81C"/>'),
    'bulu_barat': ('<path d="M34 46c17-6 35-6 52 0v8c-17-6-35-6-52 0z" fill="#C8361F"/>'
                   + _bulu(46, 44, 26, -24, '#FFB81C') + _bulu(60, 42, 32, 0, '#C8361F') + _bulu(74, 44, 26, 24, '#2A1B10')
                   + _titik('#fff', [(44, 50), (56, 48), (64, 48), (76, 50)], 1.6)),
    'bulu_selatan': ('<path d="M34 46c17-6 35-6 52 0v8c-17-6-35-6-52 0z" fill="#2A1B10"/>'
                     + ''.join(_bulu(x, 44, 30, m, '#F4EFE6', '#2A1B10') for x, m in ((42, -30), (51, -14), (60, 0), (69, 14), (78, 30)))),
    'bulu_tengah': ('<path d="M33 50c18-10 36-10 54 0l-1 7c-17-7-35-7-52 0z" fill="#8A5A2B"/>'
                    + _bulu(54, 44, 30, -10, '#FFB81C', '#C8361F') + _bulu(66, 44, 30, 10, '#FFB81C', '#C8361F')),
    'bulu_gunung': ('<path d="M33 50c18-10 36-10 54 0l-1 7c-17-7-35-7-52 0z" fill="#5A3A22"/>'
                    + _bulu(60, 44, 40, 0, '#F2A20C', '#C8361F') + _bulu(48, 46, 24, -26, '#2A1B10') + _bulu(72, 46, 24, 26, '#2A1B10')),
    'kasuari': ('<path d="M30 54C28 32 42 18 60 18s32 14 30 36c-10-6-50-6-60 0z" fill="#1B1B1B"/>'
                '<path d="M38 44l-4 10M46 38l-3 14M54 34l-1 16M62 34l1 16M70 36l3 15M78 40l4 13M84 46l3 8" stroke="#555" stroke-width="1.4" fill="none"/>'),
}

# Kunci nada lama -> bentuk topi (sumber lengkapnya: gentawaktu/core/data/provinsi.json)
ALIAS = {'gamelan': 'blangkon_solo', 'angklung': 'iket', 'talempong': 'tengkuluk', 'suling': 'bulu'}


def bentuk_dari(kunci):
    """Terima bentuk topi, kunci nada lama, atau id provinsi; kembalikan bentuk topi atau ''."""
    if kunci in AKSESORI:
        return kunci
    if kunci in ALIAS:
        return ALIAS[kunci]
    try:
        import json
        import os
        p = os.path.join(os.path.dirname(__file__), '..', 'gentawaktu', 'core', 'data', 'provinsi.json')
        for x in json.load(open(p, encoding='utf-8'))['provinsi']:
            if kunci in (x['id'], x['nada']):
                return x['topi']['bentuk']
    except (OSError, ValueError):
        pass
    return ''


_MATA = {
    'tidur': '<path d="M45 62q5 5 10 0M65 62q5 5 10 0" fill="none" stroke-linecap="round"/>',
    'senang': ('<g stroke="none" fill="#2A1B10"><circle cx="50" cy="61" r="4.5"/><circle cx="70" cy="61" r="4.5"/>'
               '<circle cx="51.5" cy="59.5" r="1.4" fill="#fff"/><circle cx="71.5" cy="59.5" r="1.4" fill="#fff"/></g>'),
    'panik': ('<circle cx="50" cy="60" r="7.5" fill="#fff" stroke-width="3"/><circle cx="70" cy="60" r="7.5" fill="#fff" stroke-width="3"/>'
              '<circle cx="50" cy="61" r="3.2" fill="#2A1B10" stroke="none"/><circle cx="70" cy="61" r="3.2" fill="#2A1B10" stroke="none"/>'),
    # ngantuk: kelopak setengah turun (habis terlewat / belum ada kebiasaan bangun)
    'ngantuk': ('<path d="M44 60h12M64 60h12" fill="none" stroke-linecap="round"/>'
                '<path d="M45.5 60.5a4.5 4 0 0 0 9 0z" fill="#2A1B10" stroke="none"/>'
                '<path d="M65.5 60.5a4.5 4 0 0 0 9 0z" fill="#2A1B10" stroke="none"/>'),
    # ceria: mata tersenyum ^ ^ (kebiasaan bangun terjaga beberapa hari)
    'ceria': '<path d="M44 63q6-8 12 0M64 63q6-8 12 0" fill="none" stroke-linecap="round"/>',
}
_MULUT = {'ngantuk': '<ellipse cx="60" cy="76" rx="4" ry="5" fill="#7A2414" stroke-width="3"/>',
          'ceria': ('<path d="M50 70q10 13 20 0z" fill="#7A2414" stroke-linejoin="round"/>'
                    '<path d="M55 75.5q5 3.5 10 0" fill="#F2846A" stroke="none"/>'),
          'tidur': '<path d="M55 73q5 3 10 0" fill="none" stroke-linecap="round"/>',
          'senang': '<path d="M52 71q8 8 16 0" fill="none" stroke-linecap="round"/>',
          'panik': '<ellipse cx="60" cy="75" rx="5" ry="6" fill="#7A2414" stroke-width="3"/>'}


def svg(suasana='senang', nada='', gelombang=None):
    """SVG Si Genta (viewBox 120x120). gelombang: tampilkan garis dentang (bawaan: hanya saat panik)."""
    if gelombang is None:
        gelombang = suasana == 'panik'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">']
    if gelombang:
        out.append('<g class="wave" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round">'
                   '<path d="M14 46a40 40 0 0 0 0 34M106 46a40 40 0 0 1 0 34"/>'
                   '<path d="M4 40a54 54 0 0 0 0 46M116 40a54 54 0 0 1 0 46" stroke-opacity=".45"/></g>' % GARIS)
    if suasana == 'ceria':           # kilau kecil di sekitar Si Genta
        out.append('<g fill="#FFB81C" stroke="%s" stroke-width="2.5" stroke-linejoin="round">'
                   '<path d="M14 34l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/><path d="M103 22l2.4 5.6 5.6 2.4-5.6 2.4-2.4 5.6'
                   '-2.4-5.6-5.6-2.4 5.6-2.4z"/></g>' % GARIS)
    if suasana == 'ngantuk':
        out.append('<text x="92" y="34" font-family="Poppins,sans-serif" font-weight="700" font-size="15" '
                   'fill="%s" opacity=".7">z</text>' % GARIS)
    if suasana == 'tidur':
        out.append('<text class="zz" x="96" y="30" font-family="Poppins,sans-serif" font-weight="700" font-size="20" '
                   'fill="%s">z</text>' % GARIS)
    out.append('<g class="hd" stroke="%s" stroke-width="4" stroke-linejoin="round">' % GARIS)
    out.append('<rect x="53" y="9" width="14" height="16" rx="6" fill="#FFB81C"/>'
               '<path d="M24 90c9-8 11-19 11-34 0-19 11-31 25-31s25 12 25 31c0 15 2 26 11 34z" fill="#FFE08A"/>'
               '<rect x="19" y="88" width="82" height="11" rx="5.5" fill="#FFB81C"/>'
               '<circle cx="60" cy="107" r="7.5" fill="#C8361F"/>')
    nada = bentuk_dari(nada)
    if nada not in AKSESORI:
        out.append('<path d="M41 44c-3 6-4 12-4 19" stroke="#fff" stroke-opacity=".9" stroke-width="5" stroke-linecap="round"/>')
    out.append('<g stroke="none"><ellipse cx="41" cy="74" rx="6" ry="3.6" fill="#F2846A" opacity=".75"/>'
               '<ellipse cx="79" cy="74" rx="6" ry="3.6" fill="#F2846A" opacity=".75"/></g>')
    out.append(_MATA[suasana] + _MULUT[suasana])
    out.append(AKSESORI.get(nada, ''))
    out.append('</g></svg>')
    return ''.join(out)


if __name__ == '__main__':      # cetak objek JS untuk web/genta-waktu.html
    import json
    print('var GENTA_AKS=' + json.dumps(AKSESORI) + ';')
    print('var GENTA_MATA=' + json.dumps(_MATA) + ';var GENTA_MULUT=' + json.dumps(_MULUT) + ';')
