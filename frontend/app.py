"""Streamlit frontend for Enterprise RAG."""
import streamlit as st
import requests
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Enterprise RAG", layout="wide", page_icon="🔐")

# Session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.messages = []

def login_screen():
    st.title("🔐 Enterprise RAG Login")
    username = st.text_input("Username (alice, bob, admin)")
    if st.button("Login"):
        resp = requests.post(f"{API_URL}/login", json={"username": username})
        if resp.status_code == 200:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Invalid user")

if not st.session_state.logged_in:
    login_screen()
    st.stop()

# Main interface
st.sidebar.markdown(f"**Logged in as:** `{st.session_state.username}`")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

st.title("📊 Enterprise RAG Assistant")

# Chat interface
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "citations" in msg:
            with st.expander("📎 Sources & Citations"):
                for c in msg["citations"]:
                    st.markdown(f"**[{c['id']}]** `{c['source']}` (score: {c['score']})")
                    st.caption(c['snippet'])

if prompt := st.chat_input("Ask about revenue, policies, logs..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Retrieving and generating..."):
        resp = requests.post(f"{API_URL}/query", json={"username": st.session_state.username, "query": prompt})

    if resp.status_code == 200:
        data = resp.json()
        answer = data["answer"]
        conf = data["confidence"]
        cites = data["citations"]
        # Build assistant message
        msg = {"role": "assistant", "content": answer, "citations": cites, "confidence": conf}
        st.session_state.messages.append(msg)
        with st.chat_message("assistant"):
            st.markdown(answer)
            col1, col2 = st.columns([1,2])
            col1.metric("Confidence", f"{conf:.0%}" if isinstance(conf, float) else conf)
            col2.progress(float(conf) if conf else 0, text="Relevance")
            with st.expander("📎 Sources & Citations"):
                for c in cites:
                    st.markdown(f"**[{c['id']}]** `{c['source']}` (score: {c['score']})")
                    st.caption(c['snippet'])
    else:
        st.error("Query failed. Please check backend connection.")