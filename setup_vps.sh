#!/bin/bash

# Hespress Chatbot VPS Setup Script
# This script sets up Streamlit on your VPS

echo "========================================"
echo "🚀 Hespress Chatbot VPS Setup"
echo "========================================"
echo ""

# Update system
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y
echo ""

# Install Python and dependencies
echo "🔧 Installing Python and pip..."
sudo apt install python3 python3-pip python3-venv -y
echo ""

# Create project directory
echo "📁 Creating project directory..."
sudo mkdir -p /opt/hespress-chatbot
sudo chown $USER:$USER /opt/hespress-chatbot
cd /opt/hespress-chatbot
echo ""

# Create Python virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo ""

# Install Streamlit and dependencies
echo "📥 Installing Streamlit and dependencies..."
pip install --upgrade pip
pip install streamlit joblib scikit-learn torch transformers nltk
echo ""

# Create .streamlit directory
echo "⚙️  Creating Streamlit configuration..."
mkdir -p .streamlit
cat > .streamlit/config.toml << EOF
[server]
port = 8501
headless = true

[theme]
base = "dark"
primaryColor = "#5B7CFA"
backgroundColor = "#11141C"
secondaryBackgroundColor = "#1D2230"
textColor = "#E8EBF4"
EOF
echo ""

# Create app.py
echo "📝 Creating app.py..."
cat > app.py << 'PYTHON_SCRIPT'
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
PYTHON_SCRIPT
echo ""

# Create systemd service
echo "🔧 Creating systemd service..."
sudo tee /etc/systemd/system/hespress-chatbot.service << EOF
[Unit]
Description=Hespress Chatbot Streamlit App
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/hespress-chatbot
Environment="PATH=/opt/hespress-chatbot/venv/bin"
ExecStart=/opt/hespress-chatbot/venv/bin/streamlit run app.py --server.port 8501 --server.headless true
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
echo "🚀 Starting Streamlit service..."
sudo systemctl daemon-reload
sudo systemctl enable hespress-chatbot
sudo systemctl start hespress-chatbot

# Check status
echo ""
echo "========================================"
echo "✅ Setup Complete!"
echo "========================================"
echo ""
echo "📊 Service Status:"
sudo systemctl status hespress-chatbot --no-pager
echo ""
echo "🌐 Your app is running at:"
echo "   Local: http://localhost:8501"
echo ""
echo "🔑 To get public access, use ngrok:"
echo "   ngrok http 8501"
echo ""
echo "📝 Check logs with:"
echo "   sudo journalctl -u hespress-chatbot -f"
echo ""
echo "🛑 Stop the service with:"
echo "   sudo systemctl stop hespress-chatbot"
echo "========================================"
