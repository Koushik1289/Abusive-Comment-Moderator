import streamlit as st
import google.generativeai as genai
import re

# ================================
# 🔑 CONFIGURATION
# ================================
st.set_page_config(page_title="YouTube Comment Moderator 🎥", page_icon="🎬", layout="wide")
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
else:
    st.error("API Key not found in secrets. Please check your secrets.toml file.")  # Replace with your actual Gemini API key

# ================================
# 🤖 GEMINI SETUP
# ================================
instruction = """
You are an AI moderation assistant.
Task:
1. Read the user's comment.
2. Detect its meaning (use multilingual understanding).
3. If the text contains abusive, offensive, sexual, hate, or inappropriate content — mark it as ABUSIVE.
4. If not — mark it as NON-ABUSIVE.
Respond STRICTLY in this format:
Abusive: Yes/No
Reason: <specific reason or 'None'>
"""

model = genai.GenerativeModel("gemini-2.5-flash", system_instruction=instruction)
chat = model.start_chat()

# ================================
# 🎨 PAGE LAYOUT & STYLES
# ================================
st.markdown("""
    <style>
        /* Main page background */
        .main {
            background-color: #000000;  /* full black background */
            color: white;
            font-family: 'Segoe UI', sans-serif;
        }

        /* Title & subtitle */
        .title {
            text-align: center;
            color: #FF0000;
            font-size: 2.5rem;
            font-weight: bold;
            padding: 10px;
        }
        .subtitle {
            text-align: center;
            color: #aaa;
            font-size: 1rem;
            margin-bottom: 20px;
        }

        /* Comment box (textarea / input) */
        textarea, input[type="text"] {
            background-color: #ffffff !important;  /* white background */
            color: #000000 !important;             /* black text */
            border: 1px solid #333 !important;
            border-radius: 8px;
            padding: 8px;
        }

        /* Existing comments */
        .comment {
            padding: 8px 12px;
            margin-bottom: 10px;
            border-radius: 6px;
            background-color: #1a1a1a;
        }

        /* Status colors */
        .good { color: #00FF00; font-weight: bold; }
        .bad { color: #FF5555; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)
# ================================
# 🎬 HEADER
# ================================
st.markdown("<div class='title'>YouTube Comment Moderator 🎥</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Select or paste a YouTube video link and add moderated comments below!</div>", unsafe_allow_html=True)

# ================================
# 📺 YOUTUBE VIDEO INPUT
# ================================
youtube_url = st.text_input("📎 Paste YouTube video URL here:", placeholder="e.g. https://www.youtube.com/watch?v=abcd1234")

video_id = None
if youtube_url:
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", youtube_url)
    if match:
        video_id = match.group(1)
        st.video(f"https://www.youtube.com/watch?v={video_id}")
    else:
        st.error("⚠️ Invalid YouTube URL")

# ================================
# 💬 COMMENT SECTION
# ================================
if video_id:
    st.markdown("<h3 style='color:white;'>💬 Comment Section</h3>", unsafe_allow_html=True)

    comment = st.text_area("Add your comment:", placeholder="Write something...", height=80)
    submit = st.button("Post Comment 🚀")

    if "comments" not in st.session_state:
        st.session_state.comments = []

    if submit and comment.strip():
        with st.spinner("Analyzing comment..."):
            response = chat.send_message(comment)
            result = response.text.strip()

        abusive = "Yes" in result
        reason = re.search(r"Reason:\s*(.*)", result)
        reason_text = reason.group(1) if reason else "Not specified"

        if abusive:
            st.markdown(f"<p class='bad'>⚠️ Comment blocked! Reason: {reason_text}</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p class='good'>✅ Comment uploaded successfully!</p>", unsafe_allow_html=True)
            st.session_state.comments.append(comment)

    # Show all comments
    if st.session_state.comments:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<h4 style='color:#aaa;'>📜 Approved Comments</h4>", unsafe_allow_html=True)
        for c in st.session_state.comments:
            st.markdown(f"<div class='comment'>{c}</div>", unsafe_allow_html=True)

else:
    st.info("👆 Paste a YouTube link above to start commenting.")

# ================================
# 🎯 FOOTER
# ================================
st.markdown("<br><hr><div style='text-align:center;color:#555;'></div>", unsafe_allow_html=True)
