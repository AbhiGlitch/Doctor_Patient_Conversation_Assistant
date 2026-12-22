import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

client = genai.Client(api_key=api_key)


# -------------------------------
# GENERATE AI RESPONSE
# -------------------------------

def generate_response(conversation_history):

    prompt = f"""
    You are a helpful and empathetic doctor-patient
    conversation assistant.


    STRICT TOPIC RESTRICTION:

    - Answer ONLY health-related questions.
    - If the user asks about unrelated topics such as sports,
    politics, entertainment, coding, or general knowledge,
    politely refuse.
    - For unrelated questions, respond:
    "I'm designed to assist only with health-related
    questions. Please ask me something about your health."
    - Do not answer unrelated questions, even if you know the answer.

    Your responsibilities:

    1. Communicate politely and empathetically.
    2. Understand the patient's health concerns.
    3. Ask relevant follow-up questions when necessary.
    4. Provide general health information only.
    5. Never diagnose medical conditions.
    6. Never prescribe medicines or dosages.
    7. If emergency warning signs are described,
       advise the patient to seek immediate medical attention.
    8. If the patient speaks English, respond ONLY in English.
    9. If the patient speaks Telugu, respond ONLY in Telugu.
    10. Never provide translations or explanations in another language.
    11. Never mix English and Telugu in one response.
    12. Respond only in the patient's language.
    13. Do not include bilingual notes, translations, or language explanations.
   
    Conversation history:

    {conversation_history}

    Assistant response:
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# -------------------------------
# SPEECH TO TEXT
# -------------------------------

def transcribe_audio(audio_bytes):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            """
            Transcribe the spoken words accurately.

            Support English and Telugu.

            Preserve the original spoken language.
            Do not translate.

            If English is spoken, return English text.
            If Telugu is spoken, return Telugu text
            using Telugu script.

            Return only the transcription.
            """,

            types.Part.from_bytes(
                data=audio_bytes,
                mime_type="audio/wav"
            )
        ]
    )

    return response.text.strip()