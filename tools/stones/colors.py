#!/usr/bin/env python3
"""「色からさがす」ページ（/stones/colors.html）を作る。build.py から呼ばれる。

拾った石の色から、図鑑の石をさがせるようにする入口。
石の説明は stones.py の「色」の行をそのまま使う（ここで新しい事実は書かない）。
色のグループに石を足すときは COLORS の ids に石のidを足すだけ。
"""
import html
import os

# (アンカー, 見出し, 色見本, ひとことヒント, [石のid])
COLORS = [
    ("white", "白い石", "#f7f5ef", "白っぽい石は、河原でいちばん見つけやすい色。ツヤやつぶの見え方で見分けよう。",
     ["quartz", "granite", "rhyolite", "pumice", "limestone", "marble", "feldspar", "calcite", "quartzite", "tuff", "jade"]),
    ("clear", "透明・半透明の石", "linear-gradient(135deg,#ffffff 0%,#d9eef7 50%,#ffffff 100%)", "光にかざして、ふちが透けるか見てみよう。ぬらすと透明感がよくわかる。",
     ["quartz", "agate", "calcite", "mica"]),
    ("black", "黒い石", "#2b2b2b", "黒い石は、ツヤがあるか・磁石にくっつくか・割れ方がうすい板になるかで見分けよう。",
     ["basalt", "obsidian", "mudstone", "slate", "shale", "magnetite", "hornfels", "gabbro", "serpentinite"]),
    ("gray", "灰色の石", "#9a9a9a", "灰色の石はたくさんある。白や黒のつぶが見えるか、手ざわりがざらざらかを見よう。",
     ["andesite", "sandstone", "limestone", "phyllite", "welded-tuff", "mudstone"]),
    ("green", "緑色の石", "#5f9a6a", "緑の石は、ぬるっとしたツヤか、キラキラ光るか、とても重いかが手がかり。",
     ["greenstone", "serpentinite", "schist", "peridotite", "olivine", "jade", "chert", "tuff"]),
    ("red", "赤・オレンジ・茶色の石", "#c0603a", "赤やオレンジの石は、透けるか・つるっとしているかで見分けよう。",
     ["agate", "chert", "garnet", "petrified-wood", "welded-tuff", "andesite"]),
    ("pink", "ピンクっぽい石", "#efb3b8", "ピンクのつぶが混ざった石は、その中の長石の色かもしれない。",
     ["granite", "feldspar", "rhyolite", "quartzite"]),
    ("yellow", "黄色・金色の石", "#e2b93b", "金色にキラッと光るつぶは、黄鉄鉱や、古くなった雲母のことが多い。",
     ["pyrite", "sandstone", "olivine", "mica"]),
    ("purple", "うす紫の石", "#b39ad6", "うす紫のヒスイは、新潟県・富山県の海岸などで見つかることがある。",
     ["jade"]),
    ("mix", "白と黒のまだら・しまの石", "linear-gradient(90deg,#f2f2f2 0 25%,#333 25% 50%,#f2f2f2 50% 75%,#333 75%)", "ごま塩のようなまだらか、しま模様かで見分けよう。",
     ["granite", "granodiorite", "diorite", "gneiss"]),
    ("sparkle", "キラキラ光る石", "radial-gradient(circle at 30% 30%,#fffbe0 0,#e8d98a 40%,#b8b8b8 100%)", "かたむけたとき、面全体が光るか、点々と光るかを見てみよう。",
     ["mica", "schist", "pyrite", "granite"]),
]

TITLE = "拾った石は何？色からさがす石の見分け方｜石の図鑑 - 石モン図鑑"
DESC = "河原や海岸で拾った石を、白・黒・緑・赤・透明など色からさがせる図鑑です。似た色の石の見分け方と、くわしいページへのリンクつき。わからなければ撮ってみよう。"


def build_colors(ROOT, ALL, card_html, search_html, ordered_ids, CATEGORIES, date):
    def esc(t):
        return html.escape(t, quote=True)

    def color_text(sid):
        st = ALL[sid]
        if "data" in st:
            return dict(st["data"]).get("色", st.get("card", ""))
        return st.get("card", "")

    groups = ordered_ids()
    all_ids = [i for k, _, _ in CATEGORIES for i in groups[k]]

    chips = "\n".join(
        f'      <a class="color-chip" href="#{a}"><span class="color-dot" style="background:{sw}"></span>{label.replace("の石", "")}</a>'
        for a, label, sw, _, ids in COLORS
    )
    sections = []
    for a, label, sw, hint, ids in COLORS:
        cards = []
        for sid in ids:
            if sid not in ALL:
                continue
            cards.append(card_html(sid, desc=color_text(sid)))
        sections.append(f"""  <section id="{a}" class="color-section" data-hide-on-search>
    <h2><span class="color-dot color-dot-lg" style="background:{sw}"></span>{label}</h2>
    <p class="color-hint">{hint}</p>
    <div class="stone-grid">
{chr(10).join(cards)}
    </div>
  </section>""")

    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<!-- SEO（tools/stones/colors.py が作る） -->
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://ishimonzukan.com/stones/colors.html">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">

<!-- OGP -->
<meta property="og:title" content="拾った石は何？色からさがす石の見分け方 | 石モン図鑑">
<meta property="og:description" content="{DESC}">
<meta property="og:type" content="article">
<meta property="og:url" content="https://ishimonzukan.com/stones/colors.html">
<meta property="og:image" content="https://ishimonzukan.com/ogp_ishimon.png">
<meta property="og:site_name" content="石モン図鑑">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://ishimonzukan.com/ogp_ishimon.png">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "headline": "拾った石は何？色からさがす石の見分け方",
      "description": "{DESC}",
      "datePublished": "{date}",
      "dateModified": "{date}",
      "inLanguage": "ja",
      "author": {{ "@type": "Organization", "name": "石モン図鑑", "url": "https://ishimonzukan.com/" }},
      "publisher": {{ "@type": "Organization", "name": "石モン図鑑", "url": "https://ishimonzukan.com/", "logo": {{ "@type": "ImageObject", "url": "https://ishimonzukan.com/icon-512.png" }} }},
      "mainEntityOfPage": "https://ishimonzukan.com/stones/colors.html"
    }},
    {{
      "@type": "BreadcrumbList",
      "itemListElement": [
        {{ "@type": "ListItem", "position": 1, "name": "ホーム", "item": "https://ishimonzukan.com/" }},
        {{ "@type": "ListItem", "position": 2, "name": "石の図鑑", "item": "https://ishimonzukan.com/stones/" }},
        {{ "@type": "ListItem", "position": 3, "name": "色からさがす", "item": "https://ishimonzukan.com/stones/colors.html" }}
      ]
    }}
  ]
}}
</script>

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
<style>
  .color-chips {{ display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 20px; }}
  .color-chip {{ display:inline-flex; align-items:center; gap:6px; padding:7px 12px; border-radius:999px; background:#fff; border:1.5px solid #e6dff0; font-weight:800; font-size:14px; color:#3a2a55; text-decoration:none; }}
  .color-dot {{ display:inline-block; width:18px; height:18px; border-radius:50%; border:1.5px solid rgba(0,0,0,0.18); flex-shrink:0; }}
  .color-dot-lg {{ width:24px; height:24px; margin-right:8px; vertical-align:-4px; }}
  .color-section {{ scroll-margin-top:72px; margin-bottom:28px; }}
  .color-hint {{ margin:-4px 0 12px; font-size:14px; color:#5a4d6b; }}
  .tip-row {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:10px; margin:6px 0 24px; }}
  .tip {{ background:#f4f9ff; border:1.5px solid #cfe3f7; border-radius:16px; padding:12px; text-align:center; font-weight:700; font-size:14px; color:#28405a; }}
  .tip .tip-icon {{ display:block; font-size:28px; margin-bottom:4px; }}
  .play-card {{ display:block; margin:28px 0; padding:18px; border-radius:20px; background:linear-gradient(135deg,#fff1c2,#ffd6a5); border:2px solid #ffb347; text-align:center; text-decoration:none; color:#4a2a00; }}
  .play-card .pc-title {{ font-size:19px; font-weight:900; margin-bottom:4px; }}
  .play-card .pc-btn {{ display:inline-block; margin-top:10px; padding:10px 22px; border-radius:999px; background:#ff6b35; color:#fff; font-weight:900; }}
</style>
</head>
<body>
<header class="site-bar"><div class="site-bar-inner"><a href="/" class="site-bar-logo"><img src="/images/logo-color.png" alt="石モン図鑑" width="160" height="34"></a><a href="/game/" class="site-bar-play">今すぐ遊ぶ（無料） →</a></div></header>
<div class="container">
  <nav class="breadcrumb">
    <a href="/">ホーム</a> &rsaquo;
    <a href="/stones/">石の図鑑</a> &rsaquo;
    色からさがす
  </nav>

  <header class="article-header">
    <div class="section-label-tag">🎨 石の図鑑 — 色からさがす</div>
    <h1 class="article-title">拾った石は何？<br><span style="font-size:0.62em">色からさがす石の見分け方</span></h1>
    <div class="article-meta">石モン図鑑 / {int(date[:4])}年{int(date[5:7])}月{int(date[8:10])}日</div>
  </header>

  <div class="prose">
    <p>河原や海岸で拾った石の<strong>色</strong>をえらぶと、その色の石が出てきます。写真と見くらべて、くわしいページで見分け方を確かめてみてください。</p>
  </div>

  <nav class="color-chips" aria-label="色をえらぶ">
{chips}
  </nav>

{search_html(all_ids)}

  <div class="tip-row" data-hide-on-search>
    <div class="tip"><span class="tip-icon">💧</span>ぬらすと本当の色や模様がよく見える</div>
    <div class="tip"><span class="tip-icon">🔦</span>光にかざすと透けるかがわかる</div>
    <div class="tip"><span class="tip-icon">🧲</span>黒い石は磁石にくっつくか試す</div>
  </div>

{chr(10).join(sections)}

  <a class="play-card" href="/game/">
    <div class="pc-title">どの石か わからなかったら？</div>
    <div>その石を撮ると、AIが石モンにしてくれるよ。石の色や形から、どんな子が生まれるかな？</div>
    <span class="pc-btn">石を撮って遊ぶ（無料）</span>
  </a>

  <div class="prose">
    <p><a href="/stones/">石の図鑑の一覧へもどる</a>（火成岩・堆積岩・変成岩・鉱物の種類別）</p>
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
</body>
</html>
"""
    open(os.path.join(ROOT, "stones", "colors.html"), "w", encoding="utf-8").write(page)
