import httpx

from src.core.exceptions import InvalidProxyError
from src.domain.models.proxy import Proxy


class ProxyManager:
    def __init__(self, proxy: Proxy):
        self.proxy = proxy

    async def check_proxy(self):
        async with httpx.AsyncClient(proxy=self.proxy.url) as client:
            your_ip = await client.get(
                url="https://eth0.me",
                timeout=10,
            )
            ip_url = your_ip.text.strip()

            if ip_url not in self.proxy.url:
                raise InvalidProxyError(f"Proxy doesn't work! It's IP is: {ip_url}")
