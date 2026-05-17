import asyncio
import httpx
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem

HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "app_client": "consumer",
    "app_version": "3.0",
    "web-version": "3.0",
    "Accept": "application/json",
}


class BlinkitScraper(BaseScraper):
    platform_name = "Blinkit"
    base_url = "https://blinkit.com"
    _lat: str = ""
    _lng: str = ""

    async def set_location(self, page: Page, pincode: str) -> None:
        # Resolve pincode → lat/lng via Blinkit's own endpoint
        async with httpx.AsyncClient(verify=False, timeout=15) as client:
            try:
                r = await client.get(
                    "https://blinkit.com/v1/location/coordinates",
                    params={"address": pincode},
                    headers=HEADERS,
                )
                data = r.json()
                self._lat = str(data.get("lat", "17.3850"))
                self._lng = str(data.get("lng", "78.4867"))
            except Exception:
                # Default: Hyderabad centre
                self._lat, self._lng = "17.3850", "78.4867"

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        async with httpx.AsyncClient(verify=False, timeout=20) as client:
            try:
                r = await client.get(
                    "https://blinkit.com/v6/search/products",
                    params={"q": query, "start": 0, "size": 5},
                    headers={
                        **HEADERS,
                        "lat": self._lat,
                        "lon": self._lng,
                    },
                )
                if r.status_code != 200:
                    return ScrapeResult(platform=self.platform_name, query=query,
                                        error=f"HTTP {r.status_code}")
                products = r.json().get("products", {}).get("objects", [])
                items = []
                for p in products[:5]:
                    try:
                        name = p.get("name", "")
                        price = float(p.get("price", 0)) / 100  # paise → rupees
                        unit = p.get("unit", "")
                        items.append(ScrapedItem(
                            platform=self.platform_name, search_query=query,
                            name=name, price=price, unit=unit,
                        ))
                    except Exception:
                        continue
                return ScrapeResult(platform=self.platform_name, query=query, items=items)
            except Exception as e:
                return await self._playwright_fallback(page, query, str(e))

    async def _playwright_fallback(self, page: Page, query: str, api_error: str) -> ScrapeResult:
        try:
            await page.goto(
                f"{self.base_url}/s/?q={query.replace(' ', '%20')}",
                wait_until="domcontentloaded", timeout=30000,
            )
            await asyncio.sleep(3)
            items = []
            cards = page.locator("[class*='Product__UpdatedPlpProductCard'], div[class*='plp-product']")
            for i in range(min(await cards.count(), 5)):
                card = cards.nth(i)
                try:
                    name = await card.locator("[class*='Product__name'], [class*='product-name']").first.inner_text(timeout=2000)
                    price_text = await card.locator("[class*='Price'], [class*='price']").first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    items.append(ScrapedItem(platform=self.platform_name, search_query=query, name=name.strip(), price=price, unit=""))
                except Exception:
                    continue
            return ScrapeResult(platform=self.platform_name, query=query, items=items,
                                error=f"API failed ({api_error}), used Playwright")
        except Exception as e2:
            return ScrapeResult(platform=self.platform_name, query=query, error=str(e2))
