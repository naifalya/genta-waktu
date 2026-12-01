"""Sumber tunggal ikon & ornamen Genta Waktu (SVG).

Dipakai oleh:
- web/genta-waktu.html (disisipkan langsung),
- tools/generate_assets.py (dirender ke PNG untuk aplikasi Kivy dengan rsvg-convert).

Ikon garis: grid 24, stroke = currentColor, tebal 1.75, ujung membulat.
Motif bersumber dari ragam rupa Nusantara di luar batik: gunungan wayang, ukiran lung-lungan
(sulur Jepara), angklung, kipas tari, daun lontar, tumpeng, atap joglo, gasing, perahu pinisi,
dan genta (lonceng upacara Bali) sebagai logo.
"""

IKON = {
    # navigasi & umum
    'alarm': '<circle cx="12" cy="13" r="7.5"/><path d="M12 9.5V13l2.6 1.6M4.5 4.8 2.8 6.6M19.5 4.8l1.7 1.8M7 19.6 5.6 21M17 19.6l1.4 1.4"/>',
    'ingat': '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 2H4.4z"/><path d="M10 20.8a2.2 2.2 0 0 0 4 0"/>',
    'budaya': '<path d="M12 2.6C9 6.4 5.6 10.2 5.6 15.2v6.2h12.8v-6.2c0-5-3.4-8.8-6.4-12.6z"/><path d="M12 7.5v8.8M12 10.5 9.4 13M12 10.5l2.6 2.5M9.2 21.4v-3.2h5.6v3.2"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'back': '<path d="M15 5l-7 7 7 7"/>',
    'next': '<path d="M9 5l7 7-7 7"/>',
    'close': '<path d="M6 6l12 12M18 6 6 18"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'gear': '<circle cx="12" cy="12" r="3"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M5.5 18.5l1.7-1.7M16.8 7.2l1.7-1.7"/>',
    'ulang': '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3.5 4.5v4h4M12 8v4.5l3 1.8"/>',
    'cek': '<circle cx="12" cy="12" r="8.5"/><path d="M8.3 12.3l2.5 2.5 5-5.2"/>',
    'lewati': '<path d="M5 5.5v13l8-6.5zM14 5.5v13M19 5.5v13"/>',
    'search': '<circle cx="11" cy="11" r="6.8"/><path d="M16.2 16.2 20.5 20.5"/>',
    'play': '<path d="M8 5.5v13l10-6.5z"/>',
    'trash': '<path d="M4 7h16M9.5 7V4.5h5V7M6.5 7l1 13h9l1-13M10 11v5M14 11v5"/>',
    'getar': '<rect x="8" y="4" width="8" height="16" rx="2"/><path d="M4.5 9v6M19.5 9v6"/>',
    'suara': '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    'nada': '<path d="M9 18V6.2l10-2v11.8"/><circle cx="6.8" cy="18" r="2.2"/><circle cx="16.8" cy="16" r="2.2"/>',
    'label': '<path d="M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.3 8.3-8.7 8.7z"/><circle cx="8" cy="8" r="1.3"/>',
    'kalender': '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    'perisai': '<path d="M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z"/><path d="M12 8v5M12 16.2v.3"/>',
    'luar': '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    'pin': '<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    'tingkat': '<path d="M4 20V14M10 20V9M16 20V4.5M20 20H3"/>',
    # tantangan umum
    'ch_shake': '<rect x="7.5" y="3" width="9" height="18" rx="2.2"/><path d="M3.5 8.5v7M20.5 8.5v7M11 17.5h2"/>',
    'ch_math': '<path d="M5 7h5M7.5 4.5v5M14 7h5M14 15h5M14 18h5M5.5 14.5l4 4M9.5 14.5l-4 4"/>',
    'ch_tap': '<path d="M9.5 13V6.5a1.5 1.5 0 0 1 3 0V12M12.5 10.5a1.5 1.5 0 0 1 3 0V13M15.5 11.5a1.5 1.5 0 0 1 3 0V15a6 6 0 0 1-6 6h-1a5 5 0 0 1-4.2-2.3L5 15.5a1.5 1.5 0 0 1 2.4-1.8L9.5 16"/>',
    'ch_dance': '<circle cx="12" cy="4.2" r="1.8"/><path d="M12 7v6l-3 8M12 13l3 8M5.5 9.5 12 7.5l6.5 2"/>',
    'ch_memory': '<rect x="3.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.8"/>',
    'ch_type': '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/><path d="M6.5 10h.01M10 10h.01M13.5 10h.01M17 10h.01M7 14h10"/>',
    'ch_mix': '<path d="M16 3.5h4.5V8M3.5 20.5 20.5 3.5M20.5 16v4.5H16M14.5 14.5l6 6M3.5 3.5l5 5"/>',
    # kategori budaya
    'k_musik': '<path d="M4.5 20.5h15M6 20.5V5M18 20.5V5M4.5 5h15"/><path d="M9.5 17.5V9M12 17.5V7.8M14.5 17.5V10"/><path d="M8.6 9h1.8M11.1 7.8h1.8M13.6 10h1.8"/>',
    'k_tari': '<path d="M12 20 4.2 10.2a10.6 10.6 0 0 1 15.6 0z"/><path d="M12 20 8.4 7.3M12 20V6.4M12 20l3.6-12.7M12 20v1.6"/>',
    'k_bahasa': '<rect x="2.5" y="7" width="19" height="4.2" rx="1.2"/><rect x="2.5" y="12.8" width="19" height="4.2" rx="1.2"/><path d="M5.5 9.1h7M5.5 14.9h10M18.5 9.1h.01M12 17v3.5"/>',
    'k_kuliner': '<path d="M12 3.5 18 16H6z"/><path d="M3.5 18.5h17M5.2 18.5c.6 1.3 3.2 2 6.8 2s6.2-.7 6.8-2M9.3 12.2h5.4"/>',
    'k_rumah': '<path d="M2.5 12 7 8h10l4.5 4M7 8l2.5-3.5h5L17 8M5 12v8h14v-8M10.5 20v-4.5h3V20"/>',
    'k_cerita': '<path d="M12 2.6C9 6.4 5.6 10.2 5.6 15.2v6.2h12.8v-6.2c0-5-3.4-8.8-6.4-12.6z"/><path d="M12 7.5v8.8M12 10.5 9.4 13M12 10.5l2.6 2.5M9.2 21.4v-3.2h5.6v3.2"/>',
    'k_main': '<path d="M12 3.5v3M6 10.5Q12 6 18 10.5L12 20.5z"/><path d="M7.6 13h8.8"/>',
    'k_lain': '<path d="M3 16h18l-2.5 4h-13z"/><path d="M9 16V4M15 16V6M9 5l-5 9h5M15 7l4.5 8H15M9 4l6 2"/>',
}

# logo: genta (lonceng upacara Bali) – bentuk isi, warna diatur lewat atribut fill
GENTA = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
         '<g fill="{emas}">'
         '<path d="M24 1.5c-2.4 1.8-2.4 4.4 0 6.2 2.4-1.8 2.4-4.4 0-6.2z"/>'
         '<path d="M19.2 3.2c.4 3 2 4.6 4.3 5.2l-.4 1.1c-2.8-.8-4.6-2.9-4.9-6.1zM28.8 3.2c-.4 3-2 4.6-4.3 5.2l.4 1.1c2.8-.8 4.6-2.9 4.9-6.1z"/>'
         '<rect x="22.6" y="8.5" width="2.8" height="6" rx="1"/>'
         '<ellipse cx="24" cy="15.2" rx="4.6" ry="1.7"/>'
         '<path d="M13.5 37.5c2.3-3.2 3.3-8.2 3.3-14.2 0-4.7 3.2-7.4 7.2-7.4s7.2 2.7 7.2 7.4c0 6 1 11 3.3 14.2z"/>'
         '<rect x="11.5" y="36.4" width="25" height="3.4" rx="1.7"/>'
         '<circle cx="24" cy="43.3" r="2.5"/></g>'
         '<path d="M19.6 22.5c-.4 3.2-.5 6.6-.9 9.8" stroke="{kilau}" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
         '</svg>')

# gunungan wayang besar (ornamen layar dering & keadaan kosong), garis
GUNUNGAN = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" fill="none" stroke="{warna}" '
            'stroke-width="{tebal}" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M60 6C46 26 22 48 22 80v32h76V80c0-32-24-54-38-74z"/>'
            '<path d="M60 26v70M60 44c-8-2-14 4-16 12M60 44c8-2 14 4 16 12M60 60c-10-2-18 4-20 14M60 60c10-2 18 4 20 14"/>'
            '<path d="M52 34c-3 2-5 5-5 8M68 34c3 2 5 5 5 8"/>'
            '<path d="M44 112V96h32v16M60 96v16M42 96l18-8 18 8"/></svg>')

# ukiran lung-lungan (sulur) untuk sudut kartu, garis
SULUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" stroke="{warna}" '
         'stroke-width="1.4" stroke-linecap="round">'
         '<path d="M62 2C40 2 26 12 26 30c0 9 6 14 12 12 5-2 5-9 0-10"/>'
         '<path d="M40 6c4-5 10-6 15-4-3 5-9 7-15 4zM30 14c-2-6 0-11 5-13 1 6-1 10-5 13zM27 24c-6-1-9-5-9-10 5 1 8 5 9 10z"/>'
         '<path d="M26 36c-4 6-10 8-16 7 3-5 9-8 16-7z"/></svg>')


def svg_ikon(nama, warna='#000', tebal=1.75, ukuran=24):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 24 24" fill="none" '
            'stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
            % (ukuran, ukuran, warna, tebal, IKON[nama]))
