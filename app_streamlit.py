"""
Hespress Sentiment Analysis Chatbot
Hosted on Streamlit Community Cloud

This app analyzes sentiment of Moroccan Arabic comments (Darija/Arabic)
"""

import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import joblib

# Import preprocessing
from src.preprocessing import nettoyer

# Configure page
st.set_page_config(
    page_title="Hespress Sentiment Analysis",
    page_icon="🇲🇦",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for better appearance
st.markdown("""
<style>
    .main {
        background-color: #f0f2f6;
    }
    h1 {
        color: #2563eb;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
    }
    .user-message {
        background-color: #2563eb;
        color: white;
    }
    .bot-message {
        background-color: white;
        color: #333;
    }
</style>
""", unsafe_allow_html=True)

# Page title and description
st.title("🇲🇦 Analyse de sentiment des commentaires Hespress")
st.markdown("""
This chatbot analyzes the sentiment of comments from the Moroccan news website Hespress.
It classifies comments as **positive**, **negative**, or **neutral** in Arabic or Darija.
""")

# Load model once at startup
@st.cache_resource
def load_model():
    """Load the sentiment analysis model"""
    model_path = Path(__file__).parent / "models" / "modele_sentiment.joblib"
    model = joblib.load(model_path)
    return model

try:
    model = load_model()
    st.success("✓ Model loaded successfully!")
except Exception as e:
    st.error(f"✗ Error loading model: {e}")
    st.stop()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Écrivez un commentaire en arabe ou darija..."):
    # Add user message to chat
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Process and analyze
    with st.chat_message("assistant"):
        with st.spinner("Analyzing sentiment..."):
            cleaned_text = nettoyer(prompt)

            if not cleaned_text:
                st.error("⚠️ Veuillez entrer un commentaire valide en arabe ou darija.")
                st.session_state.messages.append({"role": "assistant", "content": "⚠️ Veuillez entrer un commentaire valide en arabe ou darija."})
            else:
                # Make prediction
                prediction = model.predict([cleaned_text])[0]

                # Map predictions to French labels
                sentiment_map = {
                    "negative": "négatif",
                    "neutral": "neutre",
                    "positive": "positif"
                }

                # Get color class for HTML
                color_class = prediction

                # Create response with HTML styling
                response = f'Ce commentaire est <b class="{color_class}">{sentiment_map[prediction]}</b>.'
                st.markdown(response, unsafe_allow_html=True)

                # Add to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🇲🇦 Hespress Sentiment Analysis Chatbot</p>
    <p>Powered by Machine Learning • TF-IDF + Logistic Regression</p>
</div>
""", unsafe_allow_html=True)
