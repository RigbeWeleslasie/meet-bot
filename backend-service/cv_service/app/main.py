import os
import asyncio
import json
from fastapi import FastAPI, UploadFile, File, Form
from dotenv import load_dotenv
import google.generativeai as genai
from .storage import get_questions, save_questions
from .gemini_client import create_chat

load_dotenv()  # loads .env

app = FastAPI()

# File to store CV paths
CV_STORAGE_FILE = "/tmp/cv_storage.json"

# Load CV storage from file
def load_cv_storage():
    if os.path.exists(CV_STORAGE_FILE):
        with open(CV_STORAGE_FILE, 'r') as f:
            return json.load(f)
    return {}

# Save CV storage to file
def save_cv_storage(cv_files):
    with open(CV_STORAGE_FILE, 'w') as f:
        json.dump(cv_files, f)

# Initialize cv_files from storage
cv_files = load_cv_storage()

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to Meet Bot Service API"}

# Health endpoint
@app.get("/health")
def health():
    return {"status": "ok"}

# Endpoint to list all stored CV files
@app.get("/api/cv-files")
def list_cv_files():
    """
    List all stored CV files
    """
    return {
        "cv_files": cv_files,
        "count": len(cv_files)
    }

# Endpoint to list files in /tmp directory
@app.get("/api/tmp-files")
def list_tmp_files():
    """
    List all files in /tmp directory
    """
    try:
        files = os.listdir("/tmp")
        return {"files": files}
    except Exception as e:
        return {"error": str(e)}

# Endpoint to check environment variables
@app.get("/api/env")
def check_env():
    """
    Check environment variables
    """
    return {
        "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY", "NOT SET"),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", "NOT SET"),
        "GEMINI_MODEL": os.getenv("GEMINI_MODEL", "NOT SET"),
        "api_key_set": bool(os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))
    }

@app.post("/api/candidate")
async def add_candidate(
    interview_id: str = Form(...),
    name: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        file_content = await file.read()
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        # Store the file path with the interview_id
        cv_files[interview_id] = file_path
        
        # Save to persistent storage
        save_cv_storage(cv_files)
        
        print(f"[backend] Received candidate info for {name} (interview: {interview_id})")
        print(f"[backend] File name: {file.filename}")
        print(f"[backend] File size: {len(file_content)} bytes")
        print(f"[backend] File saved to: {file_path}")
        print(f"[backend] Stored file path for interview_id: {interview_id}")
        print(f"[backend] Current cv_files keys: {list(cv_files.keys())}")
        
        return {
            "status": "success",
            "interview_id": interview_id,
            "name": name,
            "filename": file.filename,
            "message": "Candidate information and CV received"
        }
        
    except Exception as e:
        print(f"[backend] Error processing candidate: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }

@app.post("/api/generate-questions")
async def generate_questions(interview_id: str = Form(...)):
    """
    Generate interview questions based on the uploaded CV
    """
    try:
        print(f"[backend] Received request to generate questions for interview_id: {interview_id}")
        print(f"[backend] Current cv_files keys: {list(cv_files.keys())}")
        
        # Get the CV file path
        cv_file_path = cv_files.get(interview_id)
        print(f"[backend] Retrieved file path: {cv_file_path}")
        
        if not cv_file_path:
            return {
                "status": "error",
                "message": f"No CV file path found for interview ID: {interview_id}"
            }
        
        if not os.path.exists(cv_file_path):
            return {
                "status": "error",
                "message": f"CV file does not exist at path: {cv_file_path}"
            }
        
        # Read the CV content
        cv_content = ""
        file_ext = os.path.splitext(cv_file_path)[1].lower()
        print(f"[backend] File extension: {file_ext}")
        
        if file_ext == '.pdf':
            # Try multiple PDF libraries
            pdf_extracted = False
            
            # Try PyMuPDF (fitz)
            try:
                import fitz  # PyMuPDF
                print(f"[backend] Reading PDF with PyMuPDF: {cv_file_path}")
                doc = fitz.open(cv_file_path)
                for page_num in range(len(doc)):
                    page = doc.load_page(page_num)
                    page_text = page.get_text()
                    if page_text:
                        cv_content += page_text + "\n"
                        print(f"[backend] Extracted {len(page_text)} characters from page {page_num} with PyMuPDF")
                doc.close()
                
                if cv_content.strip():
                    pdf_extracted = True
                    print(f"[backend] Total extracted PDF content length with PyMuPDF: {len(cv_content)}")
            except Exception as e:
                print(f"[backend] Error reading PDF with PyMuPDF: {str(e)}")
            
            # If PyMuPDF failed, try pdfplumber
            if not pdf_extracted:
                try:
                    import pdfplumber
                    print(f"[backend] Reading PDF with pdfplumber: {cv_file_path}")
                    with pdfplumber.open(cv_file_path) as pdf:
                        for i, page in enumerate(pdf.pages):
                            page_text = page.extract_text()
                            if page_text:
                                cv_content += page_text + "\n"
                                print(f"[backend] Extracted {len(page_text)} characters from page {i} with pdfplumber")
                    
                    if cv_content.strip():
                        pdf_extracted = True
                        print(f"[backend] Total extracted PDF content length with pdfplumber: {len(cv_content)}")
                except Exception as e:
                    print(f"[backend] Error reading PDF with pdfplumber: {str(e)}")
            
            # If pdfplumber failed, try PyPDF2
            if not pdf_extracted:
                try:
                    import PyPDF2
                    print(f"[backend] Reading PDF with PyPDF2: {cv_file_path}")
                    with open(cv_file_path, 'rb') as file:
                        pdf_reader = PyPDF2.PdfReader(file)
                        num_pages = len(pdf_reader.pages)
                        print(f"[backend] PDF has {num_pages} pages")
                        
                        for page_num in range(num_pages):
                            page = pdf_reader.pages[page_num]
                            page_text = page.extract_text()
                            if page_text:
                                cv_content += page_text + "\n"
                                print(f"[backend] Extracted {len(page_text)} characters from page {page_num} with PyPDF2")
                    
                    if cv_content.strip():
                        pdf_extracted = True
                        print(f"[backend] Total extracted PDF content length with PyPDF2: {len(cv_content)}")
                except Exception as e:
                    print(f"[backend] Error reading PDF with PyPDF2: {str(e)}")
            
            # If all PDF libraries failed, try reading as text
            if not pdf_extracted:
                print(f"[backend] All PDF libraries failed, trying to read as text")
                try:
                    with open(cv_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        cv_content = f.read()
                    print(f"[backend] Read as UTF-8 text, content length: {len(cv_content)}")
                except:
                    try:
                        with open(cv_file_path, 'r', encoding='latin-1', errors='ignore') as f:
                            cv_content = f.read()
                        print(f"[backend] Read as Latin-1 text, content length: {len(cv_content)}")
                    except Exception as e:
                        print(f"[backend] Error reading as text: {str(e)}")
                        return {
                            "status": "error",
                            "message": "Could not extract text from PDF file. It might be a scanned image that requires OCR."
                        }
        else:
            print(f"[backend] Reading text file: {cv_file_path}")
            with open(cv_file_path, 'r', errors='ignore') as f:
                cv_content = f.read()
            print(f"[backend] Read text content length: {len(cv_content)}")
        
        if not cv_content.strip():
            print(f"[backend] Warning: No content extracted from CV file")
            return {
                "status": "error",
                "message": "No content could be extracted from the CV file"
            }
        
        print(f"[backend] Generating questions for interview {interview_id}")
        print(f"[backend] CV content preview: {cv_content[:200]}...")
        
        # Create a prompt for Gemini
        prompt = f"""
        Based on the following CV, generate 5-10 relevant interview questions:
        
        CV:
        {cv_content}
        
        Generate questions that would be appropriate for this candidate based on their experience, skills, and qualifications.
        """
        
        print(f"[backend] Sending prompt to Gemini (length: {len(prompt)})")
        
        # Send the prompt to Gemini
        try:
            chat = create_chat()
            response = chat.send_message(prompt)
            questions = response.text
            print(f"[backend] Received response from Gemini")
        except Exception as e:
            print(f"[backend] Error calling Gemini API: {str(e)}")
            # Fallback to generate_content if send_message fails
            model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
            response = model.generate_content(prompt)
            questions = response.text
        
        print(f"[backend] Generated questions: {questions}")
        
        # Save the questions
        save_questions(interview_id, questions)
        
        return {
            "status": "success",
            "interview_id": interview_id,
            "questions": questions
        }
        
    except Exception as e:
        print(f"[backend] Error generating questions: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "message": str(e)
        }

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