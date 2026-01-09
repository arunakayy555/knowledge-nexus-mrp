# Centralized Knowledge Transfer Hub

## Overview

This is a Knowledge Transfer (KT) application that allows users to upload documents (PDF, DOCX, TXT), generate AI-powered summaries, and interact with documents through a chatbot interface. The application uses Streamlit for the UI and Google's Gemini AI for document summarization and chat functionality.

The project contains two distinct codebases:
1. **Primary Application**: A Python/Streamlit app (`app.py`, `auth.py`, `kt_logic.py`) that provides the document upload, summarization, and chatbot features
2. **React/Express Scaffold**: An unused TypeScript-based React frontend with Express backend structure that was part of the template but is not currently utilized

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Entry Point
- The main entry is `server/index.ts` which spawns a Streamlit process running `app.py` on port 5000
- This approach wraps the Python Streamlit app within a Node.js process for deployment compatibility

### Frontend Architecture
- **Streamlit**: The active UI framework (`app.py`) provides a tab-based interface with three sections:
  - Document Upload tab for file management
  - Summaries tab for viewing AI-generated document summaries
  - KT Chatbot tab for conversational interaction with uploaded documents
- **Unused React Setup**: A complete React/Vite frontend exists in `client/` with shadcn/ui components, TailwindCSS, and React Query, but is not currently integrated

### Authentication
- Simple session-based authentication using Streamlit's `st.session_state`
- Mock user database defined in `auth.py` with hardcoded credentials
- Login state persists during the session only

### AI Integration
- Google Gemini API (`gemini-pro` model) for:
  - Document summarization focused on KT context (purpose, processes, ownership, decisions)
  - Conversational chat with document context
- API key managed through environment variables or Streamlit secrets

### Document Processing
- Supports PDF (pypdf), DOCX (python-docx), and TXT files
- Documents stored in `st.session_state.documents` dictionary
- Extracts text content and generates metadata including upload timestamps

### Database Schema
- PostgreSQL schema defined in `shared/schema.ts` using Drizzle ORM
- Currently only defines a `users` table with id, username, and password
- The database is not actively used by the Streamlit application (uses mock auth instead)

## External Dependencies

### AI Services
- **Google Gemini API**: Primary AI service for document analysis and chat
  - Requires `GEMINI_API_KEY` in environment variables or Streamlit secrets

### Database
- **PostgreSQL**: Configured via Drizzle ORM but not actively used
  - Requires `DATABASE_URL` environment variable when database features are enabled
  - Drizzle Kit available for schema migrations (`npm run db:push`)

### Python Packages
- `streamlit`: Web application framework
- `google-generativeai`: Gemini AI client
- `pypdf`: PDF text extraction
- `python-docx`: Word document processing

### Node.js Packages (for deployment wrapper)
- `tsx`: TypeScript execution for the server entry point
- Full React/Express stack available but unused