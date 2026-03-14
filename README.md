# 📊 Social Sentiment Analyzer

> Upload a CSV of social media comments and get AI-powered 
> sentiment analysis — powered by GPT-4o.

## 🚩 Problem
Manually reading hundreds of comments to understand 
audience reaction is slow and inconsistent.

## ✅ Solution
Upload a CSV export from any platform — Instagram, Twitter, 
or any social tool — and get instant AI analysis with charts, 
emotion detection, and an executive summary.

## ✨ Features
- Positive / Negative / Neutral breakdown
- Emotion detection (happy, angry, sad, surprised)
- AI-written executive summary
- Most liked, most positive, most negative highlights
- Filterable per-comment sentiment table

## 🛠 Tech Stack
Python · FastAPI · GPT-4o · Pandas · Chart.js

## 🚀 Quick Start

### 1. Clone the repo
git clone https://github.com/HEMANTHCHUNDURU/social-sentiment-analyzer
cd social-sentiment-analyzer

### 2. Install dependencies
pip install -r requirements.txt

### 3. Add your API key
cp .env.example .env
# Add your OPENAI_API_KEY

### 4. Start the server
uvicorn app:app --reload

### 5. Open browser
http://localhost:8000

## 📁 CSV Format
Your CSV must have these columns:
username, comment, likes, date

## 💭 What I'd Do Next
- Add Twitter/X API integration
- Keyword extraction and word cloud
- Trend analysis over time
- Competitor comparison view
```

---

### Step 4 — Create `.env.example`
```
OPENAI_API_KEY=sk-your-key-here