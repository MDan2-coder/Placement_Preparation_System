import streamlit as st
import mysql.connector
import bcrypt
import subprocess
import sys
import os
import webbrowser

# ----------------- Database Connection -----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",  # change to your MySQL username
        password="",  # your MySQL password
        database="user_db"
    )

# ----------------- User Functions -----------------
def register_user(username, email, password):
    conn = get_connection()
    cursor = conn.cursor()
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    try:
        cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
                       (username, email, hashed_pw))
        conn.commit()
        return True
    except mysql.connector.Error as e:
        print("Error:", e)
        return False
    finally:
        cursor.close()
        conn.close()


def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return True
    return False


# ----------------- Page Config -----------------
st.set_page_config(page_title="Placement System", page_icon="🎓", layout="wide")

# ----------------- Session Variables -----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# ----------------- LOGIN PAGE -----------------
def login_page():
    st.title("🔐 Secure Login Page")

    choice = st.sidebar.selectbox("Menu", ["Login", "Register"])

    if choice == "Register":
        st.subheader("🧾 Create New Account")
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        if st.button("Register"):
            if password == confirm:
                success = register_user(username, email, password)
                if success:
                    st.success("✅ Registration successful! You can login now.")
                else:
                    st.error("⚠️ Username or Email already exists.")
            else:
                st.error("Passwords do not match!")

    elif choice == "Login":
        st.subheader("👤 Login to Your Account")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if login_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success(f"Welcome {username}! Redirecting...")
                st.rerun()
            else:
                st.error("Invalid username or password!")

# ----------------- HOME PAGE -----------------
# ----------------- HOME PAGE -----------------
def home_page():
    # Header with title, username, and logout button (aligned properly)
    col1, col2, col3 = st.columns([6, 3, 1])  # Adjust column ratios for alignment

    with col1:
        st.markdown("<h2 style='color:#1E3A8A;'>🎓 Placement Preparation System</h2>", unsafe_allow_html=True)

    with col2:
        st.markdown(
            f"<p style='text-align:right; color:#1E3A8A; font-weight:600;'>Welcome, {st.session_state.username} 👋</p>",
            unsafe_allow_html=True
        )

    with col3:
        logout_clicked = st.button("Logout", key="logout_btn", use_container_width=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # Handle logout
    if logout_clicked:
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    # ---------------- Project Cards ----------------
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 🧾 Evaluation Based on Achievements")
        st.markdown("Evaluate your performance and achievements intelligently.")
        if st.button("🚀 Launch Evaluation App", key="eval", use_container_width=True):
            eval_path = os.path.join(os.getcwd(), "Evaluation based on achievements", "Eval_app.py")
            subprocess.Popen([sys.executable, "-m", "streamlit", "run", eval_path])
            st.success("Launching Evaluation App...")

    with col2:
        st.markdown("### 🧠 Quiz Generator")
        st.markdown("Generate and attempt quizzes for interview preparation.")
        if st.button("🧩 Launch Quiz App", key="quiz", use_container_width=True):
            quiz_path = os.path.join(os.getcwd(), "Quize", "Quize_app.py")
            subprocess.Popen([sys.executable, "-m", "streamlit", "run", quiz_path])
            st.success("Launching Quiz Generator...")

    with col3:
        st.markdown("### 📄 Resume Maker")
        st.markdown("Create professional resumes effortlessly.")
        if st.button("🧩 Launch Resume Maker App", key="resume", use_container_width=True):
            resume_path = os.path.join(os.getcwd(), "resume maker", "resume.html")
            webbrowser.open_new_tab(resume_path)
            st.success("Opening Resume Maker in browser...")


# ----------------- MAIN APP FLOW -----------------
if st.session_state.logged_in:
    home_page()
else:
    login_page()
