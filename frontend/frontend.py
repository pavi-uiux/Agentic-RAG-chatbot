import streamlit as st
import requests
from datetime import datetime

# --- Page config ---
st.set_page_config(page_title="ChatBot", page_icon="💬", layout="wide")

# --- Force playful background ---
st.markdown(
    """
    <style>
    body {
        
        background: linear-gradient(to right, #fefcea, #f1da36);
    }
    /* Force all text to black */
    body, .stText, .css-18e3th9 p, .css-1v3fvcr p {
        color: black !important;
    }
    /* Input box styling */
    div[data-baseweb="input"] > input {
        border: 2px solid #ff6f61 !important;
        border-radius: 15px !important;
        padding: 10px !important;
        font-size: 16px;
    }
    /* Button styling */
    button[kind="primary"] {
        background-color: #ff6f61 !important;
        color: white !important;
        font-weight: bold !important;
        border-radius: 15px !important;
        padding: 8px 20px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("ChatBot")

# --- Initialize chat history ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Input form ---
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("Type your message here... ✨")
    submit_button = st.form_submit_button("Send ")

# --- Handle new messages ---
if submit_button and user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "time": datetime.now().strftime("%H:%M")
    })

    try:
        res = requests.post("http://127.0.0.1:8000/chat", json={"message": user_input})
        reply = res.json().get("reply", "No reply received")
    except Exception as e:
        reply = f"Error connecting to API: {e}"

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "time": datetime.now().strftime("%H:%M")
    })

# --- Display playful chat messages ---
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"""
        <div style="text-align: right; margin: 8px;">
            <p style="
                background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
                color: black;
                padding: 12px 20px;
                border-radius: 25px;
                display: inline-block;
                max-width: 70%;
                font-weight: bold;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
            ">{msg['content']} 🌟</p>
            <div style="font-size:10px; color:#555;">{msg['time']}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="text-align: left; margin: 8px;">
            <p style="
                background: linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%);
                color: black;
                padding: 12px 20px;
                border-radius: 25px;
                display: inline-block;
                max-width: 70%;
                font-weight: bold;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
            ">{msg['content']} ✨</p>
            <div style="font-size:10px; color:#555;">{msg['time']}</div>
        </div>
        """, unsafe_allow_html=True)
