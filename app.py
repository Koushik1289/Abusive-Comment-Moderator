import streamlit as st
import google.generativeai as genai
import re

# ================================
# 🔑 CONFIGURATION
# ================================
st.set_page_config(
    page_title="YouTube Comment Moderator 🎥",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Configure Gemini API
genai.configure(api_key="AIzaSyAtX1QJdv-y5xasT3elZ-fqQiPZUT8kwpY")  # Replace with your Gemini API key

# ================================
# 🤖 GEMINI SETUP
# ================================
instruction = """
You are an AI moderation assistant.
Task:
1. Understand the user's comment in ANY LANGUAGE.
2. Translate internally if needed.
3. Detect if it contains abusive, offensive, sexual, hate, or inappropriate content — mark it as ABUSIVE.
4. If clean — mark it as NON-ABUSIVE.
Respond STRICTLY in this format:
Abusive: Yes/No
Reason: <specific reason or 'None'>
"""

model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=instruction)
chat = model.start_chat()

# ================================
# 🎨 DARK THEME STYLING
# ================================
st.markdown("""
    <style>
        /* App background */
        .main {
            background: radial-gradient(circle at top, #141414 0%, #0d0d0d 100%);
            color: #ffffff;
            font-family: 'Inter', sans-serif;
        }

        /* Title */
        .title {
            text-align: center;
            color: #ff0000;
            font-size: 2.8rem;
            font-weight: 800;
            letter-spacing: 1px;
            text-shadow: 0 0 15px #ff0000aa;
            margin-bottom: 0;
        }

        .subtitle {
            text-align: center;
            color: #aaa;
            font-size: 1.1rem;
            margin-bottom: 25px;
        }

        /* Inputs and comments */
        textarea, input {
            background-color: #1a1a1a !important;
            color: white !important;
            border: 1px solid #333 !important;
            border-radius: 8px !important;
        }

        /* Buttons */
        div.stButton > button {
            background: linear-gradient(90deg, #ff0000, #ff4d4d);
            color: white;
            border: none;
            padding: 0.6rem 1.4rem;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 600;
            transition: 0.3s;
        }
        div.stButton > button:hover {
            background: linear-gradient(90deg, #ff4d4d, #ff0000);
            transform: scale(1.05);
        }

        /* Comments */
        .comment-section {
            margin-top: 25px;
        }

        .comment {
            background: #1b1b1b;
            padding: 10px 14px;
            margin-bottom: 10px;
            border-left: 4px solid #ff0000;
            border-radius: 8px;
        }

        .good {
            color: #00ff88;
            font-weight: 600;
        }
        .bad {
            color: #ff4d4d;
            font-weight: 600;
        }

        hr {
            border: none;
            border-top: 1px solid #333;
            margin: 20px 0;
        }
    </style>
""", unsafe_allow_html=True)

# ================================
# 🎬 HEADER
# ================================
st.markdown("<div class='title'>YouTube Comment Moderator 🎥</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Paste a YouTube link and post moderated comments below — powered by Gemini AI</div>", unsafe_allow_html=True)

# ================================
# 📺 YOUTUBE VIDEO INPUT
# ================================
youtube_url = st.text_input("📎 Paste YouTube video URL here:", placeholder="e.g. https://www.youtube.com/watch?v=dQw4w9WgXcQ")

video_id = None
if youtube_url:
    match = re.search(r"(?:v=|youtu\\.be/)([a-zA-Z0-9_-]{11})", youtube_url)
    if match:
        video_id = match.group(1)
        st.video(f"https://www.youtube.com/watch?v={video_id}")
    else:
        st.error("⚠️ Invalid YouTube URL")

# ================================
# 💬 COMMENT SECTION
# ================================
if video_id:
    st.markdown("<h3 style='color:#fff;margin-top:20px;'>💬 Comment Section</h3>", unsafe_allow_html=True)

    comment = st.text_area("Add your comment:", placeholder="Type your comment here...", height=90)
    submit = st.button("Post Comment 🚀")

    if "comments" not in st.session_state:
        st.session_state.comments = []

    if submit and comment.strip():
        with st.spinner("🔍 Moderating your comment..."):
            response = chat.send_message(comment)
            result = response.text.strip()

        abusive = "Yes" in result
        reason_match = re.search(r"Reason:\\s*(.*)", result)
        reason = reason_match.group(1) if reason_match else "Not specified"

        if abusive:
            st.markdown(f"<p class='bad'>⚠️ Comment blocked! Reason: {reason}</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p class='good'>✅ Comment uploaded successfully!</p>", unsafe_allow_html=True)
            st.session_state.comments.append(comment)

    # Show approved comments
    if st.session_state.comments:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<h4 style='color:#bbb;'>📜 Approved Comments</h4>", unsafe_allow_html=True)
        for c in st.session_state.comments:
            st.markdown(f"<div class='comment'>{c}</div>", unsafe_allow_html=True)
else:
    st.info("👆 Paste a YouTube video link above to start commenting.")

# ================================
# 🎯 FOOTER
# ================================
st.markdown("<br><hr><div style='text-align:center;color:#555;'></div>", unsafe_allow_html=True)
