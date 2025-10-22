# Morning Matcha ☕

An AI-powered personal news crawler that fetches and curates content overnight for your morning reading.

## Architecture

```
morning-matcha/
├── server/          # Backend API + crawler
│   ├── crawler/     # Web crawling logic
│   ├── ai/          # AI relevance filtering
│   ├── api/         # FastAPI endpoints
│   └── scheduler/   # Background job scheduling
└── client/          # Frontend feed reader
    └── src/
```

## Tech Stack

**Backend:**

- Python 3.11+
- FastAPI (async API framework)
- SQLAlchemy (ORM)
- BeautifulSoup4 / Playwright (web scraping)
- APScheduler (job scheduling)
- OpenAI/Anthropic API (content curation)

**Frontend:**

- Next.js 14
- React
- TailwindCSS
- ShadCN UI components

**Database:**

- PostgreSQL (production)
- SQLite (local development)

## Hosting

**Recommended: Railway**

- Backend: Deploy Python app with scheduler
- Frontend: Deploy Next.js app
- Database: PostgreSQL add-on
- Cost: ~$5-10/month

**Alternative: Render**

- Free tier available (with limitations)
- Similar setup to Railway

## Getting Started

### 1. Clone and Setup

```bash
git clone <your-repo>
cd morning-matcha
```

### 2. Backend Setup

```bash
cd server
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
cp .env.example .env
# Add your API keys to .env
python main.py
```

### 3. Frontend Setup

```bash
cd client
npm install
npm run dev
```

### 4. Configure Your Interests

Edit `server/config/interests.yaml` to define:

- Topics you care about
- Sources to crawl
- Keywords to prioritize
- Content types (articles, papers, forums, etc.)

## How It Works

1. **Overnight Crawling** (2-6 AM)

   - Crawler visits configured sources
   - Extracts articles, content, metadata
   - Stores raw content in database

2. **AI Curation** (6-7 AM)

   - AI analyzes each piece of content
   - Scores relevance based on your interests
   - Generates summaries and key takeaways
   - Ranks and organizes content

3. **Morning Reading** (7 AM+)
   - Visit your personal feed
   - See curated content with AI summaries
   - Click through to full articles
   - Mark as read, save favorites

## Features

- 🤖 AI-powered relevance filtering
- 📊 Personalized content scoring
- 🎨 Clean, distraction-free reading UI
- 📱 Mobile responsive
- 🔖 Save favorites
- 📈 Track reading history
- ⚙️ Customizable sources and interests

## Environment Variables

```bash
# AI
OPENAI_API_KEY=your_key_here
# or
ANTHROPIC_API_KEY=your_key_here

# Database
DATABASE_URL=postgresql://user:pass@host:5432/morning_matcha

# Server
PORT=8000
CRAWLER_SCHEDULE="0 2 * * *"  # 2 AM daily
```

## Deployment

### Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and init
railway login
railway init

# Deploy backend
cd server
railway up

# Deploy frontend
cd ../client
railway up
```

### Render

- Push to GitHub
- Connect repo to Render
- Create Web Service (backend)
- Create Static Site (frontend)
- Add PostgreSQL database
- Configure environment variables

## License

MIT
