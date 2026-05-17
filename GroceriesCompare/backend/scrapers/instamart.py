import asyncio
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem


class InstamartScraper(BaseScraper):
    platform_name = "Instamart"
    base_url = "https://www.swiggy.com/instamart"

    async def set_location(self, page: Page, pincode: str) -> None:
        await page.goto(self.base_url, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(3)
        try:
            loc_input = page.locator("input[placeholder*='location'], input[placeholder*='Search']")
            await loc_input.first.fill(pincode, timeout=5000)
            await asyncio.sleep(1)
            suggestion = page.locator("div[class*='suggestion'], li[class*='suggestion']")
            if await suggestion.count() > 0:
                await suggestion.first.click(timeout=3000)
            await asyncio.sleep(2)
        except Exception:
            pass

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        try:
            search_url = f"{self.base_url}/search?query={query.replace(' ', '%20')}"
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            items: list[ScrapedItem] = []
            product_cards = page.locator("div[class*='Product'], div[data-testid*='product']")
            count = min(await product_cards.count(), 5)

            for i in range(count):
                card = product_cards.nth(i)
                try:
                    name = await card.locator("[class*='name'], [class*='Name'], h3").first.inner_text(timeout=2000)
                    price_text = await card.locator("[class*='price'], [class*='Price']").first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    unit = ""
                    try:
                        unit = await card.locator("[class*='weight'], [class*='variant']").first.inner_text(timeout=1000)
                    except Exception:
                        pass
                    items.append(ScrapedItem(
                        platform=self.platform_name,
                        search_query=query,
                        name=name.strip(),
                        price=price,
                        unit=unit.strip(),
                    ))
                except Exception:
                    continue

            return ScrapeResult(platform=self.platform_name, query=query, items=items)
        except Exception as e:
            return ScrapeResult(platform=self.platform_name, query=query, error=str(e))
