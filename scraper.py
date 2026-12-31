import time
import re
from playwright.sync_api import sync_playwright

def clean_phone(phone_str: str) -> str:
    if not phone_str or phone_str == "N/A":
        return "N/A"
    cleaned = re.sub(r"[^\d+]", "", phone_str)
    return cleaned if cleaned else "N/A"

def fetch_nearby_sellers(locality: str, category: str, max_results: int = 10, created_by: str = "Hitesh Patil"):
    query = f"{category} in {locality}"
    search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
    results = []

    with sync_playwright() as p:
        # headless=True runs it silently in the background
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        page.goto(search_url, timeout=60000)
        page.wait_for_selector('div[role="feed"]', timeout=15000)
        time.sleep(2)

        # Scroll down to load more shops
        feed = page.locator('div[role="feed"]')
        for _ in range(3):
            feed.evaluate("el => el.scrollBy(0, 1500)")
            time.sleep(1.5)

        listings = page.locator('a.hfpxzc').all()
        seen_urls = set()

        for item in listings:
            if len(results) >= max_results:
                break
            try:
                href = item.get_attribute("href")
                if not href or href in seen_urls:
                    continue
                seen_urls.add(href)

                name = item.get_attribute("aria-label") or "Unknown Store"
                item.click()
                time.sleep(2)

                phone = "N/A"
                phone_btn = page.locator('button[data-item-id^="phone:tel:"]')
                if phone_btn.count() > 0:
                    raw_id = phone_btn.first.get_attribute("data-item-id")
                    if raw_id:
                        phone = clean_phone(raw_id.replace("phone:tel:", ""))

                results.append({
                    "Store Name": name.strip(),
                    "Google Maps Link": href,
                    "WhatsApp/Phone Number": phone,
                    "Category": category,
                    "Created By": created_by,
                    "Status": "🔍 Sourced"
                })
            except Exception:
                continue

        browser.close()
    return results