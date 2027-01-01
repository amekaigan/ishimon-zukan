#!/usr/bin/env python3
"""日本語のトップ（/index.html）から英語のトップ（/en/index.html）を作る。

使い方: python3 tools/en/build_top.py
- 日本語のトップを直したら、これを実行して英語版を作り直す
- 訳が見つからない日本語が残ると止まる（訳を TR に足す）
- 英語版では Google アナリティクス（GA4）を外す（子ども向けの配慮。Cookie を使わない Cloudflare の計測だけ）
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'index.html')
OUT = os.path.join(ROOT, 'en', 'index.html')

# 公開前は検索に出さない（ゲームの英語化と規約がそろったら False にする）
NOINDEX = True

TITLE = 'Ishimon Zukan | Snap a Rock, Meet Your Monster – Free AI Collection Game'
DESC = 'Take a photo of any rock and AI turns it into a one-of-a-kind Stone Monster. A free family collection game – no app, no sign-up. Every walk in the park becomes an adventure.'

# 長いものから順に置き換える（部分一致の取り違えを防ぐ）
TR = {
 # head
 '石の写真からAIが生み出した石モンたち': 'Stone Monsters created by AI from photos of rocks',
 # nav / hero
 '今すぐ遊ぶ（無料）→': 'Play free →',
 '<h1 class="hero-title">拾った石が、<br><span>モンスターになる。</span></h1>': '<h1 class="hero-title">Snap a rock.<br><span>Meet your monster.</span></h1>',
 '<p class="hero-lead">撮るだけで、AIが<b>世界に1体だけ</b>の<br>「石モン」に変身させる図鑑ゲーム</p>': '<p class="hero-lead">Take a photo and AI turns it into a<br><b>one-of-a-kind</b> Stone Monster</p>',
 'ざくろ石から生まれた石モン「エンバーラ」': 'Embera, a Stone Monster born from garnet',
 'ざくろ石の写真': 'Photo of garnet',
 '>ざくろ石<': '>Garnet<',
 '>エンバーラ<': '>Embera<',
 '<span class="el" id="stageEl">炎</span>': '<span class="el" id="stageEl">Fire</span>',
 '※イメージ': '*Illustration',
 '石を撮る': 'Snap',
 'AIが変身': 'AI magic',
 '図鑑に登録': 'Collect',
 '今すぐ石モンをつくる': 'Make your Stone Monster',
 '完全無料・アプリも登録も不要': 'Free · No app · No sign-up',
 # steps
 'あそびかた': 'How to play',
 '3ステップで石モンが生まれる': 'Three steps to your Stone Monster',
 '石を撮影する': 'Snap a rock',
 '公園・海・山・旅先どこでも。石ならなんでもOK。カメラを向けてシャッターを押すだけ。': 'Parks, beaches, mountains, trips – any rock works. Just point your camera and tap.',
 'AIが石モンに変える': 'AI makes a Stone Monster',
 '石の色・形・質感をAIが読み取り、世界に1体だけのオリジナル石モンが誕生。': 'AI reads the color, shape and texture of your rock, and a one-of-a-kind monster is born.',
 '図鑑に思い出を残す': 'Keep the memory',
 '場所・日付が自動記録。石は自然に返して、思い出だけを図鑑に持ち帰ろう。': 'The place and date are saved for you. Leave the rock where you found it – take home the memory.',
 # gallery
 'こんな石モンが生まれています': 'Born from real rocks',
 'みんなの石モン': 'Stone Monsters',
 '>クリスタルン<': '>Crystalun<', '>クラウディア<': '>Claudia<', '>ロッカー<': '>Rocker<', '>ドラゴラ<': '>Dragora<',
 '>キングストン<': '>Kingston<', '>サンドスパイク<': '>Sandspike<', '>サンダーボルト<': '>Thunderbolt<',
 '>石<': '>Stone<', '>雲<': '>Cloud<', '>岩<': '>Rock<', '>竜<': '>Dragon<', '>石王<': '>Stone King<', '>砂<': '>Sand<', '>雷<': '>Thunder<',
 '← スワイプして見る →': '← Swipe to see more →',
 # features
 'なぜ石モン図鑑？': 'Why Ishimon Zukan?',
 '石ころが、もっと楽しくなる': 'Every rock becomes an adventure',
 'どこでも石モンを発見': 'Find monsters anywhere',
 '公園・海・山・旅先。日常のどこにでも石はある。歩くたびに冒険になる。': 'Parks, beaches, mountains, trips. Rocks are everywhere, so every walk is a quest.',
 'AIが1体ずつデザイン': 'Each one designed by AI',
 '同じ石モンは世界に1体も存在しない。あなただけのオリジナルキャラクター。': 'No two Stone Monsters are the same. Yours is truly yours.',
 '思い出が自動で記録': 'Memories saved for you',
 '場所・日付・天気が自動保存。石モン図鑑が旅の記録帳になる。': 'Place, date and weather are saved, so your collection becomes a travel journal.',
 '家族みんなで楽しめる': 'Fun for the whole family',
 '子供から大人まで。石探しが家族の共通の楽しみになる。': 'For kids and grown-ups alike. Rock hunting becomes something you share.',
 # community
 'もっと広がる、石モンの世界': 'More adventures are coming',
 'バトル・コレクション・育成…': 'Battles, collecting, raising…',
 '石モン図鑑はまだまだ進化中。': 'Ishimon Zukan keeps growing.',
 '>石モンバトル<': '>Monster Battles<',
 '集めた石モンで友達と対戦。属性と戦略が勝敗を分ける。': 'Battle friends with your collection. Types and strategy decide the winner.',
 '>石モンマップ<': '>Monster Map<',
 'みんなが見つけた石モンが地図上に表示。名所巡りが楽しくなる。': 'See where everyone found their monsters on a map.',
 '>石モン交換<': '>Monster Trading<',
 'レアな石モンをトレード。コレクションを完成させよう。': 'Trade rare monsters and complete your collection.',
 # about teaser
 '石モン図鑑について': 'About Ishimon Zukan',
 '足元の石ころが、<br>世界に一つの石モンになる。': 'The rock at your feet<br>becomes a one-of-a-kind monster.',
 '子どもたちが誇らしげに見せてくれる「ただの石ころ」。<br>': 'It started with the "just a rock" our kids proudly showed us.<br>',
 'そこからこのゲームは生まれました。<br>': 'That is where this game was born:<br>',
 '開発のきっかけと思い、石モン図鑑が目指すものを綴っています。': 'a family project made in Japan, by a parent and his kids.',
 ' 石モン図鑑とは →</a>': ' Our story (Japanese) →</a>',
 '石の図鑑（拾える石の見分け方） →': 'Rock guide (Japanese) →',
 # illustrations alt
 '公園でしゃがんで足元の石をスマホで撮る子ども': 'A child crouching in a park, taking a photo of a rock with a phone',
 '光る石からかわいい石モンが飛び出し、スマホを持った子どもが驚いている': 'A cute Stone Monster pops out of a glowing rock as a child watches in surprise',
 '図鑑に石の写真と生まれた石モンが並び、子どもが石をそっと地面に戻している': 'A collection book shows the rock photo next to its monster while a child gently puts the rock back',
 '海・山・町・公園が広がる景色のあちこちに石モンが隠れていて、子どもが指さしている': 'Stone Monsters hiding across beaches, mountains, towns and parks as a child points at them',
 '苔・炎・氷・宝石・星の、色も形もちがう5体の石モン': 'Five Stone Monsters of moss, fire, ice, gems and stars',
 '地図のピン・カレンダー・晴れマークと、旅の写真を貼ったアルバムのそばで笑う石モン': 'A smiling Stone Monster beside an album of trip photos with a map pin, calendar and sun',
 '川原で親子が一緒に石を探し、見つけた石を見せ合って笑っている': 'A parent and child hunting for rocks by a river and showing each other what they found',
 '苔の石モンと炎の石モンが向かい合って力くらべをしている': 'A moss monster and a fire monster facing off in a friendly contest',
 # cta / footer
 '<h2 class="cta-title">さあ、<span>石モン</span>を<br>見つけに行こう</h2>': '<h2 class="cta-title">Go find your<br><span>Stone Monster</span></h2>',
 '今日から始まる、石ころ冒険。': 'Your rock adventure starts today.',
 '無料で始める': 'Start free',
 '完全無料・アカウント不要・インストール不要': 'Completely free · No account · Nothing to install',
 'X（旧Twitter）@ishimonzukan': 'X (Twitter) @ishimonzukan',
 '© 2026 石モン図鑑. All rights reserved.': '© 2026 Ishimon Zukan. All rights reserved.',
 'alt="石モン図鑑"': 'alt="Ishimon Zukan"',
 # hero stage script
 "['garnet','ざくろ石','mon2','エンバーラ','炎',4]": "['garnet','Garnet','mon2','Embera','Fire',4]",
 "['quartz','水晶','mon8','サンダーボルト','雷',5]": "['quartz','Quartz','mon8','Thunderbolt','Thunder',5]",
 "['basalt','玄武岩','mon4','ロッカー','岩',2]": "['basalt','Basalt','mon4','Rocker','Rock',2]",
 "['agate','めのう','mon5','ドラゴラ','竜',4]": "['agate','Agate','mon5','Dragora','Dragon',4]",
 "['calcite','方解石','mon3','クラウディア','雲',5]": "['calcite','Calcite','mon3','Claudia','Cloud',5]",
 "['sandstone','砂岩','mon7','サンドスパイク','砂',3]": "['sandstone','Sandstone','mon7','Sandspike','Sand',3]",
 "['granite','花こう岩','mon1','クリスタルン','石',3]": "['granite','Granite','mon1','Crystalun','Stone',3]",
 "$('stageRock').alt=p[1]+'の写真';": "$('stageRock').alt='Photo of '+p[1].toLowerCase();",
 "$('stageMon').alt=p[1]+'から生まれた石モン「'+p[3]+'」';": "$('stageMon').alt=p[3]+', a Stone Monster born from '+p[1].toLowerCase();",
}

def main():
    s = open(SRC, encoding='utf-8').read()
    # --- head ---
    s = s.replace('<html lang="ja">', '<html lang="en">', 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{TITLE}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{DESC}">', s, count=1)
    s = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{TITLE}">', s, count=1)
    s = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{DESC}">', s, count=1)
    s = s.replace('<meta property="og:url" content="https://ishimonzukan.com/">', '<meta property="og:url" content="https://ishimonzukan.com/en/">')
    s = s.replace('<meta property="og:site_name" content="石モン図鑑">', '<meta property="og:site_name" content="Ishimon Zukan">')
    s = s.replace('<meta property="og:locale" content="ja_JP">', '<meta property="og:locale" content="en_US">\n<meta property="og:locale:alternate" content="ja_JP">')
    s = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE}</title>', s, count=1)
    head_extra = '<link rel="alternate" hreflang="ja" href="https://ishimonzukan.com/">\n<link rel="alternate" hreflang="en" href="https://ishimonzukan.com/en/">\n<link rel="alternate" hreflang="x-default" href="https://ishimonzukan.com/en/">'
    if NOINDEX:
        head_extra = '<meta name="robots" content="noindex">\n' + head_extra
    s = s.replace('<link rel="canonical" href="https://ishimonzukan.com/">', '<link rel="canonical" href="https://ishimonzukan.com/en/">\n' + head_extra)
    s = s.replace('href="favicon.ico"', 'href="/favicon.ico"').replace('href="apple-touch-icon.png"', 'href="/apple-touch-icon.png"')
    # 構造化データ
    a = s.index('<script type="application/ld+json">'); b = s.index('</script>', a) + len('</script>')
    s = s[:a] + '''<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
{"@type":"WebPage","@id":"https://ishimonzukan.com/en/","url":"https://ishimonzukan.com/en/","name":"''' + TITLE + '''","inLanguage":"en","isPartOf":{"@id":"https://ishimonzukan.com/#website"}},
{"@type":["VideoGame","WebApplication"],"name":"Ishimon Zukan","alternateName":"石モン図鑑","url":"https://ishimonzukan.com/game/?lang=en","description":"Take a photo of any rock and AI turns it into a one-of-a-kind Stone Monster. A free family collection game.","image":"https://ishimonzukan.com/ogp_ishimon.png","genre":["Collection"],"gamePlatform":["iPhone","Android","Web browser"],"applicationCategory":"GameApplication","operatingSystem":"iOS, Android, Web","isAccessibleForFree":true,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"publisher":{"@id":"https://ishimonzukan.com/#org"},"inLanguage":"en"}
]}
</script>''' + s[b:]
    # GA4 を外す（Cloudflare の計測は残す）
    s = re.sub(r'<script async src="https://www.googletagmanager.com/gtag/js[^"]*"></script>\s*<script>\s*window.dataLayer.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<!-- Google tag \(gtag.js\) -->\s*', '', s)
    s = s.replace('<script src="/cta-track.js" defer></script>\n', '')
    # --- 本文 ---
    for k in sorted(TR, key=len, reverse=True):
        if k not in s:
            print('見つからない（日本語のトップが変わった？）:', k[:60]); sys.exit(1)
        s = s.replace(k, TR[k])
    # 石モンの名前・属性はどこに出ても同じ訳にする
    NAMES = {'エンバーラ':'Embera','クリスタルン':'Crystalun','クラウディア':'Claudia','ロッカー':'Rocker','ドラゴラ':'Dragora',
             'キングストン':'Kingston','サンドスパイク':'Sandspike','サンダーボルト':'Thunderbolt'}
    for k, v in NAMES.items():
        s = s.replace(k, v)
    s = re.sub(r'alt="石モン(\d)"', r'alt="Stone Monster \1"', s)
    s = s.replace('>炎<', '>Fire<')
    # リンク：ゲームは英語で開く、石の写真はゲームへ
    s = s.replace('href="/game/"', 'href="/game/?lang=en"')
    s = s.replace('<a href="/" class="nav-logo">', '<a href="/en/" class="nav-logo">')
    s = re.sub(r'(<a class="stage-rock" id="stageRockLink") href="/stones/[^"]+"', r'\1 href="/game/?lang=en"', s)
    s = s.replace("$('stageRockLink').href='/stones/'+p[0]+'.html';", '')
    # フッター：英語のページだけにする
    a = s.index('<nav class="footer-nav">'); b = s.index('</nav>', a) + len('</nav>')
    s = s[:a] + '''<nav class="footer-nav">
    <a href="/en/privacy.html">Privacy Policy</a>
    <span class="sep">·</span>
    <a href="/en/terms.html">Terms of Use</a>
    <span class="sep">·</span>
    <a href="mailto:ishimonzukan@gmail.com">Contact</a>
    <span class="sep">·</span>
    <a href="/" hreflang="ja" lang="ja">日本語</a>
  </nav>''' + s[b:]
    # ナビに日本語への切替
    s = s.replace('<a href="/game/?lang=en" class="nav-cta">', '<a href="/" class="nav-lang" hreflang="ja" lang="ja" style="margin-left:auto;margin-right:10px;font-size:13px;font-weight:700;color:#2b7fd6;text-decoration:none;">日本語</a>\n  <a href="/game/?lang=en" class="nav-cta">', 1)
    # 残った日本語の確認（コメント・CSSのフォント名・切替リンクは除く）
    body = s[s.index('<body'):]
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    body = re.sub(r'//[^\n]*', '', body)
    body = body.replace('日本語', '')
    left = re.findall(r'[ぁ-んァ-ヶ一-龯]+', body)
    if left:
        print('訳していない日本語が残っています:', sorted(set(left))[:30]); sys.exit(1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(s)
    print('wrote', OUT)

if __name__ == '__main__':
    main()
