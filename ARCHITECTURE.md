# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                         Morning Matcha                           │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐              ┌──────────────────┐
│                  │              │                  │
│     Frontend     │◄────────────►│     Backend      │
│   (Next.js)      │   REST API   │   (FastAPI)      │
│                  │              │                  │
└──────────────────┘              └────────┬─────────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
              ┌─────▼──────┐       ┌─────▼──────┐       ┌─────▼──────┐
              │            │       │            │       │            │
              │  Crawler   │       │  Database  │       │   OpenAI   │
              │  Engine    │       │ PostgreSQL │       │    API     │
              │            │       │            │       │            │
              └────────────┘       └────────────┘       └────────────┘
                    │
              ┌─────▼──────┐
              │            │
              │ Scheduler  │
              │ (APScheduler)│
              │            │
              └────────────┘
```

---

## Components

### 1. Frontend (Next.js)

**Location:** `/client`

**Responsibilities:**

- Display curated article feed
- User interactions (read, favorite, archive)
- Trigger manual crawls
- Show statistics

**Key Files:**

- `src/app/page.tsx` - Main feed page
- `src/components/ArticleCard.tsx` - Article display component
- `src/lib/api.ts` - API client

**Tech Stack:**

- Next.js 14 (App Router)
- React 18
- TypeScript
- TailwindCSS
- Axios

---

### 2. Backend (FastAPI)

**Location:** `/server`

**Responsibilities:**

- REST API for articles
- Orchestrate crawling
- Store/retrieve data
- Schedule background jobs

**Key Files:**

- `main.py` - Application entry point
- `api/routes.py` - API endpoints
- `models/database.py` - Database models

**Endpoints:**

```
GET  /api/articles          - Get curated articles
GET  /api/articles/{id}     - Get single article
PATCH /api/articles/{id}    - Update article status
GET  /api/stats             - Get statistics
GET  /api/crawl-logs        - Get crawler logs
POST /api/crawl/trigger     - Manually trigger crawl
```

---

### 3. Crawler Engine

**Location:** `/server/crawler`

**Responsibilities:**

- Fetch content from configured sources
- Extract article metadata
- Handle different site structures
- Avoid duplicate articles

**Key Files:**

- `crawler/main.py` - Main crawler logic

**Supported Sources:**

- Hacker News
- Lobste.rs
- Custom sources (extensible)

**Flow:**

```
1. Load interests.yaml
2. For each source:
   - Fetch HTML
   - Parse with BeautifulSoup
   - Extract articles (title, URL, metadata)
3. Check for duplicates
4. Pass to AI curator
5. Save to database
```

---

### 4. AI Curator

**Location:** `/server/ai`

**Responsibilities:**

- Evaluate article relevance
- Generate summaries
- Extract key takeaways
- Identify topics

**Key Files:**

- `ai/curator.py` - AI curation logic

**Process:**

```
1. Receive article (title + URL)
2. Build prompt with user interests
3. Call OpenAI API
4. Parse response (JSON)
5. Return relevance score + metadata
```

**AI Prompt Structure:**

```
Context: User interests (topics, keywords)
Input: Article title + URL
Output: {
  relevance_score: 0-100,
  summary: "2-3 sentences",
  key_takeaways: ["point 1", "point 2"],
  topics: ["topic1", "topic2"]
}
```

---

### 5. Scheduler

**Location:** `/server/scheduler`

**Responsibilities:**

- Run crawler on schedule
- Handle cron configuration
- Manage background jobs

**Key Files:**

- `scheduler/jobs.py` - Job definitions

**Default Schedule:**

- 2 AM daily (configurable via `CRAWLER_SCHEDULE`)

---

### 6. Database

**Technology:** PostgreSQL (production) / SQLite (development)

**Schema:**

**Articles Table:**

```sql
CREATE TABLE articles (
    id INTEGER PRIMARY KEY,
    url VARCHAR UNIQUE NOT NULL,
    title VARCHAR NOT NULL,
    content TEXT,
    summary TEXT,
    source VARCHAR,
    author VARCHAR,
    published_at TIMESTAMP,

    -- AI curation
    relevance_score FLOAT,
    key_takeaways TEXT (JSON),
    topics TEXT (JSON),

    -- User actions
    is_read BOOLEAN DEFAULT FALSE,
    is_favorited BOOLEAN DEFAULT FALSE,
    is_archived BOOLEAN DEFAULT FALSE,

    -- Metadata
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

**Crawl Logs Table:**

```sql
CREATE TABLE crawl_logs (
    id INTEGER PRIMARY KEY,
    source VARCHAR,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    status VARCHAR,
    articles_found INTEGER,
    articles_added INTEGER,
    error_message TEXT
);
```

---

## Data Flow

### Overnight Crawl (Automated)

```
1. Scheduler triggers at 2 AM
   ↓
2. Crawler loads config (interests.yaml)
   ↓
3. For each source:
   - Fetch articles
   - Check if already exists
   - If new → send to AI curator
   ↓
4. AI evaluates relevance (0-100)
   ↓
5. If score >= 60 → Save to database
   ↓
6. User sees curated feed in morning
```

### User Reading (Interactive)

```
1. User opens frontend
   ↓
2. Frontend calls /api/articles
   ↓
3. Backend queries database (filtered/sorted)
   ↓
4. Frontend displays articles
   ↓
5. User marks as read/favorite
   ↓
6. Frontend calls PATCH /api/articles/{id}
   ↓
7. Backend updates database
```

---

## Configuration

### User Interests (`interests.yaml`)

```yaml
interests:
  topics: [AI, web dev, startups]
  keywords:
    high_priority: [breakthrough, research]
  exclude: [celebrity, sports]

sources:
  - url: https://news.ycombinator.com
    type: aggregator
    frequency: daily

curation:
  min_relevance_score: 60
  max_articles_per_day: 25
  generate_summaries: true
```

---

## Extensibility

### Adding New Sources

1. Create crawler function:

```python
async def crawl_new_source() -> List[Dict]:
    html = await fetch_url("https://source.com")
    soup = BeautifulSoup(html, 'html.parser')
    # Extract articles
    return articles
```

2. Register in `crawl_all_sources()`:

```python
if 'source.com' in url:
    articles = await crawl_new_source()
```

3. Add to `interests.yaml`:

```yaml
sources:
  - url: https://source.com
    type: custom
```

### Custom AI Models

Switch models via environment variable:

```bash
AI_MODEL=gpt-4-turbo-preview  # or claude-3-sonnet-20240229
```

### Alternative AI Providers

Edit `ai/curator.py` to use:

- Anthropic Claude
- Local models (Ollama)
- Custom endpoints

---

## Performance

### Optimization Strategies

1. **Concurrent Crawling**

   - Use `asyncio.gather()` for parallel fetches
   - Currently: Sequential (safe, predictable)

2. **Batch AI Curation**

   - `batch_curate()` method available
   - Process multiple articles in one API call

3. **Caching**

   - Add Redis for API caching
   - Cache article scores

4. **Database Indexing**
   - Indexes on: `url`, `relevance_score`, `created_at`
   - Consider full-text search for content

### Estimated Costs

**Small Scale (100 articles/day):**

- OpenAI API: ~$0.50/day ($15/month)
- Hosting: $5-10/month
- **Total: ~$20-25/month**

**Medium Scale (500 articles/day):**

- OpenAI API: ~$2.50/day ($75/month)
- Hosting: $10-20/month
- **Total: ~$85-95/month**

---

## Security Considerations

1. **API Keys**

   - Store in environment variables
   - Never commit to git
   - Rotate periodically

2. **CORS**

   - Configured for specific frontend URL
   - Update `FRONTEND_URL` in production

3. **Rate Limiting**

   - Consider adding to prevent abuse
   - Use FastAPI middleware

4. **Database**
   - Use SSL connections in production
   - Regular backups

---

## Monitoring & Debugging

### Check Crawler Status

```bash
# View logs
curl http://localhost:8000/api/crawl-logs

# Health check
curl http://localhost:8000/health
```

### Database Queries

```sql
-- Recent articles
SELECT title, relevance_score, created_at
FROM articles
ORDER BY created_at DESC
LIMIT 10;

-- Crawler success rate
SELECT status, COUNT(*)
FROM crawl_logs
GROUP BY status;
```

### Common Issues

1. **No articles appearing**

   - Check crawler logs
   - Verify API key
   - Lower `min_relevance_score` temporarily

2. **Low relevance scores**

   - Refine `interests.yaml`
   - Add more specific keywords
   - Adjust AI prompt in `ai/curator.py`

3. **Crawler timing out**
   - Increase `CRAWL_TIMEOUT`
   - Reduce sources
   - Check network connectivity

---

## Future Enhancements

- [ ] RSS feed support
- [ ] Reddit integration
- [ ] Twitter/X thread parsing
- [ ] Full article extraction (Readability)
- [ ] Email digest option
- [ ] Mobile app (React Native)
- [ ] Multiple user support
- [ ] Search functionality
- [ ] Content recommendations
- [ ] Browser extension

---

## License

MIT - Do whatever you want with it!
