import streamlit as st
import time
import re
from ai_question_generator import generate_quiz_questions
from utils import evaluate_quiz
from streamlit_javascript import st_javascript
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="AI Quiz Generator", layout="centered")

st.title("🎓 AI-Powered Quiz Generator")

# --- Step 1: Input Section ---
with st.container():
    st.subheader("🧠 Enter Quiz Details")
    topics_input = st.text_input(
        "Enter topics (comma-separated):", "Python, Machine Learning, Data Science"
    )
    difficulty = st.selectbox("Select Difficulty Level", ["easy", "medium", "hard"])
    num_questions = st.slider("Number of Questions", 3, 50, 20)

    if st.button("🚀 Generate Quiz", use_container_width=True):
        topics = [t.strip() for t in topics_input.split(",") if t.strip()]

        # normalize helper to deduplicate on question text
        def _normalize(text: str) -> str:
            if not text:
                return ""
            # lowercase, remove punctuation, collapse whitespace
            return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", text.lower())).strip()

        # session-level seen questions to avoid repeating across multiple generation attempts
        seen = set(st.session_state.get("seen_questions", []))

        with st.spinner("🤖 Generating new random quiz (ensuring fresh questions)..."):
            gathered = []
            max_attempts = 2
            attempts = 0

            while len(gathered) < num_questions and attempts < max_attempts:
                attempts += 1
                remaining = num_questions - len(gathered)
                new_batch = generate_quiz_questions(topics, difficulty, remaining)

                if not new_batch:
                    # if generator failed, break and fall back to what we have
                    break

                for q in new_batch:
                    n = _normalize(q.get("question") or q.get("topic") or "")
                    if not n:
                        continue
                    if n in seen:
                        # skip duplicates from previous runs
                        continue
                    if any(_normalize(existing.get("question") or "") == n for existing in gathered):
                        # skip duplicates within this batch
                        continue
                    gathered.append(q)
                    seen.add(n)

            questions = gathered

        if not questions:
            st.error("⚠️ Failed to generate questions. Please try again.")
        else:
            # clear old per-quiz state
            for key in ["questions", "user_answers", "submitted", "warnings", "start_time"]:
                if key in st.session_state:
                    del st.session_state[key]

            st.session_state.questions = questions
            st.session_state.user_answers = [None] * len(questions)
            st.session_state.start_time = time.time()
            st.session_state.submitted = False
            st.session_state.warnings = 0
            # persist seen questions across session so next generate avoids repeats
            st.session_state.seen_questions = list(seen)
            st.success("✅ New Quiz generated! Scroll down to begin.")

# --- Step 2: Quiz Display with Floating Timer ---
if "questions" in st.session_state and not st.session_state.get("submitted", False):
    questions = st.session_state.questions
    total_time = 60 * len(questions)  # 1 minute per question

    st.divider()
    st.subheader("📋 Your Quiz")

    # --- Auto-refresh every 1 second for timer update ---
    st_autorefresh(interval=1000, limit=None, key="timer_refresher")

    # --- Floating Timer Placeholder ---
    timer_placeholder = st.empty()

    # --- Progress Bar Placeholder ---
    progress_placeholder = st.empty()

    # --- JavaScript for warnings when switching tabs ---
    warning_count = st_javascript("""
        let warn = window.localStorage.getItem('warns') || 0;
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                warn = parseInt(warn) + 1;
                window.localStorage.setItem('warns', warn);
            }
        });
        warn;
    """)

    if int(warning_count) > st.session_state.warnings:
        st.session_state.warnings = int(warning_count)
        st.warning(f"⚠️ Warning {st.session_state.warnings}/3: Don’t switch tabs!")
        if st.session_state.warnings >= 3:
            st.error("🚨 3 Warnings! Auto-submitting quiz.")
            st.session_state.submitted = True

    # --- Timer Calculation ---
    elapsed = int(time.time() - st.session_state.start_time)
    remaining = max(0, total_time - elapsed)

    # Update progress bar
    progress_placeholder.progress(remaining / total_time)

    # --- Floating Timer Display ---
    mins, secs = divmod(remaining, 60)
    time_text = f"⏱️ Time Remaining: {mins:02d}:{secs:02d}"
    timer_placeholder.markdown(
        f'<div id="fixed-timer">{time_text}</div>',
        unsafe_allow_html=True
    )

    # Auto-submit if time is up
    if remaining <= 0:
        st.error("⏰ Time’s up! Auto-submitting quiz.")
        st.session_state.submitted = True

    # --- Display Questions ---
    for i, q in enumerate(questions):
        st.markdown(f"**Q{i+1}. {q['question']}**")
        st.session_state.user_answers[i] = st.radio(
            "Select answer:",
            q["options"],
            key=f"q{i}",
            index=None,  # unselected by default
        )

    # Submit button
    if st.button("✅ Submit Quiz", use_container_width=True):
        st.session_state.submitted = True


# Step 3: Results
if st.session_state.get("submitted", False):
    st.divider()
    st.subheader("📊 Quiz Results")

    user_answers = st.session_state.user_answers
    correct_answers = [q["answer"] for q in st.session_state.questions]
    topics = [q["topic"] for q in st.session_state.questions]

    score, total, harder_topics = evaluate_quiz(user_answers, correct_answers, topics)
    st.success(f"🎯 Your Score: **{score}/{total}**")

    # --- Harder Topics Pie Chart ---
    # if harder_topics:
    #     st.subheader("🧩 Harder Topics Analysis")
    #     st.pyplot(show_pie_chart(harder_topics))
    # else:
    #     st.info("🎉 Congratulations! No harder topics — all answers correct!")

    if st.button("🔄 Take Another Quiz"):
        for key in ["questions", "user_answers", "submitted", "warnings", "start_time"]:
            st.session_state.pop(key, None)
        st.rerun()


    # --- NEW: Review Answers Section ---
    st.divider()
    st.subheader("📖 Review Your Answers")

    for i, q in enumerate(st.session_state.questions):
        user_ans = user_answers[i]
        correct_ans = q["answer"]

        st.markdown(f"**Q{i+1}. {q['question']}**")

        if user_ans == correct_ans:
            st.success(f"✅ Your Answer: {user_ans}")
        elif user_ans is None:
            st.warning(f"⚠️ You didn’t answer. Correct Answer: **{correct_ans}**")
        else:
            st.error(f"❌ Your Answer: {user_ans}")
            st.info(f"💡 Correct Answer: **{correct_ans}**")

        st.markdown("---")

    if st.button("🔄 Take Another Quiz", use_container_width=True):
        for key in ["questions", "user_answers", "submitted", "warnings", "start_time"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

