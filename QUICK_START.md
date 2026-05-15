# Quick Start Guide - Airbnb Goa Scraper

## 📋 Prerequisites
- Windows/Mac/Linux
- Python 3.8 or higher
- Internet connection

## 🚀 Installation (5 minutes)

### Step 1: Open PowerShell and navigate to project
```powershell
cd c:\Users\AgathiyaSelvan\Documents\SCRAPING_ASSESSMENT
```

### Step 2: Create virtual environment (optional but recommended)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Run setup script
```powershell
python setup.py
```

This will:
- ✓ Upgrade pip
- ✓ Install all Python packages
- ✓ Install Playwright browsers
- ✓ Create necessary directories

## ✅ Verify Installation

Run the test script to verify everything works:
```powershell
python test_setup.py
```

You should see: **✓ All tests passed! System is ready to use.**

## 🏃 Run the Scraper

```powershell
python main.py
```

The scraper will:
1. Launch a browser (you'll see it open)
2. Navigate to Airbnb.co.in
3. Search for Goa vacation rentals (April 18-20, 2026)
4. Scroll and collect listings
5. Save data to JSON and database
6. Generate summary report

## 📊 Access Scraped Data

### View JSON output
Data is saved to: `data/goa_listings_YYYYMMDD_HHMMSS.json`

### Access database
```powershell
python
```

```python
from src.database.db import Database

db = Database()
listings = db.get_all_listings()
print(f"Total listings: {len(listings)}")

for listing in listings[:5]:
    print(f"\n{listing.title}")
    print(f"  Price: ₹{listing.price}")
    print(f"  Rating: {listing.rating}")
    print(f"  URL: {listing.url}")
```

Press `Ctrl+Z` then `Enter` to exit Python.

## 🔧 Configuration

Edit `src/config.py` to customize:
- `headless`: Set to `False` to see browser, `True` to run hidden
- `check_in`/`check_out`: Change dates for different search periods
- `scroll_count`: Number of times to scroll (more = more listings)
- Features: Enable/disable JSON, database, CSV export, reports

## 📝 Checking Logs

View detailed logs:
```powershell
# Latest log file
Get-Content (Get-ChildItem logs\ | Sort-Object LastWriteTime | Select-Object -Last 1).FullName -Tail 20
```

## ❓ Troubleshooting

### "Playwright not found"
```powershell
playwright install
```

### "Column already exists" (database error)
```powershell
# Delete old database and restart
Remove-Item data/airbnb_listings.db
python main.py
```

### Browser won't open
- Check internet connection
- Set `headless: False` in config.py to see browser
- Check logs for errors

## 📚 Project Structure

```
├── main.py              ← Run this!
├── src/
│   ├── scraper/        ← Playwright web scraper
│   ├── database/       ← Database storage
│   ├── utils/          ← Data processing
│   └── config.py       ← Settings
├── data/               ← Saved listings (JSON, CSV, SQLite)
├── logs/               ← Application logs
├── requirements.txt    ← Python packages
└── README.md           ← Full documentation
```

## 🎯 What It Does

1. **Scrapes** vacation rental listings from Airbnb.co.in for Goa
2. **Processes** raw data (price extraction, rating parsing, validation)
3. **Stores** data in SQLite database for queries
4. **Exports** data as JSON for further analysis
5. **Generates** summary statistics (average price, ratings, etc.)
6. **Logs** all operations for debugging

## 💡 Tips

- First run is slower (Playwright setup)
- Each scroll loads ~20 listings
- Use `scroll_count: 5-10` for better coverage
- Check `logs/` folder for detailed error messages
- Database stores only validated listings

## 🆘 Need Help?

1. Check logs: `logs/scraper_*.log`
2. Run tests: `python test_setup.py`
3. Ensure internet connection
4. Verify Python 3.8+: `python --version`
5. Reinstall Playwright: `playwright install`

---

**Good Friday Weekend (Goa) 2026: April 18-20** 🏖️

Ready? Run: `python main.py`
