@echo off
echo ========================================
echo 🚀 Hespress Chatbot Deployment Script
echo ========================================
echo.

echo Step 1: Creating GitHub repository...
echo Please run this command in your browser:
echo   https://github.com/new
echo.
echo Repository settings:
echo   - Name: hespress-sentiment-chatbot
echo   - Public: YES (required for free hosting)
echo   - DO NOT initialize with README, .gitignore, or license
echo.
pause

echo.
echo Step 2: Initializing git repository...
cd /d "C:\Users\anwar\Desktop\Projet_Hespress\Projet Hespress"
git init
echo.

echo Step 3: Adding all files...
git add .
echo.

echo Step 4: Committing changes...
git commit -m "Initial commit - Hespress sentiment analysis chatbot"
echo.

echo Step 5: Adding remote repository...
echo Replace YOUR_USERNAME with your actual GitHub username
set /p USERNAME="Enter your GitHub username: "
git remote add origin https://github.com/%USERNAME%/hespress-sentiment-chatbot.git
echo.

echo Step 6: Pushing to GitHub...
git branch -M main
git push -u origin main
echo.

echo ========================================
echo ✅ Code pushed to GitHub!
echo ========================================
echo.
echo Next steps:
echo 1. Go to https://share.streamlit.io
echo 2. Sign in with GitHub
echo 3. Click "New app"
echo 4. Select repository: hespress-sentiment-chatbot
echo 5. Click "Deploy"
echo.
echo Your app will be live in 1-2 minutes!
echo ========================================
pause
