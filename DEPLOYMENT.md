# FinnacleDesk Deployment Guide

## Deploy to Railway.app

### Prerequisites
1. GitHub account
2. Railway.app account (sign up at https://railway.app)

### Steps

#### 1. Push Code to GitHub

```bash
# If you haven't created a GitHub repo yet:
# 1. Go to https://github.com/new
# 2. Create a new repository named "FinnacleDesk"
# 3. Don't initialize with README (we already have code)

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/FinnacleDesk.git

# Push code
git push -u origin main
```

#### 2. Deploy on Railway

1. Go to https://railway.app
2. Click "Start a New Project"
3. Choose "Deploy from GitHub repo"
4. Select your FinnacleDesk repository
5. Railway will auto-detect it's a Python app

#### 3. Configure Environment Variables

In Railway dashboard, go to your project → Variables tab, and add:

```
GEMINI_API_KEY=your_gemini_api_key_here
APP_NOW=2026-12-09T14:45:00+05:30
LANGSMITH_TRACING=false
LANGSMITH_PROJECT=finnacledesk
```

**Important:** 
- Copy `GEMINI_API_KEY` from your local `.env` file
- Keep `LANGSMITH_TRACING=false` to avoid tracing errors
- Or set up LangSmith properly if you want tracing

#### 4. Deploy

Railway will automatically:
- Install dependencies from `requirements.txt`
- Run the app using the command in `Procfile`
- Assign a public URL (e.g., `finnacledesk.up.railway.app`)

#### 5. Access Your App

Once deployed, Railway will give you a URL like:
```
https://finnacledesk-production.up.railway.app
```

Open it in your browser and use FinnacleDesk!

---

## Important Notes

### SQLite in Production
The current setup uses SQLite which works on Railway but has limitations:
- Data persists only within the deployment
- If Railway restarts the container, database resets
- For production, consider upgrading to PostgreSQL

### Costs
- Railway free tier: $5 credits/month
- After free tier: pay-as-you-go (~$5-10/month for small apps)
- Monitor usage in Railway dashboard

### Environment
- The app runs on `0.0.0.0:$PORT` (Railway assigns the port)
- Uses production server settings (no `--reload`)
- MCP server subprocess should work fine

---

## Troubleshooting

### Build Fails
- Check Railway logs for errors
- Ensure all dependencies are in `requirements.txt`
- Python version is 3.12 (specified in `runtime.txt`)

### App Crashes
- Check environment variables are set correctly
- Review Railway logs for error messages
- Ensure `GEMINI_API_KEY` is valid

### Database Issues
- SQLite resets on restarts
- Consider migrating to Railway's PostgreSQL addon for persistence
- Or use external database service

---

## Next Steps

After successful deployment:
1. Test all features (Q&A, receipt upload, claims)
2. Monitor logs in Railway dashboard
3. Set up custom domain (optional)
4. Consider adding PostgreSQL for data persistence
5. Set up monitoring/alerts
