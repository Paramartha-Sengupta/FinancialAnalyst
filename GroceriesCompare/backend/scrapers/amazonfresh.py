import asyncio
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem


class AmazonFreshScraper(BaseScraper):
    platform_name = "AmazonFresh"
    base_url = "https://www.amazon.in/alm/storefront"

    async def set_location(self, page: Page, pincode: str) -> None:
        await page.goto("https://www.amazon.in", wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2)
        try:
            loc_btn = page.locator("#nav-global-location-popover-link, #glow-ingress-block")
            await loc_btn.first.click(timeout=5000)
            await asyncio.sleep(1)
            pin_input = page.locator("input[placeholder*='Enter a US zip'], input[id*='GLUXZipUpdateInput'], input[placeholder*='PIN']")
            await pin_input.first.fill(pincode, timeout=5000)
            apply_btn = page.locator("input[aria-labelledby*='GLUXZipUpdate'], span:has-text('Apply')")
            await apply_btn.first.click(timeout=3000)
            await asyncio.sleep(2)
        except Exception:
            pass

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        try:
            search_url = (
                f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
                f"&rh=n%3A5940050031"  # Amazon Fresh node
            )
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            items: list[ScrapedItem] = []
            product_cards = page.locator("div[data-component-type='s-search-result']")
            count = min(await product_cards.count(), 5)

            for i in range(count):
                card = product_cards.nth(i)
                try:
                    name = await card.locator("h2 a span").first.inner_text(timeout=2000)
                    price_whole = await card.locator(".a-price-whole").first.inner_text(timeout=2000)
                    price_frac = "0"
                    try:
                        price_frac = await card.locator(".a-price-fraction").first.inner_text(timeout=1000)
                    except Exception:
                        pass
                    price = float(f"{price_whole.strip().replace(',','')}.{price_frac.strip()}")
                    unit = ""
                    try:
                        unit = await card.locator(".a-size-base.a-color-secondary").first.inner_text(timeout=1000)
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
