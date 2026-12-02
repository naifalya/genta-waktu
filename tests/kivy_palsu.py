"""Kivy tiruan (palsu) untuk uji asap tanpa layar.

Kivy asli butuh layar/OpenGL. Modul ini memasang paket `kivy` palsu di sys.modules sehingga semua
layar Genta Waktu bisa dibangun dan dinavigasi di laptop/CI tanpa jendela. Yang diuji: kode UI kita
berjalan tanpa galat (nama salah, argumen salah, data hilang). Tampilan sebenarnya tetap harus dicek
dengan `python main.py` di laptop yang sudah memasang Kivy.
"""

import sys
import types


def dp(v):
    return float(v)


class _Prop:
    """NumericProperty(0) dsb. -> nilai bawaan biasa sebagai atribut kelas."""

    def __init__(self, default=None, **kw):
        self.default = default

    def __set_name__(self, owner, name):
        setattr(owner, name, self.default)


class _Kanvas:
    def __init__(self):
        self.before = self
        self.after = self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def add(self, *a):
        pass

    def insert(self, i, ins):
        pass

    def remove(self, *a):
        pass

    def clear(self):
        pass

    def ask_update(self):
        pass


class Widget:
    """Dasar semua widget palsu: menyimpan argumen, anak, dan ukuran angka."""

    x = y = 0.0
    width = height = 100.0
    opacity = 1.0
    disabled = False
    state = 'normal'

    def __init__(self, **kw):
        self.children = []
        self.parent = None
        self.canvas = _Kanvas()
        self.size_hint = (1, 1)
        self.pos_hint = {}
        self.ids = {}
        for k, v in kw.items():
            if k.startswith('on_'):
                continue
            try:
                setattr(self, k, v)
            except AttributeError:
                pass

    # ukuran & posisi
    @property
    def size(self):
        return (self.width, self.height)

    @size.setter
    def size(self, v):
        self.width, self.height = v

    @property
    def pos(self):
        return (self.x, self.y)

    @pos.setter
    def pos(self, v):
        self.x, self.y = v

    @property
    def top(self):
        return self.y + self.height

    @top.setter
    def top(self, v):
        self.y = v - self.height

    @property
    def right(self):
        return self.x + self.width

    @right.setter
    def right(self, v):
        self.x = v - self.width

    @property
    def center_x(self):
        return self.x + self.width / 2

    @property
    def center_y(self):
        return self.y + self.height / 2

    @property
    def center(self):
        return (self.center_x, self.center_y)

    @center.setter
    def center(self, v):
        self.x, self.y = v[0] - self.width / 2, v[1] - self.height / 2

    @property
    def size_hint_x(self):
        return self.size_hint[0]

    @size_hint_x.setter
    def size_hint_x(self, v):
        self.size_hint = (v, self.size_hint[1])

    @property
    def size_hint_y(self):
        return self.size_hint[1]

    @size_hint_y.setter
    def size_hint_y(self, v):
        self.size_hint = (self.size_hint[0], v)

    # pohon widget
    def add_widget(self, w, index=0, **kw):
        assert isinstance(w, Widget), 'add_widget butuh widget, dapat %r' % (w,)
        assert w.parent is None, 'widget %r sudah punya induk' % (w,)
        w.parent = self
        self.children.insert(index, w)

    def remove_widget(self, w):
        if w in self.children:
            self.children.remove(w)
            w.parent = None

    def clear_widgets(self, *a):
        for w in list(self.children):
            self.remove_widget(w)

    def walk(self, restrict=False, loopback=False):
        yield self
        for c in self.children:
            yield from c.walk()

    # peristiwa
    def bind(self, **kw):
        for k, f in kw.items():
            assert callable(f), 'bind %s butuh fungsi' % k
            self.__dict__.setdefault('_ikatan', {}).setdefault(k, []).append(f)

    def unbind(self, **kw):
        pass

    def fbind(self, name, f, *a):
        self.bind(**{name: f})

    def setter(self, name):
        return lambda w, v: setattr(self, name, v)

    def dispatch(self, name, *a):
        for f in self.__dict__.get('_ikatan', {}).get(name, []):
            f(self, *a)
        m = getattr(self, name, None)
        if callable(m):
            m(*a)

    def collide_point(self, x, y):
        return self.x <= x <= self.right and self.y <= y <= self.top

    # sentuhan: meniru aturan Kivy asli, termasuk widget disabled yang MENELAN sentuhan di areanya
    def on_touch_down(self, t):
        if self.disabled and self.collide_point(*t.pos):
            return True
        return any(c.on_touch_down(t) for c in list(self.children))

    def on_touch_move(self, t):
        return any(c.on_touch_move(t) for c in list(self.children))

    def on_touch_up(self, t):
        return any(c.on_touch_up(t) for c in list(self.children))

    def to_window(self, x, y, **kw):
        return (x, y)

    def to_widget(self, x, y, **kw):
        return (x, y)

    def property(self, name, quiet=False):
        return None

    def get_root_window(self):
        return Window


class EventDispatcher:
    def __init__(self, **kw):
        pass

    def bind(self, **kw):
        pass


class ButtonBehavior:
    def __init__(self, **kw):
        super().__init__(**kw)

    def tekan(self):
        """Pembantu uji: picu on_release."""
        self.dispatch('on_release')


class _Tekstur:
    size = (64, 64)
    width = height = 64

    def __init__(self, *a, **kw):
        pass

    def __getattr__(self, n):
        return lambda *a, **kw: self

    @staticmethod
    def create(*a, **kw):
        return _Tekstur()


class Image(Widget):
    source = ''
    texture = None
    texture_size = (64, 64)

    def reload(self):
        pass


class Label(Widget):
    text = ''
    texture_size = (100.0, 20.0)

    def texture_update(self, *a):
        pass


class TextInput(Widget):
    text = ''
    focus = False
    minimum_height = 40.0


class Screen(Widget):
    name = ''
    manager = None

    def on_pre_enter(self, *a):
        pass

    def on_enter(self, *a):
        pass

    def on_leave(self, *a):
        pass


class ScreenManager(Widget):
    transition = None

    def __init__(self, **kw):
        self._cur = ''
        super().__init__(**kw)

    def add_widget(self, w, *a, **kw):
        super().add_widget(w)
        w.manager = self
        if not self._cur:
            self._cur = w.name

    @property
    def current(self):
        return self._cur

    @current.setter
    def current(self, nama):
        layar = {s.name: s for s in self.children}
        assert nama in layar, 'layar %r tidak ada' % nama
        if self._cur in layar and self._cur != nama:
            layar[self._cur].on_leave()
        self._cur = nama
        layar[nama].on_pre_enter()
        layar[nama].on_enter()

    @property
    def current_screen(self):
        return {s.name: s for s in self.children}[self._cur]

    def has_screen(self, nama):
        return any(s.name == nama for s in self.children)

    def get_screen(self, nama):
        return {s.name: s for s in self.children}[nama]


class _Transisi:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class ScrollView(Widget):
    scroll_y = 1.0
    scroll_x = 0.0

    def scroll_to(self, *a, **kw):
        pass


class ModalView(Widget):
    def open(self, *a, **kw):
        pass

    def dismiss(self, *a, **kw):
        pass


class Animation:
    def __init__(self, **kw):
        self.kw = kw

    def start(self, w):
        for k, v in self.kw.items():
            if k not in ('d', 't', 'duration', 'transition', 'step'):
                try:
                    setattr(w, k, v)
                except Exception:
                    pass

    def stop(self, w):
        pass

    def cancel(self, w):
        pass

    def bind(self, **kw):
        pass

    def __add__(self, o):
        return self

    __and__ = __add__

    repeat = False

    @staticmethod
    def cancel_all(*a, **kw):
        pass

    @staticmethod
    def stop_all(*a, **kw):
        pass


class _Acara:
    def cancel(self):
        pass

    def __call__(self, *a):
        pass


class _Jam:
    """Clock palsu: schedule_once dijalankan langsung bila waktunya 0 dan dikumpulkan bila tidak."""

    def __init__(self):
        self.antre = []

    def schedule_once(self, f, t=0):
        self.antre.append(f)
        return _Acara()

    def schedule_interval(self, f, t):
        f(t)                                   # jalankan sekali agar isi fungsinya ikut teruji
        return _Acara()

    def get_time(self):
        return 0.0

    def create_trigger(self, f, t=0, **kw):
        return lambda *a: self.antre.append(f)

    def unschedule(self, *a):
        pass

    def jalankan(self, putaran=3):
        """Pembantu uji: jalankan semua fungsi yang dijadwalkan (beberapa putaran)."""
        for _ in range(putaran):
            antre, self.antre = self.antre, []
            for f in antre:
                f(0)


Clock = _Jam()


class _Jendela(Widget):
    clearcolor = (0, 0, 0, 1)
    softinput_mode = ''
    width, height = 412.0, 892.0
    keyboard_height = 0


Window = _Jendela()


class App:
    _running = None

    def __init__(self, **kw):
        App._running = self
        self.user_data_dir = kw.get('user_data_dir', '/tmp')

    @staticmethod
    def get_running_app():
        return App._running

    def stop(self):
        pass


class _Instruksi:
    def __init__(self, *a, **kw):
        self.__dict__.update(kw)


def _grafis(nama):
    return type(nama, (_Instruksi,), {})


def hx(s):
    s = s.lstrip('#')
    v = [int(s[i:i + 2], 16) / 255 for i in range(0, len(s), 2)]
    return v + [1.0] * (4 - len(v))


def escape_markup(t):
    return t.replace('&', '&amp;').replace('[', '&bl;').replace(']', '&br;')


class _Suara:
    volume = 1.0
    loop = False
    state = 'stop'

    def play(self):
        pass

    def stop(self):
        pass

    def unload(self):
        pass

    def seek(self, *a):
        pass


class SoundLoader:
    @staticmethod
    def load(path):
        return _Suara()


class LabelBase:
    @staticmethod
    def register(*a, **kw):
        pass


def pasang():
    """Pasang modul kivy palsu ke sys.modules (panggil sebelum mengimpor gentawaktu.app)."""
    if 'kivy' in sys.modules and not getattr(sys.modules['kivy'], 'PALSU', False):
        return
    m = {}

    def mod(nama, **isi):
        x = types.ModuleType(nama)
        x.__dict__.update(isi)
        m[nama] = x
        return x

    mod('kivy', PALSU=True, require=lambda *a: None)
    mod('kivy.config', Config=types.SimpleNamespace(set=lambda *a: None))
    mod('kivy.animation', Animation=Animation)
    mod('kivy.app', App=App)
    mod('kivy.clock', Clock=Clock)
    mod('kivy.event', EventDispatcher=EventDispatcher)
    mod('kivy.core')
    mod('kivy.core.audio', SoundLoader=SoundLoader)
    mod('kivy.core.image', Image=_Tekstur)
    mod('kivy.core.text', LabelBase=LabelBase)
    mod('kivy.core.window', Window=Window)
    mod('kivy.graphics', **{n: _grafis(n) for n in (
        'Color', 'Ellipse', 'Line', 'Rectangle', 'RoundedRectangle', 'PopMatrix', 'PushMatrix', 'Rotate',
        'Scale', 'Translate', 'Mesh', 'Triangle', 'StencilPush', 'StencilPop', 'StencilUse', 'StencilUnUse')})
    mod('kivy.graphics.texture', Texture=_Tekstur)
    mod('kivy.metrics', dp=dp, sp=dp)
    mod('kivy.properties', **{n: _Prop for n in (
        'BooleanProperty', 'ColorProperty', 'NumericProperty', 'ObjectProperty', 'StringProperty',
        'ListProperty', 'DictProperty', 'OptionProperty')})
    mod('kivy.uix')
    mod('kivy.uix.behaviors', ButtonBehavior=ButtonBehavior)
    for nama, kelas in (('boxlayout', 'BoxLayout'), ('floatlayout', 'FloatLayout'), ('gridlayout', 'GridLayout'),
                        ('stacklayout', 'StackLayout'), ('anchorlayout', 'AnchorLayout'),
                        ('relativelayout', 'RelativeLayout')):
        mod('kivy.uix.' + nama, **{kelas: type(kelas, (Widget,), {'minimum_height': 0.0, 'minimum_width': 0.0})})
    mod('kivy.uix.image', Image=Image)
    mod('kivy.uix.label', Label=Label)
    mod('kivy.uix.modalview', ModalView=ModalView)
    mod('kivy.uix.screenmanager', Screen=Screen, ScreenManager=ScreenManager, FadeTransition=_Transisi,
        NoTransition=_Transisi, SlideTransition=_Transisi)
    mod('kivy.uix.scrollview', ScrollView=ScrollView)
    mod('kivy.uix.textinput', TextInput=TextInput)
    mod('kivy.uix.widget', Widget=Widget)
    mod('kivy.utils', escape_markup=escape_markup, get_color_from_hex=hx, platform='linux')
    sys.modules.update(m)
