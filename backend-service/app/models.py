from pydantic import BaseModel

class TranscriptPayload(BaseModel):
    interview_id: str
    text: str
    final: bool = False
