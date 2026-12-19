# 🚀 Chatbot Deployment Guide

This guide will help you host your Hespress sentiment analysis chatbot for free.

## 📋 Prerequisites

- A GitHub account (free)
- Git installed on your computer
- A GitHub repository created

---

## 🎯 Option 1: Streamlit Community Cloud (RECOMMENDED)

This is the easiest and most reliable free hosting option.

### Step 1: Create a GitHub Repository

1. Go to https://github.com and sign in
2. Click **"New repository"**
3. Name it: `hespress-sentiment-chatbot`
4. Set to **Public** (required for free hosting)
5. Click **"Create repository"**
6. **IMPORTANT**: Do NOT initialize with README, .gitignore, or license

### Step 2: Push Your Code to GitHub

Open your terminal/command prompt in the project directory:

```bash
cd "C:\Users\anwar\Desktop\Projet_Hespress\Projet Hespress"

# Initialize git if not already done
git init

# Add all files
git add .

# Commit the changes
git commit -m "Initial commit - Hespress sentiment analysis chatbot"

# Add your GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/hespress-sentiment-chatbot.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 3: Deploy to Streamlit Cloud

1. Go to https://share.streamlit.io
2. Click **"Sign up with GitHub"** and log in
3. Click **"New app"**
4. Select your repository: `hespress-sentiment-chatbot`
5. Configure:
   - **App file**: `app.py`
   - **Main branch**: `main`
6. Click **"Deploy"**

### Step 4: Access Your App

Within 1-2 minutes, your app will be live at:
```
https://hespress-sentiment-chatbot.streamlit.app
```

---

## 🎯 Option 2: GitHub Pages (Alternative)

If you prefer GitHub Pages, follow these steps:

### Step 1: Create Repository (same as above)

### Step 2: Configure Streamlit

Create a file named `app.py` that uses Streamlit Cloud's built-in server:

```python
import sys
sys.path.append(".")

from src.preprocessing import nettoyer
import joblib
from pathlib import Path
import streamlit as st

# Load model
model_path = Path(__file__).parent / "models" / "modele_sentiment.joblib"
model = joblib.load(model_path)

# App configuration
st.set_page_config(
    page_title="Hespress Sentiment Analysis",
    page_icon="🇲🇦",
    layout="centered"
)

st.title("🇲🇦 Analyse de sentiment des commentaires Hespress")
st.markdown("Le modèle dit si un commentaire en arabe ou en darija est **négatif**, **neutre** ou **positif**.")

# Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Écrivez un commentaire..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Analyze sentiment
    cleaned = nettoyer(prompt)
    if cleaned:
        prediction = model.predict([cleaned])[0]
        sentiment_map = {"negative": "négatif", "neutral": "neutre", "positive": "positif"}

        with st.chat_message("assistant"):
            st.markdown(
                f'Ce commentaire est <b class="{prediction}">{sentiment_map[prediction]}</b>.',
                unsafe_allow_html=True
            )
        st.session_state.messages.append({"role": "assistant", "content": f"Ce commentaire est {sentiment_map[prediction]}."})
    else:
        st.error("Veuillez entrer un commentaire valide en arabe ou darija.")
```

### Step 3: Deploy

1. Push the updated code to GitHub
2. Go to Settings → Pages
3. Select branch: `main` and folder: `/ (root)`
4. Click Save
5. Wait 1-2 minutes
6. Access at: `https://YOUR_USERNAME.github.io/hespress-sentiment-chatbot`

---

## 🔧 Troubleshooting

### Issue: "No module named 'src'"
**Solution**: Ensure your app.py is at the root level and src folder is included in git.

### Issue: Model file not found
**Solution**: Make sure `models/modele_sentiment.joblib` is committed to GitHub.

### Issue: Streamlit app not loading
**Solution**:
1. Check if `requirements.txt` is in the repository
2. Verify the app file path is correct
3. Check GitHub Actions logs for errors

---

## 📊 Performance Tips

1. **Model Optimization**: The current model is already optimized
2. **Caching**: Streamlit automatically caches model loading
3. **Concurrency**: Streamlit Community Cloud handles multiple users

---

## 📈 Customization

### Change the App Name
Edit `app.py`:
```python
st.set_page_config(page_title="My Custom Name", ...)
```

### Change Colors
Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#FF5733"
backgroundColor = "#FFFFFF"
```

---

## 🎉 Success!

Your chatbot is now live! Share the link with others and let them test the sentiment analysis on Moroccan Arabic comments.

**Quick Links:**
- Streamlit Community Cloud: https://share.streamlit.io
- Your deployed app: https://hespress-sentiment-chatbot.streamlit.app

---

**Need Help?**
- Streamlit Docs: https://docs.streamlit.io
- GitHub Help: https://docs.github.com
