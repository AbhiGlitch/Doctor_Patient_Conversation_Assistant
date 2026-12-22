from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel

from services.conversation_service import chat_with_memory
from services.gemini_service import transcribe_audio


app = FastAPI(
    title="Doctor-Patient Conversation Assistant",
    description="AI-powered doctor-patient conversation assistant"
)


# -------------------------------
# REQUEST MODEL
# -------------------------------

class ConversationRequest(BaseModel):

    message: str

    thread_id: str = "patient_101"


# -------------------------------
# HOME API
# -------------------------------

@app.get("/")
def home():

    return {
        "message": "Doctor-Patient Conversation Assistant API is running."
    }


# -------------------------------
# CONVERSATION API
# -------------------------------

@app.post("/conversation")
def conversation(request: ConversationRequest):

    try:

        ai_response = chat_with_memory(
            request.message,
            request.thread_id
        )

        return {
            "patient_message": request.message,
            "ai_response": ai_response
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Unable to generate a response. Please try again."
        )


# -------------------------------
# TRANSCRIPTION API
# -------------------------------

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):

    try:

        audio_bytes = await file.read()

        transcript = transcribe_audio(audio_bytes)

        return {
            "transcribed_text": transcript
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Audio transcription failed. Please try again."
        )