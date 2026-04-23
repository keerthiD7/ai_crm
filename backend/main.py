from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
import os
import json
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from db import SessionLocal, Interaction
from agent import app_graph

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input model
class Message(BaseModel):
    text: str

# Groq client
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

@app.get("/")
def home():
    return {"message": "Backend running successfully"}


def extract_data(text):
    prompt = f"""
    Extract:
    - hcp_name
    - sentiment (Positive/Negative/Neutral)
    - summary

    Text: {text}

    Return JSON only.
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )

        result = response.choices[0].message.content.strip()

        if "```" in result:
            result = result.replace("```json", "").replace("```", "").strip()

        return json.loads(result)

    except Exception as e:
        return {
            "hcp_name": "Error",
            "sentiment": "Error",
            "summary": str(e)
        }


@app.post("/chat")
def chat(msg: Message):
    data = extract_data(msg.text)

    result = app_graph.invoke({
        "text": msg.text,
        "result": data
    })

    return result["result"]