# Smart Notes Summarizer 🧠

Smart Notes Summarizer is a lightweight web app that converts long, unstructured notes  
(PDF or plain text) into a **clear, structured, and actionable summary**.

The app produces a consistent output format:

- **TL;DR**
- **Key Points**
- **Action Items**
- **Open Questions**

It is designed to be simple to run locally, fast to use, and easy to extend.

---

## 🚀 Overview

Typical use cases:

- Summarizing **meeting notes** into clear actions and decisions.
- Turning **lecture / webinar notes** into a concise study summary.
- Distilling **reports / articles / PDFs** into key points and follow-ups.
- Organizing messy idea dumps into something readable and structured.

Instead of manually scanning pages of content, you upload or paste once  
and receive a structured markdown summary ready to store, share, or refine.

---

## ✨ Features

- **Multiple input options**
  - Upload a **PDF** (`.pdf`)
  - Upload a **Text file** (`.txt`)
  - Paste raw text directly into the app

- **Structured output**
  - Enforced markdown structure:
    - `# TL;DR`
    - `# Key Points`
    - `# Action Items`
    - `# Open Questions`

- **Handles long documents**
  - Paragraph-based chunking for large texts
  - Per-chunk summarization
  - Second-pass merge into one coherent global summary

- **Download support**
  - Download the final summary as a **Markdown (`.md`) file**

- **Simple architecture**
  - No database
  - No authentication
  - Local Streamlit app + OpenAI API

---

## 🧰 Tech Stack

- **Language:** Python 3.9+
- **Frontend:** [Streamlit](https://streamlit.io/)
- **LLM Integration:** OpenAI Chat Completions API (`openai` Python SDK)
- **Document Parsing:** `PyPDF2`
- **Configuration:** `python-dotenv` for `.env` loading

---

## 📁 Project Structure

```text
smart-notes-summarizer/
├── app.py             # Streamlit application (UI and request flow)
├── summarizer.py      # Core logic: chunking + summarization + aggregation
├── requirements.txt   # Python dependencies
├── .env               # Environment variable 
└── README.md          # Project documentation
```

- `app.py`  
  Handles:
  - Streamlit layout
  - File upload / text input
  - Interaction with the summarization logic
  - Displaying and exporting the result

- `summarizer.py`  
  Contains:
  - `chunk_text(...)` – splits long text into manageable chunks  
  - `summarize_chunk(...)` – summarizes a single chunk using the LLM  
  - `summarize_long_text(...)` – orchestrates multi-chunk summarization and final merge

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/smart-notes-summarizer.git
cd smart-notes-summarizer
```

Replace `<your-username>` with your GitHub handle.

---

### 2. (Recommended) Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv .venv
.\.venv\Scripts\Activate
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes:

```text
streamlit
python-dotenv
openai
PyPDF2
```

You can pin exact versions later if needed.

---

### 4. Configure environment variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Open `.env` and set your OpenAI API key:

```text
OPENAI_API_KEY=sk-xxxxxx_your_real_key_here
```

The app reads `OPENAI_API_KEY` via `python-dotenv` and uses it for LLM calls.

---

### 5. Run the application

```bash
streamlit run app.py
```

Streamlit will start a local development server, typically at:

```text
http://localhost:8501
```

Open this URL in your browser.

---

## ▶️ Usage

### 1. Start the web app

After running `streamlit run app.py`, the main UI shows:

- Title and short description
- Two tabs:
  - **📄 Upload File**
  - **✍️ Paste Text**
- A sidebar with model and chunking settings

---

### 2. Provide input

You can use either of the two options:

#### Option A: Upload a file

1. Switch to the **“📄 Upload File”** tab.
2. Upload a file:
   - `.pdf` → text is extracted per page using `PyPDF2`
   - `.txt` → text is read directly
3. The raw text is assembled internally for summarization.

#### Option B: Paste text

1. Switch to the **“✍️ Paste Text”** tab.
2. Paste your notes, transcript, or any long-form text into the textarea.

If both input modes are used, the most recent non-empty input is used.

---

### 3. Adjust settings (optional)

On the left sidebar:

- **Model**  
  Select one of the configured models, for example:
  - `gpt-4.1-mini`
  - `gpt-4.1`
  - `gpt-4o-mini`

- **Max characters per chunk**  
  Set the approximate character limit per chunk (e.g., 4000).  
  Lower values → more but smaller chunks; higher values → fewer, larger chunks.

Defaults are chosen to be reasonable for typical documents.

---

### 4. Generate summary

1. Ensure text has been loaded (via file upload or paste).
2. Click **“🔍 Summarize”**.

The app will:

- Validate presence of `OPENAI_API_KEY`.
- Validate non-empty input content.
- Show a progress spinner while:
  - Chunking the input text.
  - Calling the LLM on each chunk.
  - Merging partial summaries into a final result.

---

### 5. Review and download result

When processing finishes:

- A **“📌 Structured Summary”** section appears.
- The output is displayed in markdown format with four sections:
  - `# TL;DR`
  - `# Key Points`
  - `# Action Items`
  - `# Open Questions`

You can also click:

- **“⬇️ Download Summary as Markdown”**  
  to save the result as `summary.md`.

This file can be stored in a knowledge base, synced to a repo, or shared with teammates.

---

## 🧠 Internal Design

### Chunking

`chunk_text(text: str, max_chars: int = 4000) -> List[str]`

- Splits text into paragraphs by newline.
- Aggregates paragraphs until the `max_chars` threshold is reached.
- Produces a list of chunks that are individually summarized.

### Summarization

`summarize_chunk(chunk: str, model: str) -> str`

- Uses a fixed system prompt that enforces the markdown structure.
- Calls the OpenAI Chat Completions API for each chunk.
- Returns a structured markdown summary for that specific piece of text.

### Aggregation

`summarize_long_text(text: str, model: str) -> str`

- If there is only one chunk → summarize directly.
- If multiple chunks:
  - Generates partial summaries for each chunk.
  - Concatenates them.
  - Sends them into a second LLM call with instructions to:
    - Remove redundancy
    - Merge insights
    - Produce one clean final summary in the same structure.

This two-pass strategy is simple but effective for long documents.

---

## ⚠️ Known Limitations

- **PDF extraction quality** depends on how the PDF was generated:
  - Scanned documents without embedded text will not extract properly.
- **Chunking is character-based**, not token-based:
  - In some edge cases, model context limits may still be approached.
- **No persistence**:
  - Summaries are not stored anywhere by default.
- **No authentication or multi-user separation**:
  - Intended for local or controlled use.

For production or multi-user environments, additional layers (auth, storage, monitoring) should be added.

---

## 🔧 Possible Extensions

Potential enhancements for future versions:

- Token-aware chunking using a tokenizer.
- Adjustable:
  - Summary length
  - Tone (e.g., formal / casual / technical)
- Additional output formats:
  - HTML
  - PDF
- Integration with:
  - Note-taking tools (Notion, Obsidian, etc.)
  - Task managers (e.g., auto-creating action items)
- Logging and cost tracking for OpenAI usage.
- Deployment to a cloud platform (Streamlit Cloud, Render, Fly.io, etc.).

---

## 🧪 Development Notes

To modify behavior:

- Change the **output structure / phrasing**:  
  Edit the `SYSTEM_PROMPT` in `summarizer.py`.

- Adjust **chunk sizes or strategy**:  
  Modify `chunk_text(...)`.

- Update **available models or defaults**:  
  Edit sidebar configuration in `app.py` and model arguments.

When experimenting, start with small sample documents before running large PDFs.

---

## 📄 License

```text
MIT License

Copyright (c) 2025 <Your Name>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights  
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell  
copies of the Software, and to permit persons to whom the Software is  
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in  
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR  
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,  
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE  
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER  
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,  
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN  
THE SOFTWARE.
```
