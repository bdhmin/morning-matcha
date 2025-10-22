# Deployment Guide

## Overview

Morning Matcha consists of two parts:

1. **Backend** (Python/FastAPI) - Crawler + API
2. **Frontend** (Next.js) - Web interface

Both can be hosted on Railway, Render, or similar platforms.

---

## Option 1: Railway (Recommended) ⭐

### Why Railway?

- ✅ Easy background job support
- ✅ Built-in PostgreSQL
- ✅ Great free tier
- ✅ Simple GitHub integration

### Steps

1. **Sign up at [railway.app](https://railway.app)**

   - Connect your GitHub account

2. **Push your code to GitHub**

   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

3. **Deploy Backend**

   - New Project → "Deploy from GitHub repo"
   - Select `morning-matcha`
   - Railway will auto-detect Python
   - Go to Variables tab, add:
     ```
     OPENAI_API_KEY=sk-...
     PORT=8000
     ENVIRONMENT=production
     ```

4. **Add Database**

   - Click "+ New" → "Database" → "PostgreSQL"
   - Railway auto-sets `DATABASE_URL` ✅

5. **Deploy Frontend**

   - "+ New" → "GitHub Repo" (same repo)
   - Settings → Change root directory to `/client`
   - Variables:
     ```
     NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app
     ```

6. **Get Your URLs**

   - Backend: Settings → Generate Domain
   - Frontend: Settings → Generate Domain
   - Update `NEXT_PUBLIC_API_URL` with backend URL

7. **Done!** 🎉
   - Visit your frontend URL
   - Crawler will run automatically at 2 AM

### Cost

- Free tier: Good for testing
- ~$5-10/month with database and two services

---

## Option 2: Render

### Steps

1. **Backend Web Service**

   - New → Web Service
   - Connect GitHub repo
   - Settings:

     - Name: `morning-matcha-server`
     - Root Directory: `server`
     - Environment: Python 3
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `python main.py`

   - Environment Variables:
     ```
     OPENAI_API_KEY=sk-...
     PORT=8000
     ENVIRONMENT=production
     ```

2. **Add PostgreSQL**

   - New → PostgreSQL
   - Copy Internal Database URL
   - Add to backend service:
     ```
     DATABASE_URL=<internal-database-url>
     ```

3. **Frontend Static Site**

   - New → Static Site
   - Root Directory: `client`
   - Build Command: `npm install && npm run build && npm run export`
   - Publish Directory: `out`

   - Environment Variable:
     ```
     NEXT_PUBLIC_API_URL=https://morning-matcha-server.onrender.com
     ```

### Cost

- Free tier available (services spin down after inactivity)
- ~$7/month for always-on backend + database

---

## Option 3: DigitalOcean/Linode (VPS)

For full control and lowest cost at scale:

### Setup

1. **Create Droplet** (Ubuntu 22.04)

   - Minimum: 1GB RAM, 1 vCPU ($6/month)

2. **SSH into server**

   ```bash
   ssh root@your-ip
   ```

3. **Install dependencies**

   ```bash
   apt update && apt upgrade -y
   apt install -y python3 python3-pip python3-venv nodejs npm postgresql
   ```

4. **Clone repo**

   ```bash
   cd /opt
   git clone https://github.com/your-username/morning-matcha.git
   cd morning-matcha
   ```

5. **Setup backend**

   ```bash
   cd server
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

   # Create .env
   nano .env
   # Add your environment variables
   ```

6. **Setup systemd service**

   ```bash
   nano /etc/systemd/system/morning-matcha.service
   ```

   ```ini
   [Unit]
   Description=Morning Matcha API
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/opt/morning-matcha/server
   Environment="PATH=/opt/morning-matcha/server/venv/bin"
   ExecStart=/opt/morning-matcha/server/venv/bin/python main.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   systemctl enable morning-matcha
   systemctl start morning-matcha
   ```

7. **Setup frontend**

   ```bash
   cd /opt/morning-matcha/client
   npm install
   npm run build

   # Serve with nginx or pm2
   npm install -g pm2
   pm2 start npm --name "morning-matcha-web" -- start
   pm2 startup
   pm2 save
   ```

8. **Configure nginx** (reverse proxy)

   ```bash
   apt install -y nginx
   nano /etc/nginx/sites-available/morning-matcha
   ```

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
       }

       location / {
           proxy_pass http://localhost:3000;
           proxy_set_header Host $host;
       }
   }
   ```

   ```bash
   ln -s /etc/nginx/sites-available/morning-matcha /etc/nginx/sites-enabled/
   nginx -t
   systemctl restart nginx
   ```

9. **Setup SSL with Certbot**
   ```bash
   apt install -y certbot python3-certbot-nginx
   certbot --nginx -d your-domain.com
   ```

### Cost

- $6/month (1GB droplet)
- Most cost-effective for long-term

---

## Environment Variables Reference

### Backend

```bash
# Required
OPENAI_API_KEY=sk-...                      # OpenAI API key
DATABASE_URL=postgresql://user:pass@host/db # Database connection

# Optional
PORT=8000                                  # Server port
HOST=0.0.0.0                              # Bind address
ENVIRONMENT=production                     # production/development
CRAWLER_SCHEDULE=0 2 * * *                # Cron schedule (2 AM daily)
FRONTEND_URL=https://your-frontend.com    # For CORS
AI_MODEL=gpt-4-turbo-preview              # OpenAI model
```

### Frontend

```bash
NEXT_PUBLIC_API_URL=https://your-api.com  # Backend API URL
```

---

## Post-Deployment Checklist

- [ ] Backend is running and accessible
- [ ] Frontend loads correctly
- [ ] Can trigger manual crawl
- [ ] Articles appear in feed
- [ ] Database is connected
- [ ] Scheduled crawler works (check logs next morning)
- [ ] CORS is configured correctly
- [ ] Environment variables are set
- [ ] Domain/SSL configured (if applicable)

---

## Monitoring

### Check Backend Health

```bash
curl https://your-backend.com/health
```

### Check Crawler Logs

- Railway: View logs in dashboard
- Render: View logs in dashboard
- VPS: `journalctl -u morning-matcha -f`

### Database Access

- Railway: Connect via Railway CLI
- Render: Use provided connection URL
- VPS: `psql -U user -d morning_matcha`

---

## Troubleshooting

### Backend won't start

- Check environment variables
- Verify DATABASE_URL is correct
- Check logs for Python errors

### Frontend can't reach API

- Verify NEXT_PUBLIC_API_URL is correct
- Check CORS settings in backend
- Ensure backend is running

### Crawler not running

- Check CRAWLER_SCHEDULE format
- Verify OpenAI API key
- Check crawler logs
- Try manual trigger via API

### Database connection errors

- Verify DATABASE_URL format
- Check database is running
- Ensure network connectivity

---

## Scaling Tips

1. **Add more sources** in `interests.yaml`
2. **Increase crawl frequency** (adjust schedule)
3. **Upgrade database** for more articles
4. **Enable caching** with Redis
5. **Add CDN** for frontend assets

Happy deploying! 🚀
