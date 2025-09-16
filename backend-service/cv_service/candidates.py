# app/candidates.py
from fastapi import APIRouter, UploadFile, Form, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Candidate
import fitz  # PyMuPDF for PDFs
import docx

router = APIRouter()

def extract_text_from_pdf(file: UploadFile):
    doc = fitz.open(stream=file.file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text("text")
    return text

def extract_text_from_docx(file: UploadFile):
    doc = docx.Document(file.file)
    return "\n".join([p.text for p in doc.paragraphs])

@router.post("/api/candidate")
async def upload_candidate(
    interview_id: str = Form(...),
    name: str = Form(...),
    file: UploadFile = None,
    db: Session = get_db()
):
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")

    if file.filename.endswith(".pdf"):
        cv_text = extract_text_from_pdf(file)
    elif file.filename.endswith(".docx"):
        cv_text = extract_text_from_docx(file)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    candidate = Candidate(
        interview_id=interview_id,
        name=name,
        cv_text=cv_text
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    return {"status": "ok", "candidate_id": candidate.id, "cv_preview": cv_text[:200]}

