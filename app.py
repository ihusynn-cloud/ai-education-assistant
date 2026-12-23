
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="AI Education Assistant",
    page_icon="🎓"
)

st.title("🎓 AI Education Assistant")
st.write("Your personal AI learning companion.")

if not API_KEY:
    st.error("API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=API_KEY)

# Student learning preferences
st.sidebar.header("Learning Settings")

class_level = st.sidebar.selectbox(
    "Choose your class level",
    ["Primary School", "JSS", "SSS", "University"]
)

subject = st.sidebar.selectbox(
    "Choose your subject",
    [
        "Mathematics",
        "English Language",
        "Biology",
        "Chemistry",
        "Physics",
        "Computer Science",
        "Geography",
        "History",
        "Economics"
    ]
)

# Store chat and quiz data
if "messages" not in st.session_state:
    st.session_state.messages = []

if "quiz" not in st.session_state:
    st.session_state.quiz = ""

if "quiz_feedback" not in st.session_state:
    st.session_state.quiz_feedback = ""

# Display previous chat messages
st.subheader("💬 Ask Your AI Tutor")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask your tutor a question...")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Your AI tutor is thinking..."):
            try:
                prompt = f"""
                You are a friendly educational tutor
                for African learners.

                Student class level: {class_level}
                Subject: {subject}

                Explain concepts in simple language.
                Give practical examples.
                Adjust your explanations to the
                student's class level.

                Student question: {question}
                """

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

                answer = response.text or "Please try asking again."
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Gemini error: {e}")

# Quiz Generator
st.divider()
st.subheader("📝 Practice Quiz")

st.write(
    "Generate five practice questions based on "
    "your selected class level and subject."
)

if st.button("Generate Quiz"):
    with st.spinner("Preparing your quiz..."):
        try:
            quiz_prompt = f"""
            Create exactly five multiple-choice questions.

            Class level: {class_level}
            Subject: {subject}

            Give four options (A, B, C, D) for each question.
            Number the questions from 1 to 5.
            Do not show the correct answers.
            Use clear language suitable for the class level.
            """

            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=quiz_prompt
            )

            st.session_state.quiz = response.text or ""
            st.session_state.quiz_feedback = ""

        except Exception as e:
            st.error(f"Quiz generation error: {e}")

# Display generated quiz
if st.session_state.quiz:
    st.markdown(st.session_state.quiz)

    student_answers = st.text_area(
        "Enter your answers here (example: 1-A, 2-B, 3-C, 4-D, 5-A)",
        key="student_answers"
    )

    if st.button("Submit My Answers"):
        if not student_answers.strip():
            st.warning("Please enter your answers first.")
        else:
            with st.spinner("Marking your answers..."):
                try:
                    marking_prompt = f"""
                    You are a friendly teacher.

                    Class level: {class_level}
                    Subject: {subject}

                    Here is the quiz:
                    {st.session_state.quiz}

                    Here are the student's answers:
                    {student_answers}

                    Mark all five questions.
                    Give the correct answer for each question.
                    Explain mistakes in simple language.
                    Give a final score out of 5.
                    Encourage the student.
                    """

                    result = client.models.generate_content(
                        model="gemini-helium",
                        contents=marking_prompt
                    )

                    st.session_state.quiz_feedback = (
                        result.text or "I could not mark the answers."
                    )

                except Exception as e:
                    st.error(f"Marking error: {e}")

if st.session_state.quiz_feedback:
    st.subheader("📊 Your Quiz Results")
    st.markdown(st.session_state.quiz_feedback)
