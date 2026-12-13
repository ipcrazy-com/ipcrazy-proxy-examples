# IPCrazy Proxy Examples

[![IPCrazy](https://img.shields.io/badge/IPCrazy-ipcrazy.com-2563eb?style=flat-square)](https://ipcrazy.com)
[![Docs](https://img.shields.io/badge/Docs-docs.ipcrazy.com-0f172a?style=flat-square)](https://docs.ipcrazy.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](./LICENSE)

Production-ready integration examples for **[IPCrazy](https://ipcrazy.com)** dynamic residential and static ISP proxies across **cURL**, **Python (`requests`, `httpx`, `Scrapy`)**, **Node.js (`undici`)**, and **Playwright**.

## White-Label Gateways

IPCrazy converges all five proxy tiers onto two standard white-label gateways — no proprietary client or SDK lock-in required:

| Product Line | Gateway Endpoint | Supported Protocols | Documentation |
| --- | --- | --- | --- |
| [Dynamic Residential (By GB)](https://ipcrazy.com/products/residential-proxies) & [Unlimited Residential](https://ipcrazy.com/products/unlimited-residential-proxies) | `gate.ipcrazy.com:2000` | HTTP(S) & SOCKS5 (`socks5h://`) | [Dynamic IP Docs](https://docs.ipcrazy.com) |
| [Standard Static ISP](https://ipcrazy.com/products/static-isp-proxies), [Native Static ISP](https://ipcrazy.com/products/static-native-proxies) & [Carrier Native ISP](https://ipcrazy.com/products/carrier-native-proxies) | `static.ipcrazy.com:6616` | HTTP(S) & SOCKS5 (`socks5h://`) | [Static ISP Docs](https://docs.ipcrazy.com) |

> Always prefer `socks5h://` over `socks5://` when using SOCKS5 so DNS resolution runs remotely through the proxy exit rather than leaking local ISP DNS queries.

## Repository Structure

```text
ipcrazy-proxy-examples/
├── .env.example                      # Environment variable template (never commit real credentials)
├── curl/
│   └── verify-gateways.sh            # Dual-protocol connectivity & TTFB timing checks
├── python/
│   ├── requirements.txt              # requests, httpx[socks], PySocks, scrapy, python-dotenv
│   ├── dynamic_residential_httpx.py  # Async httpx concurrent rotation & latency benchmark
│   ├── static_isp_requests.py        # Safe URL-encoded SOCKS5h static ISP verification & 407 guard
│   └── scrapy_spider.py              # Polite Scrapy spider with per-request static ISP routing
├── nodejs/
│   ├── package.json                  # undici, playwright, dotenv
│   └── undici_proxy.mjs              # High-throughput Node.js Undici ProxyAgent example
└── playwright/
    └── browser_profile.mjs           # Isolated Playwright context with proxy auth & asset blocking
```

## Quickstart

1. **Copy the environment template** and paste your credentials from the [IPCrazy Customer Console](https://ipcrazy.com/dashboard):

```bash
cp .env.example .env
```

2. **Run a cURL verification check**:

```bash
export IPCRAZY_DYNAMIC_USER="your_dynamic_user"
export IPCRAZY_DYNAMIC_PASS="your_dynamic_pass"
bash curl/verify-gateways.sh
```

3. **Run Python examples**:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r python/requirements.txt

python python/dynamic_residential_httpx.py
python python/static_isp_requests.py
```

4. **Run Node.js / Playwright examples**:

```bash
cd nodejs
npm install
node undici_proxy.mjs

# Optional: install Chromium once for Playwright
npx playwright install chromium
node ../playwright/browser_profile.mjs
```

## Pre-Production IP Audit Tools (Free)

Before attaching a new static ISP exit or dynamic workflow to production targets, verify exit hygiene with IPCrazy's 12 free tools at **[ipcrazy.com/tools](https://ipcrazy.com/tools)**:

- [IP Lookup & ASN Check](https://ipcrazy.com/tools/ip-lookup)
- [IP Blacklist Check](https://ipcrazy.com/tools/ip-blacklist-check)
- [Proxy Connectivity & Speed Checker](https://ipcrazy.com/tools/proxy-checker)
- [DNS Leak Test](https://ipcrazy.com/tools/dns-leak-test) & [WebRTC Leak Test](https://ipcrazy.com/tools/webrtc-leak-test)

## Official Resources

- **Website & Pricing**: [https://ipcrazy.com/pricing](https://ipcrazy.com/pricing)
- **Full Documentation (8 Languages)**: [https://docs.ipcrazy.com](https://docs.ipcrazy.com)
- **Engineering Blog**: [https://ipcrazy.com/blog](https://ipcrazy.com/blog)
- **Support**: `hi@ipcrazy.com`
