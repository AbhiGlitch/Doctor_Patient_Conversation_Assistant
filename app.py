import streamlit as st
import requests
import uuid
import os

from io import BytesIO
from gtts import gTTS


# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Doctor-Patient Conversation Assistant",
    page_icon="❤️",
    layout="centered"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)


# -------------------------------
# SESSION STATE
# -------------------------------

if "conversations" not in st.session_state:

    first_id = str(uuid.uuid4())

    st.session_state.conversations = {
        first_id: {
            "title": "New Chat",
            "messages": []
        }
    }

    st.session_state.thread_id = first_id


if "transcript" not in st.session_state:
    st.session_state.transcript = ""


# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("❤️ Health Assistant")

if st.sidebar.button(
    "➕ New Chat",
    use_container_width=True
):

    new_id = str(uuid.uuid4())

    st.session_state.conversations[new_id] = {
        "title": "New Chat",
        "messages": []
    }

    st.session_state.thread_id = new_id

    st.session_state.transcript = ""

    st.rerun()


st.sidebar.subheader("Chat History")

chat_ids = list(
    st.session_state.conversations.keys()
)

selected_chat = st.sidebar.selectbox(
    "Previous Conversations",
    chat_ids,
    index=chat_ids.index(
        st.session_state.thread_id
    ),
    format_func=lambda chat_id:
        st.session_state.conversations[chat_id]["title"]
)

st.session_state.thread_id = selected_chat


# Clear current conversation

if st.sidebar.button(
    "🗑️ Clear Current Chat",
    use_container_width=True
):

    del st.session_state.conversations[
        st.session_state.thread_id
    ]

    new_id = str(uuid.uuid4())

    st.session_state.conversations[new_id] = {
        "title": "New Chat",
        "messages": []
    }

    st.session_state.thread_id = new_id

    st.session_state.transcript = ""

    st.rerun()


# -------------------------------
# MAIN INTERFACE
# -------------------------------

st.title("❤️ Doctor-Patient Conversation Assistant")

st.write(
    "Share your health concerns through text or voice."
)


# Get current conversation messages

current_chat = st.session_state.conversations[
    st.session_state.thread_id
]

messages = current_chat["messages"]


# -------------------------------
# DISPLAY CHAT HISTORY
# -------------------------------

st.subheader("Conversation")

for message in messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message.get("audio"):

            st.audio(
                message["audio"],
                format="audio/mp3"
            )


# -------------------------------
# INPUT MODE
# -------------------------------

st.divider()

input_mode = st.radio(
    "Choose communication method",
    ["⌨️ Type", "🎙️ Speak"],
    horizontal=True
)


# -------------------------------
# TEXT INPUT
# -------------------------------

if input_mode == "⌨️ Type":

    typed_message = st.chat_input(
        "Type your health concern..."
    )

    if typed_message:

        st.session_state.pending_message = typed_message

        st.session_state.pending_voice = False


# -------------------------------
# VOICE INPUT
# -------------------------------

elif input_mode == "🎙️ Speak":

    st.write("Click the microphone and speak.")

    audio = st.audio_input(
        "Record your voice"
    )

    if audio is not None:

        if st.button("Convert Voice to Text"):

            try:

                with st.spinner("Recognizing your speech..."):

                    response = requests.post(
                        f"{API_URL}/transcribe",
                        files={
                            "file": (
                                "recording.wav",
                                audio.getvalue(),
                                "audio/wav"
                            )
                        },
                        timeout=60
                    )

                response.raise_for_status()

                st.session_state.transcript = (
                    response.json()["transcribed_text"]
                )

            except requests.RequestException as error:

                st.error(
                    f"Transcription failed: {error}"
                )


    # -------------------------------
    # REVIEW TRANSCRIPTION
    # -------------------------------

    if st.session_state.transcript:

        st.subheader("Recognized Text")

        edited_message = st.text_area(
            "Review your message:",
            value=st.session_state.transcript,
            key="reviewed_transcript"
        )

        if st.button(
            "Send Voice Message",
            type="primary"
        ):

            if edited_message.strip():

                st.session_state.pending_message = edited_message

                st.session_state.pending_voice = True

                st.session_state.transcript = ""

                st.rerun()


# -------------------------------
# SEND MESSAGE TO AI
# -------------------------------

if "pending_message" in st.session_state:

    patient_message = st.session_state.pending_message

    voice_mode = st.session_state.pending_voice

    del st.session_state.pending_message

    del st.session_state.pending_voice

    thread_id = st.session_state.thread_id

    try:

        with st.spinner("AI assistant is thinking..."):

            response = requests.post(
                f"{API_URL}/conversation",
                json={
                    "message": patient_message,
                    "thread_id": thread_id
                },
                timeout=60
            )

        response.raise_for_status()

        ai_text = response.json()["ai_response"]

        # -------------------------------
        # TEXT TO SPEECH
        # -------------------------------

        audio_bytes = None

        if voice_mode:

            try:

                language = (
                    "te"
                    if any(
                        "\u0C00" <= char <= "\u0C7F"
                        for char in ai_text
                    )
                    else "en"
                )

                audio_buffer = BytesIO()

                tts = gTTS(
                    text=ai_text,
                    lang=language
                )

                tts.write_to_fp(audio_buffer)

                audio_bytes = audio_buffer.getvalue()

            except Exception:

                st.warning(
                    "Voice generation failed. "
                    "The text response is still available."
                )

        # -------------------------------
        # SAVE CHAT IN SESSION
        # -------------------------------

        if current_chat["title"] == "New Chat":

            current_chat["title"] = patient_message[:40]

        current_chat["messages"].append({
            "role": "user",
            "content": patient_message
        })

        current_chat["messages"].append({
            "role": "assistant",
            "content": ai_text,
            "audio": audio_bytes
        })

        st.rerun()

    except requests.RequestException as error:

        st.error(
            f"Conversation failed: {error}"
        )


# -------------------------------
# MEDICAL DISCLAIMER
# -------------------------------

st.divider()

st.caption(
    "Medical Disclaimer: This assistant provides general "
    "conversational support only. It does not diagnose "
    "medical conditions or prescribe medication. "
    "For emergencies, seek immediate medical attention."
)