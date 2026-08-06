import json
import re
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import Locator, Page, sync_playwright


BASE_URL = "https://ekantipur.com"
ENTERTAINMENT_URL = f"{BASE_URL}/entertainment"
OUTPUT_PATH = Path(__file__).with_name("output.json")


def clean_text(value: str | None) -> str | None:
    if not value:
        return None
    return " ".join(value.split()) or None


def read_text(scope: Page | Locator, selector: str) -> str | None:
    locator = scope.locator(selector)
    if locator.count() == 0:
        return None
    return clean_text(locator.first.text_content())


def read_image_url(scope: Locator, selector: str, base_url: str) -> str:
    images = scope.locator(selector)
    if images.count() == 0:
        raise RuntimeError(f"Image not found with selector: {selector}")

    image = images.first
    raw_url = image.get_attribute("data-src") or image.get_attribute("src")
    if not raw_url:
        raise RuntimeError("Image element does not contain data-src or src")
    return urljoin(base_url, raw_url.strip())


def read_category(page: Page) -> str:
    selectors = (
        f'a[href="{ENTERTAINMENT_URL}"]',
        'a[href="/entertainment"]',
    )
    for selector in selectors:
        category = read_text(page, selector)
        if category:
            return category
    raise RuntimeError("Entertainment category label was not found")


def extract_entertainment_news(page: Page) -> list[dict[str, str | None]]:
    page.goto(ENTERTAINMENT_URL, wait_until="domcontentloaded")

    cards = page.locator(".category-wrapper > .category")
    cards.first.wait_for(state="attached")
    if cards.count() < 5:
        raise RuntimeError(f"Expected at least 5 entertainment articles, found {cards.count()}")

    category = read_category(page)
    articles = []

    for index in range(5):
        card = cards.nth(index)
        title = read_text(card, ".category-description h2 a")
        if not title:
            raise RuntimeError(f"Title not found for entertainment article {index + 1}")

        articles.append(
            {
                "title": title,
                "image_url": read_image_url(card, ".category-image img", page.url),
                "category": category,
                "author": read_text(card, ".author-name a"),
            }
        )

    return articles


def extract_cartoon_of_the_day(page: Page) -> dict[str, str]:
    page.goto(BASE_URL, wait_until="domcontentloaded")

    cartoons = page.locator('.cartoon-slider .c-slide[data-swiper-slide-index="0"]')
    cartoons.first.wait_for(state="attached")
    if cartoons.count() == 0:
        raise RuntimeError("Cartoon of the Day was not found")

    cartoon = cartoons.first
    images = cartoon.locator("img")
    if images.count() == 0:
        raise RuntimeError("Cartoon image was not found")

    title = clean_text(images.first.get_attribute("alt"))
    if not title:
        raise RuntimeError("Cartoon title was not found")

    author_match = re.fullmatch(r"(.+?)को\s+कार्टुन", title)
    if not author_match:
        raise RuntimeError(f"Cartoonist name could not be read from title: {title}")

    author = clean_text(author_match.group(1))
    if not author:
        raise RuntimeError("Cartoonist name was empty")

    return {
        "title": title,
        "image_url": read_image_url(cartoon, "img", page.url),
        "author": author,
    }


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(15_000)

        try:
            data = {
                "entertainment_news": extract_entertainment_news(page),
                "cartoon_of_the_day": extract_cartoon_of_the_day(page),
            }
        finally:
            browser.close()

    OUTPUT_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Saved scraped data to {OUTPUT_PATH.name}")


if __name__ == "__main__":
    main()
