# app.py

import io
import os

import streamlit as st
from dotenv import load_dotenv
from PyPDF2 import PdfReader

from summarizer import summarize_long_text

# Load .env
load_dotenv()

st.set_page_config(
    page_title="Smart Notes Summarizer",
    layout="wide",
)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


st.title("🧠 Smart Notes Summarizer")

st.write(
    "Upload your notes (PDF/TXT) or paste text below, and get a structured summary "
    "with TL;DR, key points, action items, and open questions."
)

# Sidebar config
st.sidebar.header("Settings")
model_choice = st.sidebar.selectbox(
    "Model",
    options=["gpt-4.1-mini", "gpt-4.1", "gpt-4o-mini"],  # adjust to what you have
    index=0,
)

max_chars = st.sidebar.slider(
    "Max chars per chunk", min_value=2000, max_value=8000, value=4000, step=1000
)

st.sidebar.markdown("---")
st.sidebar.markdown("Make sure `OPENAI_API_KEY` is set in your environment.")

# Input options
tab1, tab2 = st.tabs(["📄 Upload File", "✍️ Paste Text"])

input_text = ""

with tab1:
    uploaded = st.file_uploader(
        "Upload a PDF or TXT file", type=["pdf", "txt"], accept_multiple_files=False
    )
    if uploaded is not None:
        if uploaded.type == "text/plain":
            input_text = uploaded.read().decode("utf-8", errors="ignore")
        else:
            input_text = extract_text_from_pdf(uploaded.read())

with tab2:
    pasted = st.text_area(
        "Paste your notes here",
        height=300,
        placeholder="Paste any meeting notes, lecture notes, or long text...",
    )
    if pasted.strip():
        input_text = pasted.strip()

if st.button("🔍 Summarize", type="primary"):
    if not os.getenv("OPENAI_API_KEY"):
        st.error("OPENAI_API_KEY not set. Create a .env file or export it.")
    elif not input_text.strip():
        st.warning("Give me something to summarize: upload a file or paste text.")
    else:
        with st.spinner("Summarizing..."):
            summary = summarize_long_text(
                text=input_text,
                model=model_choice,
            )

        st.subheader("📌 Structured Summary")
        st.markdown(summary)

        st.download_button(
            "⬇️ Download Summary as Markdown",
            data=summary,
            file_name="summary.md",
            mime="text/markdown",
        )
        st.success("Summary generated!")