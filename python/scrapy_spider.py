"""
Polite Scrapy spider routing requests through IPCrazy's Static ISP gateway (static.ipcrazy.com:6616).

Run:
    scrapy runspider python/scrapy_spider.py
"""
import os
from urllib.parse import quote

import scrapy
from dotenv import load_dotenv

load_dotenv()


class IPCrazyStaticAuditSpider(scrapy.Spider):
    name = "ipcrazy_static_audit"
    start_urls = ["https://ipcrazy.com/api/v1/ip"]

    custom_settings = {
        "HTTPPROXY_ENABLED": True,
        "DOWNLOAD_DELAY": 1.5,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 4,
        "RETRY_TIMES": 2,
        "LOG_LEVEL": "INFO",
    }

    def start_requests(self):
        user = quote(os.environ["IPCRAZY_STATIC_USER"], safe="")
        pwd = quote(os.environ["IPCRAZY_STATIC_PASS"], safe="")
        # Always include the scheme so Scrapy parses proxy credentials reliably
        proxy_endpoint = f"http://{user}:{pwd}@static.ipcrazy.com:6616"

        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                meta={"proxy": proxy_endpoint},
                callback=self.parse,
            )

    def parse(self, response):
        self.logger.info("Verified Static ISP exit: %s", response.text)
        yield {"url": response.url, "status": response.status, "payload": response.text}
