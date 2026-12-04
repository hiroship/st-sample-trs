# Cloudflare への公開手順

トータルリフォーム湘南のサイト（`production.html`）を、独自ドメインで Cloudflare に公開する手順です。

## 0. 先に決めること

- **名義：** Cloudflare のアカウントとドメインは、**先方（トータルリフォーム湘南）の名義・先方のクレジットカード**で作る。
  ドメインは会社の持ち物なので、制作側のアカウントには置かない。作業はメンバー招待で手伝う。
- **ドメイン名：** 例 `total-reform-shonan.com`。`.jp` は Cloudflare では取れない。

## 1. アカウントとドメイン（先方の作業）

1. <https://dash.cloudflare.com/sign-up> でアカウントを作る（メールアドレスは `total.reform.shonan.sales@gmail.com` など先方のもの）。
2. 左のメニューの **Domain Registration → Register Domains** で、ドメイン名を検索して取る。
   - 料金は `.com` で年 US$10.46 前後（取得・更新とも同じ）。
   - 自動更新をオンにしておく（更新忘れでドメインを失うのを防ぐ）。
3. 制作側が作業できるよう、**Manage Account → Members** から制作側のメールアドレスを招待する。

## 2. 公開用ファイルを作る（制作側の作業）

取ったドメイン名を入れて実行する。

```bash
python3 deploy/build.py total-reform-shonan.com
```

- `dist/` と `dist.zip` ができる。
- `production.html` は `index.html` になり、試作の版（v3〜v8 など）は入らない。
- canonical・OGP・構造化データ・サイトマップの URL は、新しいドメインに書き換わる。
- `robots.txt`、古い URL からの転送（`_redirects`）、安全のための設定（`_headers`）も入る。

## 3. Cloudflare に上げる

1. **Workers & Pages → Create → Pages → Upload assets（Drag and drop）** を選ぶ。
   （画面の名前は Cloudflare の更新で変わることがある）
2. プロジェクト名を `total-reform-shonan` などにする。
3. `dist` フォルダ（または `dist.zip`）をドラッグして、**Deploy** を押す。
4. `https://<プロジェクト名>.pages.dev` で表示を確かめる。

内容を直したときは、もう一度 2 でファイルを作り、同じプロジェクトの **Create deployment** から上げ直す。

## 4. 独自ドメインをつなぐ

1. プロジェクトの **Custom domains → Set up a custom domain** で、取ったドメイン（例 `total-reform-shonan.com`）を入れる。
2. `www.total-reform-shonan.com` も追加し、ドメインの **Rules → Redirect Rules** で `www` なしへ転送する（URL を1つにそろえる）。
3. 数分で `https://` 付きで開けるようになる（証明書は自動）。

## 5. メールの転送（任意）

1. ドメインの **Email → Email Routing** を開き、案内どおりに設定する。
2. `info@total-reform-shonan.com` → `total.reform.shonan.sales@gmail.com` に転送する。
3. 転送だけで、`info@` 名義で送るにはGmail側で別の設定が要る。

## 6. 公開後にやること

- [ ] 問い合わせフォームの `ACCESS_KEY`（`production.html` の中）に Web3Forms のキーを入れ、もう一度 2〜3 をやる。テスト送信が届くか確かめる。
- [x] Google Search Console にドメインを登録し、`https://<ドメイン>/sitemap.xml` を送る（2026-12-05、DNS の TXT レコードで確認。このレコードは消さない）。
- [ ] LINE などで URL を送り、写真とタイトルのプレビューが出るか確かめる。
- [ ] Googleビジネスプロフィールのウェブサイト欄に、新しい URL を入れる。
- [ ] Instagram のプロフィールのリンクを、新しい URL にする。
- [x] GitHub Pages の `production.html`・`privacy.html` には noindex を入れてある（同じ内容が2か所にあると検索で不利）。`build.py` が本番用からは外す。
