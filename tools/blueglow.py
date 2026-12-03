"""Blue Glow edit engine (see STYLE.md).

Glowing keyword text that sits on the wall BEHIND the speaker, picture cards, slow camera pushes,
background defocus, vignette, grain.  Pure Python (OpenCV, Pillow, numpy) + ffmpeg.

    python tools/blueglow.py <edit> prep                  # upright + denoise + colour grade -> work/<edit>_g.mp4
    python tools/blueglow.py <edit> frames OUTDIR t1 t2   # test stills (t = seconds in the RAW clip)
    python tools/blueglow.py <edit> video T0 T1 out.mp4   # render a chunk (raw-clip seconds)
    python tools/blueglow.py <edit> all                   # prep + chunks in parallel + audio + mux

<edit> is a key of EDITS in tools/idris_edits.py.  Mattes come from tools/matte.py.
"""
import os, sys, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

VERT = len(sys.argv) > 1 and sys.argv[1].endswith("v") and sys.argv[1][:-1].endswith(tuple("0123456789"))
OW, OH, FPS = (1080, 1920, 30) if VERT else (1920, 1080, 30)   # an edit name ending in 'v' (v3v) = 9:16 version
SW, SH = 1280, 720
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts", "InterTight-")
# Inter Tight (OFL) = closest free match to the Helvetica Neue look of the references
FONT = {"thin": FD + "200.ttf", "key": FD + "800i.ttf", "KEY": FD + "800i.ttf", "wall": FD + "700.ttf", "med": FD + "300.ttf"}
# Per-edit look options (an edit's "look" dict overrides these; the defaults are the approved Idris look).
LOOK = dict(thin_glow=1.0,      # strength of the soft glow around the thin white words
            depth=0.0,          # 0..1: slight 3D look (solid darker side on the letters, crisp, no haze)
            shadow=0.0,         # soft dark shadow behind all text (needed on bright sky / sand)
            lit=0.0,            # 0..1: stronger light gradient inside the coloured letters (reference look)
            person_dim=0.80,    # how much the speaker is spared from the dim behind text (0 = dim evenly, no halo)
            glow=1.0,           # extra multiplier on the bloom around the text
            rim=1.0,            # coloured rim light on the speaker's edge
            matte_lo=0.08,      # cut-out threshold (higher = ignore faint, uncertain areas)
            matte_clear=[],     # boxes (x0, y0, x1, y1) in the 1280x720 grid where the cut-out is ignored
            trans=0.0,          # seconds: smooth zoom into the next framing instead of a hard cut (0 = hard cuts)
            hard_cuts=[],       # shot times that stay hard cuts even with trans (e.g. where two clips are joined)
            vtop=90,            # vertical version: top margin of the text zone
            vfit=0.97,          # vertical version: width of wall words as a share of the frame
            vpunch=1.07)        # vertical version: zoom difference between the two framings
TRACK = {"thin": -0.012, "key": -0.03, "KEY": -0.022, "wall": -0.03, "med": -0.01}

GLOW = 0.62      # overall strength of the soft bloom around the text (1.0 = very strong)

def hexc(h):  # -> BGR float 0..1
    h = h.lstrip("#"); return np.float32([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)]) / 255

PAL = {
    "blue": dict(core=hexc("#1F68FF"), hl=hexc("#8DB8FF"), deep=hexc("#1552EE"), glow=hexc("#1557FF")),
    "red": dict(core=hexc("#FF3B38"), hl=hexc("#FF9C92"), deep=hexc("#F02230"), glow=hexc("#FF2222")),
    "white": dict(core=hexc("#FFFFFF"), hl=hexc("#FFFFFF"), deep=hexc("#F0F3F8"), glow=hexc("#DCE6FF")),
}

# Owner wants the footage fairly raw: natural colours, no restyling of the room.
# Only a very small contrast touch so the phone footage does not look flat.
GRADE = "eq=contrast=1.03:saturation=1.03"

# ----------------------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def e_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def e_expo(x): x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-9 * x)
def e_io(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def e_back(x, s=1.9): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def ramp(t, a, b, fin=0.25, fout=0.25): return min(e_io((t - a) / fin), e_io((b - t) / fout))

@functools.lru_cache(None)
def font(style, px): return ImageFont.truetype(FONT[style], int(round(px)))

def text_mask(text, style, px):
    """L mask of the text (float 0..1), tight-tracked, plus baseline offset from mask top."""
    f = font(style, px); tr = TRACK[style] * px
    asc, desc = f.getmetrics()
    xs = []; x = 0.0
    for i, ch in enumerate(text):
        xs.append(x); x += f.getlength(ch) + tr + (0.07 * px if ch == " " else 0)
        if i + 1 < len(text):  # kerning pair
            x += f.getlength(text[i:i + 2]) - f.getlength(ch) - f.getlength(text[i + 1])
    w = int(math.ceil(x - tr + px * 0.35)); h = asc + desc + 8
    im = Image.new("L", (w + 8, h), 0); d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs): d.text((4 + cx + px * 0.06, 4), ch, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    cols = np.where(a.max(0) > 0.02)[0]; rows = np.where(a.max(1) > 0.02)[0]
    if len(cols) == 0: return np.zeros((2, 2), np.float32), 0, 0
    a = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    return a, (4 + asc) - rows[0], x - tr   # mask, baseline (px below mask top), advance

def blur(a, s):
    if s <= 0.3: return a
    return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_CONSTANT)

# ----------------------------------------------------------------------------- text blocks
GS = 4   # glow canvases live at 1/GS resolution

class Run:
    """One word / phrase: a fill sprite (with its tight neon halo) and a soft glow sprite."""
    def __init__(self, text, style, px, t, color, x, base_y, sheen_x0, sheen_w):
        self.t = t; self.style = style
        pal = PAL["white" if style in ("thin", "med") else color]
        a, base, adv = text_mask(text, style, px)
        self.adv = adv; P = 14 if style in ("thin", "med") else 26
        A = cv2.copyMakeBorder(a, P, P, P, P, cv2.BORDER_CONSTANT, value=0)
        h, w = A.shape; self.x = int(round(x)) - P; self.y = int(round(base_y - base)) - P
        if style in ("thin", "med"):
            col = np.broadcast_to(pal["core"], (h, w, 3)).copy()
            halo = blur(A, max(1.4, px * 0.028)) * (1 - A) * 0.5 * LOOK["thin_glow"]
            gm = None; gw = None
        else:
            # solid lit colour: deeper at the ends of the block, a soft lighter "spotlight" in its middle,
            # plus a hairline lighter rim.  No bevel, no dark outline (references are flat + lit).
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            u = ((self.x + xx) - sheen_x0) / max(sheen_w, 1)                 # 0..1 across the whole block
            vv = yy / h
            spot = np.exp(-((u - 0.50) / 0.30) ** 2) * (0.85 + 0.15 * np.cos((vv - 0.45) * 2.2))
            diag = np.exp(-(((u - 0.50) * 1.6 + (vv - 0.5) * 0.5) / 0.55) ** 2)
            k = np.clip(0.06 + 0.40 * spot * (0.55 + 0.45 * diag), 0, 0.8)[..., None]
            ends = np.clip(np.abs(u - 0.5) * 2 - 0.55, 0, 1)[..., None]
            col = pal["core"] * (1 - 0.5 * ends) + pal["deep"] * 0.5 * ends
            L = LOOK["lit"]
            if L:   # reference look: clearly lighter in the middle of the word, lighter top edge, deeper base
                k = np.clip(k + L * (0.34 * spot[..., None] + 0.10 * (1 - vv)[..., None]), 0, 0.9)
            col = col * (1 - k) + pal["hl"] * k
            if L: col = col * (1 - 0.16 * L * np.clip((vv - 0.55) / 0.45, 0, 1)[..., None])
            rim = np.clip(A - cv2.erode(A, np.ones((3, 3), np.uint8)), 0, 1)[..., None]
            col = col * (1 - (0.30 + 0.25 * LOOK["lit"]) * rim) + pal["hl"] * (0.30 + 0.25 * LOOK["lit"]) * rim
            halo = blur(A, 3.2) * (1 - A) * 0.26
            gm = 1; gw = max(48, px * 0.42)
        Dp = LOOK["depth"]
        if Dp and style not in ("thin", "med"):   # slight 3D (coloured words only; white words keep the neon look): a solid darker side going down-right, a light top-left edge, fully opaque, crisp
            big = style not in ("thin", "med")
            n = max(2, int(round(px * (0.030 if big else 0.022) * Dp))) if big else max(1, int(round(px * 0.03 * Dp)))
            E = np.zeros_like(A)
            for i in range(1, n + 1): E[i:, i:] = np.maximum(E[i:, i:], A[:-i, :-i])
            side = (pal["deep"] * (0.42 + 0.25 * (1 - Dp))) if big else np.float32([0.16, 0.13, 0.12])
            if big:
                tl = np.clip(A - np.roll(np.roll(A, 2, 0), 2, 1), 0, 1)[..., None]      # edge facing the light
                br = np.clip(A - np.roll(np.roll(A, -2, 0), -2, 1), 0, 1)[..., None]    # edge facing away
                col = col * (1 - 0.55 * Dp * tl) + pal["hl"] * 0.55 * Dp * tl
                col = col * (1 - 0.22 * Dp * br)
            Af = np.clip(A * 1.15, 0, 1); Ea = np.clip(E * 1.15, 0, 1) * (1 - Af)
            fill = np.dstack([col * Af[..., None] + side * Ea[..., None] + pal["glow"] * (halo * (1 - np.clip(Af + Ea, 0, 1)))[..., None] * 0.9,
                              np.clip(Af + Ea, 0, 1)]).astype(np.float32)
        else:
            fill = np.dstack([col * A[..., None] + pal["glow"] * halo[..., None] * 0.9, A]).astype(np.float32)
        self.fill = fill
        # soft glow sprite at 1/GS res with generous padding
        pad = int((3.0 * (gw or px * 0.2)) + 40)
        big = cv2.copyMakeBorder(A, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        sm = cv2.resize(big, (max(2, big.shape[1] // GS), max(2, big.shape[0] // GS)), interpolation=cv2.INTER_AREA)
        if gw: g = blur(sm, max(12, px * 0.10) / GS) * 0.80 + blur(sm, gw / GS) * 0.85
        else: g = (blur(sm, max(5, px * 0.11) / GS) * 1.7 + blur(sm, px * 0.32 / GS) * 1.3) * LOOK["thin_glow"]   # thin strokes need gain
        self.glow = (g[..., None] * pal["glow"]).astype(np.float32)
        self.gx = (self.x - pad) // GS; self.gy = (self.y - pad) // GS
        self.w, self.h = w, h

def paste_add(dst, spr, x, y, k=1.0):
    h, w = spr.shape[:2]; H, W = dst.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    dst[y0:y1, x0:x1] += spr[y0 - y:y1 - y, x0 - x:x1 - x] * k

def paste_over(dst, spr, x, y, k=1.0):   # premultiplied RGBA float over premultiplied RGBA float
    h, w = spr.shape[:2]; H, W = dst.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x] * k
    d = dst[y0:y1, x0:x1]
    d *= (1 - s[..., 3:4]); d += s

class Block:
    """A group of lines on the wall.  spec keys: t0, t1, pos=(x, y of first baseline-top), align, color,
    lines=[[(text, style, t, px), ...], ...], lead (line gap factor), fit (wall word width in px),
    chart ('up'/'down'), dim, behind, cut_out (no fade at t1)."""
    def __init__(self, sp):
        self.sp = sp; self.t0, self.t1 = sp["t0"], sp["t1"]
        self.color = sp.get("color", "blue"); self.behind = sp.get("behind", True)
        self.dim = sp.get("dim", 0.20); self.runs = []
        x0, y = sp["pos"]; align = sp.get("align", "l")
        lines = [list(l) for l in sp["lines"]]
        vert = sp.get("vert")
        if vert:   # 9:16: centred, re-wrapped to the narrow frame, sitting right above his head
            SZ = {"thin": 62, "key": 176, "KEY": 128}
            flat = [(tx, st, t, SZ.get(st, px)) for ln in lines for (tx, st, t, px) in ln]
            for i, (tx, st, t, px) in enumerate(flat):      # one very long keyword: shrink just that word
                if st in ("key", "KEY"):
                    w_ = text_mask(tx, st, px)[0].shape[1]
                    if w_ > 940: flat[i] = (tx, st, t, px * 940 / w_)
            lines = []; cur = []; cw = 0
            for r in flat:
                if r[1] != "thin" and not (sp.get("vinline") and r[1] == "KEY"):
                    if cur: lines.append(cur); cur = []; cw = 0
                    lines.append([r]); continue
                w_ = text_mask(r[0], r[1], r[3])[0].shape[1] + 0.32 * r[3]
                if cur and cw + w_ > sp.get("vwrap", 900): lines.append(cur); cur = []; cw = 0
                cur.append(r); cw += w_
            if cur: lines.append(cur)
            align = "c"; x0 = OW / 2; sp = dict(sp, maxw=sp.get("fit") and 99999 or 960, lead=sp.get("vlead", 1.0)); self.sp = sp
            if "fit" in sp: sp["fit"] = OW * LOOK["vfit"]
        for ln in lines:   # wall-to-wall word: scaled to the requested width
            for i, (text, style, t, px) in enumerate(ln):
                if style == "wall" and "fit" in sp:
                    a, b, adv = text_mask(text, style, 200)
                    ln[i] = (text, style, t, 200 * sp["fit"] / a.shape[1])
        if "maxw" in sp:   # shrink the whole block if its widest line is too wide
            widest = 0
            for ln in lines:
                ws = [text_mask(tx, st, px)[0].shape[1] for (tx, st, t, px) in ln]
                widest = max(widest, sum(ws) + sum(0.32 * min(ln[i][3], ln[i + 1][3]) for i in range(len(ln) - 1)))
            if widest > sp["maxw"]:
                k = sp["maxw"] / widest
                lines = [[(tx, st, t, px * k) for (tx, st, t, px) in ln] for ln in lines]
        def gapf(a, b): return (0.11 * min(a, b) + 0.035 * max(a, b)) * sp.get("lead", 1.0) + (0.34 * a if vert and max(a, b) < 90 else 0)
        if vert:   # fit the height of the free zone above the head, then bottom-align to it
            def height(ls):
                mx = [max(r[3] for r in ln) for ln in ls]
                return sum(0.73 * m for m in mx) + sum(gapf(mx[i], mx[i + 1]) for i in range(len(mx) - 1))
            top, bottom = vert
            if "fit" not in sp and height(lines) > bottom - top:
                k = (bottom - top) / height(lines)
                lines = [[(tx, st, t, px * k) for (tx, st, t, px) in ln] for ln in lines]
            y = bottom - height(lines)
            if "fit" in sp: y = bottom - height(lines) * 0.62
        # measure
        meas = []
        for ln in lines:
            ws = []; mx = 0
            for (text, style, t, px) in ln:
                a, base, adv = text_mask(text, style, px); ws.append(a.shape[1]); mx = max(mx, px)
            gap = [0.26 * min(ln[i][3], ln[i + 1][3]) + 0.06 * max(ln[i][3], ln[i + 1][3]) for i in range(len(ln) - 1)]
            meas.append((ws, gap, mx, sum(ws) + sum(gap)))
        tot_w = max(m[3] for m in meas)
        self.bbox = [1e9, 1e9, -1e9, -1e9]
        sx0 = x0 - (tot_w / 2 if align == "c" else 0); lead = sp.get("lead", 1.0)
        prev_px = None
        for ln, (ws, gap, mx, lw) in zip(lines, meas):
            cap = 0.73 * mx
            # tight packing: baseline advances by the cap height of this line plus a small gap
            y += cap + (0 if prev_px is None else gapf(prev_px, mx))
            prev_px = mx
            x = x0 - lw / 2 if align == "c" else x0
            for i, (text, style, t, px) in enumerate(ln):
                r = Run(text, style, px, t, self.color, x, y, sx0, tot_w)
                self.runs.append(r)
                self.bbox = [min(self.bbox[0], r.x), min(self.bbox[1], r.y), max(self.bbox[2], r.x + r.w), max(self.bbox[3], r.y + r.h)]
                x += ws[i] + (gap[i] if i < len(gap) else 0)
        self.last_t = max(r.t for r in self.runs)
        self.cache = None
        self.chart = make_chart(sp["chart"], self.bbox, self.color) if sp.get("chart") else None

    def compose(self, t):
        """-> fill (premult RGBA float, full frame), glow (RGB float at 1/GS)"""
        static = (t > self.last_t + 0.9) and (t < self.t1 - 0.25 or self.sp.get("cut_out"))
        if static and self.cache is not None: return self.cache
        fill = np.zeros((OH, OW, 4), np.float32); glow = np.zeros((OH // GS, OW // GS, 3), np.float32)
        out = 1.0 if self.sp.get("cut_out") else clamp((self.t1 - t) / 0.2)
        if self.chart is not None:   # thin line graphic BEHIND the word (letters stay solid)
            p = e_io((t - self.last_t - 0.10) / 0.8)
            if p > 0:
                cf, cg = self.chart(p)
                paste_over(fill, cf, 0, 0, out); glow += cg * out
        for r in self.runs:
            u = (t - r.t) / 0.30
            if u <= 0: continue
            big = r.style in ("key", "KEY", "wall")
            a = e_out(u * 1.25) * out
            s = (0.86 + 0.14 * e_back(u)) if big else (0.95 + 0.05 * e_out(u))
            g = e_out((t - r.t - 0.07) / 0.45)
            if big:   # neon switching on: a small flicker, then a soft overshoot that settles
                fr = int((t - r.t) * FPS)
                g *= {2: 0.35, 3: 1.0, 4: 0.6}.get(fr, 1.0)
                g *= 1 + 0.30 * math.sin(math.pi * clamp((t - r.t - 0.12) / 0.7))
            spr = r.fill; x, y = r.x, r.y
            if abs(s - 1) > 0.003:
                w2, h2 = max(2, int(r.w * s)), max(2, int(r.h * s))
                spr = cv2.resize(spr, (w2, h2), interpolation=cv2.INTER_LINEAR)
                x += (r.w - w2) // 2; y += (r.h - h2) // 2
            paste_over(fill, spr, x, y, a)
            paste_add(glow, r.glow, r.gx, r.gy, g * out)
        if static: self.cache = (fill, glow)
        return fill, glow

def make_chart(kind, bbox, color):
    """Thin line graphic behind the word: rising arrow-line (up) or falling chart (down).  Draws on."""
    x0, y0, x1, y1 = bbox; w = x1 - x0; h = y1 - y0
    if kind == "up":
        pts = [(-.02, 1.10), (.20, .78), (.30, .92), (.50, .52), (.60, .68), (.80, .18), (1.02, -.16)]
        col = PAL["white"]["core"]; alpha = 0.24; gk = 0.10
    else:
        pts = [(-.02, -.10), (.16, .22), (.27, .05), (.46, .50), (.58, .36), (.78, .86), (1.02, 1.14)]
        col = PAL["red"]["core"]; alpha = 0.42; gk = 0.35
    P = np.float32([(x0 + px * w, y0 + py * h) for px, py in pts])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    th = int(max(8, min(h, 420) * 0.045))
    def draw(p):
        L = cum[-1] * p; pts2 = [P[0]]
        for i in range(1, len(P)):
            if cum[i] <= L: pts2.append(P[i])
            else:
                f = (L - cum[i - 1]) / max(seg[i - 1], 1e-6); pts2.append(P[i - 1] + (P[i] - P[i - 1]) * f); break
        m = np.zeros((OH, OW), np.uint8)
        if len(pts2) > 1 and p > 0.01:
            cv2.polylines(m, [np.int32(np.round(np.array(pts2) * 8))], False, 255, th, cv2.LINE_AA, 3)
            if kind == "up" and p > 0.97:   # arrow head
                d = P[-1] - P[-2]; d /= np.linalg.norm(d); n = np.float32([-d[1], d[0]]); tip = P[-1]
                for sgn in (1, -1):
                    q = tip - d * th * 7 + n * sgn * th * 4.2
                    cv2.line(m, tuple(np.int32(tip * 8)), tuple(np.int32(q * 8)), 255, th, cv2.LINE_AA, 3)
        a = blur(m.astype(np.float32) / 255, 1.0) * alpha
        fill = np.dstack([a[..., None] * col, a])
        g = cv2.resize(a, (OW // GS, OH // GS), interpolation=cv2.INTER_AREA)
        return fill.astype(np.float32), (blur(g, 6)[..., None] * col * gk * 6).astype(np.float32)
    cache = {}
    def f(p):
        k = round(p, 3)
        if k >= 1.0:
            if 1.0 not in cache: cache[1.0] = draw(1.0)
            return cache[1.0]
        return draw(k)
    return f

# ----------------------------------------------------------------------------- picture cards
class Card:
    """A floating picture: rounded corners, hairline edge, soft shadow, faint accent glow."""
    def __init__(self, path, cx, cy, h, rot=0.0, t=0.0, crop=None, accent="blue", maxw=None):
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if crop: x0, y0, x1, y1 = crop; H, W = im.shape[:2]; im = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
        w = int(round(h * im.shape[1] / im.shape[0])); h = int(h)
        if maxw and w > maxw: h = int(h * maxw / w); w = int(maxw)
        im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if im.shape[0] > h else cv2.INTER_LANCZOS4).astype(np.float32) / 255
        r = int(h * 0.045); ss = 4
        m = Image.new("L", (w * ss, h * ss), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
        A = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255
        edge = np.clip(A - cv2.erode(A, np.ones((5, 5), np.uint8)), 0, 1)
        gy = np.linspace(1.0, 0.25, h, dtype=np.float32)[:, None]
        im = im * (1 - 0.5 * edge[..., None] * gy[..., None]) + 0.5 * edge[..., None] * gy[..., None]
        P = int(h * 0.22)
        big = cv2.copyMakeBorder(A, P, P, P, P, cv2.BORDER_CONSTANT, value=0)
        sh = blur(np.roll(big, int(h * 0.03), 0), h * 0.045) * 0.60
        gl = blur(big, h * 0.07) * 0.34
        spr = np.zeros((h + 2 * P, w + 2 * P, 4), np.float32)
        spr[..., :3] = PAL[accent]["glow"] * gl[..., None]      # additive glow (alpha stays low)
        spr[..., 3] = sh * (1 - big)
        inner = spr[P:P + h, P:P + w]
        inner[..., :3] = inner[..., :3] * (1 - A[..., None]) + im * A[..., None]
        inner[..., 3] = inner[..., 3] * (1 - A) + A
        self.spr = spr; self.cx, self.cy, self.rot, self.t = cx, cy, rot, t

    def draw(self, canvas, t, t1, seed):
        u = (t - self.t) / 0.55
        if u <= 0: return
        out = clamp((t1 - t) / 0.22)
        a = e_out(u * 1.6) * out
        s = (0.84 + 0.16 * e_expo(u)) * (1 + 0.035 * clamp((t - self.t) / 6.0)) * (0.96 + 0.04 * out)
        dy = 46 * (1 - e_expo(u)) + 5 * math.sin((t + seed) * 1.1)
        rot = self.rot * (1.6 - 0.6 * e_expo(u)) + 0.35 * math.sin((t + seed * 2) * 0.8)
        h, w = self.spr.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s)
        M[0, 2] += self.cx - w / 2; M[1, 2] += self.cy - h / 2 + dy
        lay = cv2.warpAffine(self.spr, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lay *= a
        canvas *= (1 - lay[..., 3:4]); canvas += lay

# ----------------------------------------------------------------------------- the edit
class Edit:
    def __init__(self, name, spec):
        self.name, self.sp = name, spec
        self.T0, self.T1 = spec["trim"]
        self.shots = spec["shots"]          # [(t, (x0,y0,w) start, (x0,y0,w) end), ...]
        self.blocks = None; self.cards = None
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
        r = np.sqrt(((xx - OW / 2) / (OW / 2)) ** 2 + ((yy - OH * 0.47) / (OH / 2)) ** 2 * 0.75)
        self.vig = (1 - 0.12 * np.clip((r - 0.42) / 0.95, 0, 1) ** 1.7)[..., None].astype(np.float32)

    def build(self):
        if self.blocks is None:
            self.blocks = [Block(b) for b in self.sp.get("blocks", [])]
            self.cards = [dict(t0=c["t0"], t1=c["t1"], dim=c.get("dim", 0.5),
                               items=[Card(**it) for it in c["items"]]) for c in self.sp.get("cards", [])]

    def cam(self, t):
        i = 0
        for j, s in enumerate(self.shots):
            if t >= s[0] - 1e-6: i = j
        t0 = self.shots[i][0]; t1 = self.shots[i + 1][0] if i + 1 < len(self.shots) else self.T1
        a, b = np.float32(self.shots[i][1]), np.float32(self.shots[i][2])
        u = (t - t0) / max(t1 - t0, 1e-3)
        c = a + (b - a) * (0.15 * u + 0.85 * e_io(u) if (t1 - t0) < 2.5 else u)
        TR = LOOK["trans"]
        if TR and i + 1 < len(self.shots) and t > t1 - TR and not any(abs(t1 - h) < 0.02 for h in LOOK["hard_cuts"]):
            c = c + (np.float32(self.shots[i + 1][1]) - c) * e_io((t - (t1 - TR)) / TR)     # glide into the next framing
        x0, y0, w = c
        return float(x0), float(y0), float(w), i

    def render(self, t, src, mat):
        self.build()
        x0, y0, w, shot = self.cam(t); k = OW / w
        M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
        Ms = M.copy(); Ms[:, :2] *= SW / src.shape[1]      # source may be sharper than the 1280-wide layout grid
        fr = cv2.warpAffine(src, Ms, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
        if LOOK["matte_clear"]:
            mat = mat.copy()
            for (bx0, by0, bx1, by1) in LOOK["matte_clear"]: mat[by0:by1, bx0:bx1] = 0
        m = cv2.warpAffine(mat, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        lo = LOOK["matte_lo"]; m = np.clip((m - lo) / (0.92 - lo), 0, 1)
        act = [b for b in self.blocks if b.t0 <= t < b.t1]
        cds = [c for c in self.cards if c["t0"] <= t < c["t1"]]
        dim = 0.0; foc = 0.0
        for b in act: e = ramp(t, b.t0, b.t1, 0.3, 0.01 if b.sp.get("cut_out") else 0.22); dim = max(dim, b.dim * e); foc = max(foc, 0.45 * e)
        for c in cds: e = ramp(t, c["t0"], c["t1"], 0.3, 0.22); dim = max(dim, c["dim"] * e); foc = max(foc, e)
        # background defocus (phone footage -> shallow depth of field) + dim, person stays crisp
        m3 = m[..., None]
        small = cv2.resize(fr, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
        sm_m = cv2.resize(m, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)[..., None]
        # blur only background colour (person pre-divided out so it does not halo)
        num = cv2.GaussianBlur(small * (1 - sm_m), (0, 0), 2.4 + 2.2 * foc); den = cv2.GaussianBlur(1 - sm_m, (0, 0), 2.4 + 2.2 * foc)
        den = den[..., None] if den.ndim == 2 else den
        bgb = cv2.resize(num / np.maximum(den, 0.06), (OW, OH), interpolation=cv2.INTER_LINEAR)
        kb = max(0.0, foc - 0.45) * 1.1 * (1 - m3)        # background softens only behind picture cards
        fr = fr * (1 - kb) + bgb * kb
        fr *= self.vig
        fr *= 1 - dim * (1 - LOOK["person_dim"] * (cv2.GaussianBlur(m, (0, 0), 5)[..., None] if LOOK["trans"] else m3))
        if act:
            fill = None; glow = None
            for b in act:
                f, g = b.compose(t)
                # the text is "on the wall": follow the camera push since the block appeared
                rx0, ry0, rw, rshot = self.cam(max(b.t0, self.shots[shot][0]))
                s = rw / w
                if abs(s - 1) > 1e-4 or abs(rx0 - x0) > 0.01 or abs(ry0 - y0) > 0.01:
                    kr = OW / rw; D = np.float32([[s, 0, (rx0 - x0) * k], [0, s, (ry0 - y0) * k]])
                    f = cv2.warpAffine(f, D, (OW, OH), flags=cv2.INTER_LINEAR)
                    Dg = D.copy(); Dg[:, 2] /= GS
                    g = cv2.warpAffine(g, Dg, (OW // GS, OH // GS), flags=cv2.INTER_LINEAR)
                fill = f if fill is None else _over(fill, f)
                glow = g if glow is None else glow + g
            G = cv2.resize(glow, (OW, OH), interpolation=cv2.INTER_LINEAR)
            fr += G * GLOW * LOOK.get("glow", 1.0) * (1 - 0.86 * m3)                       # wall bloom, a little spill on him
            vis = 1 - m3                                     # text is BEHIND the person
            if LOOK["shadow"]:                               # soft dark shadow so text reads on bright backgrounds
                sa = cv2.resize(fill[..., 3], (OW // GS, OH // GS), interpolation=cv2.INTER_AREA)
                # even, soft darkening right around the letters (no offset, so it never reads as a 3D shadow)
                sh = cv2.resize(np.clip(blur(sa, 22 / GS) * 1.6, 0, 1), (OW, OH))[..., None] * (1 - fill[..., 3:4])
                fr *= 1 - LOOK["shadow"] * sh * vis
            fr = fr * (1 - fill[..., 3:4] * vis) + fill[..., :3] * vis
            # accent rim light on the edge of the person facing the glow
            edge = np.clip(m - cv2.GaussianBlur(m, (0, 0), 7), 0, 1)[..., None]
            fr += edge * cv2.resize(cv2.GaussianBlur(glow, (0, 0), 6), (OW, OH)) * LOOK["rim"]
        if cds:
            lay = np.zeros((OH, OW, 4), np.float32)
            for c in cds:
                for i, it in enumerate(c["items"]): it.draw(lay, t, c["t1"], i * 1.7)
            fr = fr * (1 - lay[..., 3:4]) + lay[..., :3]
        fade = min(e_io((t - self.T0) / 0.35), e_io((self.T1 - t) / 0.5))
        return (np.clip(fr * fade, 0, 1) * 255 + 0.5).astype(np.uint8)

def _over(a, b):
    out = a * (1 - b[..., 3:4]); out += b; return out

# ----------------------------------------------------------------------------- io
def base(name): return name[:-1] if name.endswith("v") else name

def load_edit(name):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from idris_edits import EDITS as E1
    from mw_edits import EDITS as E2
    EDITS = dict(E1, **E2)
    LOOK.update(EDITS[base(name)].get("look", {}))
    if "thin_font" in LOOK: FONT["thin"] = FD + LOOK["thin_font"]
    sp = verticalize(EDITS[base(name)]) if name.endswith("v") else EDITS[name]
    return Edit(name, sp), sp

def verticalize(sp):
    """Turn a 16:9 edit into its 9:16 version: full-height crop centred on him, text re-laid-out above his
    head, pictures shown large in the middle (b-roll style)."""
    hx, hy = sp["head"]                       # head centre x / head top y in the upright 1280x720 source
    w = sp.get("vw", SH * OW / OH)            # 405 px wide window = full source height; smaller "vw" = zoomed in
    y0 = SH - w * OH / OW                     # zoomed windows sit on the bottom edge (he sits low in the frame)
    VW, VWp = (hx - w / 2, y0, w), (hx - w / 2 + 3, y0 + 4, w - 6)
    wc = w / LOOK["vpunch"]; yc = hy - (hy - y0) * wc / w if LOOK["vpunch"] > 1.08 else y0 + 14   # big punch-in keeps his head height
    VC, VCp = (hx - wc / 2, yc, wc), (hx - wc / 2 + 3, yc + 4, wc - 6)
    shots = [(t, VW, VWp) if a[2] >= 1150 else (t, VC, VCp) for (t, a, b) in sp["shots"]]
    if "vfirst_hx" in sp:                      # he walks in at the start: pan the first shot with him
        t, a_, b_ = shots[0]; d = sp["vfirst_hx"] - hx; shots[0] = (t, (a_[0] + d, a_[1], a_[2]), b_)
    zone = (LOOK["vtop"], (hy - y0) * OW / w + sp.get("vpad", 46))             # free band above the head (may tuck a little behind his hair)
    blocks = [dict(b, vert=zone, vwrap=b.get("vwrap", sp.get("vwrap", 900))) for b in sp["blocks"]]
    cards = []
    for c in sp["cards"]:
        n = len(c["items"]); items = []
        for i, it in enumerate(c["items"]):
            if n == 1: items.append(dict(it, cx=OW / 2, cy=850, h=1180, maxw=940))
            else: items.append(dict(it, cx=[285, 540, 795][i], cy=[700, 900, 1090][i], h=780, maxw=520, rot=[-6, 2.5, 7][i]))
        cards.append(dict(c, items=items, dim=0.62))
    return dict(sp, shots=shots, blocks=blocks, cards=cards, out=sp["out"].replace("_edit.mp4", "_edit_9x16.mp4"))

class Reader:
    def __init__(self, path, f0):
        self.cap = cv2.VideoCapture(path); self.i = f0
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, f0); self.last = None
    def read(self):
        ok, fr = self.cap.read()
        if ok: self.last = fr
        return self.last

def prep(name, sp):
    out = f"work/{base(name)}_g.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sp["src"], "-vf", sp.get("pre", "transpose=2") + "," + sp.get("grade", GRADE),
                    "-an", "-c:v", "libx264", "-crf", "6", "-preset", "fast", "-g", "15", "-pix_fmt", "yuv420p", out], check=True)

def frames(name, outdir, ts):
    ed, sp = load_edit(name); os.makedirs(outdir, exist_ok=True)
    for t in ts:
        f = int(round(t * FPS))
        src = Reader(f"work/{base(name)}_g.mp4", f).read(); mat = Reader(f"work/{base(name)}_matte.mp4", f).read()[..., 0]
        cv2.imwrite(f"{outdir}/{name}_{t:07.2f}.jpg", ed.render(t, src, mat), [cv2.IMWRITE_JPEG_QUALITY, 92])

ENC = ["-c:v", "libx264", "-crf", "8", "-preset", "veryfast", "-pix_fmt", "yuv420p"]          # chunk intermediates
FINAL = ["-vf", "null", "-c:v", "libx264", "-crf", "20", "-preset", "slow",
         "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709"]

def video(name, T0, T1, out):
    ed, sp = load_edit(name)
    f0, f1 = int(round(T0 * FPS)), int(round(T1 * FPS))
    src = Reader(f"work/{base(name)}_g.mp4", f0); mat = Reader(f"work/{base(name)}_matte.mp4", f0)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS),
                            "-i", "-"] + ENC + [out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        enc.stdin.write(ed.render(f / FPS, src.read(), mat.read()[..., 0]).tobytes())
    enc.stdin.close(); enc.wait()

def run_all(name, procs=int(os.environ.get("BG_PROCS", "3"))):
    ed, sp = load_edit(name)
    if not os.path.exists(f"work/{base(name)}_g.mp4"): prep(name, sp)
    f0, f1 = int(round(ed.T0 * FPS)), int(round(ed.T1 * FPS)); n = max(procs, int(math.ceil((f1 - f0) / 300)))
    cuts = [f0 + (f1 - f0) * i // n for i in range(n + 1)]
    parts = [f"work/{name}_part{i:02d}.mp4" for i in range(n)]; live = []
    for i in range(n):
        live.append(subprocess.Popen([sys.executable, __file__, name, "video", str(cuts[i] / FPS), str(cuts[i + 1] / FPS), parts[i]]))
        if len(live) >= procs: live.pop(0).wait()
    for p in live: p.wait()
    with open(f"work/{name}_parts.txt", "w") as f: f.write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"work/{name}_parts.txt", "-c", "copy", f"work/{name}_video.mp4"], check=True)
    if "--noaudio" in sys.argv: return
    finish(name, sp)

def finish(name, sp):
    import bg_audio
    bg_audio.render(name, sp, f"work/{name}_audio.wav")
    os.makedirs("edited-videos", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"work/{name}_video.mp4", "-i", f"work/{name}_audio.wav"] + FINAL + [
                    "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", sp["out"]], check=True)
    print("done", sp["out"])

if __name__ == "__main__":
    name, cmd = sys.argv[1], sys.argv[2]
    if cmd == "prep": prep(name, load_edit(name)[1])
    elif cmd == "frames": frames(name, sys.argv[3], [float(x) for x in sys.argv[4:]])
    elif cmd == "video": video(name, float(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
    elif cmd == "all": run_all(name)
    elif cmd == "finish": finish(name, load_edit(name)[1])   # audio + final encode only
