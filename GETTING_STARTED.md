# Getting Started with Morning Matcha

## Quick Start (Local Development)

### 1. Backend Setup

```bash
cd server

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the server
python main.py
```

The API will be available at `http://localhost:8000`

### 2. Frontend Setup

```bash
cd client

# Install dependencies
npm install

# Set up environment
cp .env.local.example .env.local

# Run the development server
npm run dev
```

The web app will be available at `http://localhost:3000`

### 3. Test It Out

1. Open `http://localhost:3000` in your browser
2. Click "Refresh Feed" to trigger a manual crawl
3. Wait 30-60 seconds for articles to be fetched and curated
4. Browse your personalized feed!

## Customization

### Edit Your Interests

Edit `server/config/interests.yaml` to customize:

- Topics you care about
- Sources to crawl
- Relevance filtering
- Summary preferences

### Add New Sources

To add a new source:

1. Add it to `interests.yaml`:

```yaml
sources:
  - url: https://your-source.com
    type: custom
    selector: .article-link # CSS selector for links
    frequency: daily
```

2. Implement a crawler function in `server/crawler/main.py`:

```python
async def crawl_your_source() -> List[Dict]:
    # Your crawling logic here
    pass
```

3. Add it to `crawl_all_sources()`:

```python
if 'your-source.com' in url:
    articles = await crawl_your_source()
    all_articles.extend(articles)
```

## Deployment

### Deploy to Railway

1. **Create Railway Account**

   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Create New Project**

   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your `morning-matcha` repository

3. **Deploy Backend**

   - Create a service for the server
   - Set root directory to `/server`
   - Add environment variables:
     - `OPENAI_API_KEY`
     - `DATABASE_URL` (Railway will provide PostgreSQL)
   - Deploy!

4. **Deploy Frontend**

   - Create another service for the client
   - Set root directory to `/client`
   - Add environment variable:
     - `NEXT_PUBLIC_API_URL` = your backend URL
   - Deploy!

5. **Add PostgreSQL Database**
   - Click "New" → "Database" → "PostgreSQL"
   - Railway will automatically set `DATABASE_URL`

### Deploy to Render

1. **Backend (Web Service)**

   - Connect your GitHub repo
   - Root directory: `server`
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`
   - Add environment variables

2. **Frontend (Static Site)**
   - Root directory: `client`
   - Build command: `npm install && npm run build`
   - Publish directory: `out`

## Troubleshooting

### "No articles found"

- Check your `interests.yaml` configuration
- Verify the crawler is running (check logs)
- Try triggering a manual crawl

### "AI curation error"

- Verify your `OPENAI_API_KEY` is set correctly
- Check you have API credits available
- Try with a different model in `.env`

### Database errors

- For SQLite: make sure `morning_matcha.db` can be created
- For PostgreSQL: verify `DATABASE_URL` is correct

### CORS errors

- Make sure `FRONTEND_URL` in backend `.env` matches your frontend URL
- Check that both services are running

## Next Steps

- **Scheduling**: The crawler runs automatically at 2 AM (configurable via `CRAWLER_SCHEDULE`)
- **Monitoring**: Check `/api/crawl-logs` for crawler history
- **Optimization**: Adjust relevance thresholds in `interests.yaml`
- **Sources**: Add your favorite blogs, forums, and news sites

Enjoy your morning matcha! ☕
