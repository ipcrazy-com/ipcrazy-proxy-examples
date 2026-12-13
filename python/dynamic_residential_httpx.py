#!/usr/bin/env python3
"""
Async httpx concurrent rotation & latency check through IPCrazy Dynamic Residential gateway.
Docs: https://docs.ipcrazy.com
"""
import asyncio
import os
import statistics
import time
from urllib.parse import quote

import httpx
from dotenv import load_dotenv

load_dotenv()

GATEWAY = "gate.ipcrazy.com:2000"
CHECK_URL = "https://ipcrazy.com/api/v1/ip"


def build_proxy_url(scheme: str = "socks5h") -> str:
    user = quote(os.environ["IPCRAZY_DYNAMIC_USER"], safe="")
    pwd = quote(os.environ["IPCRAZY_DYNAMIC_PASS"], safe="")
    return f"{scheme}://{user}:{pwd}@{GATEWAY}"


async def probe_once(proxy_url: str, idx: int) -> tuple[str, float]:
    t0 = time.perf_counter()
    async with httpx.AsyncClient(proxy=proxy_url, timeout=20.0) as client:
        resp = await client.get(CHECK_URL)
        resp.raise_for_status()
        payload = resp.json()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    ip = payload.get("ip") or str(payload)
    print(f"[{idx:02d}] exit={ip}  country={payload.get('country', '-')}  rtt={elapsed_ms:.0f} ms")
    return ip, elapsed_ms


async def main() -> None:
    proxy_url = build_proxy_url("socks5h")
    results = await asyncio.gather(*(probe_once(proxy_url, i) for i in range(1, 6)))
    ips = {ip for ip, _ in results}
    latencies = sorted(ms for _, ms in results)
    p50 = statistics.median(latencies)
    print(f"\nSummary: {len(results)} requests | {len(ips)} unique exits | p50={p50:.0f} ms")


if __name__ == "__main__":
    asyncio.run(main())
