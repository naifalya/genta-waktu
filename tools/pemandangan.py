"""Pemandangan Nusantara untuk kepala tab Alarm: langit ikut jam (pagi, siang, malam).

Isi ilustrasi: matahari bersinar tumpal / bulan sabit, awan bergaya mega mendung (Cirebon), gunung berapi,
deretan atap adat (rumah gadang Minang, joglo Jawa, tongkonan Toraja, honai Papua), pohon kelapa,
sawah terasering, lalu pita tumpal yang menyambung ke latar kain mori.
Dipakai oleh web/genta-waktu.html (disisipkan) dan tools/generate_assets.py (dirender ke PNG untuk Kivy).
"""
import math
import random

WAKTU={
 'pagi':dict(l1='#FFC98A',l2='#FFE7C2',l3='#FFF4E2',gun1='#E9A98A',gun2='#D98C74',haze='#F6C9A8',rumah='#7A3B2E',bukit='#C9875E',
             s1='#8DBB6A',s2='#6FA552',s3='#4E8A3E',s4='#2F6B35',garis='#B9DB8C',awan='#FFFFFF',awanG='#F0A96E',bulan=False,label='05:40 · Pagi'),
 'siang':dict(l1='#8CCBEA',l2='#BFE3F5',l3='#EAF6FB',gun1='#9FB8CF',gun2='#7F9DBA',haze='#CFE3EE',rumah='#3D2A24',bukit='#7FA56A',
             s1='#9CCB6B',s2='#7DB653',s3='#5E9D41',s4='#3D7F34',garis='#C8E79A',awan='#FFFFFF',awanG='#7FB3D6',bulan=False,label='12:30 · Siang'),
 'malam':dict(l1='#14204F',l2='#1C2F78',l3='#2C46A8',gun1='#2A3A7A',gun2='#22316A',haze='#34478F',rumah='#0E1636',bukit='#1F2C61',
             s1='#2C4E5A',s2='#24434F',s3='#1C3843',s4='#142C36',garis='#3F6B74',awan='#3B54A8',awanG='#5B74C9',bulan=True,label='21:40 · Malam'),
}

def awan_mega(x,y,s,w,c,cg):
    # awan bergaya mega mendung (Cirebon): lengkung berlapis, garis kontur di dalam
    g=f'<g transform="translate({x} {y}) scale({s})">'
    p='M0 30c0-12 10-20 22-18 4-10 16-14 26-8 8-8 24-6 28 6 12-2 22 6 20 20z'
    g+=f'<path d="{p}" fill="{c}" opacity="{w}"/>'
    for k,o in ((4,.9),(8,.6)):
        g+=f'<path d="M{k} 30c0-10 8-16 18-14 4-8 14-11 22-6 7-6 20-4 23 5 10-1 18 5 17 15" fill="none" stroke="{cg}" stroke-width="1.6" stroke-linecap="round" opacity="{o*w}" transform="translate(0 {k/2})"/>'
    g+=f'<path d="M30 22c3-5 9-6 13-2M58 18c3-4 9-4 12 0" fill="none" stroke="{cg}" stroke-width="1.6" stroke-linecap="round" opacity="{.8*w}"/>'
    return g+'</g>'

def rumah(c):
    """Deret empat atap adat lintas daerah (dipakai bila provinsi asal belum dipilih)."""
    o = f'<g fill="{c}">'
    for bentuk, x, skala in (('gonjong', 75, 1), ('joglo', 182, 1), ('tongkonan', 275, 1), ('honai', 351, 1)):
        o += f'<g transform="translate({x} 206) scale({skala})">{RUMAH[bentuk]}</g>'
    return o + '</g>'


# Siluet rumah adat, titik (0, 0) = tengah dasar rumah. Lebar sekitar 80, tinggi sekitar 60-80.
RUMAH = {
    'gonjong': ('<path d="M-35 -6l0-22h70v22z"/><path d="M-41 -24C-35 -36-31-46-29-56C-23-44-17-36 0-32C17-36 23-44 29-56'
                'C31-46 35-36 41-24Z"/><path d="M-29 -56l-3-10 6 6zM29 -56l3-10-6 6zM0 -32l0-14-4 6z"/>'),
    'joglo': ('<path d="M-32 -2v-16h64v16z"/><path d="M-42 -16L-16-30L-10-46L10-46L16-30L42-16Z"/>'
              '<path d="M-10 -46L0-56L10-46Z"/>'),
    'tongkonan': ('<path d="M-23 0v-18h46v18z"/><path d="M-39 -16C-29-26-19-38-13-40L13-40C19-38 29-26 39-16'
                  'C25-22 15-24 0-24C-15-24-25-22-39-16Z"/>'),
    'honai': '<path d="M-17 0v-12h34v12z"/><path d="M-23 -10C-21-30 21-30 23-10Z"/>',
    'bolon': ('<path d="M-30 0v-22h60v22z"/><path d="M-44 -18C-32-28-26-40-40-64C-20-48 20-48 40-64C26-40 32-28 44-18Z"/>'),
    'panggung': ('<path d="M-28 0v-14h4v14zM-2 0v-14h4v14zM24 0v-14h4v14z"/><path d="M-34 -12v-22h68v22z"/>'
                 '<path d="M-42 -32L-14-54L14-54L42-32Z"/><path d="M34 -12l10 12h-4l-10-12z"/>'),
    'sunda': ('<path d="M-30 0v-8h60v8z"/><path d="M-32 -6v-20h64v20z"/><path d="M-44 -22L0-52L44-22Z"/>'
              '<path d="M-50 -18l10-6v4zM50 -18l-10-6v4z"/>'),
    'kebaya': ('<path d="M-34 0v-24h68v24z"/><path d="M-42 -24L-26-50L26-50L42-24Z"/><path d="M-50 -16h100v-6h-100z"/>'
               '<path d="M-46 0v-16h3v16zM43 0v-16h3v16z"/>'),
    'candi_bentar': ('<path d="M-40 0L-40-12L-36-12L-36-26L-32-26L-32-40L-28-40L-26-62L-20-62L-10-40L-10 0Z"/>'
                     '<path d="M40 0L40-12L36-12L36-26L32-26L32-40L28-40L26-62L20-62L10-40L10 0Z"/>'),
    'musalaki': ('<path d="M-22 0v-10h3v10zM19 0v-10h3v10z"/><path d="M-36 -8Q-10-40 0-80Q10-40 36-8Z"/>'),
    'panjang': ('<path d="M-60 0v-14h3v14zM-30 0v-14h3v14zM0 0v-14h3v14zM30 0v-14h3v14zM57 0v-14h3v14z"/>'
                '<path d="M-62 -12v-18h124v18z"/><path d="M-68 -28L-56-46L56-46L68-28Z"/>'),
    'bubungan_tinggi': ('<path d="M-36 0v-26h72v26z"/><path d="M-42 -24L-16-38L16-38L42-24Z"/>'
                        '<path d="M-14 -34L0-80L14-34Z"/>'),
    'baileo': ('<path d="M-36 0v-16h3v16zM-12 0v-16h3v16zM9 0v-16h3v16zM33 0v-16h3v16z"/><path d="M-40 -14h80v-5h-80z"/>'
               '<path d="M-36 -19v-12h3v12zM33 -19v-12h3v12z"/><path d="M-48 -30L-24-56L24-56L48-30Z"/>'),
    'kariwari': '<path d="M-22 0v-16h44v16z"/><path d="M-30 -14L0-80L30-14Z"/>',
    'kaki_seribu': ('<path d="M-30 0v-26M-22 0v-26M-14 0v-26M-6 0v-26M2 0v-26M10 0v-26M18 0v-26M26 0v-26" '
                    'stroke="currentColor" stroke-width="2.4"/><path d="M-32 -24v-18h64v18z"/><path d="M-38 -40L0-60L38-40Z"/>'),
}


def rumah_provinsi(bentuk, c):
    """Rumah adat provinsi asal sebagai rumah utama, diapit dua rumah kecil serupa (kesan kampung)."""
    s = RUMAH[bentuk]
    return (f'<g fill="{c}" stroke="{c}" stroke-width="0" color="{c}">'
            f'<g transform="translate(78 210) scale(.62)">{s}</g>'
            f'<g transform="translate(305 212) scale(.66)">{s}</g>'
            f'<g transform="translate(192 210) scale(1.28)">{s}</g></g>')


def pemandangan(w, bentuk=None, tanpa_rumah=False, warna_rumah=None):
    d=WAKTU[w]
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 330" width="390" height="330">
<defs>
 <linearGradient id="lg{w}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{d['l1']}"/><stop offset=".55" stop-color="{d['l2']}"/><stop offset="1" stop-color="{d['l3']}"/></linearGradient>
 <linearGradient id="gn{w}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{d['gun1']}"/><stop offset="1" stop-color="{d['haze']}"/></linearGradient>
 <pattern id="tmp{w}" width="20" height="10" patternUnits="userSpaceOnUse"><path d="M0 10 10 0 20 10z" fill="#FFF7EC"/></pattern>
</defs>
<rect width="390" height="330" fill="url(#lg{w})"/>'''
    if d['bulan']:
        random.seed(4)
        for _ in range(40):
            x,y,r=random.uniform(0,390),random.uniform(0,150),random.choice([.7,1,1.3])
            s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#FFF0C7" opacity="{random.uniform(.4,.9):.2f}"/>'
        s+=f'<mask id="bl{w}"><rect x="-40" y="-40" width="80" height="80" fill="#fff"/><circle cx="9" cy="-7" r="17" fill="#000"/></mask>'
        s+=f'<g transform="translate(318 70)"><circle r="40" fill="#FFF0C7" opacity=".06"/><circle r="28" fill="#FFF0C7" opacity=".08"/><circle r="19" fill="#FFF0C7" mask="url(#bl{w})"/></g>'
    else:
        cx,cy=(300,96) if w=='pagi' else (300,58)
        s+=f'<g transform="translate({cx} {cy})">'
        for r,o in ((52,.10),(40,.16),(30,.25)):
            s+=f'<circle r="{r}" fill="#FFB81C" opacity="{o}"/>'
        # sinar tumpal mengelilingi matahari
        for i in range(16):
            a=i*math.pi/8
            x2,y2=math.cos(a)*38,math.sin(a)*38
            px,py=math.cos(a+.12)*30,math.sin(a+.12)*30;qx,qy=math.cos(a-.12)*30,math.sin(a-.12)*30
            s+=f'<path d="M{px:.1f} {py:.1f}L{x2:.1f} {y2:.1f}L{qx:.1f} {qy:.1f}z" fill="#FFB81C" opacity=".55"/>'
        s+='<circle r="22" fill="#FFB81C"/><circle r="22" fill="none" stroke="#FFF0C7" stroke-width="2" stroke-dasharray="2 4" opacity=".8"/></g>'
    s+=awan_mega(170,100,.9,.9,d['awan'],d['awanG'])+awan_mega(40,118,.6,.7,d['awan'],d['awanG'])
    # gunung berapi berlapis (dengan garis kontur tipis, gaya ilustrasi modern)
    s+='<g transform="translate(0 30)">'
    s+=f'<path d="M-10 190 L70 120 Q80 112 90 120 L150 165 L200 140 Q210 133 220 140 L300 186 Z" fill="url(#gn{w})"/>'
    s+=f'<path d="M150 200 L250 118 Q262 108 274 118 L400 205 Z" fill="{d["gun2"]}" opacity=".85"/>'
    s+=f'<path d="M250 118 Q262 108 274 118 L266 126 L262 120 L256 128 Z" fill="{d["haze"]}" opacity=".9"/>'
    for k in range(1,5):
        s+=f'<path d="M{262-k*18} {118+k*16} Q262 {124+k*10} {262+k*22} {118+k*18}" fill="none" stroke="{d["haze"]}" stroke-width="1.2" opacity=".35"/>'
        s+=f'<path d="M{80-k*14} {120+k*14} Q80 {126+k*8} {80+k*14} {120+k*14}" fill="none" stroke="{d["gun2"]}" stroke-width="1.2" opacity=".35"/>'
    # burung kuntul
    if not d['bulan']:
        for bx,by in ((120,92),(138,100),(150,88)):
            s+=f'<path d="M{bx} {by} q5 -5 9 0 q4 -5 9 0" fill="none" stroke="{d["rumah"]}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>'
    # bukit + rumah adat
    s+=f'<path d="M0 214 C60 196 120 200 190 206 C260 212 320 198 390 204 V240 H0Z" fill="{d["bukit"]}"/>'
    c = warna_rumah or d['rumah']
    if tanpa_rumah:
        pass
    elif bentuk:
        s += rumah_provinsi(bentuk, c)
    else:
        s += rumah(c)
        if d['bulan']:
            for x,y in ((60,192),(176,196),(272,198)):
                s+=f'<rect x="{x}" y="{y}" width="5" height="6" rx="1" fill="#FFB81C" opacity=".9"/>'
    # pohon kelapa
    def kelapa(x,y,h,c):
        o=f'<path d="M{x} {y} q4 {-h/2} {-2} {-h}" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>'
        tx,ty=x-2,y-h
        for dx,dy in ((-18,4),(-12,-8),(14,-8),(20,5),(-4,-14)):
            o+=f'<path d="M{tx} {ty} q{dx/2} {dy-6} {dx} {dy}" fill="none" stroke="{c}" stroke-width="3.2" stroke-linecap="round"/>'
        return o
    s+=kelapa(22,236,40,d['rumah'])+kelapa(368,240,46,d['rumah'])
    # terasering sawah
    for i,(c,y0) in enumerate(((d['s1'],226),(d['s2'],240),(d['s3'],255),(d['s4'],271))):
        s+=f'<path d="M0 {y0} C90 {y0-12-i*2} 200 {y0+10} 390 {y0-8} V300 H0Z" fill="{c}"/>'
        s+=f'<path d="M0 {y0+4} C90 {y0-8-i*2} 200 {y0+14} 390 {y0-4}" fill="none" stroke="{d["garis"]}" stroke-width="1" opacity=".55"/>'
    # pita tumpal transisi ke kain mori
    s+='</g>'
    s+=f'<rect y="318" width="390" height="12" fill="url(#tmp{w})"/>'
    return s+'</svg>'

TENUN="url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='28'%3E%3Cg fill='none' stroke='%232C46A8' stroke-opacity='.07' stroke-width='1.2'%3E%3Cpath d='M14 2 26 14 14 26 2 14Z'/%3E%3Cpath d='M14 8 20 14 14 20 8 14Z'/%3E%3C/g%3E%3Ccircle cx='14' cy='14' r='1.4' fill='%23FFB81C' fill-opacity='.45'/%3E%3Ccircle cx='0' cy='0' r='1.2' fill='%23C8361F' fill-opacity='.25'/%3E%3Ccircle cx='28' cy='28' r='1.2' fill='%23C8361F' fill-opacity='.25'/%3E%3C/svg%3E\")"



def lapisan_rumah(bentuk):
    """Hanya rumah (putih) di kanvas 390x330 yang sama, untuk ditumpuk & diwarnai di Kivy."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 330" width="390" height="330">'
            '<g transform="translate(0 30)">' + rumah_provinsi(bentuk, '#FFFFFF') + '</g></svg>')


WARNA_RUMAH = {w: d['rumah'] for w, d in WAKTU.items()}
