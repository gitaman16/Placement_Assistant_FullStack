import json
import os

import httpx

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


async def ask_gemini(prompt: str) -> str:
    """Send a prompt to Gemini and return the plain text answer."""
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    url = GEMINI_URL.format(model=model)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    params = {"key": os.getenv("GEMINI_API_KEY")}

    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(url, params=params, json=payload)
        response.raise_for_status()

    
    # async with httpx.AsyncClient(timeout=90) as client:
    #     response = await client.post(url, params=params, json=payload)

    # print("STATUS:", response.status_code)
    # print("BODY:", response.text)
    # response.raise_for_status()


    data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"]


async def ask_gemini_json(prompt: str) -> dict:
    """Ask Gemini for a JSON answer and parse it safely."""
    text = await ask_gemini(prompt)

    # the model sometimes wraps JSON in a markdown code block
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()

    return json.loads(cleaned)

