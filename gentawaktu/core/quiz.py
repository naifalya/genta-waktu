"""Pembuat soal Kuis Budaya Nusantara (hanya untuk tantangan budaya pilihan manual)."""
import random

from .culture import ENTRI, KATEGORI, PULAU


class KuisBudaya:
    def __init__(self, tingkat, kat='semua', rng=None):
        self.rng = rng or random.Random()
        self.tingkat = max(0, min(2, int(tingkat)))
        self.kat = kat if kat in KATEGORI else 'semua'
        self.pool = [e for e in ENTRI if self.kat == 'semua' or e['k'] == self.kat] or list(ENTRI)
        self.jumlah_opsi = 3 if self.tingkat == 0 else 4
        self._baru = []

    def _ambil_entri(self):
        kandidat = [e for e in self.pool if e not in self._baru] or self.pool
        e = self.rng.choice(kandidat)
        self._baru.append(e)
        if len(self._baru) > min(4, max(0, len(self.pool) - 1)):
            self._baru.pop(0)
        return e

    def soal(self):
        e = self._ambil_entri()
        r = self.rng
        if self.tingkat == 2:
            tipe = 'fakta'
        elif self.tingkat == 1:
            tipe = 'fakta' if r.random() < .6 else 'asal'
        else:
            tipe = 'kat' if r.random() < .5 else 'asal'
        if tipe == 'asal' and e['p'] == 'Lintas daerah':
            tipe = 'kat' if self.tingkat == 0 else 'fakta'
        if tipe == 'kat' and self.kat != 'semua':
            tipe = 'fakta'
        if tipe == 'kat':
            tanya, benar = e['n'] + ' termasuk kategori budaya apa?', KATEGORI[e['k']]
            salah = [v for k, v in KATEGORI.items() if k != e['k']]
        elif tipe == 'asal':
            tanya, benar = e['n'] + ' berasal dari wilayah mana?', e['p']
            salah = [p for p in PULAU if p not in (e['p'], 'Lintas daerah')]
        else:
            tanya, benar, salah = e['q'][0], e['q'][1], list(e['q'][2:])
        r.shuffle(salah)
        opsi = [benar] + salah[:self.jumlah_opsi - 1]
        r.shuffle(opsi)
        return {'tanya': tanya, 'opsi': opsi, 'benar': benar, 'entri': e, 'tipe': tipe}
