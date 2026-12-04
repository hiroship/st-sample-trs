#!/usr/bin/env python3
"""Cloudflare に上げる公開用ファイル一式を dist/ に作る。

使い方:
    python3 deploy/build.py total-reform-shonan.com

- production.html を index.html にし、privacy.html・sitemap.xml・robots.txt と、
  ページが使う画像だけを dist/ にまとめる（試作の v3〜v8 などは入れない）
- GitHub Pages の仮の URL を、指定したドメインの URL に書き換える
- dist.zip も作る（Cloudflare の画面にそのままアップロードできる）
"""
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OLD_BASE = "https://hiroship.github.io/st-sample-trs/"


def main() -> None:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", sys.argv[1]):
        sys.exit("使い方: python3 deploy/build.py <ドメイン>   例: python3 deploy/build.py total-reform-shonan.com")
    domain = sys.argv[1]
    base = f"https://{domain}/"

    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "images").mkdir(parents=True)

    def rewrite(text: str) -> str:
        # GitHub Pages の版だけを検索に載せないための noindex は、本番では外す
        text = re.sub(r'<meta name="robots" content="noindex[^"]*">[^\n]*\n', "", text)
        # Cloudflare は privacy.html を /privacy で出すので、URL もそちらにそろえる
        text = text.replace(OLD_BASE + "production.html", base)
        text = text.replace(OLD_BASE + "privacy.html", base + "privacy")
        text = text.replace(OLD_BASE, base)
        # ページどうしのリンク：production.html はトップ（/）になる
        text = re.sub(r'href="production\.html', 'href="/', text)
        text = text.replace('href="privacy.html"', 'href="/privacy"')
        return text

    pages = {"production.html": "index.html", "privacy.html": "privacy.html"}
    images = set()
    for src, dst in pages.items():
        text = rewrite((ROOT / src).read_text(encoding="utf-8"))
        if "hiroship.github.io" in text:
            sys.exit(f"{src} に仮の URL が残っています")
        if "noindex" in text:
            sys.exit(f"{src} に noindex が残っています（本番が検索に載らなくなる）")
        (DIST / dst).write_text(text, encoding="utf-8")
        images |= set(re.findall(r'images/[\w.-]+\.(?:jpe?g|png|svg|webp|gif)', text))

    # 404 ページ：ないURLでトップの中身が返る（ソフト404）のを防ぐ
    shutil.copy2(Path(__file__).resolve().parent / "404.html", DIST / "404.html")
    images.add("images/logo.jpg")

    for img in sorted(images):
        shutil.copy2(ROOT / img, DIST / img)

    today = date.today().isoformat()
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{base}</loc><lastmod>{today}</lastmod></url>\n"
        f"  <url><loc>{base}privacy</loc><lastmod>{today}</lastmod></url>\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8")

    # 古いURLで来た人をトップへ送る
    (DIST / "_redirects").write_text("/production.html / 301\n/production / 301\n", encoding="utf-8")
    # 安全のための見出しと、画像を長めにキャッシュする設定
    (DIST / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "/images/*\n"
        "  Cache-Control: public, max-age=2592000\n",
        encoding="utf-8",
    )

    zip_path = shutil.make_archive(str(ROOT / "dist"), "zip", DIST)
    files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    size = sum((DIST / f).stat().st_size for f in files)
    print(f"{domain} 用に {len(files)} ファイル（{size / 1024 / 1024:.1f} MB）を dist/ に作りました")
    for f in files:
        print("  " + f)
    print(f"zip: {zip_path}")


if __name__ == "__main__":
    main()
