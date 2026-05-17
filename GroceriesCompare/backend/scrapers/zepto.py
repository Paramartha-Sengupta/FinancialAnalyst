import asyncio
import httpx
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem

HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15",
    "Accept": "application/json",
    "x-app-version": "14.4.3",
    "x-platform": "web",
}


class ZeptoScraper(BaseScraper):
    platform_name = "Zepto"
    base_url = "https://api.zeptonow.com"
    _store_id: str = ""

    async def set_location(self, page: Page, pincode: str) -> None:
        async with httpx.AsyncClient(verify=False, timeout=15) as client:
            try:
                r = await client.get(
                    f"{self.base_url}/api/v1/store/nearest",
                    params={"pincode": pincode},
                    headers=HEADERS,
                )
                data = r.json()
                store = data.get("store", {})
                self._store_id = str(store.get("id", ""))
            except Exception:
                self._store_id = ""

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        async with httpx.AsyncClient(verify=False, timeout=20) as client:
            try:
                params = {"query": query, "pageNumber": 1, "pageSize": 5}
                if self._store_id:
                    params["storeId"] = self._store_id
                r = await client.get(
                    f"{self.base_url}/api/v1/search",
                    params=params,
                    headers=HEADERS,
                )
                if r.status_code != 200:
                    return ScrapeResult(platform=self.platform_name, query=query,
                                        error=f"HTTP {r.status_code}")
                data = r.json()
                sections = data.get("sections", [])
                items = []
                for section in sections:
                    for product_info in section.get("items", []):
                        product = product_info.get("product", product_info)
                        try:
                            name = product.get("name", "")
                            price = float(product.get("discountedSellingPrice", product.get("sellingPrice", 0))) / 100
                            unit = product.get("unitQuantity", product.get("quantity", ""))
                            items.append(ScrapedItem(
                                platform=self.platform_name, search_query=query,
                                name=name, price=price, unit=str(unit),
                            ))
                        except Exception:
                            continue
                    if len(items) >= 5:
                        break
                return ScrapeResult(platform=self.platform_name, query=query, items=items[:5])
            except Exception as e:
                return await self._playwright_fallback(page, query, str(e))

    async def _playwright_fallback(self, page: Page, query: str, api_error: str) -> ScrapeResult:
        try:
            await page.goto(
                f"https://www.zeptonow.com/search?query={query.replace(' ', '%20')}",
                wait_until="domcontentloaded", timeout=30000,
            )
            await asyncio.sleep(3)
            items = []
            cards = page.locator("div[data-testid='product-card'], div[class*='ProductCard']")
            for i in range(min(await cards.count(), 5)):
                card = cards.nth(i)
                try:
                    name = await card.locator("h5, [class*='name']").first.inner_text(timeout=2000)
                    price_text = await card.locator("[class*='price'], [class*='Price']").first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    items.append(ScrapedItem(platform=self.platform_name, search_query=query, name=name.strip(), price=price, unit=""))
                except Exception:
                    continue
            return ScrapeResult(platform=self.platform_name, query=query, items=items,
                                error=f"API failed ({api_error}), used Playwright")
        except Exception as e2:
            return ScrapeResult(platform=self.platform_name, query=query, error=str(e2))
