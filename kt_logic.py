import streamlit as st
import google.generativeai as genai
import datetime
from pypdf import PdfReader
from docx import Document
import io

# Initialize Gemini
def init_gemini(api_key):
    genai.configure(api_key=api_key)

# Global helper to access Gemini Model
def get_model():
    """
    Returns the Gemini model.
    Uses 'gemini-pro' as a stable fallback if 'gemini-1.5-flash' fails.
    """
    # The user is getting 404 for gemini-1.5-flash in some environments.
    # 'gemini-pro' is a widely available stable model.
    return genai.GenerativeModel('gemini-pro')

def process_document(uploaded_file):
    """Reads, stores, and summarizes a document."""
    if "documents" not in st.session_state:
        st.session_state.documents = {}

    file_name = uploaded_file.name
    
    # Text Extraction
    text = ""
    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            text += page.extract_text()
    elif file_name.endswith(".docx"):
        doc = Document(uploaded_file)
        for para in doc.paragraphs:
            text += para.text + "\n"
    elif file_name.endswith(".txt"):
        text = uploaded_file.getvalue().decode("utf-8")
    
    # Basic Metadata
    upload_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Generate Summary
    try:
        model = get_model()
        summary_prompt = f"""
        Summarize the following document for a Knowledge Transfer (KT) context.
        Focus on:
        1. Purpose of the document
        2. Key processes described
        3. Important contacts / ownership
        4. Key decisions made
        
        Document Content:
        {text[:20000]}
        """
        response = model.generate_content(summary_prompt)
        summary = response.text
    except Exception as e:
        # If the first attempt fails, try a fallback model name
        try:
            fallback_model = genai.GenerativeModel('gemini-pro')
            response = fallback_model.generate_content(summary_prompt)
            summary = response.text
        except Exception as e2:
            summary = f"Error generating summary: {str(e2)}"

    # Store in Session State (In-memory DB)
    st.session_state.documents[file_name] = {
        "content": text,
        "summary": summary,
        "date": upload_date,
        "uploaded_by": st.session_state.get("username", "Unknown")
    }

def get_summary(doc_name):
    """Retrieves summary for a document."""
    if "documents" in st.session_state and doc_name in st.session_state.documents:
        return st.session_state.documents[doc_name]["summary"]
    return "Summary not found."

def chat_with_docs(history, current_query):
    """Answers questions based on stored documents."""
    if "documents" not in st.session_state or not st.session_state.documents:
        return "No documents uploaded. Please upload documents first."

    # Prepare Context from ALL documents (Naive RAG)
    # For a real app, use a Vector Store (FAISS/Chroma). 
    # Here, we concatenate summaries + first chunk of text to fit in context window.
    
    context = ""
    for name, doc in st.session_state.documents.items():
        context += f"--- Document: {name} ---\n"
        context += f"Summary: {doc['summary']}\n"
        context += f"Excerpt: {doc['content'][:2000]}\n\n" # Limit excerpt size

    prompt = f"""
    You are a Knowledge Transfer (KT) assistant. Answer the user's question based ONLY on the provided document context below.
    If the answer is not in the context, say "This information is not available in the uploaded documents."
    Do not hallucinate.

    Context:
    {context}

    User Question: {current_query}
    """

    try:
        model = get_model()
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        try:
            fallback_model = genai.GenerativeModel('gemini-pro')
            response = fallback_model.generate_content(prompt)
            return response.text
        except Exception as e2:
            return f"Error generating response: {str(e2)}"
