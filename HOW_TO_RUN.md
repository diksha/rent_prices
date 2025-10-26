# How to Run the Zillow Scraper with Logging

## Overview
The scraper now uses Python's `logging` module. All scraping output goes to:
- **Console** (so you can watch progress in real-time)
- **Log file** (timestamped file saved automatically)

User input prompts remain on the console (not logged).

## Running the Script

### Basic Usage
```bash
cd ~/scraper
source ~/venv/bin/activate
python scrap.py
```

### What Happens:

1. **Logfile Created Automatically**
   - Format: `scraper_YYYYMMDD_HHMMSS.log`
   - Example: `scraper_20250126_143022.log`
   - Shown at startup

2. **Interactive Prompts** (on console only)
   - Enter city, state, zipcode
   - Enter price range, beds, baths
   - Select property types
   - Confirm before starting

3. **Scraping Output** (to both console AND logfile)
   - Progress updates
   - Property details found
   - Investment calculations
   - CSV save confirmations
   - Final summary

## Example Output

### Console shows:
```
================================================================================
ZILLOW PROPERTY SCRAPER - INVESTMENT ANALYSIS
================================================================================
Log file: scraper_20250126_143022.log
================================================================================

Enter your search criteria:
City (e.g., Apex): Apex
State code (e.g., NC, TN, CA): NC
...

[Interactive prompts continue]

2025-01-26 14:30:45 - INFO - ================================================================================
2025-01-26 14:30:45 - INFO - SCRAPING STARTED
2025-01-26 14:30:45 - INFO - Search Location: Apex, NC 27502
2025-01-26 14:30:45 - INFO - ================================================================================
2025-01-26 14:30:47 - INFO - Generated URL: https://www.zillow.com/...
2025-01-26 14:30:47 - INFO - Found 12 properties in search results
2025-01-26 14:30:47 - INFO - ================================================================================
2025-01-26 14:30:48 - INFO - [1/12] Processing property: 123 Main St, Apex, NC 27502
2025-01-26 14:30:48 - INFO -   Price: $325,000
...
```

### Logfile (`scraper_YYYYMMDD_HHMMSS.log`) contains:
- All the timestamped INFO/ERROR messages shown above
- Complete scraping history
- Perfect for reviewing later or troubleshooting

## Log Levels

The script uses these log levels:
- **INFO**: Normal operation (progress, data found, saves)
- **ERROR**: Problems scraping specific properties
- **WARNING**: Issues like no properties found

## Tips

1. **Watch progress in real-time**: Just run normally, output appears on screen
2. **Review later**: Check the timestamped `.log` file
3. **Troubleshooting**: Look for ERROR messages in the logfile
4. **Multiple runs**: Each run creates a new timestamped logfile

## Logfile Location

All logfiles are saved in the same directory as `scrap.py`:
```
~/scraper/
  ├── scrap.py
  ├── scraper_20250126_143022.log
  ├── scraper_20250126_154133.log
  └── zillow_properties.csv
```

## Clean Up Old Logs

```bash
# Delete logs older than 7 days
find ~/scraper -name "scraper_*.log" -mtime +7 -delete

# Or keep only the last 10 logs
cd ~/scraper
ls -t scraper_*.log | tail -n +11 | xargs rm
```

