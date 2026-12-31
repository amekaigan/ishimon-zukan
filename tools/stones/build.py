#!/usr/bin/env python3
"""石の図鑑ページを stones.py から作る。

使い方（リポジトリのルートで）:
    python3 tools/stones/build.py

- /stones/<id>.html を STONES ぶん作る（上書き）
- /stones/index.html の一覧を、種類別に作り直す
- sitemap.xml と sitemap.html の図鑑の部分を作り直す
手書きページ（chert・quartz）は上書きしない。
日付は石ごとに stones.py の date="YYYY-MM-DD" で持てる（ない石は DATE）。
origin_fig（できかたの図）・trivia_after（読みものの写真のあとの年表など）・where_after（どこで見つかる の写真のあとの出典など）は HTML で足せる（任意）。
場所の写真は photos.py の SCENES（"<id>"＝読みもの、"<id>:where"＝どこで見つかる、"<id>:himitsu"＝博士のひみつ）。
あとから書き直した石は updated="YYYY-MM-DD" を足す（公開日はそのまま、更新日だけ変わる）。
基本データ表のすぐ下に出す特集は feature="…HTML…"（任意）。
"""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from stones import CATEGORIES, HANDMADE, RIVER_CAUTION, STONES  # noqa: E402
from photos import PHOTOS, SCENES  # noqa: E402
from colors import build_colors  # noqa: E402

DATE = "2026-10-14"
COLORS_DATE = "2026-12-21"  # 「色からさがす」ページの公開日
SITE = "https://ishimonzukan.com"
CAT = {k: (label, desc) for k, label, desc in CATEGORIES}


def stone_date(s):
    return s.get("date", DATE)


def stone_updated(s):
    return s.get("updated", stone_date(s))


def date_ja(d):
    y, m, dd = d.split("-")
    return f"{int(y)}年{int(m)}月{int(dd)}日"

ALL = {k: dict(v, id=k) for k, v in HANDMADE.items()}
for s in STONES:
    ALL[s["id"]] = s


def esc(t):
    return html.escape(t, quote=True)


def link_or_text(sid, label=None):
    label = label or ALL[sid]["name"]
    return f'<a href="/stones/{sid}.html">{label}</a>'


def caution_box(c):
    if not c:
        return ""
    title, items = c
    lis = "\n".join(f"        <li>{i}</li>" for i in items)
    return f"""    <div class="caution-box">
      <div class="caution-title">{title}</div>
      <ul>
{lis}
      </ul>
    </div>
"""


def paras(ps):
    return "\n".join(f"      <p>{p}</p>" for p in ps)


def hero_html(sid, name):
    """石の写真（photos.py に登録があるときだけ）。撮影者とライセンスを写真の下に出す。"""
    ph = PHOTOS.get(sid)
    if not ph:
        return f"  <!-- PHOTO:START（写真は tools/stones/photos.py に登録すると出る） -->\n  <!-- PHOTO:END -->\n"
    lic = f'<a href="{ph["license_url"]}" rel="license noopener" target="_blank">{ph["license"]}</a>' if ph.get("license_url") else ph["license"]
    return f"""  <!-- PHOTO:START（tools/stones/build.py が tools/stones/photos.py から作る） -->
  <figure class="stone-hero">
    <img src="/images/stones/{sid}.webp" alt="{ph.get('alt') or name + 'の標本'}" width="{ph['w']}" height="{ph['h']}" decoding="async">
    <figcaption>写真：{ph['author']}／{lic}／<a href="{ph['page']}" rel="noopener" target="_blank">ウィキメディア・コモンズ</a></figcaption>
  </figure>
  <!-- PHOTO:END -->
"""


SCENES_STACK = {"basalt"}  # 2枚でも横に並べず、1枚ずつ大きく見せる石


def scenes_html(sid):
    """読みもの（trivia）の文章のすぐ下に出す、場所や景色の写真（photos.py の SCENES に登録があるときだけ）。"""
    items = [ph for ph in SCENES.get(sid, [])
             if os.path.exists(os.path.join(ROOT, "images", "stones", "scenes", f"{ph['file']}.webp"))]
    if not items:
        return ""
    out = []
    for ph in items:
        lic = f'<a href="{ph["license_url"]}" rel="license noopener" target="_blank">{ph["license"]}</a>' if ph.get("license_url") else ph["license"]
        out.append(f"""      <figure>
        <img src="/images/stones/scenes/{ph['file']}.webp" alt="{esc(ph['alt'])}" width="{ph['w']}" height="{ph['h']}" loading="lazy" decoding="async">
        <figcaption>{ph['caption']}<small>写真：{ph['author']}（縮小）／{lic}／<a href="{ph['page']}" rel="noopener" target="_blank">ウィキメディア・コモンズ</a></small></figcaption>
      </figure>""")
    cls = "stone-scenes stack" if len(items) == 2 and sid in SCENES_STACK else "stone-scenes"
    return f'    <div class="{cls}">\n' + "\n".join(out) + "\n    </div>\n"


def himitsu_photos(sid):
    """「博士のひみつ」のカードの下に出す写真（SCENES の "<id>:himitsu"）。"""
    h = scenes_html(sid + ":himitsu")
    return f'\n  <div class="himitsu-photos">\n{h}  </div>\n' if h else ""


def patch_handmade():
    """手書きページ（chert・quartz）の写真の部分だけを差し替える。"""
    for sid, st in HANDMADE.items():
        p = os.path.join(ROOT, "stones", f"{sid}.html")
        src = open(p, encoding="utf-8").read()
        block = hero_html(sid, st["name"])
        if "<!-- PHOTO:START" in src:
            src = re.sub(r"  <!-- PHOTO:START.*?<!-- PHOTO:END -->\n", lambda m: block, src, flags=re.S)
        else:
            src = re.sub(r"  <!-- 写真（標本が届いたら戻す）.*?-->\n", lambda m: block, src, count=1, flags=re.S)
        open(p, "w", encoding="utf-8").write(src)


# 石モン紹介カードの「石の写真→石モンの一例」（写真がある石だけ）と、石モン6体の列（2026年12月14日の #26 と同じ形）
IC_EXAMPLES = """    <div class="ic-examples">
      <div class="ic-examples-label">生まれた石モンたち</div>
      <div class="ic-examples-row">
        <img src="/images/examples/ex1.webp" alt="苔と緑の結晶をまとった石モン" width="160" height="160" loading="lazy" decoding="async">
        <img src="/images/examples/ex2.webp" alt="炎のような赤い結晶の石モン" width="160" height="160" loading="lazy" decoding="async">
        <img src="/images/examples/ex3.webp" alt="紫の翼と王冠のドラゴンの石モン" width="160" height="160" loading="lazy" decoding="async">
        <img src="/images/examples/ex4.webp" alt="パステルの結晶の石モン" width="160" height="160" loading="lazy" decoding="async">
        <img src="/images/examples/ex5.webp" alt="ツノのある灰色の石モン" width="160" height="160" loading="lazy" decoding="async">
        <img src="/images/examples/ex6.webp" alt="青い氷の結晶の石モン" width="160" height="160" loading="lazy" decoding="async">
      </div>
    </div>
"""


def ic_pair_html(sid, name, s=None):
    if sid not in PHOTOS:
        return ""
    s = s or {}
    cap = s.get("ic_caption", f"{name}を撮ると…")
    mon_alt = s.get("ic_mon_alt", "生まれる石モンの一例")
    return f"""    <div class="ic-pair">
      <figure>
        <img src="/images/stones/{sid}.webp" alt="{name}の写真" width="300" height="300" loading="lazy" decoding="async">
        <figcaption>{cap}</figcaption>
      </figure>
      <div class="ic-arrow">→</div>
      <figure>
        <img src="/images/mon1.webp" alt="{mon_alt}" width="300" height="300" loading="lazy" decoding="async">
        <figcaption>一例</figcaption>
      </figure>
    </div>
"""


HIMITSU_KIND = {
    "name": ("🏷️", "名前のひみつ"),
    "life": ("🏠", "くらしの中の石"),
    "record": ("🌟", "すごい！"),
}


def himitsu_html(s):
    """博士のひみつ：子どもが人に話したくなる事実をカードで。出典つき（stones.py の himitsu）。"""
    items = s.get("himitsu")
    if not items:
        return ""
    cards = []
    for kind, title, text, srcs in items:
        icon, label = HIMITSU_KIND[kind]
        src = "／".join(f'<a href="{u}" rel="noopener" target="_blank">{esc(n)}</a>' for n, u in srcs)
        cards.append(f"""      <div class="himitsu-card himitsu-{kind}">
        <div class="hm-head"><span class="hm-icon" aria-hidden="true">{icon}</span><span class="hm-label">{label}</span></div>
        <div class="hm-title">{title}</div>
        <p class="hm-text">{text}</p>
        <p class="hm-src">出典：{src}</p>
      </div>""")
    return f"""
  <section class="zukan-section himitsu" id="himitsu">
    <h2>🎓 博士のひみつ</h2>
    <p class="hm-lead">友だちや家族に話したくなる、{s['name']}のひみつ。</p>
    <div class="himitsu-grid">
{chr(10).join(cards)}
    </div>
  </section>
"""


# 博士バッジ（スタンプ帳・告知・お祝い）。2026-12-22〜 スタンプはGoogleアカウントにつないだ人だけ（stones/quiz.js）。False で隠す
STAMPS_ON = True
QZ_LEAD_ON = '''<p class="qz-lead">3問ぜんぶ正解で「<strong>{name}バッジ</strong>」がもらえるよ！ わからなかったら、このページを読み返してみよう。</p>
    <p class="qz-gift">🎁 バッジを集めると、ゲームで<strong>限定「ひらめきシャワー」</strong>の石モンがもらえるよ（<a href="/stones/#hk">くわしく</a>）</p>'''
QZ_LEAD_OFF = '<p class="qz-lead">3問ぜんぶ正解をめざそう！ わからなかったら、このページを読み返してみよう。</p>'
HK_BANNER = open(os.path.join(ROOT, "tools", "stones", "hakase_banner.html"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "tools", "stones", "hakase_banner.html")) else ""


def quiz_html(s):
    """博士クイズ（3問・3択）。全問正解でその石のバッジ（stones/quiz.js が端末に保存）。
    stones.py の quiz は (問題, [正解, まちがい, まちがい], 解説)。表示の順番は石ごとに決まった並べかえ。"""
    items = s.get("quiz")
    if not items:
        return ""
    import random
    qs = []
    for n, (q, choices, exp) in enumerate(items, 1):
        order = list(range(len(choices)))
        random.Random(f"{s['id']}-{n}").shuffle(order)
        btns = "".join(
            f'<button type="button" class="qz-c" data-ok="{1 if k == 0 else 0}">{esc(choices[k])}</button>'
            for k in order)
        qs.append(f"""    <div class="qz-q">
      <div class="qz-t"><span class="qz-n">Q{n}</span>{esc(q)}</div>
      <div class="qz-cs">{btns}</div>
      <p class="qz-x" hidden>{esc(exp)}</p>
    </div>""")
    return f"""
  <section class="zukan-section quiz" id="quiz" data-sid="{s['id']}" data-name="{s['name']}">
    <h2>🎓 博士クイズ</h2>
    {QZ_LEAD_ON.format(name=s['name']) if STAMPS_ON else QZ_LEAD_OFF}
{chr(10).join(qs)}
    <div class="qz-result" hidden></div>
  </section>
"""


def page(s):
    sid, name, yomi = s["id"], s["name"], s["yomi"]
    ic_pair = ic_pair_html(sid, name, s)
    cat_label = CAT[s["cat"]][0]
    url = f"{SITE}/stones/{sid}.html"
    og_title = f"{s['title'].split('｜')[0]} | 石の図鑑 - 石モン図鑑"
    full_title = f"{s['title']} | 石の図鑑 - 石モン図鑑"
    h1_name = name if name == yomi else f"{name}（{yomi}）"
    d = stone_date(s)
    updated = f"（{date_ja(stone_updated(s))}更新）" if stone_updated(s) != d else ""

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": s["title"].split("｜")[0],
                "description": s["desc"],
                "image": f"{SITE}/images/stones/{sid}.webp" if sid in PHOTOS else f"{SITE}/ogp_ishimon.png",
                "datePublished": d,
                "dateModified": stone_updated(s),
                "inLanguage": "ja",
                "author": {"@type": "Organization", "name": "石モン図鑑", "url": SITE + "/"},
                "publisher": {"@type": "Organization", "name": "石モン図鑑", "url": SITE + "/",
                              "logo": {"@type": "ImageObject", "url": f"{SITE}/icon-512.png"}},
                "mainEntityOfPage": url,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "ホーム", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "石の図鑑", "item": f"{SITE}/stones/"},
                    {"@type": "ListItem", "position": 3, "name": name, "item": url},
                ],
            },
        ],
    }

    data_rows = "\n".join(f"      <tr><th>{k}</th><td>{v}</td></tr>" for k, v in s["data"])
    checks = "\n".join(
        f"      <li><b>{b}</b>{t}</li>" for b, t in s["checks"])
    check_after = f'    <div class="prose">\n      <p>{s["check_after"]}</p>\n    </div>\n' if s.get("check_after") else ""

    comp_rows = []
    for cname, look, point, cid in s["compare"]:
        label = link_or_text(cid, cname) if cid and cid in ALL and cid != sid else cname
        comp_rows.append(f"        <tr><th>{label}</th><td>{look}</td><td>{point}</td></tr>")
    comp_rows = "\n".join(comp_rows)

    t_head, t_paras, t_caution = s["trivia"]
    where_c = s["where_caution"] if "where_caution" in s else RIVER_CAUTION
    research = "\n".join(f"      <li><b>{b}</b>：{t}</li>" for b, t in s["research"])

    rel = []
    for rid in s["related"]:
        if rid in ALL:
            rel.append(f"      {link_or_text(rid)}")
        else:
            rel.append(f"      <span>{rid}（準備中）</span>")
    rel = "\n".join(rel)
    nav_next = s["related"][0]

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<!-- SEO -->
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(s['desc'])}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">

<!-- OGP -->
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(s['lead'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/ogp_ishimon.png">
<meta property="og:site_name" content="石モン図鑑">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(s['lead'])}">
<meta name="twitter:image" content="{SITE}/ogp_ishimon.png">

<!-- 構造化データ -->
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>

<!-- Google tag (gtag.js) -->
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "640fc9295b3c49b3ae427b4069a2201e"}}'></script><!-- End Cloudflare Web Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-J4CZ7ZZST3"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-J4CZ7ZZST3');
  document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href^="/game"]');if(a)gtag('event','go_game',{{from_page:location.pathname}});}});
</script>

<link rel="stylesheet" href="/common.css">
<link rel="stylesheet" href="/stones/stones.css">
<link rel="stylesheet" href="/article.css">
</head>
<body>
<header class="site-bar"><div class="site-bar-inner"><a href="/" class="site-bar-logo"><img src="/images/logo-color.png" alt="石モン図鑑" width="160" height="34"></a><a href="/game/" class="site-bar-play">今すぐ遊ぶ（無料） →</a></div></header>
<div class="container">

  <nav class="breadcrumb">
    <a href="/">ホーム</a> &rsaquo;
    <a href="/stones/">石の図鑑</a> &rsaquo;
    {name}
  </nav>

  <header class="article-header">
    <div class="section-label-tag">🪨 石の図鑑 — {cat_label}</div>
    <h1 class="article-title">{h1_name}<br><span style="font-size:0.62em">{s['subtitle']}</span></h1>
    <div class="article-meta">石モン図鑑 / {date_ja(d)}{updated}</div>
  </header>

{hero_html(sid, name)}
  <p class="stone-lead">
    {s['lead']}
  </p>

  <table class="stone-data">
    <tbody>
{data_rows}
    </tbody>
  </table>
{s.get("feature", "")}{himitsu_html(s)}{himitsu_photos(sid)}
  <section class="zukan-section">
    <h2>{name}の見分け方</h2>
    <ul class="check-list">
{checks}
    </ul>
{check_after}
    <h3>似ている石との違い</h3>
    <table class="compare-table">
      <thead>
        <tr><th>石</th><th>見た目</th><th>見分けるポイント</th></tr>
      </thead>
      <tbody>
{comp_rows}
      </tbody>
    </table>
  </section>

  <section class="zukan-section">
    <h2>どうやってできたの？</h2>
    <div class="prose">
{paras(s['origin'])}
    </div>
{s.get('origin_fig', '')}  </section>

  <section class="zukan-section">
    <h2>{t_head}</h2>
    <div class="prose">
{paras(t_paras)}
    </div>
{scenes_html(sid)}{s.get('trivia_after', '')}{caution_box(t_caution)}  </section>

  <section class="zukan-section">
    <h2>どこで見つかる？</h2>
    <div class="prose">
{paras(s['where'])}
    </div>
{scenes_html(sid + ':where')}{s.get('where_after', '')}{caution_box(where_c)}  </section>

  <section class="zukan-section">
    <h2>自由研究にするなら</h2>
    <ul class="check-list">
{research}
    </ul>
  </section>

{quiz_html(s)}
  <!-- この石を石モンにすると -->
  <section class="ishimon-card">
    <div class="ic-label">ISHIMON ZUKAN</div>
    <div class="ic-title">{name}を、石モンにしてみよう</div>
{ic_pair}    <p>石モン図鑑は、拾った石をスマホで撮ると、その石から世界にひとつのモンスター「石モン」が生まれるゲームです。石の色や形でタイプが決まり、{s['type_text']}</p>
    <p>同じ石でも、撮る時間帯で生まれる石モンが変わることも。見つけた石を、ぜんぶ石モンにして並べてみませんか。</p>
    <div class="cta-wrap">
      <a href="/game/" class="cta-btn">▶ 石モンにしてみる</a>
      <div class="cta-sub">無料・ブラウザだけで遊べます</div>
    </div>
{IC_EXAMPLES}  </section>

  <section class="zukan-section">
    <h2>ほかの石も見てみる</h2>
    <div class="related-links">
{rel}
    </div>
  </section>

  <div class="story-nav">
    <a href="/stones/">
      <div class="nav-label">← 一覧へ</div>
      石の図鑑
    </a>
    <a href="/stones/{nav_next}.html">
      <div class="nav-label">つぎに読む</div>
      {ALL[nav_next]['name']}
    </a>
  </div>

  <nav class="footer-nav">
    <a href="/">ホーム</a>
    <span class="sep">·</span>
    <a href="/stones/">石の図鑑</a>
    <span class="sep">·</span>
    <a href="/about.html">石モン図鑑とは</a>
    <span class="sep">·</span>
    <a href="/stories/memories.html">マガジン</a>
    <span class="sep">·</span>
    <a href="/sitemap.html">サイトマップ</a>
    <span class="sep">·</span>
    <a href="/privacy.html">プライバシーポリシー</a>
    <span class="sep">·</span>
    <a href="/terms.html">利用規約</a>
    <span class="sep">·</span>
    <a href="mailto:ishimonzukan@gmail.com">お問い合わせ</a>
  </nav>

  <div class="meta-footer">石モン図鑑 / ishimonzukan.com</div>
</div>
{'<script src="/stones/quiz.js?v=12" defer></script>' if s.get("quiz") else ''}
</body>
</html>
"""


def ordered_ids():
    """一覧に出す順番：種類別、各種類の中はデータの順（手書きを先頭に）。"""
    out = {k: [] for k, _, _ in CATEGORIES}
    for k, v in HANDMADE.items():
        out[v["cat"]].append(k)
    for s in STONES:
        out[s["cat"]].append(s["id"])
    return out


def thumb_html(sid):
    """一覧のカードの写真（小さく切り抜いたもの）。写真がない石は🪨のまま。"""
    if sid in PHOTOS and os.path.exists(os.path.join(ROOT, "images", "stones", "thumb", f"{sid}.webp")):
        return f'<img src="/images/stones/thumb/{sid}.webp" alt="" width="320" height="240" loading="lazy" decoding="async">'
    return "🪨"


def has_kanji(t):
    return re.search(r"[\u4e00-\u9fff]", t or "") is not None


def card_html(sid, desc=None, extra_search="", indent="      "):
    """一覧のカード。漢字の名前には小さくひらがなをつける。data-s は検索用の文字。"""
    st = ALL[sid]
    name = st["name"]
    yomi = st.get("yomi", "")
    desc = st["card"] if desc is None else desc
    color = dict(st.get("data", [])).get("色", "")
    yomi_html = f'<div class="sc-yomi">{yomi}</div>' if has_kanji(name) and yomi else ""
    s = " ".join(x for x in [name, yomi, st["card"], color, extra_search] if x)
    i = indent
    return f"""{i}<a class="stone-card" href="/stones/{sid}.html" data-s="{esc(s)}">
{i}  <div class="sc-thumb">{thumb_html(sid)}</div>
{i}  <div class="sc-body">
{i}    {yomi_html}<div class="sc-name">{name}</div>
{i}    <div class="sc-desc">{esc(desc)}</div>
{i}  </div>
{i}</a>"""


# 博士バッジのスタンプ帳の台紙。1まいめは決まった12の石（あとから順番が変わらないように固定）。
# 2まいめは、そのあとクイズができた石を図鑑の順に入れ、足りない枠は「じゅんびちゅう」。
STAMP_CARDS = [
    {"no": 1, "icon": "🎓", "title": "石博士", "size": 12, "gift": "ひらめきシャワーの石モン",
     "ids": ["granite", "andesite", "basalt", "rhyolite", "obsidian", "limestone",
             "slate", "marble", "mica", "magnetite", "pyrite", "garnet"]},
    {"no": 2, "icon": "👑", "title": "大博士", "size": 13, "gift": "金のひらめきシャワーの石モン＋★4以上かくていガチャ", "ids": None},
]


def stamp_slot(sid):
    st = ALL[sid]
    label = st.get("yomi") if has_kanji(st["name"]) and st.get("yomi") else st["name"]
    if "<img" in thumb_html(sid):
        img = f'<img src="/images/stones/thumb/{sid}.webp" alt="" width="64" height="64" loading="lazy" decoding="async">'
    else:
        img = '<span class="st-rock">🪨</span>'
    return (f'        <a class="st-slot" href="/stones/{sid}.html#quiz" data-sid="{sid}" aria-label="{esc(st["name"])}のクイズ">'
            f'<span class="st-circle"><span class="st-q" aria-hidden="true">？</span>{img}'
            f'<span class="st-medal" aria-hidden="true">🎖️</span></span>'
            f'<span class="st-name">{esc(label)}</span></a>')


def stamp_html(quiz_ids):
    """スタンプ帳。台紙ごとに枠を並べ、quiz.js が持っているバッジに got を付ける。"""
    first = STAMP_CARDS[0]["ids"]
    rest = [i for i in quiz_ids if i not in first]
    out = []
    for c in STAMP_CARDS:
        ids = c["ids"] if c["ids"] is not None else rest[:c["size"]]
        slots = [stamp_slot(i) for i in ids]
        for _ in range(c["size"] - len(ids)):
            slots.append('        <span class="st-slot st-soon"><span class="st-circle"><span class="st-q" aria-hidden="true">？</span></span><span class="st-name">もうすぐ</span></span>')
        soon = c["size"] - len(ids)
        soon_html = f'<div class="st-note">あと{soon}この石のクイズを、これから足していくよ</div>' if soon else ""
        out.append(f'''    <div class="st-card" data-card="{c['no']}"{'' if c['no'] == 1 else ' hidden'} data-size="{c['size']}" data-title="{c['title']}" data-icon="{c['icon']}">
      <div class="st-card-h"><span class="st-card-t">{c['icon']} {c['title']}</span><span class="st-card-n"></span></div>
      <div class="st-card-g">ぜんぶおすと「{c['title']}」＆ゲームで<strong>{c['gift']}</strong></div>
      <div class="st-board">
{chr(10).join(slots)}
      </div>
      {soon_html}
    </div>''')
    tabs = "".join(
        f'<button type="button" class="st-tab{" on" if c["no"] == 1 else ""}" data-tab="{c["no"]}">{c["icon"]} {c["no"]}まいめ</button>'
        for c in STAMP_CARDS)
    return f'    <div class="st-tabs" role="tablist">{tabs}</div>\n' + "\n".join(out)


def search_html(ids):
    """名前・よみ・色で石をさがす検索。入力すると、下の一覧の代わりに当てはまる石だけを並べる。"""
    cards = "\n".join(card_html(sid, indent="      ") for sid in ids)
    return f"""  <div class="stone-search">
    <label class="ss-box"><span class="ss-icon" aria-hidden="true">🔍</span><input id="stone-q" type="search" placeholder="石の名前や色でさがす（例：くろ、みどり、かこう）" autocomplete="off" aria-label="石の名前や色でさがす"></label>
  </div>
  <div id="stone-results" class="stone-grid" hidden>
{cards}
  </div>
  <p id="stone-none" class="stone-none" hidden>見つからなかったよ。ほかの言葉でさがすか、<a href="/stones/colors.html">色からさがす</a>で見てみよう。それでもわからなければ、<a href="/game/">撮って石モンにしてみよう</a>！</p>
  <script>
  (function(){{
    var q=document.getElementById('stone-q');if(!q)return;
    var res=document.getElementById('stone-results'),none=document.getElementById('stone-none');
    function norm(s){{return (s||'').replace(/[\\u30a1-\\u30f6]/g,function(c){{return String.fromCharCode(c.charCodeAt(0)-0x60);}}).replace(/\\s+/g,'').toLowerCase();}}
    var ALIAS={{'くろ':'黒','しろ':'白','みどり':'緑','あか':'赤','きいろ':'黄','むらさき':'紫','ぴんく':'ぴんく','はいいろ':'灰色','ちゃいろ':'茶','とうめい':'透明','きらきら':'きらきら','きん':'金','ぎん':'銀','おれんじ':'おれんじ'}};
    q.addEventListener('input',function(){{
      var raw=norm(q.value);var on=raw.length>0;var keys=[raw];if(ALIAS[raw])keys.push(norm(ALIAS[raw]));
      var n=0;res.hidden=!on;
      document.querySelectorAll('[data-hide-on-search]').forEach(function(el){{el.hidden=on;}});
      res.querySelectorAll('.stone-card').forEach(function(c){{var d=norm(c.getAttribute('data-s'));var hit=on&&keys.some(function(k){{return d.indexOf(k)>=0;}});c.hidden=!hit;if(hit)n++;}});
      none.hidden=!(on&&n===0);
      if(on&&window.gtag&&!q._sent){{q._sent=1;}}
    }});
  }})();
  </script>"""


def build_index():
    p = os.path.join(ROOT, "stones", "index.html")
    src = open(p, encoding="utf-8").read()
    groups = ordered_ids()
    blocks = []
    for k, label, desc in CATEGORIES:
        cards = []
        for sid in groups[k]:
            cards.append(card_html(sid))
        blocks.append(f"""  <section id="{k}" data-hide-on-search>
    <h2>{label}<span class="cat-desc">{desc}</span></h2>
    <div class="stone-grid">
{chr(10).join(cards)}
    </div>
  </section>""")
    all_ids = [i for k, _, _ in CATEGORIES for i in groups[k]]
    quiz_total = sum(1 for i in all_ids if ALL[i].get("quiz"))
    badge = "" if not STAMPS_ON else HK_BANNER.replace('href="/stones/"', 'href="#igneous"').replace('クイズにちょうせん →', 'クイズへ ↓') + f"""  <div id="badge-summary" class="badge-summary" data-total="{quiz_total}">
    <div class="bs-head"></div>
{stamp_html([i for i in all_ids if ALL[i].get("quiz")])}
  </div>
  <script src="/stones/quiz.js?v=12" defer></script>
  <script src="/hakase-banner.js?v=2" defer></script>
"""
    body = "<!-- ZUKAN-LIST:BEGIN（tools/stones/build.py が作る） -->\n" + badge + search_html(all_ids) + "\n\n" + "\n\n".join(blocks) + "\n  <!-- ZUKAN-LIST:END -->"
    if "<!-- ZUKAN-LIST:BEGIN" in src:
        src = re.sub(r"<!-- ZUKAN-LIST:BEGIN.*?<!-- ZUKAN-LIST:END -->", lambda m: body, src, flags=re.S)
    else:
        a = src.index("  <section>\n    <h2>河原で見つかる石</h2>")
        b = src.index("  </section>", a) + len("  </section>")
        src = src[:a] + "  " + body + src[b:]
    total = sum(len(v) for v in groups.values())
    src = re.sub(r'<p class="zukan-count">.*?</p>', f'<p class="zukan-count">いま {total} 種類</p>', src)
    open(p, "w", encoding="utf-8").write(src)


def build_sitemaps():
    groups = ordered_ids()
    ids = [i for k, _, _ in CATEGORIES for i in groups[k]]
    # sitemap.xml
    p = os.path.join(ROOT, "sitemap.xml")
    src = open(p, encoding="utf-8").read()
    src = re.sub(r"\s*<url>\s*<loc>https://ishimonzukan.com/stones/[^<]+\.html</loc>.*?</url>", "", src, flags=re.S)
    urls = "".join(f"""
  <url>
    <loc>{SITE}/stones/{i}.html</loc>
    <lastmod>{stone_updated(ALL[i])}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>""" for i in ids)
    # 色からさがす（colors.py が作る入口ページ）
    urls = f"""
  <url>
    <loc>{SITE}/stones/colors.html</loc>
    <lastmod>{COLORS_DATE}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>""" + urls
    newest = max(stone_updated(ALL[i]) for i in ids)
    anchor = f"<loc>{SITE}/stones/</loc>"
    a = src.index(anchor)
    b = src.index("</url>", a) + len("</url>")
    src = src[:b] + urls + src[b:]
    src = re.sub(r"(<loc>https://ishimonzukan.com/stones/</loc>\s*<lastmod>)[^<]+", r"\g<1>" + newest, src)
    open(p, "w", encoding="utf-8").write(src)
    # sitemap.html
    p = os.path.join(ROOT, "sitemap.html")
    src = open(p, encoding="utf-8").read()
    items = ["""      <li>
        <div class="link-row"><a class="page-link" href="/stones/">石の図鑑 一覧</a></div>
        <p class="link-description">河原や海岸で拾える石を、1種類ずつ紹介。</p>
      </li>""", """      <li>
        <div class="link-row"><a class="page-link" href="/stones/colors.html">色からさがす</a></div>
        <p class="link-description">拾った石を、白・黒・緑・赤・透明などの色からさがす。</p>
      </li>"""]
    for i in ids:
        items.append(f"""      <li>
        <div class="link-row"><a class="page-link" href="/stones/{i}.html">{ALL[i]['name']}</a></div>
        <p class="link-description">{ALL[i]['card']}</p>
      </li>""")
    sec = """  <!-- 石の図鑑 -->
  <section class="section">
    <h2><span class="section-icon">🪨</span>石の図鑑</h2>
    <ul>
""" + "\n".join(items) + """
    </ul>
  </section>"""
    src = re.sub(r"  <!-- 石の図鑑 -->\n  <section class=\"section\">.*?</section>", lambda m: sec, src, flags=re.S)
    open(p, "w", encoding="utf-8").write(src)


def main():
    for s in STONES:
        open(os.path.join(ROOT, "stones", f"{s['id']}.html"), "w", encoding="utf-8").write(page(s))
    patch_handmade()
    build_colors(ROOT, ALL, card_html, search_html, ordered_ids, CATEGORIES, COLORS_DATE)
    build_index()
    build_sitemaps()
    print(f"built {len(STONES)} pages + index + sitemaps")


if __name__ == "__main__":
    main()
