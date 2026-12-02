"""Pengendali aplikasi (Python murni). UI hanya memanggil kelas ini.

Keadaan dering disimpan di berkas status bersama (lihat core/mesin.py), sehingga aplikasi dan
layanan latar Android menjalankan mesin yang sama dan tidak saling bertentangan.
"""
import random
import time
from dataclasses import dataclass, field
from datetime import datetime

from . import culture, mesin, provinsi, scheduler, teman
from .challenges import catat_hasil, pilih_tantangan, tingkat_efektif
from .models import Agenda, Alarm, pengaturan_bersih

KUOTA_DARURAT = 2                 # bawaan; bisa diubah di Pengaturan (atur['jatah_darurat'])
JENDELA_DARURAT = 7 * 86400


@dataclass
class Sesi:
    alarm: Alarm
    pilihan: object
    tingkat: int
    uji: bool = False
    key: str = ''
    ke: int = 1
    mulai: float = field(default_factory=time.time)
    salah: int = 0

    @property
    def disesuaikan(self):
        return self.tingkat != self.alarm.dif


class Controller:
    def __init__(self, store, rng=None):
        self.store = store
        self.rng = rng or random.Random()
        self.alarms, self.agenda = [], []
        self.adapt, self.darurat = {}, []
        self.riwayat = {}             # Si Genta teman bangun: {'YYYY-MM-DD': 'bangun'|'terlewat'}
        self.atur = pengaturan_bersih({})
        self.sesi = None
        self._acak_terakhir = None
        self._ditangani = set()
        self.muat()

    # ---------- data ----------
    def muat(self):
        d = self.store.muat()
        if not d:
            d = {'alarms': [{'id': 1, 'time': '06:00', 'label': 'Bangun pagi', 'days': [1, 2, 3, 4, 5],
                             'sound': 'gamelan', 'vol': 15, 'ch': 'math', 'dif': 1, 'on': False}],
                 'agenda': [{'id': 1, 'time': '12:00', 'date': '', 'text': 'Makan siang dan istirahat'}]}
        self.alarms = [Alarm.from_dict(a) for a in d.get('alarms', [])]
        self.agenda = [Agenda.from_dict(g) for g in d.get('agenda', [])]
        self.adapt = {k: int(v) for k, v in (d.get('adapt') or {}).items()}
        self.darurat = [float(x) for x in d.get('emerg', [])]
        self.atur = pengaturan_bersih(d.get('pengaturan'))
        self.riwayat = {k: v for k, v in (d.get('teman') or {}).items() if v in ('bangun', 'terlewat')}
        self.simpan()

    def simpan(self):
        self.store.simpan({'versi': 3, 'alarms': [a.to_dict() for a in self.alarms],
                           'agenda': [g.to_dict() for g in self.agenda],
                           'adapt': self.adapt, 'emerg': self.darurat, 'pengaturan': self.atur,
                           'teman': self.riwayat})

    def ubah_pengaturan(self, **kw):
        self.atur = pengaturan_bersih(dict(self.atur, **kw))
        self.simpan()

    def _id_baru(self, items):
        return max([i.id for i in items] + [int(time.time() * 1000) % 10 ** 9]) + 1

    def alarm_baru(self):
        """Alarm baru memakai nada daerah provinsi asal pengguna (bila sudah dipilih)."""
        a = Alarm(id=self._id_baru(self.alarms))
        p = provinsi.by_id(self.atur.get('provinsi'))
        if p:
            a.sound = p['nada']
        return a

    def alarm(self, aid):
        return next((a for a in self.alarms if a.id == aid), None)

    def simpan_alarm(self, alarm):
        alarm.normalized()
        for i, a in enumerate(self.alarms):
            if a.id == alarm.id:
                self.alarms[i] = alarm
                break
        else:
            self.alarms.append(alarm)
        self.simpan()
        return alarm

    def hapus_alarm(self, aid):
        self.alarms = [a for a in self.alarms if a.id != aid]
        self.simpan()

    def set_aktif(self, aid, on):
        a = self.alarm(aid)
        if a:
            a.on = bool(on)
            if not on:
                a.lewati = ''
        self.simpan()

    def lewati_sekali(self, aid, now=None):
        a = self.alarm(aid)
        t = mesin.lewati_sekali(a, now or datetime.now()) if a else None
        self.simpan()
        return t

    def alarm_terurut(self):
        return sorted(self.alarms, key=lambda a: a.time)

    def agenda_baru(self):
        return Agenda(id=self._id_baru(self.agenda))

    def simpan_agenda(self, g):
        g = Agenda.from_dict(g.to_dict())
        self.agenda = [x for x in self.agenda if x.id != g.id] + [g]
        self.simpan()

    def hapus_agenda(self, gid):
        self.agenda = [g for g in self.agenda if g.id != gid]
        self.simpan()

    def berikutnya(self, now=None):
        return scheduler.alarm_berikutnya(self.alarms, now or datetime.now())

    # ---------- detak ----------
    def tick(self, now=None):
        """Jalankan mesin; kembalikan kejadian yang belum ditangani proses ini.

        Jenis kejadian: ('alarm', Alarm, entri), ('tunda_otomatis', Alarm, entri), ('terlewat', Alarm, catatan),
        ('mendatang', Alarm, waktu), ('cek_bangun', Alarm, data), ('agenda', item),
        ('dering_berakhir', key)  <- dering yang sedang ditampilkan dihentikan oleh mesin/layanan.
        """
        now = now or datetime.now()
        with self.store.kunci():
            if self.store.diubah_luar():       # layanan latar mengubah alarm (mis. alarm sekali dimatikan)
                d = self.store.muat() or {}
                self.alarms = [Alarm.from_dict(a) for a in d.get('alarms', [])]
            st = self.store.status()
            sebelum = repr(st)
            ev = mesin.langkah(self.alarms, self.agenda, st, now, self.atur)
            ubah_alarm = False
            for e in ev:
                if e[0] == 'nonaktif':
                    e[1].on = False
                    ubah_alarm = True
            for a in self.alarms:
                ubah_alarm = mesin.bersihkan_lewati(a, now) or ubah_alarm
            if ubah_alarm:
                self.simpan()
            if repr(st) != sebelum:
                self.store.simpan_status(st)
        out = []
        for e in ev:
            if e[0] == 'nonaktif':
                continue
            if e[0] == 'dering':
                a = self.alarm(e[1]['alarm_id'])
                if a:
                    out.append(('alarm', a, e[1]))
                continue
            out.append(e)
        # dering yang sedang tampil bisa dihentikan proses lain (layanan latar)
        d = st.get('dering')
        if self.sesi and not self.sesi.uji and self.sesi.key and (not d or d.get('key') != self.sesi.key
                                                                  or d.get('ke') != self.sesi.ke):
            out.append(('dering_berakhir', self.sesi.key))
        # dering yang dimulai proses lain dan belum tampil di sini
        if d and not any(e[0] == 'alarm' for e in out):
            idk = '%s#%s' % (d['key'], d.get('ke', 1))
            if idk not in self._ditangani and not (self.sesi and self.sesi.key == d['key'] and self.sesi.ke == d.get('ke', 1)):
                a = self.alarm(d['alarm_id'])
                if a:
                    out.append(('alarm', a, d))
        for e in out:
            if e[0] == 'alarm':
                self._ditangani.add('%s#%s' % (e[2]['key'], e[2].get('ke', 1)))
        return out

    def status(self):
        return self.store.status()

    # ---------- dering & tantangan ----------
    def mulai_dering(self, alarm, uji=False, entri=None):
        p = pilih_tantangan(alarm, self.rng, self._acak_terakhir)
        if alarm.ch == 'mix':
            self._acak_terakhir = p.jenis
        e = entri or {}
        self.sesi = Sesi(alarm=alarm, pilihan=p, tingkat=tingkat_efektif(alarm, self.adapt, p.key),
                         uji=uji, key=e.get('key', ''), ke=e.get('ke', 1))
        return self.sesi

    def sisa_tunda(self):
        s = self.sesi
        if not s:
            return 0
        if s.uji:
            return s.alarm.tunda_maks
        return mesin.sisa_tunda(self.store.status(), s.alarm)

    def tunda(self, now=None):
        """S1: tunda dering saat ini. Mengembalikan waktu bunyi berikutnya, atau None bila tidak bisa."""
        s = self.sesi
        if not s:
            return None
        now = now or datetime.now()
        if s.uji:
            self.sesi = None
            return now
        with self.store.kunci():
            st = self.store.status()
            t = mesin.tunda(st, self.alarms, now)
            if t is None:
                return None
            self.store.simpan_status(st)
        self.sesi = None
        return datetime.fromtimestamp(t['bunyi_pada'])

    def respons(self, now=None):
        """Ada sentuhan di layar dering (mis. sedang mengerjakan tantangan): jangan tunda otomatis."""
        s = self.sesi
        if not s or s.uji or not s.key:
            return
        with self.store.kunci():
            st = self.store.status()
            if (st.get('dering') or {}).get('key') == s.key:
                mesin.respons(st, now or datetime.now())
                self.store.simpan_status(st)

    def catat_salah(self):
        if self.sesi:
            self.sesi.salah += 1

    def selesai_dering(self, hasil='selesai', now=None):
        """hasil: 'selesai' (tantangan tuntas) atau 'darurat'."""
        s, self.sesi = self.sesi, None
        if not s:
            return
        if s.uji:
            return
        if s.alarm.adapt:
            self.adapt = catat_hasil(self.adapt, s.pilihan.key, hasil, s.salah, time.time() - s.mulai)
        if hasil == 'darurat':
            self.darurat.append(time.time())
        else:                         # bangun sungguhan (bukan uji, bukan darurat) menambah hitungan Si Genta
            teman.catat(self.riwayat, (now or datetime.now()).date(), 'bangun')
        a = self.alarm(s.alarm.id)
        if a and a.sekali:
            a.on = False
        self.simpan()
        if s.key:
            with self.store.kunci():
                st = self.store.status()
                mesin.matikan(st, self.alarms, now or datetime.now(), hasil, self.atur['cek_bangun_menit'])
                self.store.simpan_status(st)

    def jawab_cek_bangun(self):
        with self.store.kunci():
            st = self.store.status()
            mesin.jawab_cek_bangun(st)
            self.store.simpan_status(st)

    def jatah_darurat(self):
        return int(self.atur.get('jatah_darurat', KUOTA_DARURAT))

    def sisa_darurat(self, uji=False):
        if uji:
            return max(1, self.jatah_darurat())
        batas = time.time() - JENDELA_DARURAT
        self.darurat = [t for t in self.darurat if t > batas]
        return max(0, self.jatah_darurat() - len(self.darurat))

    def darurat_pulih(self):
        """Kapan satu jatah darurat kembali (datetime), atau None bila masih ada sisa."""
        if self.sisa_darurat() > 0 or not self.darurat:
            return None
        return datetime.fromtimestamp(min(self.darurat) + JENDELA_DARURAT)

    # ---------- Si Genta teman bangun ----------
    def teman(self, now=None):
        """Keadaan Si Genta: hitungan, suasana, lencana, minggu ini. Alarm terlewat ikut dicatat di sini."""
        now = now or datetime.now()
        lama = dict(self.riwayat)
        for t in self.store.status().get('terlewat', []):
            if t.get('tanggal'):
                teman.catat(self.riwayat, t['tanggal'], 'terlewat')
        if self.riwayat != lama:
            self.simpan()
        r = self.riwayat
        n = teman.hitungan(r)
        return {'hitungan': n, 'suasana': teman.suasana(r, now.hour), 'lencana': teman.lencana(r),
                'minggu': teman.minggu_ini(r, now.date()), 'tonggak': n in teman.TONGGAK,
                'terlewat': teman.baru_terlewat(r)}

    def kalimat_teman(self, now=None):
        now = now or datetime.now()
        return teman.kalimat(self.riwayat, now.hour, provinsi.by_id(self.atur['provinsi']),
                             culture.budaya_hari_ini(now.date()), self.rng)

    # ---------- terlewat ----------
    def terlewat_baru(self):
        return mesin.terlewat_belum_dilihat(self.store.status())

    def tandai_terlewat_dilihat(self):
        with self.store.kunci():
            st = self.store.status()
            mesin.tandai_dilihat(st)
            self.store.simpan_status(st)

    def agenda_selesai(self, key):
        with self.store.kunci():
            st = self.store.status()
            st['agenda'] = [x for x in st.get('agenda', []) if x.get('k') != key]
            self.store.simpan_status(st)

    # ---------- budaya (baca saja: tidak menyentuh dering/tantangan) ----------
    @staticmethod
    def budaya_hari_ini(d=None):
        return culture.budaya_hari_ini(d)

    @staticmethod
    def tahukah_hari_ini(d=None):
        return culture.tahukah_hari_ini(d)
