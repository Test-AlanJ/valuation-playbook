# Valuation Playbook - Python Backend

A robust stock valuation app using Flask + yfinance for reliable Yahoo Finance data.

## Features
- 20+ valuation metrics
- Automatic 0-5 ratings based on thresholds
- Weighted final score (Scale 15%, Growth 15%, Value 25%, Quality 25%, Risk 10%, Balance 10%)
- Works for Indian NSE stocks (auto-appends .NS)
- Clean, responsive UI

## Local Setup

### 1. Install Python (3.9+)
Make sure you have Python installed: https://www.python.org/downloads/

### 2. Install Dependencies
```bash
cd valuation-app-python
pip install -r requirements.txt
```

### 3. Run the App
```bash
python app.py
```

### 4. Open in Browser
Go to: http://localhost:5000

---

## Deploy to Render.com (Free & Easy)

### Step 1: Create GitHub Repository
1. Go to https://github.com/new
2. Create a new repository (e.g., "valuation-playbook")
3. Upload all files from this folder

### Step 2: Deploy on Render
1. Go to https://render.com and sign up (free)
2. Click "New +" → "Web Service"
3. Connect your GitHub account
4. Select your repository
5. Configure:
   - **Name**: valuation-playbook
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
6. Click "Create Web Service"
7. Wait 2-3 minutes for deployment
8. Your app will be live at: `https://valuation-playbook.onrender.com`

---

## Deploy to Railway.app (Alternative)

### Step 1: Create GitHub Repository (same as above)

### Step 2: Deploy on Railway
1. Go to https://railway.app and sign up
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repository
4. Railway auto-detects Python and deploys
5. Click "Generate Domain" to get your URL

---

## Deploy to PythonAnywhere (Free)

### Step 1: Sign Up
1. Go to https://www.pythonanywhere.com
2. Create a free account

### Step 2: Upload Files
1. Go to "Files" tab
2. Create a new directory: `valuation-app`
3. Upload all files

### Step 3: Create Web App
1. Go to "Web" tab
2. Click "Add a new web app"
3. Choose "Flask"
4. Set source code directory to `/home/yourusername/valuation-app`
5. Set WSGI file to point to `app.py`

### Step 4: Install Dependencies
1. Go to "Consoles" → "Bash"
2. Run: `pip install --user -r valuation-app/requirements.txt`
3. Reload your web app

---

## API Endpoints

### POST /api/analyze
Analyze multiple stocks at once.

**Request:**
```json
{
  "tickers": ["ITC", "RELIANCE", "TCS"]
}
```

**Response:**
```json
{
  "results": [
    {
      "ticker": "ITC.NS",
      "name": "ITC Limited",
      "sector": "Consumer Defensive",
      "metrics": { ... },
      "ratings": { ... },
      "categoryScores": { ... },
      "finalScore": 3.45
    }
  ]
}
```

### GET /api/analyze/{ticker}
Analyze a single stock.

**Example:** `/api/analyze/RELIANCE`

---

## Rating Thresholds

| Metric | 0 | 1 | 2 | 3 | 4 | 5 |
|--------|---|---|---|---|---|---|
| Revenue (Cr) | <1K | <5K | <20K | <50K | <100K | >100K |
| Market Cap (Cr) | <1K | <5K | <20K | <100K | <500K | >500K |
| PEG | >3 | <3 | <2.5 | <2 | <1.5 | <1 |
| CAGR % | <0 | <5 | <10 | <15 | <20 | >20 |
| PE/Industry | >1.5 | <1.5 | <1.2 | <1 | <0.8 | <0.6 |
| ROIC % | <5 | <10 | <15 | <20 | <30 | >30 |
| ROE % | <8 | <12 | <15 | <20 | <30 | >30 |
| Volatility % | >30 | <30 | <25 | <20 | <15 | <10 |
| Beta | >1.5 | <1.5 | <1.2 | <1 | <0.8 | <0.6 |

---

## Troubleshooting

### "No data found" error
- Check if the ticker symbol is correct
- Indian stocks need .NS suffix (auto-added)
- Some small companies may not have data

### Slow response
- First request may be slow (cold start)
- yfinance fetches data in real-time
- Consider caching for production

### Missing metrics
- Some metrics depend on available data
- N/A is shown when data is unavailable
