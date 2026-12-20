![IPCrazy プロキシ実装サンプル — 本番対応 HTTP(S) & SOCKS5 スターター集](assets/banner.png)

**Language:** [English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Русский](README.ru.md)

# IPCrazy Proxy Examples（プロキシ実装サンプル）

[![IPCrazy](https://img.shields.io/badge/IPCrazy-ipcrazy.com-2563eb?style=flat-square)](https://ipcrazy.com)
[![Docs](https://img.shields.io/badge/Docs-docs.ipcrazy.com-0f172a?style=flat-square)](https://docs.ipcrazy.com)
[![Web Tools](https://img.shields.io/badge/Tools-ipcrazy.com/tools-0284c7?style=flat-square)](https://ipcrazy.com/tools)
[![X @IPCrazy_com](https://img.shields.io/badge/X-@IPCrazy__com-000000?style=flat-square&logo=x)](https://x.com/IPCrazy_com)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](./LICENSE)

**[IPCrazy](https://ipcrazy.com)** のダイナミックレジデンシャルプロキシおよび静的 ISP プロキシを本番環境へ組み込むための実用スターター集です。**cURL**、**Python（`requests`・`httpx`・`Scrapy`）**、**Node.js（`undici`）**、**Playwright** に対応しています。

---

## リポジトリ構成

```text
ipcrazy-proxy-examples/
├── assets/
│   └── banner.png                    # リポジトリのヒーローバナー画像
├── .env.example                      # 環境変数テンプレート（認証情報はコミット禁止）
├── curl/
│   └── verify-gateways.sh            # HTTP(S)/SOCKS5h 疎通確認と TTFB レイテンシ計測
├── python/
│   ├── requirements.txt              # requests, PySocks, httpx[socks], scrapy, python-dotenv
│   ├── dynamic_residential_httpx.py  # 非同期 httpx による並列ローテーション & p50 レイテンシ計測
│   ├── static_isp_requests.py        # URL エンコード対応 socks5h:// 静的 ISP 検証 & 407 ガード
│   └── scrapy_spider.py              # リクエスト単位で静的 ISP をルーティングする Scrapy スパイダー
├── nodejs/
│   ├── package.json                  # undici, playwright, dotenv（ESM）
│   └── undici_proxy.mjs              # 高スループット Node.js Undici ProxyAgent サンプル
└── playwright/
    └── browser_profile.mjs           # 分離された Playwright Chromium コンテキスト & アセット遮断
```

---

## 環境セットアップ

### 1. `.env.example` から `.env` を作成

テンプレートをコピーし、[IPCrazy コンソール](https://ipcrazy.com/dashboard)で発行した認証情報を設定します。

```bash
cp .env.example .env
```

```dotenv
# ダイナミックレジデンシャルゲートウェイ（gate.ipcrazy.com:2000）
IPCRAZY_DYNAMIC_USER=your_dynamic_username
IPCRAZY_DYNAMIC_PASS=your_dynamic_password

# 静的 ISP ゲートウェイ（static.ipcrazy.com:6616）
IPCRAZY_STATIC_USER=your_static_username
IPCRAZY_STATIC_PASS=your_static_password
```

> `.env` は絶対にバージョン管理へコミットしないでください（`.gitignore` に登録済みです）。

### 2. ホワイトラベル・ゲートウェイ一覧

IPCrazy は 5 つのプロキシプランすべてを 2 つの標準ゲートウェイへ集約しており、専用クライアントや独自 SDK は不要です。

| 製品ライン | ゲートウェイエンドポイント | 対応プロトコル | ドキュメント |
| --- | --- | --- | --- |
| [ダイナミックレジデンシャル（従量 GB）](https://ipcrazy.com/products/residential-proxies) & [無制限レジデンシャル](https://ipcrazy.com/products/unlimited-residential-proxies) | `gate.ipcrazy.com:2000` | HTTP(S) & SOCKS5（`socks5h://`） | [動的 IP ドキュメント](https://docs.ipcrazy.com) |
| [標準静的 ISP](https://ipcrazy.com/products/static-isp-proxies)・[ネイティブ静的 ISP](https://ipcrazy.com/products/static-native-proxies)・[キャリアネイティブ ISP](https://ipcrazy.com/products/carrier-native-proxies) | `static.ipcrazy.com:6616` | HTTP(S) & SOCKS5（`socks5h://`） | [静的 ISP ドキュメント](https://docs.ipcrazy.com) |

### 3. リモート DNS 解決のため `socks5h://` を推奨

SOCKS5 接続時は `socks5://` ではなく必ず **`socks5h://`** を使用してください。末尾の `h` により、宛先ホスト名の DNS 解決がプロキシ出口側で実行され、ローカル ISP の DNS クエリ漏洩を防げます。

### 4. 国指定・スティッキーセッション構文（ダイナミックレジデンシャル）

`gate.ipcrazy.com:2000` ではホストやポートを変更せず、ユーザー名にパラメータを付与するだけで地域指定やセッション固定が可能です。

- **国指定ローテーション IP**：`<username>-region-us`
- **国指定スティッキーセッション（例：10 分間固定）**：`<username>-region-us-time-10`

```bash
curl -sS --max-time 20 \
  --proxy "socks5h://gate.ipcrazy.com:2000" \
  --proxy-user "${IPCRAZY_DYNAMIC_USER}-region-us-time-10:${IPCRAZY_DYNAMIC_PASS}" \
  "https://ipcrazy.com/api/v1/ip"
```

利用可能な地域コードやセッション指定の詳細については [docs.ipcrazy.com](https://docs.ipcrazy.com) を参照してください。

---

## スタック別 実行ガイド

### cURL（`curl/verify-gateways.sh`）

`socks5h://` と `http://` の両プロトコルで `https://ipcrazy.com/api/v1/ip` へ接続し、DNS・接続・TLS・TTFB・合計時間を計測します。

```bash
# 方法 A: .env を読み込んで実行
set -a && source .env && set +a
bash curl/verify-gateways.sh

# 方法 B: 環境変数を直接エクスポート
export IPCRAZY_DYNAMIC_USER="your_dynamic_username"
export IPCRAZY_DYNAMIC_PASS="your_dynamic_password"
export IPCRAZY_STATIC_USER="your_static_username"
export IPCRAZY_STATIC_PASS="your_static_password"
bash curl/verify-gateways.sh
```

### Python（`requests`・`httpx`・`Scrapy`）

仮想環境を作成し、`python/requirements.txt` の依存パッケージをインストールします。

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r python/requirements.txt
```

`python-dotenv` が `.env` を自動読み込みできるよう、リポジトリのルートディレクトリから各スクリプトを実行します。

```bash
# 1. 非同期 httpx: 5 並列でダイナミックレジデンシャルを計測し、ユニーク出口数と p50 レイテンシを表示
python python/dynamic_residential_httpx.py

# 2. requests + PySocks: socks5h:// 経由で静的 ISP を 3 回検証（固定 IP 確認・HTTP 407 ガード付き）
python python/static_isp_requests.py

# 3. Scrapy: リクエストごとに静的 ISP プロキシを設定して礼儀正しくクロール（DOWNLOAD_DELAY=1.5）
scrapy runspider python/scrapy_spider.py
```

### Node.js（`nodejs/undici_proxy.mjs`）

`nodejs/` ディレクトリで依存関係（`undici`、`playwright`、`dotenv`）をインストールして実行します。

```bash
cd nodejs
npm install
DOTENV_CONFIG_PATH=../.env node undici_proxy.mjs
```

> Windows PowerShell の場合：`$env:DOTENV_CONFIG_PATH="../.env"; node undici_proxy.mjs`

### Playwright（`playwright/browser_profile.mjs`）

初回のみ Chromium をインストールし、プロキシ認証付きの独立したブラウザコンテキストを起動します。`IPCRAZY_STATIC_*` が設定されていれば静的 ISP を優先し（未設定時は `IPCRAZY_DYNAMIC_*` へフォールバック）、`image`・`media`・`font` を遮断することで従量課金時の帯域消費を 60〜80% 削減します。

```bash
cd nodejs
npx playwright install chromium
DOTENV_CONFIG_PATH=../.env node ../playwright/browser_profile.mjs
```

---

## 本番運用のベストプラクティス

1. **コネクションプール再利用と確実なクローズ**：`requests.Session()`、`httpx.AsyncClient()`、`undici` の `ProxyAgent` を複数リクエストで再利用し、不要な TLS ハンドシェイクを抑えます。終了時は `finally` ブロックで必ずリソースを解放してください（`await dispatcher.close()`、`await browser.close()`）。
2. **明示的なタイムアウト・リトライ・並列数制御**：すべてのリクエストに上限時間（`--max-time 20`、`timeout=20.0`）を設定し、一時的な `5xx` や通信エラーには指数バックオフを適用します。ドメイン単位の並列数（`DOWNLOAD_DELAY`・`CONCURRENT_REQUESTS_PER_DOMAIN`）も適切に制限してください。
3. **認証情報のパーセントエンコードとログ秘匿**：パスワードに `@`・`:`・`%`・`#` が含まれる場合に備え、必ず `urllib.parse.quote(val, safe="")`（Python）または `encodeURIComponent()`（Node.js）でエンコードし、`user:pass` を含む URL をログへ出力しないようにします。
4. **`proxy-doctor` による事前ヘルスチェック**：CI や本番クローラーへ組み込む前に、[`proxy-doctor`](https://github.com/ipcrazy-com/proxy-doctor) で疎通・`p50`/`p95` レイテンシ・出口 ASN/ISP 属性・DNS リーク警告を事前診断できます。

```bash
# npx でインストール不要実行（Node.js 18+）
npx @ipcrazy/proxy-doctor "socks5h://${IPCRAZY_STATIC_USER}:${IPCRAZY_STATIC_PASS}@static.ipcrazy.com:6616"

# または PyPI から導入し、動的出口のローテーションを 5 ラウンド計測
pip install ipcrazy-proxy-doctor
proxy-doctor "socks5h://${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}@gate.ipcrazy.com:2000" --rounds 5
```

ブラウザ側での検証には、**[ipcrazy.com/tools](https://ipcrazy.com/tools)** で提供している 12 種類の無料診断ツール（IP/ASN チェック、ブラックリスト検査、プロキシ速度チェック、DNS リークテスト、WebRTC リークテスト）もご活用ください。

---

## トラブルシューティング

| 症状 | 主な原因 | 対処法 |
| --- | --- | --- |
| `HTTP 407 Proxy Authentication Required` | 認証情報の誤り、特殊文字の未エンコード、ゲートウェイの取り違え、または残高・契約期限切れ。 | 動的認証は `gate.ipcrazy.com:2000`、静的認証は `static.ipcrazy.com:6616` へ送信しているか確認し、`@`・`:`・`%` を URL エンコードした上で [ipcrazy.com/dashboard](https://ipcrazy.com/dashboard) のステータスを確認してください。 |
| DNS リークテストでローカル ISP の DNS が検出される | `socks5h://` ではなく `socks5://` を指定しており、クライアント側で名前解決されている。 | スキームを `socks5h://` に変更してください（Python では `PySocks` / `httpx[socks]` の導入が必要です）。 |
| Node.js / Playwright 実行時に `IPCRAZY_*` 未設定エラーが出る | `dotenv/config` はカレントディレクトリ（`nodejs/`）の `.env` を参照するため、リポジトリ直下の `.env` が読み込まれない。 | `nodejs/` から実行する際は `DOTENV_CONFIG_PATH=../.env` を指定するか、シェル側で環境変数をエクスポートしてください。 |
| Playwright 初回実行時に起動失敗またはタイムアウトする | Chromium バイナリが未導入、または重いメディア資産の読み込みで遅延している。 | `nodejs/` 内で `npx playwright install chromium` を実行し、`image`/`media`/`font` の遮断設定を有効のまま維持してください。 |

---

## 公式リソース

- **公式サイト・料金プラン**：[https://ipcrazy.com](https://ipcrazy.com) · [料金プラン](https://ipcrazy.com/pricing)
- **開発者ドキュメント**：[https://docs.ipcrazy.com](https://docs.ipcrazy.com)
- **無料 IP・プロキシ診断ツール**：[https://ipcrazy.com/tools](https://ipcrazy.com/tools)
- **公式 X（Twitter）**：[https://x.com/IPCrazy_com](https://x.com/IPCrazy_com)
- **サポート窓口**：`hi@ipcrazy.com`
