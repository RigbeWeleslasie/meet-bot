
# Simple in-memory storage for questions (for demonstration)
questions_store = {}

def save_questions(interview_id: str, questions: str):
    print(f"[storage] Saving questions for interview {interview_id}: {questions}")
    questions_store[interview_id] = questions

def get_questions(interview_id: str):
    questions = questions_store.get(interview_id, [])
    print(f"[storage] Retrieved questions for interview {interview_id}: {questions}")
    return questions
