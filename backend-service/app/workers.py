import os
from .storage import get_questions, save_questions

async def transcript_worker(transcript_queue, create_chat, cv_files):
    print("[worker] Starting transcript worker")
    
    while True:
        interview_id, text, final = await transcript_queue.get()
        
        if final:
            print(f"[worker] Processing final transcript for interview {interview_id}")
            
            # Get the CV file path from the shared dictionary
            cv_file_path = cv_files.get(interview_id)
            
            if cv_file_path and os.path.exists(cv_file_path):
                # Read the CV content
                with open(cv_file_path, 'r', errors='ignore') as f:
                    cv_content = f.read()
                
                print(f"[worker] Found CV for interview {interview_id}")
                print(f"[worker] CV content preview: {cv_content[:200]}...")
                
                # Create a prompt that includes both CV and transcript
                prompt = f"""
                Based on the following CV and interview transcript, generate relevant interview questions:
                
                CV:
                {cv_content}
                
                Interview Transcript:
                {text}
                
                Generate 5-10 questions that would be appropriate for this candidate based on their CV and the interview discussion.
                """
                
                # Send the prompt to Gemini
                chat = create_chat()
                response = chat.send_message(prompt)
                questions = response.text
                
                print(f"[worker] Generated questions: {questions}")
                
                # Save the questions
                save_questions(interview_id, questions)
                print(f"[worker] Saved questions for interview {interview_id}")
            else:
                print(f"[worker] No CV found for interview {interview_id}")