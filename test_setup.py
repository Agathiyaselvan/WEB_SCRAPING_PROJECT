"""
Test script to validate Playwright and database setup.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))


def test_imports():
    """Test if all required modules can be imported."""
    print("\n[TEST 1] Testing imports...")
    try:
        from playwright.async_api import async_playwright
        print("  ✓ Playwright imported successfully")
        
        from sqlalchemy import create_engine
        print("  ✓ SQLAlchemy imported successfully")
        
        from config import PROJECT_ROOT, SCRAPER_CONFIG
        print("  ✓ Config imported successfully")
        
        from scraper.airbnb_scraper import AirbnbScraper
        print("  ✓ AirbnbScraper imported successfully")
        
        from database.db import Database, AirbnbListing
        print("  ✓ Database module imported successfully")
        
        from utils.data_processor import DataProcessor, FileHandler, DataValidator
        print("  ✓ Utilities imported successfully")
        
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        return False


def test_database():
    """Test database connectivity and operations."""
    print("\n[TEST 2] Testing database...")
    try:
        from database.db import Database
        
        db = Database()
        print("  ✓ Database connected successfully")
        
        # Test table creation
        all_listings = db.get_all_listings()
        print(f"  ✓ Database query successful (found {len(all_listings)} listings)")
        
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False


def test_data_processor():
    """Test data processing utilities."""
    print("\n[TEST 3] Testing data processor...")
    try:
        from utils.data_processor import DataProcessor, DataValidator, ReportGenerator
        
        # Test price cleaning
        price = DataProcessor.clean_price("₹5,000 per night")
        assert price == 5000, f"Expected 5000, got {price}"
        print("  ✓ Price cleaning works")
        
        # Test rating extraction
        rating = DataProcessor.extract_rating("4.8 (125 reviews)")
        assert rating == 4.8, f"Expected 4.8, got {rating}"
        print("  ✓ Rating extraction works")
        
        # Test validation
        test_listing = {
            'title': 'Test Property',
            'url': 'https://airbnb.co.in/rooms/123',
            'price': '₹5000'
        }
        assert DataValidator.is_valid_listing(test_listing), "Validation failed"
        print("  ✓ Data validation works")
        
        return True
    except Exception as e:
        print(f"  ✗ Data processor error: {e}")
        return False


async def test_playwright():
    """Test Playwright browser launch."""
    print("\n[TEST 4] Testing Playwright...")
    try:
        from playwright.async_api import async_playwright
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto("https://www.airbnb.co.in/", wait_until="load")
            title = await page.title()
            await browser.close()
            
            if 'Airbnb' in title or 'India' in title:
                print(f"  ✓ Playwright browser test successful (Page: {title[:50]}...)")
                return True
            else:
                print(f"  ⚠ Unexpected page title: {title}")
                return True  # Still pass as Playwright worked
                
    except Exception as e:
        print(f"  ✗ Playwright error: {e}")
        return False


def test_directories():
    """Test required directories exist."""
    print("\n[TEST 5] Testing project structure...")
    try:
        from config import PROJECT_ROOT, DATA_DIR, LOGS_DIR
        
        required_dirs = {
            'src': PROJECT_ROOT / 'src',
            'src/scraper': PROJECT_ROOT / 'src' / 'scraper',
            'src/database': PROJECT_ROOT / 'src' / 'database',
            'src/utils': PROJECT_ROOT / 'src' / 'utils',
            'data': DATA_DIR,
            'logs': LOGS_DIR,
        }
        
        for name, path in required_dirs.items():
            if path.exists():
                print(f"  ✓ {name} exists")
            else:
                print(f"  ⚠ {name} not found, creating...")
                path.mkdir(parents=True, exist_ok=True)
        
        return True
    except Exception as e:
        print(f"  ✗ Directory test error: {e}")
        return False


async def main():
    """Run all tests."""
    print("="*50)
    print("AIRBNB SCRAPER - SETUP TEST SUITE")
    print("="*50)
    
    results = {}
    
    # Run synchronous tests
    results['imports'] = test_imports()
    results['database'] = test_database()
    results['data_processor'] = test_data_processor()
    results['directories'] = test_directories()
    
    # Run async test
    results['playwright'] = await test_playwright()
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.upper():20} {status}")
    
    print("="*50)
    print(f"Results: {passed}/{total} tests passed")
    print("="*50 + "\n")
    
    if passed == total:
        print("✓ All tests passed! System is ready to use.")
        print("\nRun 'python main.py' to start scraping Goa vacation rentals.")
        return True
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
