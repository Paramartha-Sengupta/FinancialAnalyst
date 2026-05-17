import asyncio
import httpx
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-IN,en;q=0.9",
    "Origin": "https://www.bigbasket.com",
    "Referer": "https://www.bigbasket.com/",
}


class BigBasketScraper(BaseScraper):
    platform_name = "BigBasket"
    base_url = "https://www.bigbasket.com"
    _city_id: int = 3  # 3 = Hyderabad

    async def set_location(self, page: Page, pincode: str) -> None:
        async with httpx.AsyncClient(verify=False, timeout=15) as client:
            try:
                r = await client.get(
                    f"{self.base_url}/pincode/serviceability/",
                    params={"pincode": pincode},
                    headers=HEADERS,
                )
                data = r.json()
                self._city_id = data.get("cityId", 3)
            except Exception:
                self._city_id = 3

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        async with httpx.AsyncClient(verify=False, timeout=20) as client:
            try:
                r = await client.get(
                    f"{self.base_url}/product/v2/listing/",
                    params={
                        "type": "search",
                        "slug": query,
                        "page": 1,
                        "tab_type": '["ci","cs","dc"]',
                        "city_id": self._city_id,
                    },
                    headers=HEADERS,
                )
                if r.status_code != 200:
                    return ScrapeResult(platform=self.platform_name, query=query,
                                        error=f"HTTP {r.status_code}")
                data = r.json()
                tabs = data.get("tab_info", [data]) if isinstance(data, dict) else [data]
                items = []
                for tab in tabs:
                    for prod in tab.get("prod_list", [])[:5]:
                        try:
                            name = prod.get("desc", "")
                            pricing = prod.get("pricing", {})
                            price = float(pricing.get("discount", {}).get("dsc_prc", pricing.get("np", 0)))
                            unit = prod.get("w", "")
                            items.append(ScrapedItem(
                                platform=self.platform_name, search_query=query,
                                name=name, price=price, unit=str(unit),
                            ))
                        except Exception:
                            continue
                    if items:
                        break
                return ScrapeResult(platform=self.platform_name, query=query, items=items[:5])
            except Exception as e:
                return await self._playwright_fallback(page, query, str(e))

    async def _playwright_fallback(self, page: Page, query: str, api_error: str) -> ScrapeResult:
        try:
            await page.goto(
                f"{self.base_url}/ps/?q={query.replace(' ', '%20')}",
                wait_until="domcontentloaded", timeout=30000,
            )
            await asyncio.sleep(3)
            items = []
            cards = page.locator("li[class*='ProdList'], div[class*='SKU']")
            for i in range(min(await cards.count(), 5)):
                card = cards.nth(i)
                try:
                    name = await card.locator("[class*='prod-name'], [class*='Name']").first.inner_text(timeout=2000)
                    price_text = await card.locator("[class*='discnt-price'], [class*='price']").first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    items.append(ScrapedItem(platform=self.platform_name, search_query=query, name=name.strip(), price=price, unit=""))
                except Exception:
                    continue
            return ScrapeResult(platform=self.platform_name, query=query, items=items,
                                error=f"API failed ({api_error}), used Playwright")
        except Exception as e2:
            return ScrapeResult(platform=self.platform_name, query=query, error=str(e2))
