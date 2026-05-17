import asyncio
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem


class ZeptoScraper(BaseScraper):
    platform_name = "Zepto"
    base_url = "https://www.zeptonow.com"

    async def set_location(self, page: Page, pincode: str) -> None:
        await page.goto(self.base_url, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2)
        try:
            pincode_input = page.locator("input[placeholder*='pincode'], input[placeholder*='Enter']")
            await pincode_input.first.fill(pincode, timeout=5000)
            await page.keyboard.press("Enter")
            await asyncio.sleep(2)
        except Exception:
            pass

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        try:
            search_url = f"{self.base_url}/search?query={query.replace(' ', '%20')}"
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            items: list[ScrapedItem] = []
            product_cards = page.locator("[data-testid*='product'], div[class*='product-card']")
            count = min(await product_cards.count(), 5)

            for i in range(count):
                card = product_cards.nth(i)
                try:
                    name = await card.locator("h3, h4, [class*='name'], [class*='title']").first.inner_text(timeout=2000)
                    price_text = await card.locator("[class*='price'], [class*='Price']").first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    unit = ""
                    try:
                        unit = await card.locator("[class*='weight'], [class*='quantity']").first.inner_text(timeout=1000)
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
