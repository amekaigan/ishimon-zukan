def page(title, desc, canonical, jahref, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{title} | Ishimon Zukan</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://ishimonzukan.com{canonical}">
<link rel="alternate" hreflang="ja" href="https://ishimonzukan.com{jahref}">
<link rel="alternate" hreflang="en" href="https://ishimonzukan.com{canonical}">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "640fc9295b3c49b3ae427b4069a2201e"}}'></script><!-- End Cloudflare Web Analytics -->
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; color: #33304a; line-height: 1.75; background: linear-gradient(180deg, #7fd0ff 0%, #b8e8ff 30%, #e9f7ff 60%, #fff3c4 100%); background-attachment: fixed; padding: 0 12px 64px; }}
.bar {{ margin: 0 -12px 18px; background: rgba(255,255,255,0.96); border-bottom: 1px solid rgba(26,16,40,0.08); }}
.bar-in {{ max-width: 760px; margin: 0 auto; padding: 10px 16px; display: flex; align-items: center; gap: 12px; }}
.bar-in img {{ height: 32px; display: block; }}
.bar-in .ja {{ margin-left: auto; font-size: 13px; font-weight: 700; color: #2b7fd6; text-decoration: none; }}
.wrap {{ max-width: 760px; margin: 0 auto; background: #fff; border-radius: 24px; padding: 30px 22px 36px; box-shadow: 0 10px 30px rgba(40,90,160,0.16); }}
h1 {{ font-size: 30px; color: #1a1028; line-height: 1.3; }}
.updated {{ font-size: 13px; color: #6a7080; margin: 6px 0 18px; }}
.intro {{ background: #fff8db; border: 1.5px solid #ffe08a; border-radius: 16px; padding: 14px 16px; font-size: 16px; margin-bottom: 8px; }}
h2 {{ font-size: 21px; color: #1a1028; margin: 30px 0 10px; line-height: 1.4; }}
h3 {{ font-size: 17px; color: #1a1028; margin: 16px 0 6px; }}
p, li {{ font-size: 16px; }}
p {{ margin-bottom: 10px; }}
ul {{ padding-left: 1.3em; margin-bottom: 10px; }}
li {{ margin-bottom: 4px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; margin: 8px 0 12px; }}
th, td {{ border: 1px solid #d6e4f2; padding: 8px; text-align: left; vertical-align: top; }}
th {{ background: #e8f5ff; color: #2b7fd6; }}
.kids {{ background: #eaf8ee; border: 1.5px solid #a8dcb6; border-radius: 16px; padding: 14px 16px; }}
a {{ color: #2b7fd6; }}
.foot {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 30px; }}
.foot a {{ display: block; text-align: center; text-decoration: none; font-weight: 700; color: #1a1028; background: #f4faff; border: 1px solid rgba(43,127,214,0.2); border-radius: 12px; padding: 12px 6px; }}
</style>
</head>
<body>
<header class="bar"><div class="bar-in"><a href="/en/"><img src="/images/logo-color.png" alt="Ishimon Zukan" width="150" height="32"></a><a class="ja" href="{jahref}" hreflang="ja" lang="ja">日本語</a></div></header>
<main class="wrap">
{body}
<nav class="foot"><a href="/en/">Home</a><a href="/game/?lang=en">Play</a><a href="/en/privacy.html">Privacy Policy</a><a href="/en/terms.html">Terms of Use</a></nav>
</main>
</body>
</html>
'''
