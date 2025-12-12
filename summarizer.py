# summarizer.py

import os
from typing import List

from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def chunk_text(text: str, max_chars: int = 4000) -> List[str]:
   
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks = []
    current = ""

    for p in paragraphs:
        # +2 for the newline we’ll re-add
        if len(current) + len(p) + 2 <= max_chars:
            current += p + "\n\n"
        else:
            if current:
                chunks.append(current.strip())
            current = p + "\n\n"

    if current.strip():
        chunks.append(current.strip())

    return chunks


SYSTEM_PROMPT = """
You are an assistant that turns messy notes or long documents into structured,
actionable summaries.

Your output MUST be in this markdown structure:

# TL;DR
- ...

# Key Points
- ...

# Action Items
- ... (if none, write: "None identified.")

# Open Questions
- ... (if none, write: "None identified.")
""".strip()


def summarize_chunk(chunk: str, model: str = "gpt-4o-mini") -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Summarize the following notes:\n\n{chunk}",
            },
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()


def summarize_long_text(text: str, model: str = "gpt-4o-mini") -> str:
    """
    1. Chunk long text
    2. Summarize each chunk
    3. Summarize the summaries into a final structured output
    """
    chunks = chunk_text(text)

    if len(chunks) == 1:
        return summarize_chunk(chunks[0], model=model)

    partial_summaries = []
    for c in chunks:
        partial_summaries.append(summarize_chunk(c, model=model))

    combined = "\n\n\n".join(partial_summaries)

    # Second pass: global summary
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "You are given multiple partial summaries of one long document.\n"
                    "Merge them into ONE clean, non-repetitive summary using the same structure.\n\n"
                    f"{combined}"
                ),
            },
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()
