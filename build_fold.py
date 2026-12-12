"""ＢＬＯＯＭの蛇腹折り(Z折り)パンフレット(A4 横)を HTML で書き出す。

`python3 build_fold.py` で次の3つを書く。
- fold-outside.html: 絵の面。全部ひらいて裏返すと、3つの面が1枚の横長の絵としてつながる。右端の面が表紙
- fold-inside.html : 文の面。表紙をめくると左と真ん中の面が見え、さらに広げると右の面が出る。
                     右の面は、折ったときの裏表紙を兼ねる
- fold-preview.html: 折ったときと開いたときの見え方を並べた確認用のページ(PNG を切り抜いて見せる)

蛇腹折りなので、3つの面は同じ幅(99mm)にする。
絵の面の筋(2026-12-13 に道畑さんが「実績が使われている街」を選んだ): 朝の街の中で、ＢＬＯＯＭが
つくったものが事務所で使われている。表紙の紙飛行機の破線が、実績の吹き出しの下を通って左端まで続く。
文は build_flyer.py の「文」の節から読む。
"""
from __future__ import annotations

import random

import build_flyer as bf
from build_flyer import INK, SKY, e

world = bf.world

# ---------------------------------------------------------------- 面の寸法(mm)

P = 99                    # 面の幅
PAGE_W, PAGE_H = 297, 210

# 絵の座標: 街の単位(world)を mm に直す倍率。昼の街の 0〜1600 を紙の幅 297mm に入れる
K = 1600 / PAGE_W
TOP = -860                # 絵の上端(街の単位)。地面 y=0 は上から約 160mm
VIEW_H = PAGE_H * K

PLANE_L, PLANE_T, PLANE_W = 221, 42, 28  # 表紙の紙飛行機(mm)。クレーンの腕(上から約 70mm)より上に置く
# 紙飛行機の尾の位置。紙飛行機の大きさに対する割合を PNG で測って決めた(左から 0.175、上から 0.55)
TAIL = (PLANE_L + PLANE_W * 0.175, PLANE_T + PLANE_W * 0.55)

# 実績の吹き出し: (左, 上, 幅, 吹き出しの線が指す建物の窓)。単位は mm
CARDS = ((10, 24, 72, (30, 150)), (P + 12, 18, 72, (137, 140)))
# 写真の無い実績のラベルの位置(左, 上)。WORKS_SUB の順に置く
TAGS = ((150, 110), (157, 133), (52, 122))  # 表紙(198mm から右)にはかからないように置く


# ---------------------------------------------------------------- 絵の面

def day_town() -> str:
    """昼の街を紙の幅いっぱいに描く。雲を1つと、すじ雲を1つ足す。"""
    back, _, front, _ = world.city()
    out = []
    for L, op in ((back, 0.7), (front, 1.0)):
        s = L["svg"]
        s = s.replace("<svg ", f'<svg class="art" style="left:0;width:{PAGE_W}mm;opacity:{op}" ', 1)
        s = s.replace(f'viewBox="0 {L["top"]:g} 1600 {L["h"]:g}"', f'viewBox="0 {TOP} 1600 {VIEW_H:.1f}"')
        s = s.replace('viewBox="0 -360 1600 380"', f'viewBox="0 {TOP} 1600 {VIEW_H:.1f}"')
        s = s.replace('viewBox="0 -640 1600 1240"', f'viewBox="0 {TOP} 1600 {VIEW_H:.1f}"')
        out.append(s)
    rng = random.Random(31)
    clouds = world.cloud(330, -270, 170, 50, rng, "oc1", "k") + world.cirrus(90, -230, 200, rng)
    out.insert(0, f'<svg class="art" style="left:0;width:{PAGE_W}mm" viewBox="0 {TOP} 1600 {VIEW_H:.1f}" '
                  f'preserveAspectRatio="none" aria-hidden="true"><defs>{world.patterns("k")}</defs>{clouds}</svg>')
    return "".join(out)


def dot(x: float, y: float) -> str:
    """吹き出しの線が指す窓の、オレンジの明かり。"""
    return (f'<circle cx="{x}" cy="{y}" r="2.6" fill="#F29A45" fill-opacity=".22"/>'
            f'<circle cx="{x}" cy="{y}" r="1.2" fill="#F29A45"/>')


def outside() -> str:
    # 吹き出し: 写真のある実績2つ。説明は1行に縮める(吹き出しの中の画面の文字は小さくて読めないため)
    short = ("商談を録音して、記録の下書きをつくる。", "申込みの受付から書類の送付まで。")
    cards, lines = "", ""
    lead = 'stroke="#1E3043" stroke-width=".3" stroke-dasharray="1 1"'
    for (f, t, g, _), d, (left, top, w, (wx, wy)) in zip(bf.WORKS_MAIN, short, CARDS):
        cards += (f'<div class="card" style="left:{left}mm;top:{top}mm;width:{w}mm">{bf.label("Products")}'
                  f'<img src="{bf.IMG}{f}" alt=""><h3>{e(t)}</h3><p class="tag">{e(g)}</p><p class="d">{e(d)}</p></div>')
        # 吹き出しの下端(上 + 約 62mm)から、建物の窓へ線を引く
        lines += f'<path d="M{wx},{wy} L{left + 30},{top + 62}" {lead}/>{dot(wx, wy)}'
    tags = "".join(
        f'<div class="btag" style="left:{x}mm;top:{y}mm"><b>{e(t)}</b><span>{e(d)}</span></div>'
        for (t, d), (x, y) in zip(bf.WORKS_SUB, TAGS)
    )
    tx, ty = TAIL
    dash = 'fill="none" stroke="#F29A45" stroke-width=".5" stroke-dasharray="1.6 1.4" stroke-linecap="round"'
    trail = (f'<svg class="trail" viewBox="0 0 {PAGE_W} {PAGE_H}" aria-hidden="true">{lines}'
             f'<path d="M{tx:.1f},{ty:.1f} C205,74 196,96 170,98 S110,92 92,100 S40,112 8,104" {dash}/></svg>')
    sun = f'<div class="sun">{world.sun_svg()}</div>'
    plane = bf.logo("op", flip=True, cls="o-plane")
    mark = (f'<div class="o-brand">{bf.logo("om", cls="mark")}'
            '<span class="wm"><b>ＢＬＯＯＭ</b><small>SYSTEM ARCHITECTURE</small></span></div>')
    cover = f'<div class="cover"><h1>{e(bf.HEAD[0])}<br>{e(bf.HEAD[1])}</h1></div>'
    body = (f'<div class="sheet" style="background:{SKY}">{day_town()}{sun}{trail}{plane}{mark}{cover}{cards}{tags}'
            f'{guides(("左の面", "真ん中の面", "表紙"))}</div>')
    return doc("絵の面", body)


# ---------------------------------------------------------------- 文の面

def inside_town() -> str:
    """文の面の下に、3つの面を通して昼の街を帯で敷く。

    街の絵(横 1600)を1枚で 297mm に広げると帯が高くなりすぎ、切り出すとビルの上が切れる。
    そこで半分の幅に縮めた街を2枚並べ、左の1枚は左右を反転して同じ並びに見えないようにする。
    (右を反転すると、2台のクレーンが真ん中で鏡写しに並ぶため、左を反転してクレーンを両端へ離す)
    """
    back, _, front, _ = world.city()
    half = PAGE_W / 2
    out = []
    for i, flip in enumerate((True, False)):
        for L, op in ((back, 0.7), (front, 1.0)):
            s = L["svg"]
            s = s.replace('viewBox="0 -360 1600 380"', 'viewBox="0 -500 1600 540"')
            s = s.replace('viewBox="0 -640 1600 1240"', 'viewBox="0 -500 1600 540"')
            s = s.replace('preserveAspectRatio="none"', 'preserveAspectRatio="xMidYMax meet"')
            s = s.replace('id="', f'id="t{i}').replace("url(#", f"url(#t{i}")
            tf = "transform:scaleX(-1);" if flip else ""
            s = s.replace("<svg ", f'<svg style="position:absolute;left:{i * half}mm;width:{half}mm;height:100%;opacity:{op};{tf}" ', 1)
            out.append(s)
    return f'<div class="i-town" aria-hidden="true">{"".join(out)}</div>'


def panel_about() -> str:
    """左の面(表紙をめくると最初に見える): リード文と、保険代理店に求められること。

    求められることの3つは、枠で囲まない(枠で区切ると、のびのびした紙面が窮屈に見えるという
    道畑さんの指摘、2026-12-13)。大きな番号と細い線で区切って読みやすくする。
    """
    needs = "".join(f'<li><span class="n">{i + 1:02d}</span>{e(t)}</li>' for i, t in enumerate(bf.NEEDS))
    return (f'<section class="p p1"><p class="lead">{e(bf.LEAD)}</p>'
            f'<div class="about">{bf.label("About")}<h2>保険代理店に<br>求められることが増えています。</h2>'
            f'<ol class="needs">{needs}</ol><p>{e(bf.NEEDS_BODY)}</p></div></section>')


def panel_service() -> str:
    """真ん中の面: 私たちにできること。"""
    svc = "".join(f'<li><span class="no">{no}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for no, t, d in bf.SERVICES)
    return f'<section class="p p2">{bf.label("Service")}<h2>私たちにできること</h2><ul>{svc}</ul></section>'


def panel_back() -> str:
    """右の面(折ったときの裏表紙): お問い合わせ、会社概要、Web サイトの QR。メンバーは下の方に置く。

    メンバーを先頭に置くと偉そうに見える、という道畑さんの指摘(2026-12-13)により、最後の面の下に置く。
    """
    rows = "".join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in bf.COMPANY)
    mem = "".join(f'<li><b>{e(n)}</b><span class="r">{e(r)}</span><span class="d">{e(d)}</span></li>'
                  for n, _, r, d in bf.MEMBERS)
    return (f'<section class="p p3">{bf.label("Contact")}<h2>お問い合わせ</h2><p>{e(bf.CONTACT)}</p>'
            f'<p class="mail">{e(bf.MAIL)}</p>'
            f'<div class="row"><div class="co">{bf.label("Company")}<p class="name">株式会社ＢＬＯＯＭ(ブルーム)</p>'
            f'<dl>{rows}</dl></div><div class="web">{bf.qr()}<p>Web サイト</p></div></div>'
            f'<div class="mem">{bf.label("Members")}<ul>{mem}</ul></div></section>')


def inside() -> str:
    body = (f'<div class="sheet in" style="background:{SKY}">{inside_town()}{panel_about()}{panel_service()}{panel_back()}'
            f'{guides(("表紙の裏", "真ん中の面", "裏表紙"))}</div>')
    return doc("文の面", body)


# ---------------------------------------------------------------- 共通

def guides(names: tuple[str, str, str]) -> str:
    """折り目と面の名前(画面で見るときだけ出し、印刷しない)。"""
    o = "".join(f'<i class="fold" style="left:{x}mm"></i>' for x in (P, 2 * P))
    o += "".join(f'<b class="pname" style="left:{i * P}mm;width:{P}mm">{e(nm)} {P}mm</b>' for i, nm in enumerate(names))
    return f'<div class="guides" aria-hidden="true">{o}</div>'


CSS = f"""
@page{{size:A4 landscape;margin:0}}
.sheet{{width:{PAGE_W}mm;height:{PAGE_H}mm;position:relative;overflow:hidden;background:#fff;margin:10mm auto;box-shadow:0 2px 12px rgba(30,48,67,.18)}}
html.raw body{{background:#fff}} html.raw .sheet{{margin:0;box-shadow:none}} html.raw .guides{{display:none}}
@media print{{html,body{{background:#fff}}.sheet{{margin:0;box-shadow:none}}.guides{{display:none}}}}
.guides .fold{{position:absolute;top:0;bottom:0;border-left:.3mm dashed #E0447A;z-index:20}}
.guides .pname{{position:absolute;bottom:1.5mm;text-align:center;font-size:6pt;font-weight:500;color:#E0447A;z-index:20}}
/* 絵の面 */
.art{{position:absolute;top:0;height:{PAGE_H}mm;display:block}}
.trail{{position:absolute;inset:0;width:100%;height:100%;z-index:3}}
.sun{{position:absolute;left:{3 * P - 26}mm;top:9mm;width:17mm;opacity:.9}}
.sun svg{{width:100%;display:block}}
.o-plane{{position:absolute;width:{PLANE_W}mm;left:{PLANE_L}mm;top:{PLANE_T}mm;transform:rotate(-12deg);z-index:4}}
.o-brand{{position:absolute;left:{2 * P + 12}mm;bottom:12mm;z-index:4;display:flex;align-items:center;gap:2.4mm}}
.o-brand .mark{{width:10mm}}
.cover{{position:absolute;left:{2 * P + 12}mm;top:24mm;z-index:4}}
.cover h1{{font-size:17pt;line-height:1.45}}
.card{{position:absolute;z-index:5;background:#fff;border:.3mm solid {INK};border-radius:2mm;padding:2.6mm}}
.card img{{width:100%;aspect-ratio:16/9;object-fit:cover;object-position:top;border-radius:1mm;border:.25mm solid #C9D3DC;display:block;margin:1.2mm 0 1.6mm}}
.card h3{{font-size:9pt}}
.card p.d{{font-size:7.4pt;line-height:1.6}}
.card .tag{{font-size:7pt;color:#2E87B8}}
.btag{{position:absolute;z-index:5;background:#fff;border:.25mm solid {INK};border-radius:1.4mm;padding:1.2mm 2mm;font-size:7pt;line-height:1.45;max-width:41mm}}
.btag b{{display:block;font-size:8pt}}
/* 文の面 */
.in{{display:grid;grid-template-columns:{P}mm {P}mm {P}mm;grid-template-rows:{PAGE_H}mm}}
.i-town{{position:absolute;left:0;right:0;bottom:0;height:{PAGE_W / 2 * 540 / 1600:.1f}mm;z-index:0;opacity:.75}}
.p{{position:relative;z-index:1;padding:15mm 9mm 0 10mm;display:flex;flex-direction:column}}
.p h2{{font-size:13pt;margin:.8mm 0 4.5mm}}
.p p{{font-size:8.2pt;line-height:1.8}}
.p1 .lead{{font-size:11pt;line-height:1.9;font-weight:500;margin-bottom:12mm}}
.p1 .needs{{list-style:none;margin:0 0 5mm;padding:0}}
.p1 .needs li{{display:flex;align-items:baseline;gap:3.4mm;padding:2.4mm 0;font-size:11pt;font-weight:700;letter-spacing:.03em}}
.p1 .needs li + li{{border-top:.25mm dotted #9FB2C3}}
.p1 .needs .n{{font-size:15pt;font-weight:500;color:#2E87B8;width:9mm;flex:none;line-height:1}}
.p2 ul{{display:flex;flex-direction:column;gap:8mm}}
.p2 li{{display:flex;gap:3.4mm;border-top:.4mm solid {INK};padding-top:3.4mm}}
.p2 .no{{font-size:14pt;color:#2E87B8;font-weight:500;width:9mm;flex:none;line-height:1.1}}
.p2 h3{{font-size:11.5pt;margin-bottom:1.4mm}}
.p3 p{{font-size:8pt}}
.p3 .mail{{font-size:11pt;font-weight:700;margin-top:1.4mm;letter-spacing:.03em}}
.p3 .row{{display:flex;gap:3mm;align-items:flex-end;margin-top:6mm}}
.p3 .co{{flex:1}}
.p3 .name{{font-size:8.6pt;font-weight:700;margin:1mm 0 1.2mm}}
.p3 dl{{display:grid;grid-template-columns:auto 1fr;gap:.6mm 2.4mm;font-size:7.2pt;line-height:1.6}}
.p3 dt{{color:#56687A}}
.p3 .web{{text-align:center}}
.p3 .web p{{font-size:7pt;color:#56687A;margin-top:1mm}}
.p3 .qr{{border:.25mm solid #C9D3DC}}
.p3 .qr svg{{width:18mm;height:18mm}}
.p3 .mem{{margin-top:6mm;border-top:.3mm solid #C9D3DC;padding-top:3mm}}
.p3 .mem ul{{display:flex;flex-direction:column;gap:2.4mm}}
.p3 .mem li{{font-size:7.2pt;line-height:1.6}}
.p3 .mem b{{font-size:8.4pt;margin-right:1.6mm}}
.p3 .mem .r{{color:#2E87B8;font-size:7pt}}
.p3 .mem .d{{display:block;color:#3A4C5E}}
"""

RAW_JS = "<script>if(location.search.includes('raw'))document.documentElement.classList.add('raw')</script>"


def doc(title: str, body: str) -> str:
    return (
        '<!doctype html><html lang="ja"><head><meta charset="utf-8">'
        f'<title>ＢＬＯＯＭ 三つ折り({e(title)})</title>{bf.FONT}{RAW_JS}<style>{bf.BASE}{CSS}</style></head>'
        f'<body>{body}</body></html>'
    )


# ---------------------------------------------------------------- 印刷所に出す版

BLEED = 3      # 塗り足し(mm)。仕上がりの外へ、絵と色をはみ出させる幅
MARGIN = 10    # 塗り足しの外に、トンボを描く余白(mm)


def print_doc(title: str, html_: str, ground_top: float) -> str:
    """画面用の HTML を、塗り足しとトンボ付きの印刷用に包み直す。

    紙は仕上がり(297x210mm)の外に塗り足し 3mm と余白 10mm を足した大きさにする。
    塗り足しには、空の色を敷き、絵の svg を枠の外まで描かせる(overflow:visible)。
    街の地面は絵の左右に 10 単位(約 2mm)しか伸びていないので、地面より下は地面の色の帯で埋める。
    ground_top は、仕上がりの上端から地面の線までの距離(mm)。
    """
    o = BLEED + MARGIN                     # 仕上がりの左上(紙の左上から)
    W, H = PAGE_W + 2 * o, PAGE_H + 2 * o
    tx0, ty0, tx1, ty1 = o, o, o + PAGE_W, o + PAGE_H
    k = "stroke:#000;stroke-width:.1"      # トンボは黒の細線
    marks = []
    for x, sx in ((tx0, -1), (tx1, 1)):
        for y, sy in ((ty0, -1), (ty1, 1)):
            # 角のトンボ: 仕上がりの線と、塗り足しの線を、それぞれ外へ向けて引く
            for d in (0, BLEED):
                ex, ey = x + sx * d, y + sy * d
                marks.append(f'<line x1="{ex}" y1="{y + sy * BLEED}" x2="{ex}" y2="{y + sy * (o - 1)}" style="{k}"/>')
                marks.append(f'<line x1="{x + sx * BLEED}" y1="{ey}" x2="{x + sx * (o - 1)}" y2="{ey}" style="{k}"/>')
    # 辺の真ん中のトンボ(十字)と、折り目の印(破線)
    cx, cy = W / 2, H / 2
    for y in (ty0 - BLEED - 5, ty1 + BLEED + 5):
        marks.append(f'<line x1="{cx - 5}" y1="{y}" x2="{cx + 5}" y2="{y}" style="{k}"/><line x1="{cx}" y1="{y - 4}" x2="{cx}" y2="{y + 4}" style="{k}"/>')
    for x in (tx0 - BLEED - 5, tx1 + BLEED + 5):
        marks.append(f'<line x1="{x - 4}" y1="{cy}" x2="{x + 4}" y2="{cy}" style="{k}"/><line x1="{x}" y1="{cy - 5}" x2="{x}" y2="{cy + 5}" style="{k}"/>')
    for fx in (tx0 + P, tx0 + 2 * P):
        for y0, y1 in ((1, ty0 - BLEED - 1), (ty1 + BLEED + 1, H - 1)):
            marks.append(f'<line x1="{fx}" y1="{y0}" x2="{fx}" y2="{y1}" style="{k};stroke-dasharray:1 .8"/>')
    svg = f'<svg class="marks" viewBox="0 0 {W} {H}">{"".join(marks)}</svg>'
    ground = world.mix(world.PAPER, world.GRAY, .12)
    css = (f"@page{{size:{W}mm {H}mm;margin:0}}"
           f".pg{{width:{W}mm;height:{H}mm;position:relative;background:#fff;margin:0 auto}}"
           f".bleed{{position:absolute;left:{MARGIN}mm;top:{MARGIN}mm;width:{PAGE_W + 2 * BLEED}mm;height:{PAGE_H + 2 * BLEED}mm;"
           f"overflow:hidden;background:{SKY}}}"
           f".gband{{position:absolute;left:0;right:0;top:{BLEED + ground_top:.2f}mm;bottom:0;background:{ground}}}"
           f".bleed>.sheet{{position:absolute;left:{BLEED}mm;top:{BLEED}mm;margin:0;box-shadow:none;overflow:visible;background:transparent !important}}"
           ".bleed svg{overflow:visible}.guides{display:none}"
           f".marks{{position:absolute;inset:0;width:{W}mm;height:{H}mm}}")
    a, b = html_.index('<div class="sheet'), html_.rindex("</body>")
    body = f'<div class="pg"><div class="bleed"><div class="gband"></div>{html_[a:b]}</div>{svg}</div>'
    head = html_[:a].replace("</style>", css + "</style>", 1).replace(f"ＢＬＯＯＭ 三つ折り({title})", f"ＢＬＯＯＭ 三つ折り({title}・入稿用)")
    return head + body + "</body></html>"


# 地面の線の位置(仕上がりの上端から、mm)
GROUND_OUT = -TOP / K                                      # 絵の面: 街の地面 y=0
GROUND_IN = PAGE_H - PAGE_W / 2 * 540 / 1600 * 40 / 540    # 文の面: 帯の viewBox(-500〜40)の y=0


# ---------------------------------------------------------------- 見え方の確認

def preview() -> str:
    """outside.png / inside.png(余白なし)を切り抜いて、蛇腹折りの見え方を読む順に並べる。"""
    def crop(img: str, x0: float, w: float) -> str:
        return (f'<div class="pv" style="width:{w * 2.2}px;background-image:url({img});'
                f'background-position:-{x0 * 2.2}px 0"></div>')
    o, i = "outside.png", "inside.png"
    states = [
        ("1. 折った状態の表紙", crop(o, 2 * P, P)),
        ("2. 表紙をめくると", crop(i, 0, 2 * P)),
        ("3. さらに広げると(文の面)", crop(i, 0, PAGE_W)),
        ("4. 裏返すと(絵の面)", crop(o, 0, PAGE_W)),
        ("5. 折った状態の裏表紙", crop(i, 2 * P, P)),
    ]
    items = "".join(f'<figure><figcaption>{e(t)}</figcaption><div class="row">{c}</div></figure>' for t, c in states)
    css = (
        "body{font-family:'Zen Maru Gothic',sans-serif;background:#d9dee3;color:#1E3043;padding:24px}"
        "h1{font-size:18px;margin:0 0 16px}figure{margin:0 0 28px}figcaption{font-size:14px;font-weight:700;margin-bottom:8px}"
        f".row{{display:flex;gap:2px}}.pv{{height:{PAGE_H * 2.2}px;background-size:{PAGE_W * 2.2}px {PAGE_H * 2.2}px;"
        "box-shadow:0 2px 8px rgba(30,48,67,.2)}"
    )
    return (f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>三つ折りの見え方</title>{bf.FONT}'
            f'<style>{css}</style></head><body><h1>蛇腹折りの見え方</h1>{items}</body></html>')


if __name__ == "__main__":
    out_html, in_html = outside(), inside()
    for name, html_ in (("fold-outside", out_html), ("fold-inside", in_html), ("fold-preview", preview()),
                        ("fold-outside-print", print_doc("絵の面", out_html, GROUND_OUT)),
                        ("fold-inside-print", print_doc("文の面", in_html, GROUND_IN))):
        (bf.HERE / f"{name}.html").write_text(html_, encoding="utf-8")
        print("wrote", name)
