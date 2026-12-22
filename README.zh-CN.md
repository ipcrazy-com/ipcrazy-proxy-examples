![IPCrazy 代理集成示例 — 生产级 HTTP(S) 与 SOCKS5 接入模板](assets/banner.png)

**Language:** [English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Русский](README.ru.md)

# IPCrazy 代理集成示例（Proxy Examples）

[![IPCrazy](https://img.shields.io/badge/IPCrazy-ipcrazy.com-2563eb?style=flat-square)](https://ipcrazy.com)
[![Docs](https://img.shields.io/badge/Docs-docs.ipcrazy.com-0f172a?style=flat-square)](https://docs.ipcrazy.com)
[![Web Tools](https://img.shields.io/badge/Tools-ipcrazy.com/tools-0284c7?style=flat-square)](https://ipcrazy.com/tools)
[![X @IPCrazy_com](https://img.shields.io/badge/X-@IPCrazy__com-000000?style=flat-square&logo=x)](https://x.com/IPCrazy_com)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](./LICENSE)

面向生产环境的 **[IPCrazy](https://ipcrazy.com)** 动态住宅代理与静态 ISP 代理接入示例，覆盖 **cURL**、**Python（`requests`、`httpx`、`Scrapy`）**、**Node.js（`undici`）** 与 **Playwright**。

---

## 仓库目录结构

```text
ipcrazy-proxy-examples/
├── assets/
│   └── banner.png                    # 仓库顶部横幅图
├── .env.example                      # 环境变量模板（切勿提交真实凭证）
├── curl/
│   └── verify-gateways.sh            # 双协议连通性与 TTFB 耗时检测脚本
├── python/
│   ├── requirements.txt              # requests、PySocks、httpx[socks]、scrapy、python-dotenv
│   ├── dynamic_residential_httpx.py  # 异步 httpx 并发轮换与 p50 延迟基准测试
│   ├── static_isp_requests.py        # URL 编码安全的 socks5h:// 静态 ISP 校验与 407 诊断
│   └── scrapy_spider.py              # 按请求路由静态 ISP 代理的礼貌型 Scrapy 爬虫
├── nodejs/
│   ├── package.json                  # undici、playwright、dotenv（ESM）
│   └── undici_proxy.mjs              # 高吞吐 Node.js Undici ProxyAgent 示例
└── playwright/
    └── browser_profile.mjs           # 独立 Playwright Chromium 上下文与资源拦截省流示例
```

---

## 环境配置

### 1. 从 `.env.example` 创建 `.env`

复制模板文件，并填入你在 [IPCrazy 控制台](https://ipcrazy.com/dashboard) 获取的代理凭证：

```bash
cp .env.example .env
```

```dotenv
# 动态住宅代理网关（gate.ipcrazy.com:2000）
IPCRAZY_DYNAMIC_USER=your_dynamic_username
IPCRAZY_DYNAMIC_PASS=your_dynamic_password

# 静态 ISP 代理网关（static.ipcrazy.com:6616）
IPCRAZY_STATIC_USER=your_static_username
IPCRAZY_STATIC_PASS=your_static_password
```

> 切勿将 `.env` 提交到版本库，`.gitignore` 已默认忽略该文件。

### 2. 白标标准网关

IPCrazy 将全部五档代理产品收敛至两个标准白标网关，无需安装专有客户端或绑定私有 SDK：

| 产品线 | 网关地址 | 支持协议 | 官方文档 |
| --- | --- | --- | --- |
| [动态住宅代理（按 GB）](https://ipcrazy.com/products/residential-proxies) & [不限量动态住宅](https://ipcrazy.com/products/unlimited-residential-proxies) | `gate.ipcrazy.com:2000` | HTTP(S) & SOCKS5（`socks5h://`） | [动态代理文档](https://docs.ipcrazy.com) |
| [标准静态 ISP](https://ipcrazy.com/products/static-isp-proxies)、[原生静态 ISP](https://ipcrazy.com/products/static-native-proxies) & [运营商原生静态 ISP](https://ipcrazy.com/products/carrier-native-proxies) | `static.ipcrazy.com:6616` | HTTP(S) & SOCKS5（`socks5h://`） | [静态 ISP 文档](https://docs.ipcrazy.com) |

### 3. 优先使用 `socks5h://` 防止本地 DNS 泄漏

使用 SOCKS5 协议时，请始终优先使用 **`socks5h://`** 而非 `socks5://`。后缀 `h` 表示将目标域名交由远端代理出口解析，避免客户端在本地发起 DNS 查询导致本地运营商 DNS 暴露。

### 4. 地区定向与粘性会话语法（动态住宅）

连接 `gate.ipcrazy.com:2000` 时，无需更改网关域名或端口，只需在动态用户名后追加参数即可控制地区与会话保持时长：

- **指定国家轮换出口**：`<username>-region-us`
- **指定国家粘性会话（例如保持 10 分钟）**：`<username>-region-us-time-10`

```bash
curl -sS --max-time 20 \
  --proxy "socks5h://gate.ipcrazy.com:2000" \
  --proxy-user "${IPCRAZY_DYNAMIC_USER}-region-us-time-10:${IPCRAZY_DYNAMIC_PASS}" \
  "https://ipcrazy.com/api/v1/ip"
```

完整的国家/地区代码与会话参数说明，请参阅 [docs.ipcrazy.com](https://docs.ipcrazy.com)。

---

## 分步运行指南

### cURL（`curl/verify-gateways.sh`）

同时校验 `socks5h://` 与 `http://` 协议连通性，并输出请求 `https://ipcrazy.com/api/v1/ip` 的 DNS、建连、TLS、TTFB 与总耗时：

```bash
# 方式一：直接加载 .env 中的变量
set -a && source .env && set +a
bash curl/verify-gateways.sh

# 方式二：手动导出环境变量
export IPCRAZY_DYNAMIC_USER="your_dynamic_username"
export IPCRAZY_DYNAMIC_PASS="your_dynamic_password"
export IPCRAZY_STATIC_USER="your_static_username"
export IPCRAZY_STATIC_PASS="your_static_password"
bash curl/verify-gateways.sh
```

### Python（`requests`、`httpx`、`Scrapy`）

创建独立虚拟环境并安装 `python/requirements.txt` 中的依赖：

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r python/requirements.txt
```

在仓库根目录执行以下示例（以便 `python-dotenv` 自动读取 `.env`）：

```bash
# 1. 异步 httpx：并发发起 5 次动态住宅探测，统计去重出口数与 p50 延迟
python python/dynamic_residential_httpx.py

# 2. requests + PySocks：通过 socks5h:// 连续校验 3 次静态 ISP 出口固定性与 HTTP 407 诊断
python python/static_isp_requests.py

# 3. Scrapy：礼貌型爬虫，按请求注入静态 ISP 代理（DOWNLOAD_DELAY=1.5）
scrapy runspider python/scrapy_spider.py
```

### Node.js（`nodejs/undici_proxy.mjs`）

进入 `nodejs/` 目录安装依赖（`undici`、`playwright`、`dotenv`）并运行：

```bash
cd nodejs
npm install
DOTENV_CONFIG_PATH=../.env node undici_proxy.mjs
```

> Windows PowerShell 写法：`$env:DOTENV_CONFIG_PATH="../.env"; node undici_proxy.mjs`

### Playwright（`playwright/browser_profile.mjs`）

首次运行前先安装 Chromium 内核，随后启动带代理认证的隔离浏览器上下文。脚本会在配置了 `IPCRAZY_STATIC_*` 时优先使用静态 ISP（否则回退到 `IPCRAZY_DYNAMIC_*`），并自动拦截 `image`、`media`、`font` 请求，在按流量计费场景下可节省 60%–80% 带宽：

```bash
cd nodejs
npx playwright install chromium
DOTENV_CONFIG_PATH=../.env node ../playwright/browser_profile.mjs
```

---

## 生产环境最佳实践

1. **复用连接池并及时释放资源**：在多次请求间复用 `requests.Session()`、`httpx.AsyncClient()` 或共享 `undici` `ProxyAgent`，减少重复 TLS 握手开销；务必在 `finally` 块中关闭调度器与浏览器实例（`await dispatcher.close()`、`await browser.close()`）。
2. **显式超时、退避重试与合理并发**：始终设置明确超时（`--max-time 20`、`timeout=20.0`），对偶发 `5xx` 或网络抖动采用指数退避重试，并限制单域名并发（如 `DOWNLOAD_DELAY` 与 `CONCURRENT_REQUESTS_PER_DOMAIN`）。
3. **凭证百分号编码与日志脱敏**：密码若包含 `@`、`:`、`%`、`#` 等特殊字符，必须先用 `urllib.parse.quote(val, safe="")`（Python）或 `encodeURIComponent()`（Node.js）编码；切勿在日志或异常堆栈中直接打印含 `user:pass` 的完整代理 URL。
4. **上线前使用 `proxy-doctor` 做预检**：将代理接入 CI 或生产采集任务前，推荐使用 [`proxy-doctor`](https://github.com/ipcrazy-com/proxy-doctor) 批量核验可用性、`p50`/`p95` 延迟、出口 ASN/ISP 纯净度与 DNS 泄漏风险：

```bash
# Node.js 18+ 零安装直接运行
npx @ipcrazy/proxy-doctor "socks5h://${IPCRAZY_STATIC_USER}:${IPCRAZY_STATIC_PASS}@static.ipcrazy.com:6616"

# 或通过 PyPI 安装并测试 5 轮动态出口轮换
pip install ipcrazy-proxy-doctor
proxy-doctor "socks5h://${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}@gate.ipcrazy.com:2000" --rounds 5
```

如需在浏览器侧核验出口质量，可使用 IPCrazy 提供的 12 款免费在线诊断工具：**[ipcrazy.com/tools](https://ipcrazy.com/tools)**（IP 归属与 ASN 查询、IP 黑名单检测、代理连通测速、DNS 泄漏检测、WebRTC 泄漏检测等）。

---

## 常见问题排查

| 现象 | 常见原因 | 解决方法 |
| --- | --- | --- |
| `HTTP 407 Proxy Authentication Required` | 账号/密码错误、特殊字符未编码、网关端口与产品类型不匹配，或套餐余额/租期已到期。 | 确认动态凭证连接 `gate.ipcrazy.com:2000`、静态凭证连接 `static.ipcrazy.com:6616`；对 `@`、`:`、`%` 做 URL 编码，并在 [ipcrazy.com/dashboard](https://ipcrazy.com/dashboard) 核对状态。 |
| DNS 泄漏检测显示本地运营商 DNS | 客户端使用了 `socks5://` 而非 `socks5h://`，域名在本地完成解析。 | 将协议头改为 `socks5h://`（Python 环境需确保已安装 `PySocks` / `httpx[socks]`）。 |
| 运行 Node.js / Playwright 提示未配置 `IPCRAZY_*` | `dotenv/config` 默认从当前工作目录（`nodejs/`）查找 `.env`，而模板位于仓库根目录。 | 在 `nodejs/` 下运行时传入 `DOTENV_CONFIG_PATH=../.env`，或直接在终端导出环境变量。 |
| Playwright 首次启动报错或超时 | 尚未安装 Chromium 内核，或目标页面媒体资源过大。 | 在 `nodejs/` 目录下先执行 `npx playwright install chromium`，并保留 `image`/`media`/`font` 拦截逻辑。 |

---

## 官方资源

- **官网与定价**：[https://ipcrazy.com](https://ipcrazy.com) · [产品定价](https://ipcrazy.com/pricing)
- **官方 Chrome 代理插件（Manifest V3）**：[前往 Chrome 应用商店免费安装](https://chromewebstore.google.com/detail/ipcrazy-proxy/gconplafmabijincjjiocmlkbgilenoh)（[功能介绍](https://ipcrazy.com/zh/chrome-extension) · [GitHub](https://github.com/ipcrazy-com/ipcrazy-proxy-extension)）— 支持一键切换 HTTP/HTTPS/SOCKS5、自动 407 鉴权与一键验出口 IP
- **完整开发文档**：[https://docs.ipcrazy.com](https://docs.ipcrazy.com)
- **免费 IP 与代理工具箱**：[https://ipcrazy.com/tools](https://ipcrazy.com/tools)
- **官方 X（Twitter）**：[https://x.com/IPCrazy_com](https://x.com/IPCrazy_com)
- **技术支持**：`hi@ipcrazy.com`
