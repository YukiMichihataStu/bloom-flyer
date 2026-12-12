"""ＢＬＯＯＭの案内物の、文(「文」の節)と、ロゴ・街の絵・QR の部品を置く。

三つ折りパンフレットは build_fold.py がこのファイルの文と部品を読んで書き出す。
`python3 build_flyer.py` を実行すると、三つ折りの前に作った A4 1枚のチラシの試作
(flyer-tate.html と flyer-yoko.html)も書き出せる。
街の絵は lib/world.py(Web サイトの試作で使った街の絵の部品の写し)で描き、
文はサイト(index.html)の文を短くして使う。写真は img/ の写しを使う。
絵・写真・QR はすべてこのリポジトリの中に置く(README.md)。
"""
from __future__ import annotations

import html
import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
import world  # noqa: E402  サイトと同じ街の絵を使う

SITE_URL = "https://bloom-system.jp/"  # www は https://bloom-system.jp/ へ転送される(2026-12-13 に確認)
IMG = "img/"

INK = "#1E3043"
BLUE = "#63B9E8"
SKY = "#F1F5F8"
FACE = "#DAEEF9"  # ロゴの手前の面(logo-line.svg と同じ色)


def e(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- 絵の部品

def logo(uid: str, flip: bool = False, cls: str = "") -> str:
    """線画のロゴ(logo-line.svg と同じ形)。flip で機首を右へ向け、紙飛行機として使う。"""
    tf = ' transform="translate(545 0) scale(-1 1)"' if flip else ""
    return (
        f'<svg class="{cls}" viewBox="0 0 545 420" aria-hidden="true">'
        f'<defs><pattern id="ht{uid}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="4.5" y1="-1" x2="4.5" y2="10" stroke="{INK}" stroke-width="1.6" stroke-opacity=".78"/></pattern></defs>'
        f'<g{tf} stroke="{INK}" stroke-width="7" stroke-linejoin="round">'
        f'<polygon points="72,157 465,252 352,372" fill="url(#ht{uid})"/>'
        f'<polygon points="380,45 72,157 352,372" fill="{FACE}"/></g></svg>'
    )


def town(uid: str, align: str = "xMaxYMax") -> str:
    """サイトの昼の街(奥と手前の2層)を、地面の線までで切り出す。"""
    back, _, front, _ = world.city()
    out = []
    for L, op in ((back, 0.7), (front, 1.0)):
        s = L["svg"]
        # 層ごとの viewBox を、クレーンの先から地面の破線までに揃える
        s = re.sub(r'viewBox="[^"]+"', 'viewBox="0 -480 1600 520"', s, count=1)
        s = s.replace('preserveAspectRatio="none"', f'preserveAspectRatio="{align} slice"', 1)
        # 同じページに縦と横の絵が並ぶことはないが、念のため pattern の id を層ごとに分ける
        s = re.sub(r'id="([a-z]+)"', lambda m: f'id="{uid}{m.group(1)}"', s)
        s = re.sub(r'url\(#([a-z]+)\)', lambda m: f'url(#{uid}{m.group(1)})', s)
        out.append(f'<div class="tl" style="opacity:{op}">{s}</div>')
    return f'<div class="town" aria-hidden="true">{"".join(out)}</div>'


QR_FILE = HERE / "img" / "qr-site.svg"


def qr() -> str:
    """SITE_URL の QR。segno が入っていれば作り直して img/qr-site.svg に保存し、無ければ保存済みのものを使う。"""
    try:
        import segno
    except ImportError:
        segno = None
    if segno is not None:
        svg = segno.make(SITE_URL, error="m").svg_inline(dark=INK, scale=1, border=0, omitsize=True)
        QR_FILE.write_text(svg, encoding="utf-8")
    elif QR_FILE.exists():
        svg = QR_FILE.read_text(encoding="utf-8")
    else:
        return '<div class="qr qr-empty">QR</div>'
    return f'<div class="qr">{svg}</div>'


# ---------------------------------------------------------------- 文

HEAD = ("保険代理店に、", "システムの相談相手を。")
LEAD = "私たちは保険代理店の仕事を知ったうえで必要なものをつくり、現場に定着するまで関わります。"

NEEDS_HEAD = "保険代理店に求められることが増えています。"
NEEDS = ("比較推奨販売の記録", "監査への対応", "生産性の向上")
NEEDS_BODY = ("私たちは保険代理店と一緒に、できるところからひとつずつ進めます。"
              "担当するのは、現役の保険代理店の経営者と、その業務に長く関わってきたエンジニアです。")

SERVICES = (
    ("01", "コンサルティング", "毎月、課題を聞いて優先順位をつけ、次にやることを一緒に決めます。AI の使い方や監査対応の相談も受けています。"),
    ("02", "システム実装", "仕事の流れに合わせて、kintone のアプリや RPA、Web の申込フォームなどをつくります。"),
    ("03", "定着支援", "つくったものが現場で使われるようになるまで、続けて話を聞きます。"),
)

WORKS_MAIN = (
    ("hiyoco-1-c43.jpg", "ひよこ(ベータ版)", "比較推奨販売の記録",
     "商談を録音して文字に起こし、比較推奨販売の記録と、お客さまに渡す書類の下書きをつくります。"),
    ("pta-1-c43.jpg", "PTA 団体総合補償制度の Web 申込", "Web 申込と kintone",
     "申込みの受付から書類の送付までを Web と kintone で行います。"),
)
WORKS_SUB = (
    ("kintone の構築", "仕事の流れに合わせてアプリをつくります。"),
    ("RPA の構築", "くり返すパソコンの作業を自動化します。"),
    ("Web サイトの制作", "保険代理店の Web サイトをつくります。"),
)

MEMBERS = (
    ("道畑 優紀", "みちはた ゆき", "株式会社ＢＬＯＯＭ 代表取締役",
     "ウェブマーケデザイナ / エンジニア。柳の代理店の業務に長く関わり、Web サイトと kintone をつくってきました。"),
    ("柳 昌樹", "やなぎ まさき", "株式会社ＢＬＯＯＭ 取締役 / 有限会社ブリス保険コンサルタント 社長",
     "現役の保険代理店の経営者として、現場で必要なものを道畑に伝えています。"),
)

COMPANY = (
    ("所在地", "広島県広島市中区"),
    ("設立", "2025年4月14日"),
    ("事業内容", "システム導入の相談、保険代理店向けシステムの開発、kintone の構築、RPA の構築、Web サイトの制作"),
)
MAIL = "info@bloom-system.jp"
CONTACT = "話を聞いてみたい方は、紹介してくれた方にそう伝えてください。メールでも受け付けています。"


# ---------------------------------------------------------------- 節

def label(en: str) -> str:
    return f'<p class="lb"><span class="tri"></span>{e(en)}</p>'


def brand() -> str:
    return (f'<div class="brand">{logo("b", cls="mark")}'
            '<span class="wm"><b>ＢＬＯＯＭ</b><small>SYSTEM ARCHITECTURE</small></span></div>')


def hero(uid: str) -> str:
    # 紙飛行機は機首を右上に向け、左下から破線の道すじを引く(サイトの「飛行、上昇」)
    trail = (
        '<svg class="trail" viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true">'
        f'<path d="M2,38 C30,36 48,26 62,18 S82,6 90,5" fill="none" stroke="{INK}" stroke-width=".35" '
        'stroke-dasharray="1.4 1.2" vector-effect="non-scaling-stroke" stroke-opacity=".55"/></svg>'
    )
    return (
        f'<section class="hero">{brand()}'
        f'<h1>{e(HEAD[0])}<br>{e(HEAD[1])}</h1><p class="lead">{e(LEAD)}</p>'
        f'{trail}{logo(uid + "p", flip=True, cls="plane")}{town(uid)}</section>'
    )


def needs() -> str:
    chips = "".join(f'<li><span class="n">{i + 1}</span>{e(t)}</li>' for i, t in enumerate(NEEDS))
    return (f'<section class="needs">{label("About")}<h2>{e(NEEDS_HEAD)}</h2>'
            f'<ul class="chips">{chips}</ul><p class="body">{e(NEEDS_BODY)}</p></section>')


def service() -> str:
    cols = "".join(f'<li><span class="no">{no}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for no, t, d in SERVICES)
    return f'<section class="service">{label("Service")}<h2>私たちにできること</h2><ul class="cols">{cols}</ul></section>'


def works() -> str:
    main = "".join(
        f'<li><img src="{IMG}{f}" alt=""><div><h3>{e(t)}</h3><p class="tag">{e(tag)}</p><p>{e(d)}</p></div></li>'
        for f, t, tag, d in WORKS_MAIN
    )
    sub = "".join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in WORKS_SUB)
    return (f'<section class="works">{label("Products")}<h2>開発と構築の実績</h2>'
            f'<ul class="main">{main}</ul><ul class="sub">{sub}</ul></section>')


def members() -> str:
    li = "".join(
        f'<li><div class="face" aria-hidden="true">顔写真</div><div><h3>{e(n)}<small>{e(k)}</small></h3>'
        f'<p class="role">{e(r)}</p><p>{e(d)}</p></div></li>'
        for n, k, r, d in MEMBERS
    )
    return f'<section class="members">{label("Members")}<h2>代表と取締役</h2><ul>{li}</ul></section>'


def foot() -> str:
    rows = "".join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in COMPANY)
    return (
        '<section class="foot">'
        f'<div class="co">{label("Company")}<p class="name">株式会社ＢＬＯＯＭ(ブルーム)</p><dl>{rows}</dl></div>'
        f'<div class="ct">{label("Contact")}<p>{e(CONTACT)}</p><p class="mail">{e(MAIL)}</p></div>'
        f'<div class="web">{qr()}<p>Web サイト</p>{logo("f", flip=True, cls="mini")}</div>'
        '</section>'
    )


# ---------------------------------------------------------------- 見た目

FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap" rel="stylesheet">')

BASE = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#d9dee3}}
body{{font-family:"Zen Maru Gothic",sans-serif;color:{INK};font-feature-settings:"palt";-webkit-print-color-adjust:exact;print-color-adjust:exact}}
ul{{list-style:none}}
.page{{background:#fff;margin:10mm auto;overflow:hidden;position:relative;flex:none;box-shadow:0 2px 12px rgba(30,48,67,.18)}}
@media print{{html,body{{background:#fff}}.page{{margin:0;box-shadow:none}}}}
h1{{font-weight:700;letter-spacing:.02em;line-height:1.35}}
h2{{font-weight:700;font-size:13.5pt;line-height:1.4;margin:.6mm 0 2.6mm}}
h3{{font-weight:700;font-size:9.5pt;line-height:1.4}}
p{{font-size:7.6pt;line-height:1.7}}
.lb{{font-size:7pt;letter-spacing:.14em;color:#2E87B8;font-weight:500;display:flex;align-items:center;gap:1.6mm}}
.tri{{width:2.6mm;height:2.6mm;background:{BLUE};clip-path:polygon(0 50%,100% 0,70% 100%)}}
.brand{{display:flex;align-items:center;gap:2.4mm;position:relative;z-index:2}}
.brand .mark{{width:11mm}}
.wm b{{display:block;font-size:11pt;letter-spacing:.08em;font-weight:700}}
.wm small{{display:block;font-size:5.6pt;letter-spacing:.24em;color:#56687A}}
.hero{{background:{SKY};position:relative;overflow:hidden}}
.hero h1,.hero .lead{{position:relative;z-index:2}}
.lead{{font-size:8.6pt;line-height:1.85}}
.town{{position:absolute;left:0;right:0;bottom:0;z-index:0}}
.tl{{position:absolute;inset:0}}
.tl svg{{width:100%;height:100%;display:block}}
.plane{{position:absolute;z-index:1}}
.trail{{position:absolute;z-index:1}}
.chips{{display:flex;gap:2.4mm;margin-bottom:2.6mm}}
.chips li{{flex:1;border:.3mm solid {INK};border-radius:2mm;padding:2.2mm 2.6mm;font-size:8.6pt;font-weight:700;display:flex;align-items:center;gap:2mm;background:#fff}}
.chips .n{{width:5mm;height:5mm;border-radius:50%;background:{FACE};display:grid;place-items:center;font-size:7pt;flex:none}}
.cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}}
.cols li{{border-top:.5mm solid {INK};padding-top:2.2mm}}
.cols .no{{font-size:7pt;color:#2E87B8;letter-spacing:.1em;font-weight:500}}
.cols h3{{margin:.4mm 0 1mm}}
.works .main{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.works .main li{{display:flex;gap:3mm;align-items:flex-start}}
.works img{{width:38mm;flex:none;aspect-ratio:4/3;object-fit:cover;border-radius:1.6mm;border:.25mm solid #C9D3DC;display:block}}
.works .tag{{font-size:6.6pt;color:#2E87B8;line-height:1.5}}
.works .sub{{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:3mm;background:{SKY};border-radius:2mm;padding:2.6mm 3.2mm}}
.works .sub h3{{font-size:8.4pt}}
.members ul{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.members li{{display:flex;gap:3mm;align-items:flex-start}}
.face{{flex:none;width:17mm;height:21mm;border:.3mm dashed #8FA0B0;border-radius:1.6mm;display:grid;place-items:center;font-size:6pt;color:#8FA0B0;background:{SKY}}}
.members h3{{font-size:10.5pt}}
.members h3 small{{font-size:6.2pt;font-weight:400;margin-left:2mm;color:#56687A}}
.members .role{{font-size:6.6pt;color:#2E87B8;line-height:1.5;margin-bottom:.6mm}}
.foot{{background:{INK};color:#fff;display:grid;gap:6mm;align-items:start}}
.foot .lb{{color:{BLUE}}}
.foot .name{{font-size:9pt;font-weight:700;margin:1mm 0 1.2mm}}
.foot dl{{display:grid;grid-template-columns:auto 1fr;gap:.6mm 3mm;font-size:6.8pt;line-height:1.6}}
.foot dt{{color:#A9BACB}}
.foot .ct p{{margin-top:1mm}}
.foot .mail{{font-size:10pt;font-weight:700;letter-spacing:.04em;margin-top:1.6mm}}
.web{{position:relative;text-align:center}}
.web p{{font-size:6.4pt;margin-top:1.2mm;color:#A9BACB}}
.qr{{background:#fff;padding:1.6mm;border-radius:1.4mm;display:inline-block}}
.qr svg{{width:20mm;height:20mm;display:block}}
.qr-empty{{width:23mm;height:23mm;display:grid;place-items:center;color:{INK}}}
.web .mini{{display:none}}
"""

TATE = """
@page{size:A4 portrait;margin:0}
.page{width:210mm;height:297mm;display:flex;flex-direction:column}
.hero{flex:none;height:84mm;padding:9mm 14mm 0}
.page h2{font-size:12.5pt;margin-bottom:2.2mm}
.needs .body{display:none}
.works img{width:34mm}
.face{width:15mm;height:18.5mm}
.hero h1{font-size:23pt;margin-top:4mm}
.hero .lead{margin-top:4mm;width:96mm}
.hero .town{height:24mm}
.hero .plane{width:22mm;right:22mm;top:12mm;transform:rotate(-8deg)}
.hero .trail{left:108mm;top:15mm;width:70mm;height:26mm}
.needs,.service,.works,.members{padding:0 14mm}
.needs{padding-top:4mm}
.service{padding-top:4mm}
.works{padding-top:4mm}
.members{padding-top:4mm}
.foot{flex:none;margin-top:auto;grid-template-columns:1.25fr 1fr auto;padding:4mm 14mm 4.5mm}
"""

YOKO = """
@page{size:A4 landscape;margin:0}
.page{width:297mm;height:210mm;display:grid;grid-template-columns:112mm 1fr;grid-template-rows:1fr auto}
.hero{grid-row:1/3;padding:11mm 11mm 0}
.hero h1{font-size:21pt;margin-top:24mm}
.hero .lead{margin-top:5mm}
.hero .town{height:54mm}
.hero .plane{width:22mm;right:12mm;top:92mm;transform:rotate(-10deg)}
.hero .trail{left:4mm;top:86mm;width:92mm;height:40mm}
.right{padding:8mm 11mm 0 10mm;display:flex;flex-direction:column;gap:3.6mm}
.right h2{font-size:11pt;margin-bottom:1.6mm}
.right p{font-size:7pt;line-height:1.6}
.right .chips li{padding:1.6mm 2.4mm;font-size:8pt}
.right .works .sub{margin-top:2mm;padding:2mm 3mm}
.face{width:14mm;height:17mm}
.needs .body{display:none}
.works .main img{width:32mm}
.foot{grid-column:2;grid-template-columns:1.2fr 1fr auto;padding:4mm 11mm 5mm 10mm}
.foot p,.foot dl{font-size:6.4pt}
"""


def page(kind: str) -> str:
    if kind == "tate":
        body = hero("t") + needs() + service() + works() + members() + foot()
        css, title = TATE, "縦置き"
    else:
        body = hero("y") + '<div class="right">' + needs() + service() + works() + members() + "</div>" + foot()
        css, title = YOKO, "横置き"
    return (
        '<!doctype html><html lang="ja"><head><meta charset="utf-8">'
        f'<title>ＢＬＯＯＭ チラシ({title})</title>{FONT}<style>{BASE}{css}</style></head>'
        f'<body><main class="page">{body}</main></body></html>'
    )


if __name__ == "__main__":
    # このファイルは文と部品の置き場。パンフレットは build_fold.py で書き出す。
    # 下は三つ折りの前に作った A4 1枚のチラシの試作を書き出す(使うときだけ)
    for k in ("tate", "yoko"):
        (HERE / f"flyer-{k}.html").write_text(page(k), encoding="utf-8")
        print("wrote", HERE / f"flyer-{k}.html")
