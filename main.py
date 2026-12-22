import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
app = FastAPI(title="Orbit Ask")
EXAMPLES = {
    "Why do sunsets look orange?": (
        "Sunlight takes a longer path through the atmosphere at sunset. Air molecules scatter blue light more strongly than red light, so much of the blue gets redirected before it reaches your eyes.\n\n"
        "The light that travels straight to you is richer in red and orange. Clouds can catch that warm light and spread the color across the sky."
    ),
    "Give me three weekend project ideas.": (
        "1. Build a one-button journal. Save one sentence each day and show a random memory each morning.\n\n"
        "2. Make a color scavenger hunt. Pick a color and photograph five things that match it.\n\n"
        "3. Design a study timer that grows a tiny pixel garden after every focused session."
    ),
    "Show me a Python list comprehension.": (
        "Start with a list of numbers and keep only the even ones. Square each number you keep.\n\n"
        "squares = [n ** 2 for n in range(1, 7) if n % 2 == 0]\n\n"
        "The result is [4, 16, 36]. The condition selects 2, 4 and 6 before the expression squares them."
    ),
}


class Question(BaseModel):
    prompt: str = Field(max_length=8000)


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/config")
def config():
    return {"demo": not KEY, "prompts": list(EXAMPLES)}


def chunks(prompt):
    if not KEY:
        answer = EXAMPLES[prompt]
        for i in range(0, len(answer), 10):
            time.sleep(0.035)
            yield answer[i:i + 10]
        return
    from google import genai
    from google.genai import types

    with genai.Client(api_key=KEY) as client:
        for part in client.models.generate_content_stream(
            model=MODEL, contents=prompt,
            config=types.GenerateContentConfig(max_output_tokens=1200),
        ):
            if part.text:
                yield part.text


@app.post("/ask")
def ask(question: Question):
    prompt = question.prompt.strip()
    if not prompt:
        raise HTTPException(400, "Enter a question first.")
    if not KEY and prompt not in EXAMPLES:
        raise HTTPException(400, "Demo mode supports the three suggested questions. Set GEMINI_API_KEY in .env and restart for custom questions.")

    def generate():
        try:
            for text in chunks(prompt):
                yield json.dumps({"chunk": text}) + "\n"
        except Exception:
            yield json.dumps({"error": "Gemini could not finish. Check your API key, model and quota."}) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")
