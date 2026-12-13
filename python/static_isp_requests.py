#!/usr/bin/env python3
"""
Static ISP proxy verification with safe percent-encoded credentials and redacted 407 diagnostics.
Gateway: static.ipcrazy.com:6616 (Standard / Native / Carrier Native Static ISP)
Docs: https://docs.ipcrazy.com
"""
import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

STATIC_GATEWAY = "static.ipcrazy.com:6616"
CHECK_URL = "https://ipcrazy.com/api/v1/ip"


def verify_static_exit(samples: int = 3) -> None:
    # Always percent-encode credentials in case passwords contain '@', ':', or '%'
    user = quote(os.environ["IPCRAZY_STATIC_USER"], safe="")
    pwd = quote(os.environ["IPCRAZY_STATIC_PASS"], safe="")
    proxy_url = f"socks5h://{user}:{pwd}@{STATIC_GATEWAY}"
    proxies = {"http": proxy_url, "https": proxy_url}

    seen_ips: set[str] = set()
    for i in range(1, samples + 1):
        try:
            r = requests.get(CHECK_URL, proxies=proxies, timeout=20)
            if r.status_code == 407:
                raise RuntimeError(
                    "HTTP 407 Proxy Authentication Required — check IPCRAZY_STATIC_USER/PASS "
                    "and lease status at https://ipcrazy.com/dashboard (credentials redacted)."
                )
            r.raise_for_status()
            data = r.json()
            ip = data.get("ip", "unknown")
            seen_ips.add(ip)
            print(f"Sample {i}/{samples}: ip={ip} asn={data.get('asn', '-')} country={data.get('country', '-')}")
        except requests.RequestException as exc:
            print(f"Sample {i}/{samples} failed against {STATIC_GATEWAY}: {type(exc).__name__}")
            raise

    if len(seen_ips) == 1:
        print(f"\nOK: Dedicated Static ISP exit stayed pinned on {next(iter(seen_ips))}.")
    else:
        print(f"\nWARN: Observed {len(seen_ips)} distinct exits: {sorted(seen_ips)}")


if __name__ == "__main__":
    verify_static_exit()
