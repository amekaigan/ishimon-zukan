#!/usr/bin/env python3
"""IndexNow：本番で変わったページを、Bing などの検索エンジンにすぐ知らせる（2026年12月2日、運営者の依頼で追加）。

GitHub Pages で配信しているため Cloudflare の Crawler Hints が使えない。その代わりに、
本番に保存されるたびに .github/workflows/indexnow.yml がこのスクリプトを動かす。

- 知らせるのは sitemap.xml に載っているURLだけ（下書き・作業用のファイルは送らない）
- 鍵はリポジトリ直下の <32桁の英数字>.txt（中身はファイル名と同じ）。IndexNow の決まりで公開が必要
- 失敗しても本番の公開は止めない（記録を残すだけ）

使い方：python3 .github/scripts/indexnow.py <前の保存> <今の保存>
"""
import json, os, re, subprocess, sys, urllib.request

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout

def locs(xml):
    return set(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml or ""))

def main():
    before, after = (sys.argv[1:3] + ["", ""])[:2]
    host = open("CNAME").read().strip()
    keys = [f for f in os.listdir(".") if re.fullmatch(r"[0-9a-f]{32}\.txt", f) and open(f).read().strip() == f[:-4]]
    if not keys:
        print("鍵のファイルが見つからないので終わります"); return
    key = keys[0][:-4]
    site = f"https://{host}"
    now = locs(git("show", f"{after}:sitemap.xml"))
    if not before or set(before) == {"0"} or not git("cat-file", "-t", before).strip():
        before = git("rev-parse", f"{after}~1").strip()
    old = locs(git("show", f"{before}:sitemap.xml"))
    changed = [f for f in git("diff", "--name-only", before, after).split("\n") if f]
    urls = set(now - old)  # サイトマップに新しく載ったページ
    for f in changed:
        if f.endswith("index.html"):
            u = f"{site}/{f[:-len('index.html')]}"
        elif f.endswith(".html"):
            u = f"{site}/{f}"
        else:
            continue
        if u in now:
            urls.add(u)
    if not urls:
        print("知らせるページはありません"); return
    urls = sorted(urls)[:10000]
    if os.environ.get("INDEXNOW_DRY"):
        print(f"（試しの実行）送る予定 {len(urls)} 件"); [print(" -", u) for u in urls]; return
    body = json.dumps({"host": host, "key": key, "keyLocation": f"{site}/{key}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow に {len(urls)} 件を送りました（応答 {r.status}）")
    except urllib.error.HTTPError as e:
        print(f"IndexNow の応答 {e.code}：{e.read()[:300]!r}")
    except Exception as e:
        print(f"IndexNow に送れませんでした：{e}")
    for u in urls:
        print(" -", u)

if __name__ == "__main__":
    main()
