# Implementation Plan: Premium Groq AI Chatbot with Streamlit

This plan outlines the design and implementation of a premium, feature-rich, and visually stunning AI Chatbot using Streamlit and the Groq API. The application will include chat history persistence, document parsing (for context/RAG-style chat), custom CSS styles (dark mode with glassmorphism), and real-time generation metrics.

---

## User Review Required

> [!IMPORTANT]
> **API Key Setup**: We detected that `GROQ_API_KEY` is already present in your `.env` file. We will use this key for authentication.
>
> **Extra Dependencies**: To support parsing PDFs, we suggest installing `pypdf`. We will add it to the requirements if approved, or fall back to native text file parsing if you prefer not to install new packages. Let us know if you want pdf parsing support enabled.

---

## Proposed Changes

We will organize the code cleanly across the entry point and the `src` directory, using object-oriented practices for chatbot logic.

### Core Architecture

```mermaid
graph TD
    App[app.py - UI & Orchestration] --> Utils[src/utils.py - Custom Styles & File Parsers]
    App --> Chatbot[src/chatbot.py - Groq Client & Prompt Builder]
    Utils --> SessionsDir[(data/sessions/ - JSON Store)]
    Chatbot --> Groq[Groq API Cloud]
```

---

### Component Breakdown

#### [MODIFY] [app.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/app.py)
This will serve as the entry point of the Streamlit application. It will:
- Initialize page configurations, title, and session state.
- Inject custom CSS styles for the dark glassmorphic theme.
- Draw the sidebar with parameters (model, temperature, max tokens, system presets, session history, file uploads).
- Render the main conversation layout: glassmorphic header, suggested quick-action cards, chat history feed with custom styling, and the message input.
- Handle chat submission, call the streaming API, calculate performance metrics (tokens/second), and update history.

#### [NEW] [chatbot.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/src/chatbot.py)
Contains the `GroqChatbot` class wrapper. It will manage:
- Initializing the `Groq` client.
- Fetching available models dynamically from Groq (with static fallbacks).
- Assembling the prompt, including:
  - System prompt (preset or custom).
  - Uploaded document context (if any file is uploaded).
  - Conversation history.
- Calling the Chat Completions API with parameters (model, temperature, max tokens, stream=True) and returning a generator for streaming.

#### [NEW] [utils.py](file:///c:/Users/vansh/OneDrive/Desktop/BBT_Chatbot/src/utils.py)
Utility module providing helper functions:
- `load_custom_css()`: Inject custom styled CSS to transform Streamlit's interface (adding shadows, borders, gradient backgrounds, hover transitions, and glassmorphic blur).
- `parse_document(file)`: Helper to read text from uploaded `.txt`, `.md`, or `.pdf` files.
- Session Management:
  - `save_session(session_id, messages, metadata)`: Saves the conversation log to `data/sessions/<session_id>.json`.
  - `load_sessions()`: Lists all saved sessions for the sidebar list.
  - `delete_session(session_id)`: Removes a stored session.

---

## UI/UX Design Specifications

To ensure the interface feels premium and state-of-the-art:
1. **Typography & Styling**:
   - Primary colors: Sleek dark background (`#0e1117`), Deep Indigo/Purple accent colors (`#6366f1`, `#4f46e5`, `#818cf8`).
   - Custom fonts (e.g. Inter) and container borders with 1px semi-transparent borders to resemble glassmorphism.
2. **Interactive Quick Actions**:
   - Display a grid of 3 clickable modern cards at the start:
     - 💡 *Explain a Concept* (e.g., "Explain quantum computing in simple terms")
     - 💻 *Code Assistant* (e.g., "Write a python function to find prime numbers")
     - 📝 *Creative Writer* (e.g., "Draft a professional follow-up email")
3. **Execution Metrics**:
   - A small, clean horizontal badge under each new assistant response showing:
     - ⚡ **Speed**: `XX.X tokens/sec`
     - ⏱️ **Time**: `X.XXs`
     - 🤖 **Model**: `model-name`

---

## Verification Plan

### Automated/Local Execution
- Launch the Streamlit application using:
  ```powershell
  .\venv\Scripts\python.exe -m streamlit run app.py
  ```

### Manual Verification Checklist
1. **API & Connection**: Check if Groq models list loads dynamically.
2. **Basic Conversing**: Type a message and verify streaming speed and output.
3. **Parameters Modification**: Toggle temperature (0.0 to 2.0) and observe responses.
4. **Chat Persistence**: Start a conversation, name it, create a new chat, then reload the first one. Verify JSON files are saved to `data/sessions/`.
5. **Document Parsing**: Upload a text/markdown file, verify that the bot acknowledges it and can answer questions about the file content.
6. **Suggested Prompts**: Click on a suggested prompt card and confirm it executes correctly.
