# Zillow Scraper Setup Guide

## Quick Start (Already Configured!)

Your scraper is ready to use! The API key has been moved to a `.env` file for security.

```bash
cd ~/scraper
source ~/venv/bin/activate
python scrap.py
```

## Security Setup ✅ Complete

### What Was Done:

1. **API Key Removed from Code**
   - The Scrapfly API key is no longer hardcoded in `scrap.py`
   - Now loaded from `.env` file (which is gitignored)

2. **Environment Variables Setup**
   - Created `.env` file with your API key
   - Added `python-dotenv` package to load environment variables
   - Created `env.template` as a reference

3. **Git Protection**
   - `.env` is in `.gitignore` (won't be committed)
   - `env.template` can be committed (no secrets)
   - API key is safe from accidental commits

## How It Works

### File Structure:
```
~/scraper/
├── .env                    # Your API key (NEVER commit)
├── env.template           # Template (safe to commit)
├── .gitignore            # Protects .env
├── scrap.py              # Code (no secrets!)
└── requirements.txt      # Dependencies
```


### How Code Loads It:
```python
from dotenv import load_dotenv
import os

load_dotenv()
SCRAPFLY_API_KEY = os.getenv('SCRAPFLY_API_KEY')
```

## For New Users / Team Members

If someone else needs to run this:

1. **Clone the repository**
   ```bash
   git clone <your-repo>
   cd scraper
   ```

2. **Copy the template**
   ```bash
   cp env.template .env
   ```

3. **Add their API key**
   ```bash
   # Edit .env and replace 'your_api_key_here' with actual key
   nano .env
   ```

4. **Install dependencies**
   ```bash
   source ~/venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Run the scraper**
   ```bash
   python scrap.py
   ```

## Verify Git Protection

Check that `.env` is ignored:
```bash
cd ~/scraper
git status
```

You should NOT see `.env` in the list of changes.

## Getting Your API Key

If you need a new API key:
1. Go to https://scrapfly.io/dashboard
2. Create an account or log in
3. Copy your API key
4. Add to `.env` file

## Troubleshooting

### Error: "SCRAPFLY_API_KEY not found"
**Solution:** Create `.env` file:
```bash
cp env.template .env
# Then edit .env with your actual API key
```

### Error: "No module named 'dotenv'"
**Solution:** Install python-dotenv:
```bash
source ~/venv/bin/activate
pip install python-dotenv
```

### API Key Still in Git History?
If you already committed the API key, you'll need to:
1. Rotate your API key at https://scrapfly.io/dashboard
2. Update `.env` with new key
3. (Optional) Clean git history with BFG or git-filter-repo

## Best Practices

✅ **DO:**
- Keep `.env` file in `.gitignore`
- Use `env.template` for documentation
- Rotate API keys if exposed
- Use different keys for different environments

❌ **DON'T:**
- Never commit `.env` file
- Never share API keys in chat/email
- Don't hardcode secrets in code
- Don't screenshot files with API keys

## Additional Environment Variables

You can add more secrets to `.env`:
```bash
# .env
SCRAPFLY_API_KEY=your_key_here
DATABASE_PASSWORD=your_password
AWS_SECRET_KEY=your_secret
```

Then load them:
```python
db_password = os.getenv('DATABASE_PASSWORD')
aws_secret = os.getenv('AWS_SECRET_KEY')
```

