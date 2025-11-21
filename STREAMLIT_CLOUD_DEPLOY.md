# Deploy to Streamlit Community Cloud - FREE

This guide will help you deploy your Pipe Cutter Calculator to Streamlit Community Cloud for **FREE**. You'll get a permanent URL like `your-app.streamlit.app` that works on all devices.

## Time Required: 10-15 minutes

## What You'll Get

✅ **Free permanent URL** - Works forever at no cost  
✅ **Works on all devices** - iPhone, Android, computers, tablets  
✅ **Professional appearance** - All your styling, warnings, and features  
✅ **Always online** - 24/7 availability  
✅ **Easy updates** - Just upload new files when you make changes  

⚠️ **Requires internet** - Employees need WiFi or cellular data to access

## Step-by-Step Instructions

### Step 1: Download Your App Files

1. Download the entire `streamlit_deployment` folder from this Replit
2. Make sure you have these files:
   - `app.py` (your main application)
   - `requirements.txt` (dependencies list)
   - `.streamlit/config.toml` (configuration)
   - `attached_assets/` folder (with AFT logo)

### Step 2: Create a GitHub Account (If You Don't Have One)

Streamlit Cloud deploys from GitHub, so you need a free GitHub account.

1. Go to https://github.com
2. Click **"Sign up"**
3. Enter your email, create a password
4. Verify your email
5. **Free forever** - no payment needed

### Step 3: Upload Your App to GitHub

#### Option A: Using GitHub Website (Easiest)

1. Log in to https://github.com
2. Click the **"+"** icon (top right) → **"New repository"**
3. Name it: `aft-pipe-cutter` (or whatever you prefer)
4. Select **"Public"** (required for free Streamlit Cloud)
5. Check **"Add a README file"**
6. Click **"Create repository"**

7. **Upload your files:**
   - Click **"Add file"** → **"Upload files"**
   - Drag all files from the `streamlit_deployment` folder:
     - `app.py`
     - `requirements.txt`
     - `.streamlit` folder (drag the whole folder)
     - `attached_assets` folder (drag the whole folder)
   - Click **"Commit changes"**

#### Option B: Using GitHub Desktop (If You Prefer)

1. Download GitHub Desktop: https://desktop.github.com/
2. Install and log in
3. Click **"Create New Repository"**
4. Name: `aft-pipe-cutter`
5. Local path: Choose where to save it
6. Click **"Create repository"**
7. Copy all files from `streamlit_deployment` folder into this new folder
8. Click **"Commit to main"** → **"Publish repository"**

### Step 4: Sign Up for Streamlit Community Cloud

1. Go to https://streamlit.io/cloud
2. Click **"Sign up"**
3. Choose **"Continue with GitHub"**
4. Authorize Streamlit to access your GitHub account
5. **100% Free** - no credit card required

### Step 5: Deploy Your App

1. Once logged in, click **"New app"**
2. Fill in the form:
   - **Repository:** Select `aft-pipe-cutter` (or your repo name)
   - **Branch:** `main`
   - **Main file path:** `app.py`
3. Click **"Advanced settings"** (optional):
   - Python version: 3.11 (default is fine)
4. Click **"Deploy!"**

### Step 6: Wait for Deployment (2-5 minutes)

You'll see:
- "Your app is in the oven! 🔥"
- Progress indicator showing installation
- When ready, your app will appear!

### Step 7: Get Your URL and Share It

1. Your app URL will be something like:
   ```
   https://aft-pipe-cutter.streamlit.app
   ```
   Or:
   ```
   https://your-username-aft-pipe-cutter.streamlit.app
   ```

2. **Customize the URL (Optional):**
   - Click **Settings** in Streamlit Cloud dashboard
   - Change the app name to get a custom subdomain
   - Example: `pipecutter.streamlit.app`

3. **Share with employees:**
   - Send them the URL via email
   - Post it on company intranet
   - Add to employee handbook

## Using the App

### On Any Phone (iPhone or Android):

1. Open the URL in browser (Safari, Chrome, etc.)
2. The calculator loads immediately
3. Works just like the Replit version - all features included!

### Add to Home Screen (Optional):

**iPhone:**
1. Open the URL in Safari
2. Tap the Share button
3. Scroll down and tap **"Add to Home Screen"**
4. Name it "AFT Pipe Cutter"
5. Tap **"Add"**
6. An icon appears on your home screen!

**Android:**
1. Open the URL in Chrome
2. Tap the menu (⋮)
3. Tap **"Add to Home screen"**
4. Name it "AFT Pipe Cutter"
5. Tap **"Add"**
6. An icon appears on your home screen!

## Updating Your App

When you need to make changes:

1. **Update files on GitHub:**
   - Go to your GitHub repository
   - Click on `app.py`
   - Click the pencil icon (Edit)
   - Make your changes
   - Click **"Commit changes"**

2. **Streamlit Cloud automatically redeploys:**
   - Your app updates within 1-2 minutes
   - No manual redeployment needed
   - Employees see the new version immediately

## Troubleshooting

### "App failed to deploy"
- Check that all files uploaded correctly to GitHub
- Verify `requirements.txt` includes: streamlit, numpy, matplotlib
- Look at the deployment logs in Streamlit Cloud for error details

### "Module not found" error
- Make sure `requirements.txt` lists all dependencies
- Try adding specific versions:
  ```
  streamlit==1.28.0
  numpy==1.24.0
  matplotlib==3.7.0
  ```

### App is slow to load
- First load takes 10-20 seconds (normal)
- If app hasn't been used in a while, it "wakes up" (takes ~30 seconds)
- After waking, it's fast for everyone

### Image/logo not showing
- Make sure `attached_assets` folder uploaded to GitHub
- Check that the folder structure is correct:
  ```
  aft-pipe-cutter/
  ├── app.py
  ├── requirements.txt
  ├── .streamlit/
  │   └── config.toml
  └── attached_assets/
      └── We Work Best Under Pressure (1)_1762783025305.png
  ```

### Can't make repository public
- Streamlit Community Cloud requires public repositories
- Alternative: Upgrade to Streamlit Cloud Teams ($250/month) for private repos
- Or keep it public (no sensitive data in your app anyway)

## Privacy & Security

**Your app is public:**
- Anyone with the URL can access it
- This is fine for internal tools (just don't share the URL publicly)
- The URL is hard to guess: `aft-pipe-cutter-abc123.streamlit.app`
- No sensitive data is stored or transmitted
- All calculations happen in the browser

**To restrict access:**
- Don't advertise the URL publicly
- Share only with employees
- Consider adding a simple password screen in the app if needed

## Cost

**Streamlit Community Cloud:**
- ✅ 100% FREE
- ✅ No credit card required
- ✅ Unlimited usage for reasonable traffic
- ✅ Free forever for public apps

**If you need private deployment:**
- Streamlit Cloud Teams: $250/month
- Not necessary for most internal tools

## Support

**If you need help:**
- Streamlit Community Forum: https://discuss.streamlit.io/
- Streamlit Documentation: https://docs.streamlit.io/
- GitHub Issues: Report problems in your repository

## Summary

1. ✅ Download `streamlit_deployment` folder
2. ✅ Create free GitHub account
3. ✅ Upload files to GitHub repository (public)
4. ✅ Sign up for Streamlit Community Cloud (free)
5. ✅ Deploy app (one click)
6. ✅ Share URL with employees
7. ✅ Done! Your app is live forever, for free!

**Employees can now access your Pipe Cutter Calculator from any device, anywhere in the world!**

---

**Need help with any step?** The Streamlit community is very responsive and helpful!
