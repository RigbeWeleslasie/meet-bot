
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

# Get the API key from environment variables
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Neither GOOGLE_API_KEY nor GEMINI_API_KEY environment variable is set")

# Configure the Gemini API
genai.configure(api_key=api_key)

# Get the model name from environment variables
model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

def create_chat():
    try:
        print(f"[gemini] Using model: {model_name}")
        print(f"[gemini] API key length: {len(api_key) if api_key else 0}")
        model = genai.GenerativeModel(model_name)
        return model.start_chat(history=[])
    except Exception as e:
        print(f"[gemini] Error with model {model_name}: {str(e)}")
        raise

# System prompt for generating interview questions
SYSTEM_PROMPT = """
You are an AI assistant that generates interview questions based on a candidate's CV.
Your questions should be relevant to the candidate's experience, skills, and qualifications.
Generate 5-10 questions that would help assess the candidate's suitability for a position.
"""
