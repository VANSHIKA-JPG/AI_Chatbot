# Walkthrough: Premium Groq AI Chatbot with Streamlit

We have successfully designed and built a premium, production-grade AI Chatbot using **Streamlit** for the interface and **Groq** for the high-speed LLM backend.

---

## 🌟 Key Features Built

1. **Stunning Glassmorphic UI**:
   - Beautiful dark background featuring an indigo/purple neon theme.
   - Custom styled buttons, expanders, and cards with smooth hover animations.
   - Segmented user and assistant chat bubbles for high readability.
2. **Context-Aware File Parsing (RAG)**:
   - Integrated `pypdf` for robust, page-labeled PDF content extraction.
   - Supported text, markdown, and PDF file uploads to act as dynamic chat context.
3. **Session Persistence**:
   - Automatically stores active conversations in `data/sessions/` in JSON format.
   - Sidebar chat history scanner with automatic naming based on your first query, allowing you to switch, rename, or delete sessions.
4. **LLM Customization Panel**:
   - Sidebar parameter settings for selecting models dynamically, adjusting `temperature`, and configuring `max output tokens`.
   - Custom System Persona presets (General Assistant, Coding Expert, Creative Writer, and Analytical Researcher).
5. **Real-time Telemetry**:
   - Small metrics indicator showing token generation speed (tokens/sec), generation time (seconds), and the active model used.

---

## 📂 File Layout Map

- [app.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/app.py): Entry point for the Streamlit UI, page configuration, state logic, cards layout, and streaming loop.
- [chatbot.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/src/chatbot.py): Contains the `GroqChatbot` class wrapper which connects to Groq API, fetches active models dynamically, builds contextual system prompts, and handles the chat stream generator.
- [utils.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/src/utils.py): Helper methods for loading custom CSS rules, reading document uploads, and loading/saving chat sessions to JSON.

---

## 🚀 How to Run the App

1. Make sure you are in the project folder and start the Streamlit server using your virtual environment:
   ```powershell
   .\venv\Scripts\python.exe -m streamlit run app.py
   ```
2. Open the URL printed in the console (usually `http://localhost:8501`) in your browser to experience the chatbot!

---

## 🧪 Verification Log
- **Compilation Check**: We verified code syntax and imports using the `py_compile` module; all files compiled successfully with zero syntax errors.
- **Dependencies**: Verified that `pypdf`, `groq`, `streamlit`, and `python-dotenv` are fully installed and configured.
