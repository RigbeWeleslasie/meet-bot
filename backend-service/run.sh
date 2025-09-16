#!/bin/bash
export GEMINI_API_KEY="GEMINI_API_KEY"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
