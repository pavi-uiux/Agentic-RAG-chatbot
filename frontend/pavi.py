import streamlit as st
import requests
from datetime import datetime

# --- Page config ---
st.set_page_config(page_title="ChatBot", page_icon="💬", layout="wide")

# --- Initialize state ---
if "chats" not in st.session_state:
    st.session_state.chats = {}  # {chat_id: {"name": str, "messages": []}}
if "current_chat" not in st.session_state:
    st.session_state.current_chat = None
if "rename_chat" not in st.session_state:
    st.session_state.rename_chat = None

# --- Sidebar: Manage chats ---
st.sidebar.title("💬 Chat Sessions")

# New chat button
if st.sidebar.button("➕ New Chat"):
    chat_id = f"chat_{len(st.session_state.chats) + 1}"
    st.session_state.chats[chat_id] = {"name": "New Chat", "messages": []}
    st.session_state.current_chat = chat_id

# Show chats with menu
if st.session_state.chats:
    for chat_id, chat_data in list(st.session_state.chats.items()):
        col1, col2 = st.sidebar.columns([7, 1])

        # Select chat
        if col1.button(chat_data["name"], key=f"select_{chat_id}"):
            st.session_state.current_chat = chat_id

        # 3-dot menu
        with col2.popover("⋮"):
            st.markdown("### Options")
            if st.button("✏️ Rename", key=f"rename_{chat_id}"):
                st.session_state.rename_chat = chat_id
            if st.button("📦 Archive", key=f"archive_{chat_id}"):
                st.session_state.chats[chat_id]["archived"] = True
            if st.button("🗑️ Delete", key=f"delete_{chat_id}"):
                if chat_id == st.session_state.current_chat:
                    st.session_state.current_chat = None
                del st.session_state.chats[chat_id]
                st.rerun()

        # Inline rename input
        if st.session_state.rename_chat == chat_id:
            new_name = st.sidebar.text_input("Rename chat:", chat_data["name"], key=f"rename_input_{chat_id}")
            if st.sidebar.button("✅ Save", key=f"save_{chat_id}"):
                st.session_state.chats[chat_id]["name"] = new_name or "Untitled Chat"
                st.session_state.rename_chat = None
else:
    st.sidebar.info("Start a new chat to begin!")

# --- Main title ---
st.markdown("<h1 style='text-align: center; color: white;'>🤖 ChatBot</h1>", unsafe_allow_html=True)

# --- Input form & Chat display ---
if st.session_state.current_chat and st.session_state.current_chat in st.session_state.chats:
    col1, col2 = st.columns([1, 6])  # Plus button + Input box

    with col1.popover("➕"):
        st.write("📎 Attach file or image")
        uploaded_file = st.file_uploader(
            "Upload",
            type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
            label_visibility="collapsed"
        )

    with col2:
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input("Type your message...", "")
            submit_button = st.form_submit_button("Send")

    # Handle file upload
    if uploaded_file:
        file_name = uploaded_file.name
        if uploaded_file.type.startswith("image/"):
            st.session_state.chats[st.session_state.current_chat]["messages"].append(
                {"role": "user", "content": f"🖼️ Image uploaded: {file_name}", "time": datetime.now().strftime("%H:%M")}
            )
            st.session_state.chats[st.session_state.current_chat]["messages"].append(
                {"role": "user", "content": uploaded_file, "type": "image", "time": datetime.now().strftime("%H:%M")}
            )
        else:
            st.session_state.chats[st.session_state.current_chat]["messages"].append(
                {"role": "user", "content": f"📄 File uploaded: {file_name}", "time": datetime.now().strftime("%H:%M")}
            )

    # Handle text send
    if submit_button and user_input:
        st.session_state.chats[st.session_state.current_chat]["messages"].append(
            {"role": "user", "content": user_input, "time": datetime.now().strftime("%H:%M")}
        )
        try:
            res = requests.post("http://127.0.0.1:8000/chat", json={"message": user_input})
            reply = res.json().get("reply", "No reply received")
        except Exception as e:
            reply = f"Error connecting to API: {e}"

        st.session_state.chats[st.session_state.current_chat]["messages"].append(
            {"role": "assistant", "content": reply, "time": datetime.now().strftime("%H:%M")}
        )

    # --- Show chat ---
    for msg in st.session_state.chats[st.session_state.current_chat]["messages"]:
        align = "right" if msg["role"] == "user" else "left"
        color = "#ff7eb3" if msg["role"] == "user" else "#43cea2"

        if msg.get("type") == "image":  # show image bubble
            st.markdown(
                f"""
                <div style="text-align: {align}; margin: 10px;">
                    <div style="background:{color};padding:12px 18px;border-radius:12px;display:inline-block;color:white;">
                        🖼️ Image
                    </div>
                    <div style="font-size:10px;color:#222;">{msg['time']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.image(msg["content"], width=250)

        else:  # text/file bubble
            st.markdown(
                f"""
                <div style="text-align: {align}; margin: 10px;">
                    <div style="background:{color};padding:12px 18px;border-radius:12px;display:inline-block;color:white;">
                        {msg['content']}
                    </div>
                    <div style="font-size:10px;color:#222;">{msg['time']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
