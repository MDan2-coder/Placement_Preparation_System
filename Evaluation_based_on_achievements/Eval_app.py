import streamlit as st

st.title("🎓 Student Evaluation")
st.write("Fill the student details below:")

# Inputs
cgpa = st.number_input("CGPA", 0.0, 10.0, 7.0, step=0.1)
comm = st.selectbox("Communication Skill", ["Low", "Satisfactory", "Better", "Good", "Excellent"])
interns = st.number_input("Internships", 0, 10, 0)
projects = st.number_input("Projects", 0, 10, 0)

# Thresholds
cgpa_thresh = 6.0
comm_levels = {"Low": 1, "Satisfactory": 2, "Better": 3, "Good": 4, "Excellent": 5}
comm_thresh = 3  # 'Better' or above
intern_thresh = 1
proj_thresh = 2

if st.button("Predict Placement"):
    improvements = []

    if cgpa < cgpa_thresh:
        improvements.append("📘 Focus on improving your academic performance (CGPA).")
    if comm_levels[comm] < comm_thresh:
        improvements.append("💬 Try to improve your communication skills through practice and interaction.")
    if interns < intern_thresh:
        improvements.append("💼 Gain more internship experience to strengthen your profile.")
    if projects < proj_thresh:
        improvements.append("🧠 Work on more practical projects to build strong technical skills.")

    # Decision logic
    if improvements:
        st.error("❌ Student may NOT be placed currently.\n\n**Suggestions for Improvement:**\n\n" + "\n".join(improvements))
    else:
        st.success("✅ Excellent! You are well-prepared and likely to be placed. Keep up the great work! 💪")
