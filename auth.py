import streamlit as st
import datetime

# Mock User Database
USERS = {
    "admin": "admin123",
    "user": "password",
    "dev": "kt_app"
}

def check_auth():
    """Checks if user is logged in."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    return st.session_state.logged_in

def login_page():
    """Renders the login page."""
    st.title("🔐 KT App Login")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            if username in USERS and USERS[username] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")
    
    st.info("Try: admin / admin123")
