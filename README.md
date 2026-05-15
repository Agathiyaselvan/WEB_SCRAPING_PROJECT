# Airbnb Goa Vacation Rental Scraper

A Playwright-based web scraping system for collecting vacation rental data from Airbnb.co.in for Goa during Good Friday Weekend (April 18-20, 2026).

## Project Structure

```
SCRAPING_ASSESSMENT/
├── src/
│   ├── scraper/
│   │   └── airbnb_scraper.py      # Main Playwright scraper
│   ├── database/
│   │   └── db.py                  # SQLAlchemy database models
│   ├── utils/
│   │   └── data_processor.py       # Data processing utilities
│   ├── config.py                  # Configuration settings
│   └── __init__.py
├── data/                          # Scraped data storage
├── logs/                          # Application logs
├── main.py                        # Entry point
├── requirements.txt               # Python dependencies
└── README.md
```

## Features

- **Playwright Browser Automation**: Reliable web scraping with JavaScript support
- **SQLite Database**: Persistent storage of rental listings
- **Data Processing**: Cleaning and validation of scraped data
- **Report Generation**: Summary statistics and analysis
- **JSON Export**: Structured data export
- **Comprehensive Logging**: Detailed operation logs

## Installation

### Prerequisites
- Python 3.8+
- pip or conda

### Setup Steps

1. **Clone/Navigate to project**:
   ```powershell
   cd c:\Users\AgathiyaSelvan\Documents\SCRAPING_ASSESSMENT
   ```

2. **Create virtual environment** (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**:
   ```powershell
   playwright install
   ```

## Usage

### Run the scraper:
```powershell
python main.py
```

### Using the scraper in your own code:
```python
import asyncio
from src.scraper.airbnb_scraper import AirbnbScraper

async def scrape():
    scraper = AirbnbScraper(headless=True)
    await scraper.scrape_goa_rentals(
        check_in="2026-04-18",
        check_out="2026-04-20"
    )

asyncio.run(scrape())
```

### Access database:
```python
from src.database.db import Database

db = Database()
listings = db.get_all_listings()
for listing in listings:
    print(f"{listing.title} - ₹{listing.price}")
```

## Configuration

Edit `src/config.py` to customize:
- Scraper behavior (headless mode, timeouts)
- Database location
- Check-in/check-out dates
- Features to enable/disable
- Logging settings

## Data Schema

Each listing includes:
- `title`: Property name
- `price`: Nightly rate
- `rating`: Guest rating (0-5)
- `reviews`: Number of reviews
- `url`: Airbnb listing URL
- `image_url`: Property image
- `location`: Location details
- `property_type`: Type of accommodation
- `check_in/check_out`: Booking dates
- `scraped_at`: Timestamp of data collection

## Logging

Logs are saved to `logs/` directory with detailed timestamps and operation information.

## Important Notes

- **Terms of Service**: Ensure web scraping complies with Airbnb's terms
- **Rate Limiting**: The scraper includes delays to be respectful to servers
- **User Agent**: Includes realistic browser identification
- **Error Handling**: Comprehensive error logging and recovery

## Troubleshooting

1. **Playwright not found**: Run `playwright install`
2. **Database errors**: Check write permissions in `data/` directory
3. **Timeout issues**: Adjust `timeout` in `src/config.py`
4. **Navigation failures**: Check internet connection and Airbnb accessibility

## Dependencies

- `playwright`: Browser automation
- `sqlalchemy`: ORM for database
- `pandas`: Data analysis
- `python-dotenv`: Environment configuration
- `pytest`: Testing framework

## License

Proprietary - Travel Agency Project

## Support

For issues or questions, check logs in the `logs/` directory for detailed error messages.
