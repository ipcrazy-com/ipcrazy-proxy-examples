#!/usr/bin/env bash
# Dual-protocol connectivity & timing verification for IPCrazy gateways.
# Docs: https://docs.ipcrazy.com  |  Live IP tools: https://ipcrazy.com/tools
set -euo pipefail

CHECK_URL="https://ipcrazy.com/api/v1/ip"
TIMING_FMT='\n  dns=%{time_namelookup}s connect=%{time_connect}s tls=%{time_appconnect}s ttfb=%{time_starttransfer}s total=%{time_total}s status=%{http_code}\n'

if [[ -n "${IPCRAZY_DYNAMIC_USER:-}" && -n "${IPCRAZY_DYNAMIC_PASS:-}" ]]; then
  echo "==> Dynamic Residential (SOCKS5h -> remote DNS) via gate.ipcrazy.com:2000"
  curl -sS --max-time 20 \
    --proxy "socks5h://gate.ipcrazy.com:2000" \
    --proxy-user "${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}" \
    -w "${TIMING_FMT}" \
    "${CHECK_URL}"

  echo "==> Dynamic Residential (HTTP tunnel) via gate.ipcrazy.com:2000"
  curl -sS --max-time 20 \
    --proxy "http://gate.ipcrazy.com:2000" \
    --proxy-user "${IPCRAZY_DYNAMIC_USER}:${IPCRAZY_DYNAMIC_PASS}" \
    -w "${TIMING_FMT}" \
    "${CHECK_URL}"
else
  echo "Skipping dynamic checks (set IPCRAZY_DYNAMIC_USER and IPCRAZY_DYNAMIC_PASS)."
fi

if [[ -n "${IPCRAZY_STATIC_USER:-}" && -n "${IPCRAZY_STATIC_PASS:-}" ]]; then
  echo "==> Static ISP (SOCKS5h -> remote DNS) via static.ipcrazy.com:6616"
  curl -sS --max-time 20 \
    --proxy "socks5h://static.ipcrazy.com:6616" \
    --proxy-user "${IPCRAZY_STATIC_USER}:${IPCRAZY_STATIC_PASS}" \
    -w "${TIMING_FMT}" \
    "${CHECK_URL}"
else
  echo "Skipping static ISP checks (set IPCRAZY_STATIC_USER and IPCRAZY_STATIC_PASS)."
fi
