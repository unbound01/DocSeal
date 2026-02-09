# Hosting Guide - Quick Deploy for LinkedIn Demo

## 🎯 Recommended: Render.com (Free Tier)

**Perfect for demos** - Free, persistent, automatic HTTPS

### Quick Steps:

1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Evidence Sealing Service"
   git push
   ```

2. **Deploy on Render**:
   - Go to https://render.com
   - Click "New +" → "Web Service"
   - Connect GitHub repo
   - Settings:
     - Build: `pip install -r requirements-phase2.txt`
     - Start: `python evidence_service.py`
   - Click "Create"

3. **Done!** Your URL: `https://your-app.onrender.com`

---

## 🔒 Before Deploying

Create `.gitignore`:
```
keypair.bin
*.db
__pycache__/
.venv/
```

---

## 🧪 Test Your Deployment

1. Visit: `https://your-app.com/`
2. Click "Launch Application"
3. Seal a document
4. Verify it works
5. Share on LinkedIn!

---

## 🚀 Other Options

- **Railway.app** - $5 free credit/month
- **Fly.io** - Always-on free tier
- **PythonAnywhere** - Python-specific hosting

---

## 📱 Share on LinkedIn

```
🚀 Just deployed my Evidence Sealing Service!

Live demo: https://your-app.com

✅ Post-Quantum Cryptography
✅ Tamper Detection
✅ Append-Only Ledger

Try it out! #Cryptography #Python
```
