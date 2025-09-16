
import os
import asyncio
from fastapi import FastAPI
from dotenv import load_dotenv
from .models import TranscriptPayload
from .gemini_client import create_chat, SYSTEM_PROMPT
from .workers import transcript_worker
from .storage import get_questions

load_dotenv()  # loads .env

app = FastAPI()
transcript_queue: asyncio.Queue = asyncio.Queue()

@app.post("/api/transcripts")
async def receive_transcript(payload: TranscriptPayload):
    """
    Receive transcript from meet-bot-service.
    payload: { interview_id, text, final }
    """
    # Put a tuple (interview_id, text, final) into the worker queue
    await transcript_queue.put((payload.interview_id, payload.text, payload.final))
    return {"status": "ok"}

@app.get("/api/questions/{interview_id}")
def get_questions_endpoint(interview_id: str):
    """
    Get all generated questions for an interview
    """
    questions = get_questions(interview_id)
    return {
        "interview_id": interview_id,
        "questions": questions,
        "count": len(questions)
    }

@app.on_event("startup")
async def startup_event():
    # start background worker
    asyncio.create_task(transcript_worker(transcript_queue, create_chat))
    print("[backend] transcript worker started")

# Optional: healthcheck
@app.get("/health")
def health():
    return {"status": "ok"}
