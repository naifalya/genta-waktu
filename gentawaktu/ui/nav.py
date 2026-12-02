"""Bilah tab bawah: Alarm · Pengingat · Budaya."""

from kivy.animation import Animation
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget

from .theme import C
from .widgets import (
    Ikon,
    Permukaan,
    Teks,
)


# ================================================================ NAVIGASI BAWAH
class ItemNav(ButtonBehavior, BoxLayout):
    def __init__(self, kunci, ikon, label, **kw):
        super().__init__(orientation='vertical', padding=(0, dp(8), 0, dp(8)), spacing=dp(4), **kw)
        self.kunci = kunci
        self.pil = Permukaan(size_hint=(None, None), size=(dp(56), dp(30)), radius=dp(15), pos_hint={'center_x': .5})
        self.pil.add_widget(Widget())
        kol = BoxLayout(orientation='vertical')
        kol.add_widget(Widget())
        self.ik = Ikon(ikon, C['faint'], dp(22), pos_hint={'center_x': .5})
        kol.add_widget(self.ik)
        kol.add_widget(Widget())
        self.pil.add_widget(kol)
        self.pil.add_widget(Widget())
        self.lbl = Teks(label, 'mini', C['faint'], rata='center')
        self.add_widget(self.pil)
        self.add_widget(self.lbl)

    def aktif(self, on):
        self.ik.color = self.lbl.color = C['nila'] if on else C['faint']
        self.lbl.bold = on
        self.pil.warna = C['gold_soft'] if on else (0, 0, 0, 0)


class NavBawah(Permukaan):
    ITEM = [('alarm', 'alarm', 'Alarm'), ('ingat', 'ingat', 'Pengingat'), ('budaya', 'budaya', 'Budaya')]

    def __init__(self, app, **kw):
        super().__init__(orientation='horizontal', size_hint=(None, None), height=dp(68), warna=C['s1'], radius=0, **kw)
        with self.canvas.after:
            Color(rgba=C['line'])
            self._garis = Rectangle()
        self.bind(pos=lambda *a: self._g(), size=lambda *a: self._g())
        self.item = {}
        for k, ik, lb in self.ITEM:
            it = ItemNav(k, ik, lb)
            it.bind(on_release=lambda w, k=k: app.buka_tab(k))
            self.item[k] = it
            self.add_widget(it)

    def _g(self):
        self._garis.pos, self._garis.size = (self.x, self.top - 1), (self.width, 1)

    def tandai(self, kunci):
        for k, it in self.item.items():
            it.aktif(k == kunci)

    def tampil(self, ya):
        # Catatan: JANGAN memakai self.disabled untuk menyembunyikan. Di Kivy, widget disabled tetap
        # "menelan" sentuhan di areanya, sehingga tombol di bawahnya (mis. Lanjut) tidak bisa ditekan.
        self.terlihat = ya
        Animation.cancel_all(self)
        Animation(opacity=1 if ya else 0, d=.12).start(self)

    def on_touch_down(self, t):
        return super().on_touch_down(t) if getattr(self, 'terlihat', True) else False

    def on_touch_move(self, t):
        return super().on_touch_move(t) if getattr(self, 'terlihat', True) else False

    def on_touch_up(self, t):
        return super().on_touch_up(t) if getattr(self, 'terlihat', True) else False
