![IPCrazy Proxy Examples — Production HTTP(S) & SOCKS5 Starters](assets/banner.png)

**Language:** [English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Русский](README.ru.md)

# IPCrazy Proxy Examples

[![IPCrazy](https://img.shields.io/badge/IPCrazy-ipcrazy.com-2563eb?style=flat-square)](https://ipcrazy.com)
[![Docs](https://img.shields.io/badge/Docs-docs.ipcrazy.com-0f172a?style=flat-square)](https://docs.ipcrazy.com)
[![Web Tools](https://img.shields.io/badge/Tools-ipcrazy.com/tools-0284c7?style=flat-square)](https://ipcrazy.com/tools)
[![X @IPCrazy_com](https://img.shields.io/badge/X-@IPCrazy__com-000000?style=flat-square&logo=x)](https://x.com/IPCrazy_com)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](./LICENSE)

Production-ready integration starters for **[IPCrazy](https://ipcrazy.com)** dynamic residential and static ISP proxies across **cURL**, **Python (`requests`, `httpx`, `Scrapy`)**, **Node.js (`undici`)**, and **Playwright**.

---

## Repository Structure

```text
ipcrazy-proxy-examples/
├── assets/
│   └── banner.png                    # Repository hero banner
├── .env.example                      # Environment variable template (never commit real credentials)
├── curl/
│   └── verify-gateways.sh            # Dual-protocol connectivity & TTFB timing checks
├── python/
│   ├── requirements.txt              # requests, PySocks, httpx[socks], scrapy, python-dotenv
│   ├── dynamic_residential_httpx.py  # Async httpx concurrent rotation & p50 latency benchmark
│   ├── static_isp_requests.py        # Safe URL-encoded socks5h:// Static ISP check & 407 guard
│   └── scrapy_spider.py              # Polite Scrapy spider with per-request Static ISP routing
├── nodejs/
│   ├── package.json                  # undici, playwright, dotenv (ESM)
│   └── undici_proxy.mjs              # High-throughput Node.js Undici ProxyAgent example
└── playwright/
    └── browser_profile.mjs           # Isolated Playwright Chromium context with asset blocking
```

---

## Environment Setup

### 1. Create `.env` from `.env.example`

Copy the template and fill in your credentials from the [IPCrazy Customer Console](https://ipcrazy.com/dashboard):

```bash
cp .env.example .env
```

```dotenv
# Dynamic Residential gateway (gate.ipcrazy.com:2000)
IPCRAZY_DYNAMIC_USER=your_dynamic_username
IPCRAZY_DYNAMIC_PASS=your_dynamic_password

# Static ISP gateway (static.ipcrazy.com:6616)
IPCRAZY_STATIC_USER=your_static_username
IPCRAZY_STATIC_PASS=your_static_password
```

> Never commit `.env` to version control. `.gitignore` already excludes `.env`.

### 2. White-Label Gateways

IPCrazy converges all five proxy tiers onto two standard white-label gateways — no proprietary client or SDK lock-in required:

| Product Line | Gateway Endpoint | Supported Protocols | Documentation |
| --- | --- | --- | --- |
| [Dynamic Residential (By GB)](https://ipcrazy.com/products/residential-proxies) & [Unlimited Residential](https://ipcrazy.com/products/unlimited-residential-proxies) | `gate.ipcrazy.com:2000` | HTTP(S) & SOCKS5 (`socks5h://`) | [Dynamic IP Docs](https://docs.ipcrazy.com) |
| [Standard Static ISP](https://ipcrazy.com/products/static-isp-proxies), [Native Static ISP](https://ipcrazy.com/products/static-native-proxies) & [Carrier Native ISP](https://ipcrazy.com/products/carrier-native-proxies) | `static.ipcrazy.com:6616` | HTTP(S) & SOCKS5 (`socks5h://`) | [Static ISP Docs](https://docs.ipcrazy.com) |

### 3. Prefer `socks5h://` for Remote DNS Resolution

When connecting over SOCKS5, always use **`socks5h://`** rather than `socks5://`. The `h` instructs the client to send the target hostname through the proxy so DNS resolution executes on the remote exit instead of leaking local ISP DNS queries.

### 4. Geo-Targeting & Sticky Session Syntax (Dynamic Residential)

On `gate.ipcrazy.com:2000`, append routing parameters directly to your dynamic username without changing the gateway host or port:

- **Country-targeted rotating IP**: `<username>-region-us`
- **Country-targeted sticky session (e.g. 10 minutes)**: `<username>-region-us-time-10`

```bash
curl -sS --max-time 20 \
  --proxy "socks5h://gate.ipcrazy.com:2000" \
  --proxy-user "${IPCRAZY_DYNAMIC_USER}-region-us-time-10:${IPCRAZY_DYNAMIC_PASS}" \
  "https://ipcrazy.com/api/v1/ip"
```

See [docs.ipcrazy.com](https://docs.ipcrazy.com) for the full list of supported region codes and session duration options.

---

## Step-by-Step Usage Guide

### cURL (`curl/verify-gateways.sh`)

Tests `socks5h://` and `http://` connectivity and prints DNS, connect, TLS, TTFB, and total request timings against `https://ipcrazy.com/api/v1/ip`.

```bash
# Option A: Load variables from .env
set -a && source .env && set +a
bash curl/verify-gateways.sh

# Option B: Export inline
export IPCRAZY_DYNAMIC_USER="your_dynamic_username"
export IPCRAZY_DYNAMIC_PASS="your_dynamic_password"
export IPCRAZY_STATIC_USER="your_static_username"
export IPCRAZY_STATIC_PASS="your_static_password"
bash curl/verify-gateways.sh
```

### Python (`requests`, `httpx`, `Scrapy`)

Create an isolated virtual environment and install dependencies from `python/requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r python/requirements.txt
```

Run each example from the repository root (so `python-dotenv` automatically loads `.env`):

```bash
# 1. Async httpx: 5 concurrent Dynamic Residential probes + unique exit & p50 latency summary
python python/dynamic_residential_httpx.py

# 2. requests + PySocks: 3 Static ISP probes over socks5h:// with pinned-IP & HTTP 407 guard
python python/static_isp_requests.py

# 3. Scrapy: Polite spider routing per-request Static ISP traffic (DOWNLOAD_DELAY=1.5)
scrapy runspider python/scrapy_spider.py
```

### Node.js (`nodejs/undici_proxy.mjs`)

Install Node.js dependencies (`undici`, `playwright`, `dotenv`) inside `nodejs/`:

```bash
cd nodejs
npm install
DOTENV_CONFIG_PATH=../.env node undici_proxy.mjs
```

> On Windows PowerShell: `$env:DOTENV_CONFIG_PATH="../.env"; node undici_proxy.mjs`

### Playwright (`playwright/browser_profile.mjs`)

Install Chromium once, then launch an isolated browser context routed through your proxy. The script automatically uses `IPCRAZY_STATIC_*` when configured (falling back to `IPCRAZY_DYNAMIC_*`) and aborts `image`, `media`, and `font` requests to reduce pay-by-GB bandwidth by 60–80%:

```bash
cd nodejs
npx playwright install chromium
DOTENV_CONFIG_PATH=../.env node ../playwright/browser_profile.mjs
```

---

## Production Best Practices

1. **Reuse connections & close resources cleanly**: Reuse `requests.Session()`, `httpx.AsyncClient()`, or a shared `undici` `ProxyAgent` across requests to avoid redundant TLS handshakes, and always close dispatchers/browsers in `finally` blocks (`await dispatcher.close()`, `await browser.close()`).
2. **Set explicit timeouts, retries & polite concurrency**: Always bound request latency (`--max-time 20`, `timeout=20.0`), apply exponential backoff on transient `5xx`/network errors, and cap per-domain concurrency (`DOWNLOAD_DELAY`, `CONCURRENT_REQUESTS_PER_DOMAIN`).
3. **Percent-encode & redact credentials**: Always wrap credentials with `urllib.parse.quote(val, safe="")` (Python) or `encodeURIComponent()` (Node.js) in case passwords contain `@`, `:`, `%`, or `#`. Never log full proxy URLs containing `user:pass`.
4. **Run a pre-flight check with `proxy-doctor`**: Before wiring new exits into CI or production scrapers, audit liveness, `p50`/`p95` latency, exit ASN/ISP purity, and DNS leak risks using [`proxy-doctor`](https://github.com/ipcrazy-com/proxy-doctor):

```bash
# Zero-install via npx (Node.js 18+)
npx @ipcrazy/proxy-doctor "socks5h://${IPCRAZY_STATIC_USER}:${IPCRAZY_STATIC_PASS}@static.ipcrazy.com:6616"

# Or install via PyPI and benchmark 5 dynamic rotation rounds
pip install ipcrazy-proxy-doctor
proxy-doctor "socks5h://${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}@gate.ipcrazy.com:2000" --rounds 5
```

You can also inspect exit hygiene in the browser with IPCrazy's 12 free diagnostic utilities at **[ipcrazy.com/tools](https://ipcrazy.com/tools)** (IP Lookup & ASN Check, IP Blacklist Check, Proxy Checker, DNS Leak Test, and WebRTC Leak Test).

---

## Troubleshooting

| Symptom | Root Cause | Fix |
| --- | --- | --- |
| `HTTP 407 Proxy Authentication Required` | Wrong username/password, unescaped special characters, mismatched gateway port, or expired lease/balance. | Verify `IPCRAZY_DYNAMIC_*` is sent to `gate.ipcrazy.com:2000` and `IPCRAZY_STATIC_*` to `static.ipcrazy.com:6616`. Percent-encode special characters (`@`, `:`, `%`) and check active status in [ipcrazy.com/dashboard](https://ipcrazy.com/dashboard). |
| Local ISP DNS appears in DNS leak tests | Client used `socks5://` instead of `socks5h://`, causing hostnames to resolve locally before tunneling. | Switch the scheme to `socks5h://` (ensure `PySocks` / `httpx[socks]` is installed in Python). |
| `Set IPCRAZY_* in .env first` when running Node.js / Playwright | `dotenv/config` looks for `.env` in the current working directory (`nodejs/`), whereas `.env` lives in the repository root. | Pass `DOTENV_CONFIG_PATH=../.env` when running from `nodejs/`, or export the variables in your shell. |
| Timeout on first Playwright run | Chromium binary not downloaded yet or slow target assets. | Run `npx playwright install chromium` inside `nodejs/` and keep asset blocking enabled for `image`/`media`/`font`. |

---

## Official Resources

- **Website & Pricing**: [https://ipcrazy.com](https://ipcrazy.com) · [Pricing](https://ipcrazy.com/pricing)
- **Official Chrome Extension (Manifest V3)**: [Install IPCrazy Proxy on Chrome Web Store](https://chromewebstore.google.com/detail/ipcrazy-proxy/gconplafmabijincjjiocmlkbgilenoh) ([Overview](https://ipcrazy.com/chrome-extension) · [GitHub](https://github.com/ipcrazy-com/ipcrazy-proxy-extension)) — 1-click HTTP/HTTPS/SOCKS5 switching, auto 407 auth, smart paste & live exit IP check
- **Full Documentation**: [https://docs.ipcrazy.com](https://docs.ipcrazy.com)
- **Free IP & Proxy Tools**: [https://ipcrazy.com/tools](https://ipcrazy.com/tools)
- **X (Twitter)**: [https://x.com/IPCrazy_com](https://x.com/IPCrazy_com)
- **Support**: `hi@ipcrazy.com`
