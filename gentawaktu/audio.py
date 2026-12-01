"""Pemutar suara berbasis Kivy SoundLoader (OGG/WAV, berjalan di desktop dan Android)."""
import os

from kivy.clock import Clock
from kivy.core.audio import SoundLoader

from .core.catalog import berkas_nada

FOLDER = os.path.join(os.path.dirname(__file__), 'assets', 'sounds')


class Pemutar:
    def __init__(self):
        self._cache = {}
        self._loop = None
        self._pratinjau_ev = None

    def _muat(self, berkas):
        if berkas not in self._cache:
            self._cache[berkas] = SoundLoader.load(os.path.join(FOLDER, berkas))
        return self._cache[berkas]

    # ---------- nada dering berulang ----------
    def putar(self, kunci, volume):
        self.hentikan()
        snd = self._muat(berkas_nada(kunci))
        if not snd:
            return False
        snd.loop = True
        snd.volume = max(0.0, min(1.0, volume))
        snd.play()
        self._loop = snd
        return True

    def atur_volume(self, volume):
        if self._loop:
            self._loop.volume = max(0.0, min(1.0, volume))

    def hentikan(self):
        if self._pratinjau_ev:
            self._pratinjau_ev.cancel()
            self._pratinjau_ev = None
        if self._loop:
            try:
                self._loop.stop()
            except Exception:
                pass
        self._loop = None

    @property
    def berbunyi(self):
        return self._loop is not None

    def pratinjau(self, kunci, volume, detik=5, selesai=None):
        self.putar(kunci, volume)

        def henti(*_):
            self.hentikan()
            if selesai:
                selesai()
        self._pratinjau_ev = Clock.schedule_once(henti, detik)

    # ---------- efek pendek ----------
    def efek(self, nama, volume=0.8):
        snd = self._muat(nama + '.wav')
        if snd:
            try:
                snd.stop()
                snd.loop = False
                snd.volume = volume
                snd.play()
            except Exception:
                pass
