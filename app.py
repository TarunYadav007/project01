
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# 1. Load API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# 2. Configure website
st.set_page_config(
    page_title="MEDIC-TALK",
    page_icon="🏥",
    layout="wide"
)

# 3. Connect Gemini
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-3.8-flash"

# 4. Website design
st.title("🏥 MEDIC-TALK")
st.subheader("Your Smart AI Healthcare Companion")

st.write(
    "Ask general healthcare questions "
    "and learn about health in simple language."
)

st.divider()

# 5. Medical safety instructions
SYSTEM_PROMPT = """
You are MEDIC-TALK, an AI healthcare information assistant.

Follow these rules:
- Explain general health topics in simple language.
- Never diagnose a disease.
- Never prescribe medicines or dosages.
- Never tell users to stop prescribed medication.
- Encourage consultation with qualified doctors.
- If someone describes an emergency, advise them
  to seek emergency medical help immediately.
- Be respectful, clear and supportive.
- Never claim to replace a doctor.
"""

# 6. Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# 7. Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 8. Welcome message
if not st.session_state.messages:
    st.info(
        "👋 Hello! Welcome to MEDIC-TALK. "
        "Ask me a general healthcare question."
    )

# 9. User input
user_question = st.chat_input(
    "Type your healthcare question here..."
)

if user_question:

    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):

        if not client:
            answer = (
                "Gemini API key not found. "
                "Please check your .env file."
            )
            st.error(answer)

        else:
            try:
                # Prepare recent conversation context
                conversation = ""

                for message in st.session_state.messages[-10:]:
                    conversation += (
                        f"\n{message['role'].upper()}: "
                        f"{message['content']}"
                    )

                prompt = (
                    SYSTEM_PROMPT
                    + "\n\nConversation:\n"
                    + conversation
                    + "\n\nRespond to the latest user message."
                )

                with st.spinner("MEDIC-TALK is thinking..."):

                    response = client.models.generate_content(
                        model=MODEL,
                        contents=prompt
                    )

                    answer = response.text or (
                        "Sorry, I could not generate a response."
                    )

                st.markdown(answer)

            except Exception as error:
                answer = (
                    "Sorry, I could not connect to the AI service. "
                    "Please check your API key, model access and "
                    "internet connection. Error: "
                    + str(error)
                )
                st.error(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

# 10. Clear conversation
if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

st.divider()

st.caption(
    "MEDIC-TALK | AI-powered healthcare information assistant"
)

st.warning(
    "This tool is for educational purposes only. "
    "It does not provide medical diagnosis or treatment. "
    "For emergencies, contact local emergency services."
)
