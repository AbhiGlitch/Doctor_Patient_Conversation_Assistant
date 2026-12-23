# Doctor-Patient Conversation Assistant

An AI-powered conversation assistant that helps users discuss general health concerns through text or voice. It supports English and Telugu conversations and maintains separate chat histories.

## Features

- Text-based conversations.
- Voice input using microphone.
- English and Telugu speech transcription.
- AI responses in the same language as the patient.
- Text-to-speech responses for voice conversations.
- Conversation memory within the same chat.
- Multiple chat histories.
- New Chat option for starting a separate conversation.
- Health-related questions only.
- Basic error handling.

## Technologies Used

- Python
- Streamlit
- FastAPI
- Google Gemini API
- LangGraph
- gTTS
- Requests

## Project Architecture

```text
Patient
   |
   v
Streamlit Frontend
   |
   v
FastAPI Backend
   |
   v
Conversation Service
   |
   v
LangGraph
   |
   v
Google Gemini API
   |
   v
AI Response
   |
   v
Streamlit Frontend
```

For voice conversations, audio is first sent to the transcription service. The recognized text is then processed through the conversation service. The AI response is converted into audio using gTTS.

## Project Structure

```text
Doctor_Patient_Conversation_Assistant/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── backend/
│   ├── __init__.py
│   └── main.py
│
└── services/
    ├── __init__.py
    ├── gemini_service.py
    └── conversation_service.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/AbhiGlitch/Doctor_Patient_Conversation_Assistant.git
```

### 2. Open the project folder

```bash
cd Doctor_Patient_Conversation_Assistant
```

### 3. Create a virtual environment

```bash
py -m venv myvenv
```

### 4. Activate the virtual environment

```powershell
.\myvenv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 6. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

### 7. Run the backend

Open the first terminal:

```bash
py -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 8. Run the frontend

Open a second terminal and activate the virtual environment if needed.

```bash
py -m streamlit run app.py
```

Open the application:

```text
http://localhost:8501
```

## API Endpoints

| Method | Endpoint        | Description                          |
| ------ | --------------- | ------------------------------------ |
| GET    | `/`             | Check backend status                 |
| POST   | `/conversation` | Generate an AI conversation response |
| POST   | `/transcribe`   | Convert voice input into text        |

## Important Note

This application provides general health information and conversation support only. It does not diagnose medical conditions or prescribe medicines.

For serious or emergency symptoms, seek immediate medical attention. This project is a learning and demonstration application, not a substitute for professional medical care.

**Conversation Memory:** Conversation history is maintained temporarily using in-memory storage. It resets when the backend server restarts.
