"""
Simple Airbnb Goa vacation rental scraper using Playwright.
Scrapes rental listings and saves to CSV/JSON format.
"""

import asyncio
import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AirbnbScraper:
    """Simple Airbnb scraper for Goa vacation rentals."""

    BASE_URL = "https://www.airbnb.co.in"

    def __init__(self, headless=True):
        self.headless = headless
        self.listings = []

    async def scrape_goa_rentals(self, check_in="2026-04-18", check_out="2026-04-20"):
        """Scrape Goa vacation rentals for specified dates."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()

            # Set user agent and headers to avoid bot detection
            await page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            })

            try:
                # Try a simpler search URL first
                search_url = f"{self.BASE_URL}/s/Goa--India"

                logger.info(f"Navigating to Airbnb Goa search...")
                await page.goto(search_url, wait_until="networkidle")

                # Wait and check if we need to set dates
                await asyncio.sleep(3)

                # Try to set check-in and check-out dates if the page allows it
                try:
                    # Look for date picker elements
                    date_picker = await page.query_selector('[data-testid="structured-search-input-field-split-dates-0"]')
                    if date_picker:
                        await date_picker.click()
                        await asyncio.sleep(1)
                        # This is complex, for now let's just search with the URL parameters
                except:
                    pass

                # Navigate to the full search URL with dates
                full_search_url = f"{self.BASE_URL}/s/Goa--India/homes?checkin={check_in}&checkout={check_out}&adults=1"
                logger.info(f"Navigating to full search URL...")
                await page.goto(full_search_url, wait_until="networkidle")

                # Wait for listings to load
                await asyncio.sleep(5)

                # Debug: Get page title and URL
                title = await page.title()
                current_url = page.url
                logger.info(f"Page title: {title}")
                logger.info(f"Current URL: {current_url}")

                # Check page content for listings
                page_text = await page.inner_text('body')
                if 'Goa' in page_text and ('₹' in page_text or '$' in page_text):
                    logger.info("Page appears to contain Goa listings with prices")
                else:
                    logger.info("Page may not contain expected listings")

                # Try multiple strategies to find listings
                listings_found = False

                # Strategy 1: Look for room links specifically
                room_links = await page.query_selector_all('a[href*="/rooms/"]')
                if room_links and len(room_links) > 0:
                    logger.info(f"Found {len(room_links)} room links")
                    target_elements = room_links[:10]
                    listings_found = True

                # Strategy 2: Look for common listing container patterns
                if not listings_found:
                    container_selectors = [
                        '[data-testid*="listing-card"]',
                        '[data-testid*="card-container"]',
                        '.g1qv1ctd',  # Common Airbnb grid class
                        '[itemprop="itemListElement"]',
                        '.c1l1h97y'  # Another common class
                    ]

                    for selector in container_selectors:
                        containers = await page.query_selector_all(selector)
                        if containers and len(containers) > 3:  # At least a few containers
                            logger.info(f"Found {len(containers)} containers with selector: {selector}")
                            target_elements = containers[:10]
                            listings_found = True
                            break

                # Strategy 3: Scroll and search for dynamically loaded content
                if not listings_found:
                    logger.info("Scrolling to load dynamic content...")
                    for i in range(5):
                        await page.evaluate('window.scrollBy(0, window.innerHeight)')
                        await asyncio.sleep(2)

                        # Check again for room links after scrolling
                        room_links = await page.query_selector_all('a[href*="/rooms/"]')
                        if room_links and len(room_links) > 0:
                            logger.info(f"After scrolling, found {len(room_links)} room links")
                            target_elements = room_links[:10]
                            listings_found = True
                            break

                if not listings_found:
                    logger.warning("No listings found with any strategy")
                    # As a last resort, get some page content for debugging
                    body_text = await page.inner_text('body')
                    logger.info(f"Page body preview: {body_text[:500]}...")
                    return

                # Scrape the found elements
                logger.info(f"Scraping {len(target_elements)} potential listings...")
                for idx, element in enumerate(target_elements):
                    try:
                        listing_data = {}

                        # Get text content
                        text_content = (await element.text_content()).strip()

                        # Skip if this looks like navigation/header content
                        skip_keywords = ['skip to content', 'homes', 'experiences', 'services', 'help centre', 'log in', 'sign up']
                        if any(keyword in text_content.lower() for keyword in skip_keywords):
                            continue

                        listing_data['raw_text'] = text_content[:300]

                        # Extract information using regex
                        import re

                        # Price pattern
                        price_match = re.search(r'[₹$]\s*[\d,]+(?:\s*(?:per night|night|total|₹|$))?', text_content, re.IGNORECASE)
                        if price_match:
                            listing_data['price'] = price_match.group(0).strip()

                        # Rating pattern
                        rating_match = re.search(r'(\d+\.?\d*)\s*\((\d+)\)', text_content)
                        if rating_match:
                            listing_data['rating'] = rating_match.group(1)
                            listing_data['reviews'] = rating_match.group(2)

                        # URL
                        try:
                            href = await element.get_attribute('href')
                            if href and ('/rooms/' in href or '/experiences/' in href):
                                if href.startswith('/'):
                                    listing_data['url'] = f"{self.BASE_URL}{href}"
                                else:
                                    listing_data['url'] = href
                        except:
                            pass

                        # Extract title - look for substantial text blocks
                        lines = [line.strip() for line in text_content.split('\n') if line.strip() and len(line.strip()) > 3]

                        # Filter out lines that are clearly not titles
                        title_candidates = []
                        for line in lines:
                            if not re.match(r'^[₹$]', line) and \
                               not re.match(r'^\d+\.?\d*\s*\(', line) and \
                               not line.lower().startswith(('per night', 'total', 'guests', 'bed', 'bath')) and \
                               len(line) > 5 and len(line) < 100:
                                title_candidates.append(line)

                        if title_candidates:
                            listing_data['title'] = title_candidates[0]

                            # Try to extract location from remaining candidates
                            if len(title_candidates) > 1:
                                for candidate in title_candidates[1:]:
                                    if len(candidate) > 5 and len(candidate) < 50 and ',' in candidate:
                                        listing_data['location'] = candidate
                                        break

                        # Add timestamp
                        listing_data['scraped_at'] = datetime.now().isoformat()

                        # Only add if we have meaningful data
                        if (listing_data.get('title') or listing_data.get('price') or listing_data.get('url')) and \
                           len(text_content) > 10:  # Avoid very short text
                            self.listings.append(listing_data)
                            title_display = listing_data.get('title', 'No title')[:50]
                            logger.info(f"Scraped listing {idx + 1}: {title_display}...")

                    except Exception as e:
                        logger.warning(f"Error scraping element {idx}: {e}")
                        continue

                logger.info(f"Successfully scraped {len(self.listings)} listings")

            except Exception as e:
                logger.error(f"Error during scraping: {e}")
                raise
            finally:
                await browser.close()
                for i in range(2):
                    await page.evaluate('window.scrollBy(0, window.innerHeight)')
                    await asyncio.sleep(2)

                # Scrape each listing
                logger.info("Scraping listings...")
                for idx, listing in enumerate(listings):
                    try:
                        listing_data = {}

                        # Try to get text content from the element
                        text_content = (await listing.text_content()).strip()
                        listing_data['raw_text'] = text_content[:200]  # First 200 chars

                        # Look for price in the text
                        if '₹' in text_content:
                            # Extract price
                            price_start = text_content.find('₹')
                            price_end = text_content.find(' ', price_start)
                            if price_end == -1:
                                price_end = len(text_content)
                            listing_data['price'] = text_content[price_start:price_end]

                        # Look for numbers that might be ratings
                        import re
                        rating_match = re.search(r'(\d+\.?\d*)\s*\((\d+)\)', text_content)
                        if rating_match:
                            listing_data['rating'] = rating_match.group(1)
                            listing_data['reviews'] = rating_match.group(2)

                        # Get href if it's a link
                        try:
                            href = await listing.get_attribute('href')
                            if href and '/rooms/' in href:
                                if href.startswith('/'):
                                    listing_data['url'] = f"{self.BASE_URL}{href}"
                                else:
                                    listing_data['url'] = href
                        except:
                            pass

                        # Try to extract title (usually the longest text segment)
                        lines = [line.strip() for line in text_content.split('\n') if line.strip()]
                        if lines:
                            # Title is usually the first substantial line
                            for line in lines:
                                if len(line) > 10 and not line.startswith('₹') and not '(' in line:
                                    listing_data['title'] = line
                                    break

                        # Add timestamp
                        listing_data['scraped_at'] = datetime.now().isoformat()

                        if listing_data.get('title') or listing_data.get('price'):
                            self.listings.append(listing_data)
                            logger.info(f"Scraped listing {idx + 1}: {listing_data.get('title', 'No title')}")

                    except Exception as e:
                        logger.warning(f"Error scraping listing {idx}: {e}")
                        continue

                logger.info(f"Successfully scraped {len(self.listings)} listings")

            except Exception as e:
                logger.error(f"Error during scraping: {e}")
                raise
            finally:
                await browser.close()

    def save_to_json(self, filename=None):
        """Save listings to JSON file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"goa_airbnb_listings_{timestamp}.json"

        output_path = Path("data") / filename
        output_path.parent.mkdir(exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.listings, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(self.listings)} listings to {output_path}")
        return output_path

    def save_to_csv(self, filename=None):
        """Save listings to CSV file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"goa_airbnb_listings_{timestamp}.csv"

        output_path = Path("data") / filename
        output_path.parent.mkdir(exist_ok=True)

        if not self.listings:
            logger.warning("No listings to save")
            return

        # Get all unique keys from listings
        fieldnames = set()
        for listing in self.listings:
            fieldnames.update(listing.keys())
        fieldnames = sorted(fieldnames)

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.listings)

        logger.info(f"Saved {len(self.listings)} listings to {output_path}")
        return output_path


async def main():
    """Main execution function."""
    logger.info("Starting Airbnb Goa scraper...")

    # Initialize scraper
    scraper = AirbnbScraper(headless=False)  # Set to True for headless mode

    try:
        # Scrape listings for Good Friday Weekend 2026
        await scraper.scrape_goa_rentals(
            check_in="2026-04-18",  # Good Friday
            check_out="2026-04-20"  # Easter Sunday
        )

        # Save to both JSON and CSV
        json_path = scraper.save_to_json()
        csv_path = scraper.save_to_csv()

        logger.info("Scraping completed successfully!")
        logger.info(f"JSON saved to: {json_path}")
        logger.info(f"CSV saved to: {csv_path}")

    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
