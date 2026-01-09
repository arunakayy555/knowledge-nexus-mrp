import streamlit as st
import google.generativeai as genai
import os
from kt_logic import process_document, get_summary, chat_with_docs, init_gemini
from auth import check_auth, login_page

# --- Configuration ---
st.set_page_config(
    page_title="Centralized KT App",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Load Environment Variables ---
# In Replit, secrets are in st.secrets or os.environ
if "GEMINI_API_KEY" in os.environ:
    api_key = os.environ["GEMINI_API_KEY"]
elif "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = None

# Initialize Gemini
if api_key:
    init_gemini(api_key)
else:
    st.error("⚠️ GEMINI_API_KEY not found. Please add it to Replit Secrets.")
    st.stop()

# --- Authentication ---
if not check_auth():
    login_page()
    st.stop()

# --- Main App ---
st.title("📚 Centralized Knowledge Transfer Hub")
st.sidebar.success(f"Logged in as {st.session_state.get('username')}")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

# Tabs
tab1, tab2, tab3 = st.tabs(["📂 Upload Documents", "📝 Summaries", "🤖 KT Chatbot"])

# --- Tab 1: Upload ---
with tab1:
    st.header("Upload Project Documents")
    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX, or TXT files", 
        type=["pdf", "docx", "txt"], 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button("Process Files"):
            with st.spinner("Processing and Summarizing..."):
                for uploaded_file in uploaded_files:
                    process_document(uploaded_file)
                st.success("Files processed successfully!")

    # List uploaded documents
    st.subheader("Uploaded Documents")
    if "documents" in st.session_state and st.session_state.documents:
        for doc_name, doc_data in st.session_state.documents.items():
            st.write(f"- **{doc_name}** (Uploaded: {doc_data['date']})")
    else:
        st.info("No documents uploaded yet.")

# --- Tab 2: Summaries ---
with tab2:
    st.header("Document Summaries")
    if "documents" in st.session_state and st.session_state.documents:
        selected_doc = st.selectbox("Select a document", list(st.session_state.documents.keys()))
        if selected_doc:
            summary = get_summary(selected_doc)
            st.markdown(summary)
    else:
        st.info("Upload documents to see summaries.")

# --- Tab 3: Chatbot ---
with tab3:
    st.header("KT Chatbot")
    st.caption("Ask questions about the uploaded project documents.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    if prompt := st.chat_input("How does the module X work?"):
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.spinner("Thinking..."):
            response = chat_with_docs(st.session_state.messages, prompt)
            st.chat_message("assistant").markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
