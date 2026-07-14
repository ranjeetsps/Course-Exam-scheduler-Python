import streamlit as st

st.set_page_config(page_title="AI Powered Scheduler", layout="wide")
st.title("🏠 Welcome to the AI Scheduler App")
st.write(
    "This app helps you schedule exams based on faculty, room capacity, and conflicts."
)
st.markdown("---")

exam_schedular = st.Page("pages/01_exam_schedular.py", title="Exam Schedular", icon="⚙️")
course_schedular = st.Page(
    "pages/02_course_schedular.py", title="Course Schedular", icon="⚙️"
)
pg = st.navigation([exam_schedular, course_schedular])
pg.run()
