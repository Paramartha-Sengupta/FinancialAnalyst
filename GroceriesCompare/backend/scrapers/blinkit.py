import asyncio
from playwright.async_api import Page
from .base import BaseScraper, ScrapeResult, ScrapedItem


class BlinkitScraper(BaseScraper):
    platform_name = "Blinkit"
    base_url = "https://blinkit.com"

    async def set_location(self, page: Page, pincode: str) -> None:
        await page.goto(self.base_url, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2)

        try:
            # Accept cookies / dismiss any overlay
            dismiss = page.locator("button:has-text('Allow'), button:has-text('Ok'), button:has-text('Close')")
            if await dismiss.count() > 0:
                await dismiss.first.click(timeout=3000)
        except Exception:
            pass

        try:
            loc_btn = page.locator("[data-testid='location-btn'], .locate-me, button:has-text('Detect')")
            await loc_btn.first.click(timeout=5000)
        except Exception:
            pass

        try:
            pincode_input = page.locator("input[placeholder*='pincode'], input[placeholder*='Enter your'], input[type='tel']")
            await pincode_input.first.fill(pincode, timeout=5000)
            await page.keyboard.press("Enter")
            await asyncio.sleep(2)
        except Exception:
            pass

    async def _scrape_query(self, page: Page, query: str) -> ScrapeResult:
        try:
            search_url = f"{self.base_url}/search?q={query.replace(' ', '%20')}"
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            items: list[ScrapedItem] = []

            product_cards = page.locator(
                ".product-card, [data-testid='product-card'], .ProductCard, div[class*='product']"
            )
            count = min(await product_cards.count(), 5)

            for i in range(count):
                card = product_cards.nth(i)
                try:
                    name = await card.locator(
                        ".product-name, [class*='Name'], [class*='name'], h3, h4"
                    ).first.inner_text(timeout=2000)

                    price_text = await card.locator(
                        "[class*='price'], [class*='Price'], .final-price"
                    ).first.inner_text(timeout=2000)
                    price = float("".join(c for c in price_text if c.isdigit() or c == "."))

                    unit = ""
                    try:
                        unit = await card.locator(
                            "[class*='weight'], [class*='unit'], [class*='quantity']"
                        ).first.inner_text(timeout=1000)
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
