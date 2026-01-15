# saiAI Deployment Guide

## Deploy Backend (Render.com)

1. **Create account** at [render.com](https://render.com)

2. **Create Web Service:**
   - Connect your GitHub repository
   - Root Directory: `saiai-backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment: `Python 3.11`

3. **Set environment variables:**
   - No additional variables needed

4. **Deploy:**
   - Click "Create Web Service"
   - Wait for deployment (~2-3 minutes)

5. **Note your backend URL:** `https://saiai-api.onrender.com`

---

## Deploy Frontend (Vercel)

1. **Create account** at [vercel.com](https://vercel.com)

2. **Import project:**
   - Connect your GitHub repository
   - Root Directory: `saiAI-frontend`
   - Framework: `React`

3. **Set environment variables:**
   - `REACT_APP_API_URL`: Your backend URL (e.g., `https://saiai-api.onrender.com`)

4. **Deploy:**
   - Click "Deploy"
   - Wait for deployment (~1 minute)

5. **Note your frontend URL:** `https://saiai-frontend.vercel.app`

---

## Deploy Backend (Railway alternative)

1. **Create account** at [railway.app](https://railway.app)

2. **Deploy:**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Select your repo and `saiai-backend` folder
   - Railway auto-detects Python

3. **Set PORT environment variable:**
   - Railway sets this automatically

4. **Deploy:**
   - Click "Deploy"
   - Wait for deployment

---

## Quick Deploy Links

| Service | URL | Instructions |
|---------|-----|--------------|
| **Render Backend** | https://render.com | Free tier available |
| **Vercel Frontend** | https://vercel.com | Free tier available |
| **Railway Backend** | https://railway.app | Generous free tier |

---

## After Deployment

1. **Update frontend env:**
   ```bash
   # In saiAI-frontend/.env.production
   REACT_APP_API_URL=https://your-backend-url.onrender.com
   ```

2. **Redeploy frontend** to pick up new API URL

3. **Test:**
   - Open frontend URL
   - Try uploading a video
   - Search for scenes

---

## Troubleshooting

### CORS Errors
If frontend can't reach backend:
- Check backend has CORS enabled for your frontend URL
- Update `app.add_middleware(CORSMiddleware, ...)` in `main.py`

### Video Upload Fails
- Backend needs file system storage (Render's ephemeral filesystem may cause issues)
- Consider using S3 for file storage in production

### OpenCV Issues
- Use `opencv-python-headless` for server deployments
- Remove GUI dependencies

---

## Production Checklist

- [ ] Backend deployed and running
- [ ] Frontend deployed with correct API URL
- [ ] CORS configured for production domains
- [ ] Environment variables set
- [ ] Health endpoint working (`/health`)
- [ ] Video upload tested
- [ ] Scene search tested
