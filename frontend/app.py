"""Streamlit UI; all model requests go through the separate backend."""
import os

import httpx
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
st.set_page_config(page_title="Local Chat", page_icon="💬", layout="centered")
st.title("Local Chat")
st.caption("Your conversations, powered by Ollama on your machine.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Chat settings")
    try:
        status_response = httpx.get(f"{BACKEND_URL}/health", timeout=7)
        status_response.raise_for_status()
        status = status_response.json()
        st.caption(f"Model: {status['model']}")
        if status["status"] == "ready":
            st.success("Ollama is ready")
        else:
            st.warning(f"Download the model: ollama pull {status['model']}")
    except (httpx.HTTPError, ValueError, KeyError):
        st.warning("Backend or Ollama is offline. See the README for startup steps.")
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1,
                            help="Lower values give more predictable responses.")
    if st.button("New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("History stays in this browser session. New chat clears it.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


def generate_reply():
    """Only save complete replies; retain failed prompts for retry."""
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking…"):
                response = httpx.post(
                    f"{BACKEND_URL}/chat",
                    json={"messages": st.session_state.messages, "temperature": temperature},
                    timeout=httpx.Timeout(310, connect=5),
                )
                response.raise_for_status()
                content = response.json()["content"]
            st.markdown(content)
            st.session_state.messages.append({"role": "assistant", "content": content})
        except httpx.HTTPStatusError as exc:
            try:
                detail = exc.response.json().get("detail", "Backend request failed.")
            except ValueError:
                detail = "Backend request failed. Check the backend logs."
            st.error(str(detail))
        except (httpx.RequestError, ValueError, KeyError):
            st.error("Could not get a reply. Check the backend and try again.")


pending = bool(st.session_state.messages and st.session_state.messages[-1]["role"] == "user")
if pending:
    if st.button("Retry reply"):
        generate_reply()
        st.rerun()

if prompt := st.chat_input("Ask anything…", disabled=pending):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    generate_reply()
    st.rerun()
