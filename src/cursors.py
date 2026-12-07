"""Noir Compacto - Windows cursor set.
Every cursor is drawn as vector-ish shapes in a 100x100 design space, rendered
supersampled and written as multi-resolution .cur / .ani files."""
import math, os, struct, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

SS = 8                     # supersampling
SIZES = [32, 48, 64, 96, 128]
VARIANTS = {'Small': 0.55, 'Regular': 0.70, 'Medium': 0.85, 'High': 1.0}

# palettes: 'preto' (original) and 'branco'. GLYPH = details drawn on top of the body,
# BACK = the halo behind badges ('?', person, no-sign), TRACK = idle part of the spinner ring.
THEMES = {
    'preto':  dict(top=[58, 58, 64], bot=[6, 6, 8], edge=[200, 202, 208], gloss=[120, 122, 130], glyph=[225, 228, 235],
                   back=[0, 0, 0], track=[40, 44, 60], ringback=[0, 0, 0], dot=[245, 248, 255], band=[150, 152, 160],
                   tip=[215, 218, 225], crease=[90, 92, 100]),
    'branco': dict(top=[255, 255, 255], bot=[214, 217, 224], edge=[26, 27, 32], gloss=[255, 255, 255], glyph=[34, 36, 42],
                   back=[255, 255, 255], track=[214, 218, 228], ringback=[255, 255, 255], dot=[26, 27, 32], band=[120, 122, 130],
                   tip=[40, 42, 48], crease=[168, 170, 178]),
}
T = {}
def set_theme(name):
    global FILL_TOP, FILL_BOT, EDGE
    T.clear(); T.update({k: np.array(v, np.float32) for k, v in THEMES[name].items()})
    FILL_TOP, FILL_BOT, EDGE = T['top'], T['bot'], T['edge']
set_theme('preto')
CYAN = np.array([46, 226, 255], np.float32)
VIOLET = np.array([140, 92, 255], np.float32)
RED = np.array([226, 62, 86], np.float32)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# ---------------------------------------------------------------- shape helpers
class Canvas:
    """Draws in design units (0..100) onto a supersampled grid."""
    def __init__(self, px):
        self.px = px                       # final pixel size of the 100-unit box
        self.ss = int(min(16, max(4, 768 // px)))
        self.n = px * self.ss
        self.k = self.n / 100.0
    def new(self):
        return Image.new('L', (self.n, self.n), 0)
    def P(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]
    def poly(self, m, pts, fill=255):
        ImageDraw.Draw(m).polygon(self.P(pts), fill=fill)
    def ell(self, m, cx, cy, rx, ry=None, fill=255):
        ry = rx if ry is None else ry
        ImageDraw.Draw(m).ellipse([(cx - rx) * self.k, (cy - ry) * self.k, (cx + rx) * self.k, (cy + ry) * self.k], fill=fill)
    def rrect(self, m, x0, y0, x1, y1, r, fill=255):
        ImageDraw.Draw(m).rounded_rectangle([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], radius=r * self.k, fill=fill)
    def ring(self, m, cx, cy, r, w, a0=0, a1=360, fill=255):
        ImageDraw.Draw(m).arc([(cx - r) * self.k, (cy - r) * self.k, (cx + r) * self.k, (cy + r) * self.k], a0, a1, fill=fill, width=max(1, int(w * self.k)))
    def line(self, m, pts, w, fill=255):
        ImageDraw.Draw(m).line(self.P(pts), fill=fill, width=max(1, int(w * self.k)), joint='curve')

def rot(pts, ang, c=(50, 50)):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]

def arr(m):
    return np.asarray(m, np.float32) / 255.0

class Layer:
    """RGBA float accumulator in supersampled space."""
    def __init__(self, cv):
        self.cv = cv; n = cv.n
        self.rgb = np.zeros((n, n, 3), np.float32); self.a = np.zeros((n, n), np.float32)
    def over(self, rgb, a):
        a = np.clip(a, 0, 1)
        out_a = a + self.a * (1 - a)
        rgb = np.broadcast_to(rgb, self.rgb.shape)
        self.rgb = (rgb * a[..., None] + self.rgb * self.a[..., None] * (1 - a[..., None])) / np.maximum(out_a[..., None], 1e-6)
        self.a = out_a
    def body(self, mask, edge_w=3.2, shadow=True, fill=None, edge=None, gloss=True):
        """Black glossy body with a silver outline and a soft drop shadow."""
        cv = self.cv; m = arr(mask) > 0.5
        if edge is None: edge = EDGE
        edge_w = max(edge_w, 2.3 * 100.0 / cv.px)   # keep the outline >= ~1.15 px when tiny
        r = max(1, int(edge_w * cv.k / 2))
        outer = nd.binary_dilation(m, iterations=r)
        if shadow:
            sh = nd.gaussian_filter(outer.astype(np.float32), 2.2 * cv.k)
            sh = nd.shift(sh, (1.6 * cv.k, 1.2 * cv.k), order=1)
            self.over(np.zeros(3, np.float32), sh * 0.55)
        self.over(edge, outer.astype(np.float32))
        n = cv.n
        if fill is None:
            ys, xs = np.nonzero(m)
            y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, n)
            t = np.clip((np.arange(n)[:, None, None] - y0) / max(1, y1 - y0), 0, 1)
            fill = FILL_TOP * (1 - t) + FILL_BOT * t
            fill = np.broadcast_to(fill, (n, n, 3))
        self.over(fill, m.astype(np.float32))
        if gloss:
            # thin highlight just inside the top-left edge
            inner = nd.binary_erosion(m, iterations=max(1, int(1.2 * cv.k)))
            rim = m & ~inner
            sh2 = nd.shift(m.astype(np.float32), (1.5 * cv.k, 1.5 * cv.k), order=0) < 0.5
            hl = (rim & sh2).astype(np.float32)
            self.over(T['gloss'], nd.gaussian_filter(hl, 0.5 * cv.k) * 0.8)
    def paint(self, mask, color, alpha=1.0, blur=0):
        a = arr(mask)
        if blur: a = nd.gaussian_filter(a, blur * self.cv.k)
        self.over(np.asarray(color, np.float32), a * alpha)
    def image(self, px, offset=(0, 0), canvas_px=None):
        rgba = np.dstack([self.rgb, self.a * 255]).clip(0, 255).astype(np.uint8)
        im = Image.fromarray(rgba, 'RGBA')
        # premultiply-safe downscale
        pm = np.asarray(im, np.float32); pm[..., :3] *= pm[..., 3:4] / 255
        small = Image.fromarray(pm.clip(0, 255).astype(np.uint8), 'RGBA').resize((px, px), Image.LANCZOS)
        s = np.asarray(small, np.float32); a = s[..., 3:4]
        s[..., :3] = np.where(a > 0, s[..., :3] * 255 / np.maximum(a, 1), 0)
        small = Image.fromarray(s.clip(0, 255).astype(np.uint8), 'RGBA')
        if canvas_px is None: return small
        out = Image.new('RGBA', (canvas_px, canvas_px), (0, 0, 0, 0))
        out.paste(small, offset, small)
        return out

# ---------------------------------------------------------------- designs
ARROW = [(6, 4), (6, 70), (21, 56), (32, 82), (43, 77), (32, 52), (53, 52)]

def d_arrow(cv, L, extra=None):
    m = cv.new(); cv.poly(m, ARROW); L.body(m)

def d_help(cv, L):
    d_arrow(cv, L)
    m = Image.new('L', (cv.n, cv.n), 0)
    f = ImageFont.truetype(FONT, int(40 * cv.k))
    ImageDraw.Draw(m).text((66 * cv.k, 92 * cv.k), '?', font=f, fill=255, anchor='ms')
    ma = arr(m) > 0.5
    L.over(T['back'], nd.binary_dilation(ma, iterations=int(2.2 * cv.k)).astype(np.float32))
    L.paint(m, T['glyph'])

def ring_arc(cv, L, cx, cy, r, w, phase):
    """Cyan->violet spinning arc with a soft glow."""
    base = cv.new(); cv.ring(base, cx, cy, r, w + 2.4)
    L.paint(base, T['ringback'], 0.85)
    track = cv.new(); cv.ring(track, cx, cy, r, w)
    L.paint(track, T['track'], 1)
    for i in range(10):
        a0 = phase + i * 24; seg = cv.new(); cv.ring(seg, cx, cy, r, w, a0, a0 + 26)
        t = i / 9
        col = CYAN * (1 - t) + VIOLET * t
        L.paint(seg, col, 0.35 + 0.65 * (1 - t) ** 0.6)
    glow = cv.new(); cv.ring(glow, cx, cy, r, w, phase, phase + 140)
    L.paint(glow, CYAN, 0.35, blur=2.0)

def d_working(cv, L, phase=0):
    d_arrow(cv, L); ring_arc(cv, L, 68, 70, 15, 5.5, phase)

def d_busy(cv, L, phase=0):
    ring_arc(cv, L, 50, 50, 40, 7, phase)
    m = cv.new()
    cv.poly(m, [(32, 22), (68, 22), (68, 27), (54, 48), (54, 52), (68, 73), (68, 78), (32, 78), (32, 73), (46, 52), (46, 48), (32, 27)])
    L.body(m, edge_w=2.6, shadow=False)
    # sand: top shrinks, bottom grows with the phase
    k = (phase % 360) / 360.0
    top = cv.new(); cv.poly(top, [(36 + 9 * k, 28 + 18 * k), (64 - 9 * k, 28 + 18 * k), (51, 47), (49, 47)])
    bot = cv.new(); h = 6 + 16 * k; cv.poly(bot, [(37, 75), (63, 75), (63 - 6, 75 - h), (37 + 6, 75 - h)])
    L.paint(top, CYAN, 0.9); L.paint(bot, CYAN, 0.9)
    st = cv.new(); cv.rrect(st, 49.2, 46, 50.8, 75, 0.8); L.paint(st, CYAN, 0.7 if k < 0.95 else 0)

def d_cross(cv, L):
    m = cv.new()
    cv.ring(m, 50, 50, 20, 5)
    for a, b in (((50, 12), (50, 36)), ((50, 64), (50, 88)), ((12, 50), (36, 50)), ((64, 50), (88, 50))):
        cv.line(m, [a, b], 4.5)
    L.body(m, edge_w=2.4, gloss=False)
    dot = cv.new(); cv.ell(dot, 50, 50, 3.2); L.paint(dot, T['dot'])
    L.paint(dot, T['dot'], 0.4, blur=2.5)

def d_ibeam(cv, L):
    m = cv.new()
    cv.rrect(m, 46, 16, 54, 84, 2)
    cv.rrect(m, 33, 10, 67, 19, 4.5); cv.rrect(m, 33, 81, 67, 90, 4.5)
    L.body(m, edge_w=3.0)

def d_pen(cv, L):
    body = rot([(30, 44), (82, 44), (82, 58), (30, 58)], -45, (50, 50))
    m = cv.new(); cv.poly(m, body)
    cv.poly(m, rot([(30, 44), (30, 58), (14, 51)], -45, (50, 50)))
    L.body(m, edge_w=3.0)
    band = cv.new(); cv.poly(band, rot([(70, 44), (74, 44), (74, 58), (70, 58)], -45, (50, 50))); L.paint(band, T['band'], 0.9)
    tip = cv.new(); cv.poly(tip, rot([(22, 47.5), (22, 54.5), (14, 51)], -45, (50, 50))); L.paint(tip, T['tip'])

def d_no(cv, L):
    d_arrow(cv, L)
    m = cv.new(); cv.ell(m, 68, 72, 15)
    L.over(T['back'], nd.binary_dilation(arr(m) > 0.5, iterations=int(1.6 * cv.k)).astype(np.float32))
    r = cv.new(); cv.ring(r, 68, 72, 12.5, 4.5); cv.line(r, [(59.5, 80.5), (76.5, 63.5)], 4.5)
    L.paint(r, RED); L.paint(r, RED, 0.4, blur=2)

def double_arrow(len_=44, head=16, shaft=6, hw=14):
    """Horizontal double-headed arrow centred at (50,50)."""
    x0, x1 = 50 - len_, 50 + len_
    return [(x0, 50), (x0 + head, 50 - hw), (x0 + head, 50 - shaft / 2), (x1 - head, 50 - shaft / 2), (x1 - head, 50 - hw),
            (x1, 50), (x1 - head, 50 + hw), (x1 - head, 50 + shaft / 2), (x0 + head, 50 + shaft / 2), (x0 + head, 50 + hw)]

def d_size(cv, L, ang):
    m = cv.new(); cv.poly(m, rot(double_arrow(), ang)); L.body(m, edge_w=3.0)

def d_move(cv, L):
    m = cv.new()
    cv.poly(m, double_arrow(44, 15, 6, 12)); cv.poly(m, rot(double_arrow(44, 15, 6, 12), 90))
    L.body(m, edge_w=3.0)
    dot = cv.new(); cv.ell(dot, 50, 50, 3); L.paint(dot, T['glyph'])

def d_up(cv, L):
    m = cv.new(); cv.poly(m, [(50, 5), (80, 40), (60, 40), (60, 94), (40, 94), (40, 40), (20, 40)]); L.body(m)

def d_hand(cv, L):
    m = cv.new()
    cv.rrect(m, 34, 4, 46, 52, 6)                       # index finger
    cv.rrect(m, 45, 30, 57, 60, 6)                      # middle (bent)
    cv.rrect(m, 56, 34, 68, 62, 6)                      # ring
    cv.rrect(m, 67, 40, 78, 64, 5.5)                    # little
    cv.rrect(m, 30, 46, 78, 92, 12)                     # palm
    cv.line(m, [(36, 70), (17, 52)], 12)                # thumb
    cv.ell(m, 17, 52, 6); cv.ell(m, 36, 70, 6)
    L.body(m, edge_w=3.0)
    # knuckle creases
    cr = cv.new()
    for x in (45.5, 56.5, 67.5): cv.line(cr, [(x, 48), (x, 60)], 1.4)
    L.paint(cr, T['crease'], 0.8)

def d_pin(cv, L):
    m = cv.new(); cv.ell(m, 50, 34, 26); cv.poly(m, [(28, 46), (72, 46), (50, 95)])
    L.body(m)
    hole = cv.new(); cv.ell(hole, 50, 34, 9); L.paint(hole, T['glyph'])

def d_person(cv, L):
    d_arrow(cv, L)
    p = cv.new(); cv.ell(p, 70, 60, 7.5); cv.rrect(p, 57, 70, 83, 92, 9)
    pa = arr(p) > 0.5
    L.over(T['back'], nd.binary_dilation(pa, iterations=int(1.8 * cv.k)).astype(np.float32))
    L.paint(p, T['glyph'])

# role -> (filename, draw fn, hotspot in design units, anchor ('tl' or 'c'), animated)
ROLES = [
    ('Arrow',      'Normal Select',          'pointer',     d_arrow,   (6, 4),   'tl', False),
    ('Help',       'Help Select',            'help',        d_help,    (6, 4),   'tl', False),
    ('AppStarting','Working in Background',  'working',     d_working, (6, 4),   'tl', True),
    ('Wait',       'Busy',                   'busy',        d_busy,    (50, 50), 'c',  True),
    ('Crosshair',  'Precision Select',       'precision',   d_cross,   (50, 50), 'c',  False),
    ('IBeam',      'Text Select',            'text',        d_ibeam,   (50, 50), 'c',  False),
    ('NWPen',      'Handwriting',            'handwriting', d_pen,     None,     'tl', False),
    ('No',         'Unavailable',            'unavailable', d_no,      (6, 4),   'tl', False),
    ('SizeNS',     'Vertical Resize',        'vert',        lambda cv, L: d_size(cv, L, 90),  (50, 50), 'c', False),
    ('SizeWE',     'Horizontal Resize',      'horz',        lambda cv, L: d_size(cv, L, 0),   (50, 50), 'c', False),
    ('SizeNWSE',   'Diagonal Resize 1',      'dgn1',        lambda cv, L: d_size(cv, L, 45),  (50, 50), 'c', False),
    ('SizeNESW',   'Diagonal Resize 2',      'dgn2',        lambda cv, L: d_size(cv, L, -45), (50, 50), 'c', False),
    ('SizeAll',    'Move',                   'move',        d_move,    (50, 50), 'c',  False),
    ('UpArrow',    'Alternate Select',       'alternate',   d_up,      (50, 5),  'c',  False),
    ('Hand',       'Link Select',            'link',        d_hand,    (40, 5),  'tl', False),
    ('Pin',        'Location Select',        'pin',         d_pin,     (50, 95), 'c',  False),
    ('Person',     'Person Select',          'person',      d_person,  (6, 4),   'tl', False),
]
# pen tip after rotation
PEN_TIP = rot([(14, 51)], -45, (50, 50))[0]

FRAMES = 12

def render(fn, px, phase=None):
    cv = Canvas(px); L = Layer(cv)
    if phase is None: fn(cv, L)
    else: fn(cv, L, phase)
    return L

# ---------------------------------------------------------------- file writers
def dib(im):
    """32-bit BGRA DIB + 1-bit AND mask for a .cur/.ico entry."""
    w, h = im.size
    a = np.asarray(im.convert('RGBA'))
    bgra = a[::-1, :, [2, 1, 0, 3]].tobytes()
    and_row = ((w + 31) // 32) * 4
    mask = np.zeros((h, and_row * 8), np.uint8)
    mask[:, :w] = (a[::-1, :, 3] == 0)
    and_bytes = np.packbits(mask, axis=1).tobytes()
    hdr = struct.pack('<IiiHHIIiiII', 40, w, h * 2, 1, 32, 0, len(bgra) + len(and_bytes), 0, 0, 0, 0)
    return hdr + bgra + and_bytes

def cur_bytes(entries):
    """entries: list of (PIL image, (hx, hy))."""
    out = io.BytesIO()
    out.write(struct.pack('<HHH', 0, 2, len(entries)))
    blobs = [dib(im) for im, _ in entries]
    off = 6 + 16 * len(entries)
    for (im, (hx, hy)), b in zip(entries, blobs):
        w, h = im.size
        out.write(struct.pack('<BBBBHHII', w % 256, h % 256, 0, 0, hx, hy, len(b), off)); off += len(b)
    for b in blobs: out.write(b)
    return out.getvalue()

def ani_bytes(frames, jiffies):
    """frames: list of .cur byte strings."""
    def chunk(tag, data):
        pad = b'\0' if len(data) % 2 else b''
        return tag + struct.pack('<I', len(data)) + data + pad
    anih = struct.pack('<IIIIIIIII', 36, len(frames), len(frames), 0, 0, 0, 0, jiffies, 1)
    fram = b'fram' + b''.join(chunk(b'icon', f) for f in frames)
    body = b'ACON' + chunk(b'anih', anih) + chunk(b'LIST', fram)
    return b'RIFF' + struct.pack('<I', len(body)) + body
