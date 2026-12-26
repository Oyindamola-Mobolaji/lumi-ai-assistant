
import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

# Load API key
# Load API key from local .env or Streamlit Cloud secrets
# Load API key from local .env or Streamlit Cloud secrets
# Load API key from local .env or Streamlit Cloud secrets
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

try:
    api_key = st.secrets.get("GEMINI_API_KEY", api_key)
except (FileNotFoundError, KeyError):
    pass

if not api_key:
    st.error("Gemini API key not found. Add GEMINI_API_KEY to your .env file or Streamlit secrets.")
    st.stop()

try:
    api_key = st.secrets.get("GEMINI_API_KEY", api_key)
except (FileNotFoundError, KeyError):
    pass

if not api_key:
    st.error("Gemini API key not found. Add GEMINI_API_KEY to your .env file or Streamlit secrets.")
    st.stop()

try:
    api_key = st.secrets.get("GEMINI_API_KEY", api_key)
except (FileNotFoundError, KeyError):
    pass

if not api_key:
    st.error("Gemini API key not found. Add GEMINI_API_KEY to your .env file or Streamlit secrets.")
    st.stop()

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# Page settings
st.set_page_config(
    page_title="Lumi - Ask Anything",
    page_icon="✨",
    layout="centered"
)

# Initialize conversations
if "conversations" not in st.session_state:
    st.session_state.conversations = [
        {"id": 1, "title": "New chat", "messages": []}
    ]
    st.session_state.active_chat_id = 1
    st.session_state.next_chat_id = 2

# Sidebar
with st.sidebar:
    st.title("🤖 Lumi")
    st.caption("Ask Anything")

    # New conversation
    if st.button("➕ New Chat", use_container_width=True):
        new_id = st.session_state.next_chat_id

        st.session_state.conversations.append({
            "id": new_id,
            "title": "New chat",
            "messages": []
        })

        st.session_state.active_chat_id = new_id
        st.session_state.next_chat_id += 1
        st.rerun()

    st.divider()
    st.subheader("Recent Conversations")

    # Display conversation history
    for chat in reversed(st.session_state.conversations):
        col1, col2 = st.columns([5, 1])

        with col1:
            label = chat["title"]

            if chat["id"] == st.session_state.active_chat_id:
                label = "● " + label

            if st.button(
                label,
                key=f"open_{chat['id']}",
                use_container_width=True
            ):
                st.session_state.active_chat_id = chat["id"]
                st.rerun()

        with col2:
            if st.button(
                "🗑️",
                key=f"delete_{chat['id']}",
                help="Delete conversation"
            ):
                st.session_state.conversations = [
                    c for c in st.session_state.conversations
                    if c["id"] != chat["id"]
                ]

                if not st.session_state.conversations:
                    new_id = st.session_state.next_chat_id
                    st.session_state.conversations.append({
                        "id": new_id,
                        "title": "New chat",
                        "messages": []
                    })
                    st.session_state.active_chat_id = new_id
                    st.session_state.next_chat_id += 1

                elif st.session_state.active_chat_id == chat["id"]:
                    st.session_state.active_chat_id = (
                        st.session_state.conversations[0]["id"]
                    )

                st.rerun()

    st.divider()

    # About section
    with st.expander("About Lumi"):
        st.write(
            "Lumi is an AI-powered question answering "
            "system designed to provide helpful answers "
            "across different topics."
        )

    with st.expander("Features"):
        st.write("💬 Ask questions")
        st.write("🧠 AI-generated answers")
        st.write("📚 Explore different topics")
        st.write("📥 Download conversations")

    st.caption("Powered by Google Gemini")
    st.caption("Version 1.0")

# Get the active conversation
active_chat = next(
    chat for chat in st.session_state.conversations
    if chat["id"] == st.session_state.active_chat_id
)

messages = active_chat["messages"]

# Main application
st.title("✨ Lumi")
st.subheader("Ask Anything")

# Welcome screen
if not messages:
    st.markdown("""
    Welcome to Lumi!

    I'm here to help you find answers, understand complex
    topics, learn new things, and explore ideas.

    **What would you like to know today?**
    """)

    st.divider()
    st.subheader("Try asking:")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📚 Explain a difficult topic"):
            st.session_state.pending_prompt = (
                "Explain a difficult topic in simple terms."
            )

        if st.button("💻 Ask a technology question"):
            st.session_state.pending_prompt = (
                "What are the uses of technology in business?"
            )

    with col2:
        if st.button("🌍 Learn something new"):
            st.session_state.pending_prompt = (
                "Teach me an interesting fact about the world."
            )

        if st.button("✍️ Understand a concept"):
            st.session_state.pending_prompt = (
                "Explain a complex concept with examples."
            )

# Display conversation
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Clear current conversation
if messages:
    if st.button("🗑️ Clear Current Chat"):
        messages.clear()
        active_chat["title"] = "New chat"
        st.rerun()

# Chat input
prompt = st.chat_input("Type your question here...")

if st.session_state.get("pending_prompt"):
    prompt = st.session_state.pop("pending_prompt")

if prompt:

    # Save user's question
    messages.append({
        "role": "user",
        "content": prompt
    })

    # Generate conversation title
    if active_chat["title"] == "New chat":
        active_chat["title"] = prompt[:35]
        if len(prompt) > 35:
            active_chat["title"] += "..."

    # Display question
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI answer
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                conversation = "\n".join(
                    f"{msg['role']}: {msg['content']}"
                    for msg in messages
                )

                stream = client.models.generate_content_stream(
                    model="gemini-3.5-flash",
                    contents=conversation
                )

                answer = ""
                response_placeholder = st.empty()

                for chunk in stream:
                    if chunk.text:
                        answer += chunk.text
                        response_placeholder.markdown(answer + "▌")

                response_placeholder.markdown(answer)

                messages.append({
                    "role": "assistant",
                    "content": answer
                })
                st.rerun()

            except Exception as e:
                st.error(f"Something went wrong: {e}")

# Download current conversation
if messages:
    chat_text = "\n\n".join(
        f"{msg['role'].capitalize()}: {msg['content']}"
        for msg in messages
    )

    st.download_button(
        label="📥 Download Conversation",
        data=chat_text,
        file_name="chat_history.txt",
        mime="text/plain"
    )
