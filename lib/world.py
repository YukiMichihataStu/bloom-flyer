"""線画の街と空を SVG の文字列として組み立てる。

座標は世界の単位で、横 0〜1600、地面が y=0、上が負。層ごとに 1 枚の SVG にし、
ページ側の JS が層を縦に動かして目線の高さを表す。乱数は種を固定し、毎回同じ絵にする。
形は輪郭線で作り、濃淡はハッチング(pattern を図形で切り抜いたもの)、色は線の内側に薄く敷く。
"""
from __future__ import annotations

import math
import random

INK = "#1E3043"
PAPER = (244, 247, 249)
BLUE = (99, 185, 232)
GRAY = (160, 160, 160)
GREEN = (156, 197, 164)
NIGHT_LINE = "#8EA4B9"
NIGHT_FACE = "#1C2836"
NIGHT_SIDE = "#152029"
LIT = "#DCE8F1"
ORANGE = "#F29A45"

W = 1600


def n(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> str:
    r, g, bl = (round(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return f"#{r:02X}{g:02X}{bl:02X}"


def patterns(p: str, ink: str = INK, op: float = 1.0) -> str:
    """層ごとのハッチング。id は層の接頭辞 p で分ける。"""
    def lines(pid: str, size: float, rot: float, sw: float, o: float, cross: bool = False) -> str:
        c = size / 2
        body = f'<line x1="{n(c)}" y1="-1" x2="{n(c)}" y2="{n(size + 1)}"/>'
        if cross:
            body += f'<line x1="-1" y1="{n(c)}" x2="{n(size + 1)}" y2="{n(c)}"/>'
        return (
            f'<pattern id="{p}{pid}" width="{n(size)}" height="{n(size)}" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate({n(rot)})"><g stroke="{ink}" stroke-width="{sw}" stroke-opacity="{o * op:.2f}">'
            f"{body}</g></pattern>"
        )

    return (
        lines("d", 5, 45, 0.55, 0.8)       # 斜線(影の面)
        + lines("dd", 3, 45, 0.5, 0.75)    # 密な斜線(ガラスの映り込み、暗い窓)
        + lines("h", 4, 90, 0.5, 0.7)      # 横線(雲の影、地面)
        + lines("v", 4, 0, 0.45, 0.6)      # 縦線(糸杉の影)
        + lines("g", 4, -55, 0.5, 0.75)    # 木の影
        + lines("x", 6, 45, 0.45, 0.7, True)  # 交差線(最も暗い所)
    )


def svg(layer_id: str, top: float, h: float, body: str, p: str, ink: str = INK, op: float = 1.0) -> dict:
    return {
        "id": layer_id,
        "top": top,
        "h": h,
        "svg": (
            f'<svg viewBox="0 {n(top)} {W} {n(h)}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            f"<defs>{patterns(p, ink, op)}</defs>{body}</svg>"
        ),
    }


# ---------------------------------------------------------------- 曲線

def smooth_closed(pts: list[tuple[float, float]]) -> str:
    """Catmull-Rom で閉じた滑らかな輪郭を作る。"""
    k = len(pts)
    d = f"M{n(pts[0][0])},{n(pts[0][1])}"
    for i in range(k):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{n(c1[0])},{n(c1[1])} {n(c2[0])},{n(c2[1])} {n(p2[0])},{n(p2[1])}"
    return d + "Z"


def smooth_open(pts: list[tuple[float, float]]) -> str:
    d = f"M{n(pts[0][0])},{n(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{n(c1[0])},{n(c1[1])} {n(c2[0])},{n(c2[1])} {n(p2[0])},{n(p2[1])}"
    return d


def blob(cx: float, cy: float, rx: float, ry: float, rng: random.Random, k: int = 11, j: float = 0.13) -> list[tuple[float, float]]:
    ph = rng.uniform(0, 6.28)
    out = []
    for i in range(k):
        a = 2 * math.pi * i / k
        r = 1 + j * math.sin(3 * a + ph) + rng.uniform(-j, j) * 0.6
        out.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return out


# ---------------------------------------------------------------- 建物

class Building:
    def __init__(self, x: float, w: float, h: float, kind: str, rng: random.Random, tint: str = "blue") -> None:
        self.x, self.w, self.h, self.kind, self.rng, self.tint = x, w, h, kind, rng, tint
        self.d = rng.uniform(10, 16)
        self.dy = self.d * 0.55
        self.roof = []  # 屋上の小物 (x, w, h)
        if h > 140 and rng.random() < 0.75:
            bw = w * rng.uniform(0.22, 0.4)
            self.roof.append((x + rng.uniform(0.1, 0.5) * (w - bw), bw, rng.uniform(9, 18)))
        self.antenna = rng.random() < 0.45 and h > 200
        self.cells = self._cells()

    def _cells(self) -> list[tuple[float, float, float, float]]:
        x, w, h = self.x, self.w, self.h
        if self.kind == "curtain":
            cw, ch, gx, gy = 6.5, 6.5, 2.2, 2.8
        elif self.kind == "ribbon":
            cw, ch, gx, gy = 9.0, 5.0, 1.6, 6.5
        else:
            cw, ch, gx, gy = 5.0, 7.0, 6.0, 6.0
        cols = max(1, int((w - 10) // (cw + gx)))
        rows = max(1, int((h - 16) // (ch + gy)))
        ox = x + (w - (cols * (cw + gx) - gx)) / 2
        cells = []
        for r in range(rows):
            for c in range(cols):
                cells.append((ox + c * (cw + gx), -h + 10 + r * (ch + gy), cw, ch))
        return cells

    def faces(self) -> tuple[str, str, str]:
        x, w, h, d, dy = self.x, self.w, self.h, self.d, self.dy
        front = f"M{n(x)},0 V{n(-h)} H{n(x + w)} V0Z"
        side = f"M{n(x + w)},0 L{n(x + w + d)},{n(-dy)} V{n(-h - dy)} L{n(x + w)},{n(-h)}Z"
        roof = f"M{n(x)},{n(-h)} L{n(x + d)},{n(-h - dy)} H{n(x + w + d)} L{n(x + w)},{n(-h)}Z"
        return front, side, roof

    def day(self, p: str, cid: str, line_op: float = 1.0) -> str:
        x, w, h = self.x, self.w, self.h
        front, side, roof = self.faces()
        base = BLUE if self.tint == "blue" else GRAY
        f_fill = mix(PAPER, base, 0.13 if self.tint == "blue" else 0.2)
        s_fill = mix(PAPER, base, 0.24 if self.tint == "blue" else 0.3)
        r_fill = mix(PAPER, GRAY, 0.1)
        o = []
        o.append(f'<path d="{side}" fill="{s_fill}"/><path d="{side}" fill="url(#{p}d)"/>')
        o.append(f'<path d="{roof}" fill="{r_fill}"/>')
        o.append(f'<path d="{front}" fill="{f_fill}"/>')
        o.append(f'<clipPath id="{cid}"><path d="{front}"/></clipPath>')
        win = []
        if self.kind == "curtain":
            m = self.rng.uniform(7, 10)
            xx = x + m
            while xx < x + w - 2:
                win.append(f"M{n(xx)},{n(-h + 5)}V-3")
                xx += m
            yy = -h + 9
            while yy < -4:
                win.append(f"M{n(x + 3)},{n(yy)}H{n(x + w - 3)}")
                yy += 9
            o.append(f'<path d="{" ".join(win)}" stroke="{INK}" stroke-width=".45" stroke-opacity="{0.5 * line_op:.2f}" fill="none"/>')
            # ガラスの映り込みを斜めの帯で描く
            bx = x + self.rng.uniform(0.1, 0.5) * w
            band = f"M{n(bx)},0 L{n(bx + 26)},0 L{n(bx + 26 + h * 0.55)},{n(-h)} L{n(bx + h * 0.55)},{n(-h)}Z"
            o.append(f'<path d="{band}" fill="url(#{p}dd)" clip-path="url(#{cid})" opacity=".55"/>')
        elif self.kind == "ribbon":
            rows = {}
            for cx, cy, cw, ch in self.cells:
                rows.setdefault(cy, []).append(cx)
            for cy in rows:
                win.append(f"M{n(x + 4)},{n(cy)}H{n(x + w - 4)}M{n(x + 4)},{n(cy + 5)}H{n(x + w - 4)}")
            o.append(f'<path d="{" ".join(win)}" stroke="{INK}" stroke-width=".5" stroke-opacity="{0.6 * line_op:.2f}" fill="none"/>')
            for cy in list(rows)[:: 2]:
                o.append(f'<rect x="{n(x + 4)}" y="{n(cy)}" width="{n(w * 0.38)}" height="5" fill="url(#{p}dd)" opacity=".5"/>')
        else:
            dark = []
            for cx, cy, cw, ch in self.cells:
                win.append(f"M{n(cx)},{n(cy)}h{n(cw)}v{n(ch)}h{n(-cw)}Z")
                if self.rng.random() < 0.22:
                    dark.append(f"M{n(cx)},{n(cy)}h{n(cw)}v{n(ch)}h{n(-cw)}Z")
            if dark:
                o.append(f'<path d="{" ".join(dark)}" fill="url(#{p}dd)"/>')
            o.append(f'<path d="{" ".join(win)}" stroke="{INK}" stroke-width=".5" stroke-opacity="{0.65 * line_op:.2f}" fill="none"/>')
        # 屋上の小物
        for rx, rw, rh in self.roof:
            rd = self.d * 0.5
            o.append(
                f'<path d="M{n(rx)},{n(-h)} V{n(-h - rh)} H{n(rx + rw)} V{n(-h)}Z" fill="{f_fill}"/>'
                f'<path d="M{n(rx + rw)},{n(-h)} l{n(rd)},{n(-rd * .55)} V{n(-h - rh - rd * .55)} L{n(rx + rw)},{n(-h - rh)}Z" fill="url(#{p}d)"/>'
                f'<path d="M{n(rx)},{n(-h)} V{n(-h - rh)} H{n(rx + rw)} V{n(-h)} M{n(rx)},{n(-h - rh)} l{n(rd)},{n(-rd * .55)} h{n(rw)} l{n(-rd)},{n(rd * .55)} M{n(rx + rw + rd)},{n(-h - rh - rd * .55)} V{n(-h - rd * .55)}" '
                f'fill="none" stroke="{INK}" stroke-width=".8" stroke-opacity="{line_op:.2f}"/>'
            )
        if self.antenna:
            ax = x + w * self.rng.uniform(0.3, 0.7)
            ah = self.rng.uniform(22, 48)
            o.append(
                f'<path d="M{n(ax)},{n(-h - self.dy * .5)} V{n(-h - ah)} M{n(ax - 5)},{n(-h - ah * .7)} H{n(ax + 5)}" '
                f'stroke="{INK}" stroke-width=".8" stroke-opacity="{line_op:.2f}" fill="none"/>'
            )
        # 輪郭は最後に重ねる
        o.append(
            f'<path d="{front} {side} {roof}" fill="none" stroke="{INK}" stroke-width="1.15" '
            f'stroke-opacity="{line_op:.2f}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>'
            f'<path d="M{n(x)},{n(-h + 2.5)}H{n(x + w)}" stroke="{INK}" stroke-width=".5" stroke-opacity="{0.6 * line_op:.2f}"/>'
        )
        return "".join(o)

    def night(self, orange: bool = False) -> str:
        front, side, roof = self.faces()
        o = [
            f'<path d="{side}" fill="{NIGHT_SIDE}"/><path d="{side}" fill="url(#nd)"/>',
            f'<path d="{roof}" fill="{NIGHT_SIDE}"/><path d="{front}" fill="{NIGHT_FACE}"/>',
        ]
        lit, dim = [], []
        rng = random.Random(int(self.x * 13 + self.h))
        for cx, cy, cw, ch in self.cells:
            (lit if rng.random() < 0.26 else dim).append(f"M{n(cx)},{n(cy)}h{n(cw)}v{n(ch)}h{n(-cw)}Z")
        if dim:
            o.append(f'<path d="{" ".join(dim)}" fill="none" stroke="{NIGHT_LINE}" stroke-width=".4" stroke-opacity=".35"/>')
        # 灯の窓は、連絡先の節に入ったときに建物ごとに順にともる(build.py の CSS .lamps)。
        # 遅れは建物の位置(左から右へ)に、建物ごとのばらつきを足して決める
        delay = self.x / 1600 * 1.1 + rng.uniform(0, 0.35)
        if lit:
            o.append(f'<path class="lit" style="--wd:{delay:.2f}s" d="{" ".join(lit)}" fill="{LIT}" fill-opacity=".82"/>')
        if orange and self.cells:
            cx, cy, cw, ch = self.cells[len(self.cells) // 2 + 1]
            o.append(f'<rect class="lit" style="--wd:1.9s" x="{n(cx)}" y="{n(cy)}" width="{n(cw)}" height="{n(ch)}" fill="{ORANGE}"/>')
        o.append(
            f'<path d="{front} {side} {roof}" fill="none" stroke="{NIGHT_LINE}" stroke-width="1" '
            f'stroke-opacity=".75" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>'
        )
        return "".join(o)


# ---------------------------------------------------------------- 木

def tree(x: float, size: float, rng: random.Random, p: str, cid: str, kind: str = "broad") -> str:
    fill = mix(PAPER, GREEN, 0.5)
    o = []
    if kind == "poplar":
        hh, ww = size * 2.6, size * 0.42
        top, bot = -hh - 6, -6
        lens = f"M{n(x)},{n(top)} C{n(x + ww)},{n(top + hh * .3)} {n(x + ww * .9)},{n(bot - hh * .15)} {n(x)},{n(bot)} C{n(x - ww * .9)},{n(bot - hh * .15)} {n(x - ww)},{n(top + hh * .3)} {n(x)},{n(top)}Z"
        o.append(f'<path d="M{n(x)},0V{n(bot + 2)}" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<path d="{lens}" fill="{fill}"/>')
        o.append(f'<clipPath id="{cid}"><path d="{lens}"/></clipPath>')
        o.append(f'<rect x="{n(x + ww * .05)}" y="{n(top)}" width="{n(ww)}" height="{n(hh + 2)}" fill="url(#{p}v)" clip-path="url(#{cid})"/>')
        o.append(f'<path d="{lens}" fill="none" stroke="{INK}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
        return "".join(o)
    trunk_h = size * 0.55
    cy = -trunk_h - size * 0.55
    pts = blob(x, cy, size * 0.95, size * 0.72, rng)
    canopy = smooth_closed(pts)
    shade = smooth_closed(blob(x + size * 0.3, cy + size * 0.32, size * 0.85, size * 0.62, rng, j=0.1))
    o.append(
        f'<path d="M{n(x - 2.2)},0 L{n(x - 1.2)},{n(-trunk_h - 6)} M{n(x + 2.2)},0 L{n(x + 1.2)},{n(-trunk_h - 6)} '
        f'M{n(x - 1)},{n(-trunk_h)} l{n(-size * .3)},{n(-size * .3)} M{n(x + 1)},{n(-trunk_h * 1.1)} l{n(size * .28)},{n(-size * .34)}" '
        f'stroke="{INK}" stroke-width=".9" fill="none"/>'
    )
    o.append(f'<path d="{canopy}" fill="{fill}"/>')
    o.append(f'<clipPath id="{cid}"><path d="{canopy}"/></clipPath>')
    o.append(f'<path d="{shade}" fill="url(#{p}g)" clip-path="url(#{cid})"/>')
    o.append(f'<path d="{canopy}" fill="none" stroke="{INK}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
    return "".join(o)


# ---------------------------------------------------------------- クレーンと建設中の骨組み

def crane(mx: float, mh: float, jib_l: float, jib_r: float) -> str:
    o = []
    s = 7.0
    d = f"M{n(mx - s)},0 V{n(-mh)} M{n(mx + s)},0 V{n(-mh)}"
    y = 0.0
    flip = False
    while y > -mh + 1:
        y2 = max(y - 14, -mh)
        d += f" M{n(mx - s if flip else mx + s)},{n(y)} L{n(mx + s if flip else mx - s)},{n(y2)}"
        d += f" M{n(mx - s)},{n(y2)} H{n(mx + s)}"
        y, flip = y2, not flip
    top = -mh
    jt, jb = top - 12, top
    d += f" M{n(mx - jib_l)},{n(jt)} H{n(mx + jib_r)} M{n(mx - jib_l)},{n(jb)} H{n(mx + jib_r)}"
    xx, flip = mx - jib_l, False
    while xx < mx + jib_r - 1:
        x2 = min(xx + 12, mx + jib_r)
        d += f" M{n(xx)},{n(jb if flip else jt)} L{n(x2)},{n(jt if flip else jb)}"
        xx, flip = x2, not flip
    head = top - 52
    d += f" M{n(mx - s)},{n(jt)} L{n(mx)},{n(head)} L{n(mx + s)},{n(jt)}"
    d += f" M{n(mx)},{n(head)} L{n(mx - jib_l * .92)},{n(jt)} M{n(mx)},{n(head)} L{n(mx + jib_r * .96)},{n(jt)}"
    ty = mx - jib_l * 0.62
    d += f" M{n(ty - 6)},{n(jb)} h12 v5 h-12z M{n(ty - 1.5)},{n(jb + 5)} V{n(jb + 170)} M{n(ty + 1.5)},{n(jb + 5)} V{n(jb + 170)}"
    d += f" M{n(ty - 4)},{n(jb + 170)} h8 l-2,7 h-4z M{n(ty)},{n(jb + 177)} q0,7 -5,6"
    o.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width=".75" stroke-linejoin="round"/>')
    cw = f"M{n(mx + jib_r - 34)},{n(jb)} h28 v22 h-28z"
    o.append(f'<path d="{cw}" fill="url(#cx)"/><path d="{cw}" fill="none" stroke="{INK}" stroke-width=".9"/>')
    cab = f"M{n(mx - s - 16)},{n(jb + 2)} h16 v14 h-16z"
    o.append(f'<path d="{cab}" fill="{mix(PAPER, BLUE, .2)}" stroke="{INK}" stroke-width=".8"/>')
    return "".join(o)


def frame_building(x: float, w: float, h: float, floors: int) -> str:
    fh = h / floors
    d = ""
    cols = 5
    for c in range(cols + 1):
        cx = x + w * c / cols
        d += f" M{n(cx)},0 V{n(-h)}"
    for f in range(1, floors + 1):
        d += f" M{n(x - 3)},{n(-fh * f)} H{n(x + w + 3)}"
    hatch = "".join(
        f'<rect x="{n(x - 3)}" y="{n(-fh * f - 3)}" width="{n(w + 6)}" height="3" fill="url(#cd)"/>' for f in range(1, floors + 1)
    )
    lower = f'<rect x="{n(x)}" y="{n(-fh * 2)}" width="{n(w)}" height="{n(fh * 2)}" fill="{mix(PAPER, GRAY, .18)}"/>'
    return (
        lower + hatch
        + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width=".8"/>'
        + f'<path d="M{n(x)},0 V{n(-fh * 2)} H{n(x + w)} V0" fill="none" stroke="{INK}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>'
    )


# ---------------------------------------------------------------- 雲

def cloud(cx: float, base: float, w: float, h: float, rng: random.Random, cid: str, p: str) -> str:
    k = rng.randint(5, 8)
    circles = []
    for i in range(k):
        x = cx - w / 2 + w * (i + 0.5) / k + rng.uniform(-1, 1) * w / k * 0.18
        t = 1 - abs((x - cx) / (w / 2))
        r = h * (0.3 + 0.5 * t ** 0.9) * rng.uniform(0.85, 1.1)
        circles.append((x, base - r * rng.uniform(0.45, 0.75), r))
    for _ in range(rng.randint(1, 3)):
        x = cx + rng.uniform(-0.22, 0.22) * w
        r = h * rng.uniform(0.38, 0.55)
        circles.append((x, base - h + r * 0.95, r))
    left = min(c[0] - c[2] for c in circles)
    right = max(c[0] + c[2] for c in circles)
    topy = min(c[1] - c[2] for c in circles)
    cs = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>' for x, y, r in circles)
    shade = "".join(
        f'<circle cx="{n(x + r * .22)}" cy="{n(y + r * .38)}" r="{n(r * .8)}"/>' for x, y, r in circles
    )
    pad = 4
    box = f'x="{n(left - pad)}" y="{n(topy - pad)}" width="{n(right - left + 2 * pad)}" height="{n(base - topy + pad)}"'
    o = [
        "<defs>",
        f'<clipPath id="{cid}b"><rect {box}/></clipPath>',
        f'<clipPath id="{cid}u">{cs}</clipPath>',
        f'<clipPath id="{cid}s">{shade}</clipPath>',
        f'<mask id="{cid}m" maskUnits="userSpaceOnUse" {box}><g fill="#fff" stroke="#fff" stroke-width="2.6">{cs}</g><g fill="#000">{cs}</g></mask>',
        "</defs>",
        f'<g clip-path="url(#{cid}b)">',
        f'<g fill="#fff" fill-opacity=".62">{cs}</g>',
        f'<g clip-path="url(#{cid}u)"><rect {box} fill="url(#{p}h)" clip-path="url(#{cid}s)"/></g>',
        f'<rect {box} fill="{INK}" mask="url(#{cid}m)"/>',
        "</g>",
    ]
    bl, br = left + (right - left) * 0.04, right - (right - left) * 0.06
    o.append(
        f'<path d="M{n(bl)},{n(base)} H{n(br)} M{n(bl + 30)},{n(base + 5)} H{n(br - 50)} M{n(bl + 80)},{n(base + 10)} H{n(br - 120)}" '
        f'stroke="{INK}" stroke-width=".6" stroke-opacity=".55" fill="none"/>'
    )
    return "".join(o)


def cirrus(x: float, y: float, w: float, rng: random.Random) -> str:
    d = ""
    for i in range(rng.randint(3, 5)):
        ox, oy = rng.uniform(-20, 40) + i * 14, i * 5.5
        ww = w * rng.uniform(0.55, 1.0)
        pts = [(x + ox + ww * t, y + oy - math.sin(t * math.pi) * 14 + t * 10) for t in (0, 0.33, 0.66, 1)]
        d += smooth_open(pts) + " "
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width=".6" stroke-opacity=".38" stroke-linecap="round"/>'


# ---------------------------------------------------------------- 地形

def ridge(x0: float, x1: float, peaks: list[tuple[float, float, float]], step: float = 6) -> list[tuple[float, float]]:
    """非対称なガウスの和で稜線を作る。peaks は (中心, 高さ, 幅)。"""
    pts = []
    x = x0
    while x <= x1:
        y = 0.0
        for c, hgt, wd in peaks:
            sk = wd * (1.35 if x > c else 0.75)
            y += hgt * math.exp(-((x - c) / sk) ** 2)
        y += 4 * math.sin(x / 23) + 2.5 * math.sin(x / 9.7)
        pts.append((x, -max(y, 0)))
        x += step
    return pts


def mountains(rng: random.Random) -> dict:
    o = []
    for layer, (peaks, op) in enumerate([
        ([(180, 150, 160), (520, 210, 190), (900, 140, 170), (1280, 240, 210), (1560, 160, 150)], 0.42),
        ([(60, 90, 140), (380, 120, 150), (760, 95, 160), (1100, 130, 150), (1450, 100, 170)], 0.62),
    ]):
        pts = ridge(-40, W + 40, peaks)
        line = " ".join(f"{n(x)},{n(y)}" for x, y in pts)
        o.append(f'<polygon class="skyf" points="{line} {W + 40},120 -40,120"/>')
        hach = ""
        for i in range(1, len(pts) - 1):
            if rng.random() < 0.35:
                continue
            x, y = pts[i]
            sl = (pts[i + 1][1] - pts[i - 1][1]) / 12
            ln = 5 + 34 * min(abs(sl), 1.2) * rng.uniform(0.5, 1.1) + rng.uniform(0, 6)
            dx = -sl * ln * 0.35
            hach += f"M{n(x)},{n(y + 2)} l{n(dx)},{n(ln)} "
        o.append(f'<path d="{hach}" stroke="{INK}" stroke-width=".55" stroke-opacity="{op * .8:.2f}" fill="none"/>')
        o.append(f'<polyline points="{line}" fill="none" stroke="{INK}" stroke-width="1" stroke-opacity="{op:.2f}" vector-effect="non-scaling-stroke"/>')
    return svg("mountains", -300, 430, "".join(o), "m", op=0.6)


def hills(rng: random.Random) -> dict:
    o = []
    fill = mix(PAPER, GREEN, 0.24)
    for idx, (x0, x1, peaks) in enumerate([
        (-60, 980, [(260, 120, 260), (700, 70, 180)]),
        (520, 1680, [(980, 85, 200), (1420, 110, 240)]),
    ]):
        pts = ridge(x0, x1, peaks, 8)
        line = " ".join(f"{n(x)},{n(y)}" for x, y in pts)
        poly = f"{line} {n(x1)},40 {n(x0)},40"
        cid = f"hl{idx}"
        o.append(f'<clipPath id="{cid}"><polygon points="{poly}"/></clipPath>')
        o.append(f'<polygon points="{poly}" fill="{fill}"/>')
        rows = ""
        for j in range(1, 9):
            off = j * 9
            rp = [(x, y * (1 - j * 0.09) + off) for x, y in pts[::3]]
            rows += smooth_open(rp) + " "
        o.append(f'<path d="{rows}" clip-path="url(#{cid})" fill="none" stroke="{INK}" stroke-width=".5" stroke-opacity=".45"/>')
        o.append(f'<polyline points="{line}" fill="none" stroke="{INK}" stroke-width="1" stroke-opacity=".7" vector-effect="non-scaling-stroke"/>')
        # 稜線に並ぶ細い木
        for x, y in pts[6:-6:9]:
            if rng.random() < 0.5:
                continue
            hh = rng.uniform(10, 18)
            o.append(
                f'<path d="M{n(x)},{n(y - hh)} C{n(x + 3)},{n(y - hh * .6)} {n(x + 2.6)},{n(y - 2)} {n(x)},{n(y + 1)} C{n(x - 2.6)},{n(y - 2)} {n(x - 3)},{n(y - hh * .6)} {n(x)},{n(y - hh)}Z" '
                f'fill="{mix(PAPER, GREEN, .5)}" stroke="{INK}" stroke-width=".6" stroke-opacity=".8"/>'
            )
    return svg("hills", -200, 260, "".join(o), "l")


def ground() -> str:
    return (
        f'<rect x="-10" y="0" width="{W + 20}" height="600" fill="{mix(PAPER, GRAY, .12)}"/>'
        f'<rect x="-10" y="0" width="{W + 20}" height="12" fill="url(#cd)"/>'
        f'<path d="M-10,34 H{W + 10} M-10,40 H{W + 10}" stroke="{INK}" stroke-width=".5" stroke-opacity=".5"/>'
        f'<path d="M-10,37 H{W + 10}" stroke="{INK}" stroke-width=".6" stroke-opacity=".5" stroke-dasharray="14 10"/>'
        f'<path d="M-10,70 H{W + 10}" stroke="{INK}" stroke-width=".5" stroke-opacity=".35"/>'
        f'<path id="horizon" d="M-10,0 H{W + 10}" stroke="{INK}" stroke-width="1.8" vector-effect="non-scaling-stroke" pathLength="1"/>'
    )


# ---------------------------------------------------------------- 街

def city() -> tuple[dict, dict, dict, dict]:
    rng = random.Random(11)
    # 奥の街並み(薄い線)。左は低く、右は高く
    back = []
    x = -10.0
    while x < W:
        w = rng.uniform(46, 96)
        if x < 820:
            h = rng.uniform(70, 165)
        elif x < 1180:
            h = rng.uniform(180, 300)
        else:
            h = rng.uniform(150, 280)
        back.append(Building(x, w, h, rng.choice(["punched", "ribbon", "curtain"]), rng, rng.choice(["blue", "gray"])))
        x += w + rng.uniform(-6, 10)

    front_spec = [
        # (x, w, h, kind, tint)
        (20, 92, 118, "punched", "gray"),
        (128, 70, 86, "ribbon", "blue"),
        (470, 84, 132, "punched", "gray"),
        (566, 118, 104, "ribbon", "blue"),
        (700, 76, 150, "punched", "gray"),
        (860, 110, 300, "curtain", "blue"),
        (984, 82, 214, "ribbon", "gray"),
        (1080, 96, 372, "curtain", "blue"),
        (1190, 74, 250, "punched", "gray"),
        (1478, 110, 330, "curtain", "blue"),
    ]
    front = [Building(x, w, h, k, rng, t) for x, w, h, k, t in front_spec]

    b_day = "".join(b.day("b", f"cb{i}", 0.55) for i, b in enumerate(back))
    b_night = "".join(b.night() for b in back)

    f_day = []
    f_day.append(frame_building(1300, 130, 210, 9))
    f_day.append(crane(1392, 470, 120, 210))
    for i, b in enumerate(front):
        f_day.append(b.day("c", f"cf{i}"))
    trng = random.Random(5)
    trees = [
        (232, 30, "broad"), (268, 22, "poplar"), (300, 34, "broad"), (352, 26, "broad"), (392, 20, "poplar"),
        (428, 28, "broad"), (548, 18, "poplar"), (690, 20, "broad"), (836, 22, "poplar"), (1290, 18, "poplar"),
        (1452, 16, "poplar"), (1600, 26, "broad"),
    ]
    for i, (tx, ts, tk) in enumerate(trees):
        f_day.append(tree(tx, ts, trng, "c", f"tr{i}", tk))
    f_day.append(ground())

    f_night = []
    fr = "".join(f"M{1300 + 26 * c},0 V-210 " for c in range(6)) + "".join(f"M1297,{-23.3 * f:.1f} H1433 " for f in range(1, 10))
    f_night.append(f'<path d="{fr}" fill="none" stroke="{NIGHT_LINE}" stroke-width=".7" stroke-opacity=".55"/>')
    f_night.append(f'<rect x="1300" y="-46.7" width="130" height="46.7" fill="{NIGHT_FACE}" stroke="{NIGHT_LINE}" stroke-width=".8" stroke-opacity=".6"/>')
    for i, b in enumerate(front):
        f_night.append(b.night(orange=(i == 6)))
    for tx, ts, tk in trees:
        if tk == "poplar":
            f_night.append(f'<ellipse cx="{tx}" cy="{n(-ts * 1.4)}" rx="{n(ts * .42)}" ry="{n(ts * 1.3)}" fill="#14202A" stroke="{NIGHT_LINE}" stroke-width=".6" stroke-opacity=".5"/>')
        else:
            f_night.append(f'<ellipse cx="{tx}" cy="{n(-ts * 1.1)}" rx="{n(ts * .95)}" ry="{n(ts * .72)}" fill="#14202A" stroke="{NIGHT_LINE}" stroke-width=".6" stroke-opacity=".5"/>')
    f_night.append(f'<rect x="-10" y="0" width="{W + 20}" height="600" fill="#101922"/>')
    f_night.append(f'<path d="M-10,0 H{W + 10}" stroke="{NIGHT_LINE}" stroke-width="1.2" stroke-opacity=".7" vector-effect="non-scaling-stroke"/>')
    f_night.append(f'<path d="M-10,37 H{W + 10}" stroke="{LIT}" stroke-width=".8" stroke-opacity=".35" stroke-dasharray="14 10"/>')

    night_defs = (
        f'<pattern id="nd" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="2.5" y1="-1" x2="2.5" y2="6" stroke="{NIGHT_LINE}" stroke-width=".5" stroke-opacity=".3"/></pattern>'
    )
    return (
        svg("cityBack", -360, 380, b_day, "b", op=0.6),
        svg("cityBackN", -360, 380, b_night, "bn"),
        svg("city", -640, 1240, "".join(f_day), "c"),
        svg("cityN", -640, 1240, night_defs + "".join(f_night), "cn"),
    )


def skies() -> tuple[dict, dict]:
    rng = random.Random(23)
    low = []
    # (中心x, 雲の底の高さ, 幅, 厚み)。本文の列(左)を避け、右寄りに置く
    for i, (cx, alt, w, h) in enumerate([
        (1320, 430, 300, 92), (1250, 640, 230, 70), (1480, 760, 360, 104), (1160, 930, 260, 80),
        (1400, 1110, 330, 96), (1010, 1280, 220, 66),
    ]):
        low.append(cloud(cx, -alt, w, h, rng, f"lc{i}", "k"))
    low.append(cirrus(980, -1000, 420, rng))
    high = []
    for i, (cx, alt, w, h) in enumerate([
        (1380, 1480, 320, 90), (1060, 1660, 240, 72), (1500, 1830, 380, 110), (1150, 2010, 260, 76),
        (1440, 2480, 300, 84), (1060, 2650, 220, 64),
    ]):
        high.append(cloud(cx, -alt, w, h, rng, f"hc{i}", "q"))
    # 夕暮れの場面で日が沈む雲の土手
    bank = []
    x = 900.0
    while x < 1700:
        w = rng.uniform(200, 280)
        bank.append(cloud(x + w / 2, -2230 - rng.uniform(-8, 8), w, rng.uniform(80, 120), rng, f"bk{int(x)}", "q"))
        x += w * 0.62
    for cx, alt, w in [(900, 1560, 520), (1250, 1920, 460), (820, 2380, 480), (1180, 2800, 520)]:
        high.append(cirrus(cx, -alt, w, rng))
    return (
        svg("cloudsLow", -1500, 1560, "".join(low), "k"),
        svg("cloudsHigh", -2950, 1510, "".join(high + bank), "q"),
    )


def sun_svg() -> str:
    """日は太陽を版画の線で描く。外周の目盛りは光の線、内側の横線は影。"""
    ticks = ""
    for i in range(72):
        a = 2 * math.pi * i / 72
        r0, r1 = 44, (54 if i % 2 == 0 else 49)
        ticks += f"M{n(60 + math.cos(a) * r0)},{n(60 + math.sin(a) * r0)} L{n(60 + math.cos(a) * r1)},{n(60 + math.sin(a) * r1)} "
    rows = "".join(f"M{n(60 - math.sqrt(max(0, 34 ** 2 - (y - 60) ** 2)))},{y} H{n(60 + math.sqrt(max(0, 34 ** 2 - (y - 60) ** 2)))} " for y in range(66, 94, 4))
    return (
        '<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false">'
        f'<circle cx="60" cy="60" r="34" fill="{mix(PAPER, (242, 226, 196), .7)}"/>'
        f'<path d="{rows}" stroke="{INK}" stroke-width=".6" stroke-opacity=".5"/>'
        f'<circle cx="60" cy="60" r="34" fill="none" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="60" cy="60" r="38.5" fill="none" stroke="{INK}" stroke-width=".5" stroke-opacity=".7"/>'
        f'<path d="{ticks}" stroke="{INK}" stroke-width=".6" stroke-opacity=".75"/>'
        "</svg>"
    )


def layers() -> list[dict]:
    """奥から手前の順。k は目線の高さに対する動きの割合(遠いものほど小さい)。"""
    rng = random.Random(3)
    cb, cbn, c, cn = city()
    low, high = skies()
    m = mountains(rng)
    h = hills(rng)
    out = [
        dict(m, k=0.15, night=None),
        dict(h, k=0.4, night=None),
        dict(high, k=1.0, night=None, cloud=True),
        dict(low, k=0.95, night=None, cloud=True),
        dict(cb, k=0.8, night=None),
        dict(cbn, k=0.8, night="in"),
        dict(c, k=1.0, night=None),
        dict(cn, k=1.0, night="in"),
    ]
    return out
