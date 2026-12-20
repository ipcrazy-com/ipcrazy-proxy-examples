![IPCrazy Proxy Examples — Готовые шаблоны HTTP(S) и SOCKS5 для продакшена](assets/banner.png)

**Language:** [English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Русский](README.ru.md)

# IPCrazy Proxy Examples

[![IPCrazy](https://img.shields.io/badge/IPCrazy-ipcrazy.com-2563eb?style=flat-square)](https://ipcrazy.com)
[![Docs](https://img.shields.io/badge/Docs-docs.ipcrazy.com-0f172a?style=flat-square)](https://docs.ipcrazy.com)
[![Web Tools](https://img.shields.io/badge/Tools-ipcrazy.com/tools-0284c7?style=flat-square)](https://ipcrazy.com/tools)
[![X @IPCrazy_com](https://img.shields.io/badge/X-@IPCrazy__com-000000?style=flat-square&logo=x)](https://x.com/IPCrazy_com)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](./LICENSE)

Готовые к продакшену примеры интеграции динамических резидентных и статических ISP-прокси **[IPCrazy](https://ipcrazy.com)** для **cURL**, **Python (`requests`, `httpx`, `Scrapy`)**, **Node.js (`undici`)** и **Playwright**.

---

## Структура репозитория

```text
ipcrazy-proxy-examples/
├── assets/
│   └── banner.png                    # Баннер репозитория
├── .env.example                      # Шаблон переменных окружения (не коммитьте реальные ключи)
├── curl/
│   └── verify-gateways.sh            # Проверка доступности по HTTP(S)/SOCKS5h и замер TTFB
├── python/
│   ├── requirements.txt              # requests, PySocks, httpx[socks], scrapy, python-dotenv
│   ├── dynamic_residential_httpx.py  # Асинхронный httpx: конкурентная ротация и замер p50
│   ├── static_isp_requests.py        # Безопасное URL-кодирование socks5h:// для Static ISP и защита от 407
│   └── scrapy_spider.py              # Аккуратный паук Scrapy с проксированием каждого запроса через Static ISP
├── nodejs/
│   ├── package.json                  # undici, playwright, dotenv (ESM)
│   └── undici_proxy.mjs              # Высокопроизводительный пример Node.js Undici ProxyAgent
└── playwright/
    └── browser_profile.mjs           # Изолированный контекст Playwright Chromium с блокировкой медиа-ресурсов
```

---

## Настройка окружения

### 1. Создайте `.env` из `.env.example`

Скопируйте шаблон и вставьте учётные данные из [личного кабинета IPCrazy](https://ipcrazy.com/dashboard):

```bash
cp .env.example .env
```

```dotenv
# Шлюз динамических резидентных прокси (gate.ipcrazy.com:2000)
IPCRAZY_DYNAMIC_USER=your_dynamic_username
IPCRAZY_DYNAMIC_PASS=your_dynamic_password

# Шлюз статических ISP-прокси (static.ipcrazy.com:6616)
IPCRAZY_STATIC_USER=your_static_username
IPCRAZY_STATIC_PASS=your_static_password
```

> Никогда не коммитьте `.env` в систему контроля версий — файл уже добавлен в `.gitignore`.

### 2. White-Label шлюзы

IPCrazy объединяет все пять тарифных линеек прокси на двух стандартных шлюзах без привязки к проприетарным клиентам или SDK:

| Линейка продуктов | Адрес шлюза | Протоколы | Документация |
| --- | --- | --- | --- |
| [Динамические резидентные (по ГБ)](https://ipcrazy.com/products/residential-proxies) и [Безлимитные резидентные](https://ipcrazy.com/products/unlimited-residential-proxies) | `gate.ipcrazy.com:2000` | HTTP(S) и SOCKS5 (`socks5h://`) | [Документация Dynamic IP](https://docs.ipcrazy.com) |
| [Standard Static ISP](https://ipcrazy.com/products/static-isp-proxies), [Native Static ISP](https://ipcrazy.com/products/static-native-proxies) и [Carrier Native ISP](https://ipcrazy.com/products/carrier-native-proxies) | `static.ipcrazy.com:6616` | HTTP(S) и SOCKS5 (`socks5h://`) | [Документация Static ISP](https://docs.ipcrazy.com) |

### 3. Используйте `socks5h://` для удалённого разрешения DNS

При работе через SOCKS5 всегда указывайте **`socks5h://`** вместо `socks5://`. Суффикс `h` заставляет клиент передавать доменное имя через туннель, чтобы DNS-запрос выполнялся на стороне выходного узла прокси, а не у локального провайдера.

### 4. Геотаргетинг и синтаксис sticky-сессий (Dynamic Residential)

На шлюзе `gate.ipcrazy.com:2000` страна выхода и длительность удержания сессии задаются прямо в имени пользователя без смены хоста и порта:

- **Ротируемый IP выбранной страны**: `<username>-region-us`
- **Sticky-сессия в выбранной стране (например, на 10 минут)**: `<username>-region-us-time-10`

```bash
curl -sS --max-time 20 \
  --proxy "socks5h://gate.ipcrazy.com:2000" \
  --proxy-user "${IPCRAZY_DYNAMIC_USER}-region-us-time-10:${IPCRAZY_DYNAMIC_PASS}" \
  "https://ipcrazy.com/api/v1/ip"
```

Полный справочник кодов стран и параметров сессий доступен на [docs.ipcrazy.com](https://docs.ipcrazy.com).

---

## Пошаговый запуск примеров

### cURL (`curl/verify-gateways.sh`)

Проверяет подключение по `socks5h://` и `http://` к `https://ipcrazy.com/api/v1/ip` с выводом метрик DNS, TCP-соединения, TLS, TTFB и общего времени ответа:

```bash
# Вариант A: загрузить переменные из .env
set -a && source .env && set +a
bash curl/verify-gateways.sh

# Вариант B: экспортировать переменные вручную
export IPCRAZY_DYNAMIC_USER="your_dynamic_username"
export IPCRAZY_DYNAMIC_PASS="your_dynamic_password"
export IPCRAZY_STATIC_USER="your_static_username"
export IPCRAZY_STATIC_PASS="your_static_password"
bash curl/verify-gateways.sh
```

### Python (`requests`, `httpx`, `Scrapy`)

Создайте виртуальное окружение и установите зависимости из `python/requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r python/requirements.txt
```

Запускайте скрипты из корня репозитория (чтобы `python-dotenv` автоматически подхватил `.env`):

```bash
# 1. Асинхронный httpx: 5 конкурентных запросов через Dynamic Residential + сводка уникальных IP и p50
python python/dynamic_residential_httpx.py

# 2. requests + PySocks: 3 проверки Static ISP через socks5h:// с контролем закреплённого IP и HTTP 407
python python/static_isp_requests.py

# 3. Scrapy: аккуратный паук с маршрутизацией каждого запроса через Static ISP (DOWNLOAD_DELAY=1.5)
scrapy runspider python/scrapy_spider.py
```

### Node.js (`nodejs/undici_proxy.mjs`)

Установите зависимости (`undici`, `playwright`, `dotenv`) в каталоге `nodejs/` и запустите пример:

```bash
cd nodejs
npm install
DOTENV_CONFIG_PATH=../.env node undici_proxy.mjs
```

> В Windows PowerShell: `$env:DOTENV_CONFIG_PATH="../.env"; node undici_proxy.mjs`

### Playwright (`playwright/browser_profile.mjs`)

Один раз загрузите Chromium и запустите изолированный контекст браузера с аутентификацией на прокси. Скрипт автоматически выбирает `IPCRAZY_STATIC_*`, если задан статический аккаунт (иначе переключается на `IPCRAZY_DYNAMIC_*`), а также блокирует `image`, `media` и `font`, снижая расход трафика на тарифах с оплатой за ГБ на 60–80%:

```bash
cd nodejs
npx playwright install chromium
DOTENV_CONFIG_PATH=../.env node ../playwright/browser_profile.mjs
```

---

## Рекомендации для продакшена

1. **Переиспользуйте пулы соединений и закрывайте ресурсы**: используйте один экземпляр `requests.Session()`, `httpx.AsyncClient()` или `undici` `ProxyAgent` для серии запросов, чтобы избежать лишних TLS-рукопожатий, и всегда освобождайте ресурсы в блоке `finally` (`await dispatcher.close()`, `await browser.close()`).
2. **Задавайте таймауты, ретраи и лимиты конкурентности**: ограничивайте время ожидания (`--max-time 20`, `timeout=20.0`), применяйте экспоненциальную задержку при временных `5xx`/сетевых сбоях и контролируйте нагрузку на целевой домен (`DOWNLOAD_DELAY`, `CONCURRENT_REQUESTS_PER_DOMAIN`).
3. **Кодируйте и маскируйте учётные данные**: обязательно экранируйте логин и пароль через `urllib.parse.quote(val, safe="")` (Python) или `encodeURIComponent()` (Node.js), если они содержат `@`, `:`, `%` или `#`. Никогда не логируйте полные URL прокси с `user:pass`.
4. **Проводите предполетную проверку через `proxy-doctor`**: перед подключением прокси к CI или боевым парсерам проверьте доступность, задержки `p50`/`p95`, ASN/ISP выходных IP и риски утечки DNS с помощью [`proxy-doctor`](https://github.com/ipcrazy-com/proxy-doctor):

```bash
# Запуск без установки через npx (Node.js 18+)
npx @ipcrazy/proxy-doctor "socks5h://${IPCRAZY_STATIC_USER}:${IPCRAZY_STATIC_PASS}@static.ipcrazy.com:6616"

# Или установка через PyPI и тест 5 раундов динамической ротации
pip install ipcrazy-proxy-doctor
proxy-doctor "socks5h://${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}@gate.ipcrazy.com:2000" --rounds 5
```

Для дополнительной проверки из браузера используйте 12 бесплатных инструментов на **[ipcrazy.com/tools](https://ipcrazy.com/tools)** (IP Lookup & ASN Check, IP Blacklist Check, Proxy Checker, DNS Leak Test и WebRTC Leak Test).

---

## Устранение неполадок

| Проблема | Причина | Решение |
| --- | --- | --- |
| `HTTP 407 Proxy Authentication Required` | Неверный логин/пароль, неэкранированные спецсимволы, несоответствие шлюза тарифу либо истёк баланс/аренда. | Убедитесь, что `IPCRAZY_DYNAMIC_*` отправляется на `gate.ipcrazy.com:2000`, а `IPCRAZY_STATIC_*` — на `static.ipcrazy.com:6616`. Закодируйте `@`, `:`, `%` и проверьте статус в [ipcrazy.com/dashboard](https://ipcrazy.com/dashboard). |
| В тесте утечки DNS виден локальный провайдер | Использована схема `socks5://` вместо `socks5h://`, из-за чего домены разрешаются локально. | Переключите схему на `socks5h://` (в Python убедитесь, что установлены `PySocks` / `httpx[socks]`). |
| Ошибка `Set IPCRAZY_* in .env first` в Node.js / Playwright | `dotenv/config` ищет `.env` в текущей рабочей директории (`nodejs/`), тогда как файл находится в корне репозитория. | Передайте `DOTENV_CONFIG_PATH=../.env` при запуске из `nodejs/` или экспортируйте переменные в текущей оболочке. |
| Таймаут или ошибка при первом запуске Playwright | Не скачан бинарник Chromium или страница перегружена тяжёлыми медиафайлами. | Выполните `npx playwright install chromium` внутри `nodejs/` и оставьте включённой блокировку `image`/`media`/`font`. |

---

## Официальные ресурсы

- **Сайт и тарифы**: [https://ipcrazy.com](https://ipcrazy.com) · [Тарифы](https://ipcrazy.com/pricing)
- **Документация**: [https://docs.ipcrazy.com](https://docs.ipcrazy.com)
- **Бесплатные инструменты диагностики IP и прокси**: [https://ipcrazy.com/tools](https://ipcrazy.com/tools)
- **X (Twitter)**: [https://x.com/IPCrazy_com](https://x.com/IPCrazy_com)
- **Поддержка**: `hi@ipcrazy.com`
