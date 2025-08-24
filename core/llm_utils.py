# Groq API + Llama 3 prompts and helper functions
import os
import re
import json
import time
from groq import Groq

JSON_BLOCK_RE = re.compile(r"\{[\s\S]*\}")

def get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set.")
    return Groq(api_key=api_key)

def call_llm(messages, model="llama3-70b-8192", temperature=0.2, max_retries=2) -> str:
    client = get_groq_client()
    last_err = None
    for attempt in range(max_retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                top_p=1,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            last_err = e
            time.sleep(0.7 * (attempt + 1))
    raise RuntimeError(f"Groq LLM call failed: {last_err}")

def extract_json_block(text: str):
    m = JSON_BLOCK_RE.search(text)
    if not m:
        return None
    block = m.group(0)
    try:
        return json.loads(block)
    except Exception:
        try:
            block2 = re.sub(r",\s*([}\]])", r"\1", block)
            return json.loads(block2)
        except Exception:
            return None
