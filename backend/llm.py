import os
from openai import OpenAI


def get_client() -> OpenAI:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENROUTER_API_KEY. Set it in env or .env.")
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )


def chat_complete(system_prompt: str, user_prompt: str) -> str:
    model = os.getenv("OPENROUTER_MODEL", "tngtech/deepseek-r1t-chimera:free")
    client = get_client()

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""

import json
import re

def extract_json_object(text: str) -> dict:
    """
    Extract the first JSON object from model output.
    Handles cases where the model adds extra text around JSON.
    """
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        raise ValueError("Model did not return JSON.")
    return json.loads(m.group(0))
