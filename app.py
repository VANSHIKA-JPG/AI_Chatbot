import os
import time
import streamlit as st
from dotenv import load_dotenv
from datetime import datetime

# Import chatbot logic and helpers
from src.chatbot import GroqChatbot
from src.utils import (
    load_custom_css,
    parse_document,
    save_session,
    load_sessions,
    load_session_messages,
    delete_session
)

# Load environment variables
load_dotenv()

# Set up page configurations
st.set_page_config(
    page_title="AI Chatbot - Groq Assistant",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- SESSION STATE INITIALIZATION -----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

if "document_context" not in st.session_state:
    st.session_state.document_context = None

if "document_name" not in st.session_state:
    st.session_state.document_name = None

if "chat_input_text" not in st.session_state:
    st.session_state.chat_input_text = ""

if "active_page" not in st.session_state:
    st.session_state.active_page = "home"

# Render Secure Login screen if not logged in
if not st.session_state.logged_in:
    st.markdown(
        """
        <style>
        div[data-testid="stForm"] {
            background-color: rgba(30, 41, 59, 0.25) !important;
            border: 1px solid rgba(99, 102, 241, 0.25) !important;
            border-radius: 16px !important;
            padding: 35px !important;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2) !important;
        }
        div[data-testid="stForm"] button {
            background-color: #6366f1 !important;
            color: white !important;
            border: none !important;
            font-weight: 600 !important;
        }
        div[data-testid="stForm"] button:hover {
            background-color: #4f46e5 !important;
            box-shadow: 0 0 10px rgba(99, 102, 241, 0.4) !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    _, col_center, _ = st.columns([1, 1.8, 1])
    with col_center:
        st.markdown("<br/><br/>", unsafe_allow_html=True)
        with st.form("login_form"):
            st.markdown(
                """
                <div style='text-align: center; margin-bottom: 20px;'>
                    <span style='font-size: 3rem;'>🔮</span>
                    <h2 style='margin-top: 10px; color: #f8fafc; font-weight: 700;'>AI Chatbot Workspace</h2>
                    <p style='color: #94a3b8; font-size: 0.9rem;'>Please sign in to access your secure chatbot session</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.write("---")
            username = st.text_input("Username", placeholder="Enter admin username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            st.write("")
            submitted = st.form_submit_button("Sign In to Workspace", use_container_width=True)
            
            if submitted:
                if username == "admin" and password == "password":
                    st.session_state.logged_in = True
                    st.success("Access granted! Opening Workspace...")
                    time.sleep(0.8)
                    st.rerun()
                else:
                    st.error("Invalid credentials. Hint: use admin/password for testing.")
                    
        st.write("")
        st.info("ℹ️ **Default Credentials**:\n- Username: `admin`\n- Password: `password`")
    st.stop()

# Initialize default Groq client API key from env
groq_api_key = os.getenv("GROQ_API_KEY")

# ----------------- SIDEBAR CONFIGURATION -----------------

st.sidebar.title("🔮 AI CHATBOT")
st.sidebar.write("Configure your workspace & model")

# Sidebar Theme Toggle
light_mode = st.sidebar.toggle("Light Mode ☀️", value=False)

if light_mode:
    st.markdown(
        """
        <style>
        /* Light mode core overrides */
        .stApp {
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }
        .stApp p, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp subheader {
            color: #0f172a !important;
        }
        div[data-testid="stChatMessage"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #e2e8f0 !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
        }
        div[data-baseweb="input"] input {
            color: #0f172a !important;
            background-color: #ffffff !important;
        }
        div[data-testid="stForm"] {
            background-color: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05) !important;
        }
        div[data-testid="stForm"] h2, div[data-testid="stForm"] p {
            color: #0f172a !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# 1. API Key Section (Fallback input if .env is missing or user wants to overwrite)
if not groq_api_key:
    st.sidebar.warning("⚠️ GROQ_API_KEY not found in .env")
    user_key = st.sidebar.text_input("Enter Groq API Key:", type="password", key="sidebar_api_key")
    if user_key:
        groq_api_key = user_key
        st.sidebar.success("API key loaded from input!")

# 2. Chatbot Setup
chatbot = None
if groq_api_key:
    try:
        chatbot = GroqChatbot(api_key=groq_api_key)
        available_models = chatbot.get_available_models()
    except Exception as e:
        st.sidebar.error(f"Error connecting to Groq: {str(e)}")
        available_models = GroqChatbot.DEFAULT_MODELS
else:
    available_models = GroqChatbot.DEFAULT_MODELS

# 3. Model & Parameter Configuration Expander
with st.sidebar.expander("🛠️ Model & Parameters", expanded=True):
    selected_model = st.selectbox(
        "Select Model",
        options=available_models,
        index=0 if available_models else None,
        help="Choose the LLM model to power responses."
    )
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Higher values mean more creative, lower values mean more focused and deterministic."
    )
    
    max_tokens = st.slider(
        "Max Output Tokens",
        min_value=256,
        max_value=8192,
        value=4096,
        step=256,
        help="Maximum length of the assistant response."
    )

# Theme selector removed (replaced by sidebar toggle)

# Default System Instructions
custom_system_prompt = "You are a helpful, smart, friendly, and precise AI assistant."

# 5. Document Upload Context Expander
with st.sidebar.expander("📁 Upload Your Documents", expanded=False):
    uploaded_file = st.file_uploader(
        "Upload context (.txt, .md, .pdf)",
        type=["txt", "md", "pdf"],
        help="Provide contextual details that the chatbot can answer questions about."
    )
    
    if uploaded_file:
        if st.session_state.document_name != uploaded_file.name:
            with st.spinner("Extracting file contents..."):
                try:
                    text_content = parse_document(uploaded_file)
                    st.session_state.document_context = text_content
                    st.session_state.document_name = uploaded_file.name
                    st.toast(f"📄 Successfully loaded {uploaded_file.name}!", icon="✅")
                except Exception as e:
                    st.error(f"Failed to parse document: {str(e)}")
                    st.session_state.document_context = None
                    st.session_state.document_name = None
                    
        # File success badge
        if st.session_state.document_context:
            st.success(f"📄 {st.session_state.document_name} active")
            
            if st.button("🗑️ Remove Document", use_container_width=True):
                st.session_state.document_context = None
                st.session_state.document_name = None
                st.toast("Document context removed.", icon="🗑️")
                st.rerun()

# 6. Session History list
st.sidebar.divider()
st.sidebar.markdown("### 💬 Saved Conversations")

# New Chat button
if st.sidebar.button("➕ New Conversation", use_container_width=True):
    st.session_state.current_session_id = None
    st.session_state.messages = []
    st.session_state.chat_input_text = ""
    st.session_state.active_page = "home"
    st.toast("Started a new session", icon="✨")
    st.rerun()

# Load and list past chats
saved_chats = load_sessions()

if saved_chats:
    for sess_id, meta in saved_chats.items():
        title = meta.get("title", "Untitled Chat")
        
        is_active = (sess_id == st.session_state.current_session_id)
        btn_label = f"✨ {title}" if is_active else f"📁 {title}"
        
        if st.sidebar.button(btn_label, key=f"session_btn_{sess_id}", use_container_width=True):
            messages, metadata = load_session_messages(sess_id)
            messages = [m for m in messages if not (m["role"] == "assistant" and not m["content"].strip())]
            st.session_state.messages = messages
            st.session_state.current_session_id = sess_id
            st.session_state.chat_input_text = ""
            st.session_state.active_page = "home"
            st.rerun()
else:
    st.sidebar.info("No saved chats yet.")

# Delete current chat
if st.session_state.current_session_id:
    if st.sidebar.button("🗑️ Delete Current Chat", use_container_width=True):
        delete_session(st.session_state.current_session_id)
        st.session_state.current_session_id = None
        st.session_state.messages = []
        st.toast("Chat deleted successfully.", icon="🗑️")
        st.rerun()

# Logout button
st.sidebar.markdown("<br/><br/>", unsafe_allow_html=True)
if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.current_session_id = None
    st.session_state.messages = []
    st.session_state.chat_input_text = ""
    st.session_state.active_page = "home"
    st.toast("Logged out successfully.", icon="🚪")
    st.rerun()


# ----------------- MAIN UI -----------------

st.title("AI CHATBOT")
st.markdown("A High-Performance Chatbot Interface Powered by Groq")

# Return to Home / New Chat button (shown only when messages exist)
if st.session_state.messages:
    col_home, col_page_title = st.columns([1, 4])
    with col_home:
        if st.button("🏠 Home Workspace", use_container_width=True):
            st.session_state.current_session_id = None
            st.session_state.messages = []
            st.session_state.chat_input_text = ""
            st.session_state.active_page = "home"
            st.rerun()
    with col_page_title:
        if st.session_state.active_page == "explain_concept":
            st.info("💡 Concept Explainer Workspace Page")
        elif st.session_state.active_page == "code_assistant":
            st.info("💻 Code Helper Workspace Page")
        elif st.session_state.active_page == "email_writer":
            st.info("📝 Writer Workspace Page")

st.divider()

# Print warning if client is not configured
if not groq_api_key:
    st.info("👋 Welcome! To begin using the AI Chatbot, please configure your `GROQ_API_KEY` in the `.env` file or paste it in the sidebar input box.")
    st.stop()

# Helper function to process chat inputs
def handle_chat_completion(prompt):
    if not chatbot:
        st.error("Groq client not initialized. Check your API key.")
        return
        
    # Generate new session ID if it is a new chat
    if not st.session_state.current_session_id:
        st.session_state.current_session_id = datetime.now().strftime("%Y%m%d%H%M%S%f")
        
    # Append user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Save session file with updated messages list
    save_session(
        session_id=st.session_state.current_session_id,
        messages=st.session_state.messages
    )
    
    # Rerun to draw user message immediately
    st.rerun()

# 1. Workspace Page layout (shown only when messages are empty)
if not st.session_state.messages:
    if st.session_state.active_page == "explain_concept":
        st.markdown("### 💡 Concept Explainer Page")
        st.markdown("Welcome to the **Concept Explainer** page! Learn any complex topic easily through simple terms and analogies.")
        st.info("💡 Write down any concept or topic you'd like explained in the input box below and hit Send.")
        if st.button("⬅️ Back to Home Workspace", use_container_width=False):
            st.session_state.active_page = "home"
            st.session_state.chat_input_text = ""
            st.rerun()
            
    elif st.session_state.active_page == "code_assistant":
        st.markdown("### 💻 Code Helper Page")
        st.markdown("Welcome to the **Code Helper** page! Generate, explain, optimize, or debug code in any language.")
        st.info("💻 Enter your coding requirements, bugs to fix, or features to implement below.")
        if st.button("⬅️ Back to Home Workspace", use_container_width=False):
            st.session_state.active_page = "home"
            st.session_state.chat_input_text = ""
            st.rerun()
            
    elif st.session_state.active_page == "email_writer":
        st.markdown("### 📝 Writer Workspace Page")
        st.markdown("Welcome to the **Email & Copywriter** page! Draft professional emails, pitches, articles, or resumes.")
        st.info("📝 Describe the email template or writing piece you need drafted below.")
        if st.button("⬅️ Back to Home Workspace", use_container_width=False):
            st.session_state.active_page = "home"
            st.session_state.chat_input_text = ""
            st.rerun()
            
    else: # "home" page
        st.markdown("### Get started with one of these ideas:")
        
        cols = st.columns(3)
        with cols[0]:
            st.subheader("💡 Explain a Concept")
            st.write("Explain quantum computing in simple, easy-to-understand terms.")
            if st.button("Try: Explain Concept", key="action_explain", use_container_width=True):
                st.session_state.active_page = "explain_concept"
                st.session_state.chat_input_text = "Explain quantum computing in simple terms, using an analogy."
                st.rerun()
                
        with cols[1]:
            st.subheader("💻 Code Assistant")
            st.write("Write a Python function to find prime numbers with annotations.")
            if st.button("Try: Coding Assistant", key="action_code", use_container_width=True):
                st.session_state.active_page = "code_assistant"
                st.session_state.chat_input_text = "Write a python function to check if a number is prime, including comments and doctests."
                st.rerun()
                
        with cols[2]:
            st.subheader("📝 Creative Writer")
            st.write("Draft a professional follow-up email after a job interview.")
            if st.button("Try: Email Writer", key="action_email", use_container_width=True):
                st.session_state.active_page = "email_writer"
                st.session_state.chat_input_text = "Draft a professional and polite follow-up email to send 3 days after a software engineer job interview."
                st.rerun()

# 2. Render Chat Feed
for i, msg in enumerate(st.session_state.messages):
    role = msg["role"]
    with st.chat_message(role):
        st.markdown(msg["content"])
        
        # Render performance metrics for assistant messages
        if role == "assistant" and "metrics" in msg:
            m = msg["metrics"]
            st.caption(f"⚡ Speed: {m.get('speed', 0):.1f} tokens/s | ⏱️ Time: {m.get('time', 0):.2f}s | 🤖 Model: {m.get('model', 'Unknown')}")

# 3. Stream response logic for new message
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    user_prompt = st.session_state.messages[-1]["content"]
    
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        
        start_time = time.time()
        full_response = ""
        
        try:
            stream_generator = chatbot.generate_stream(
                messages=st.session_state.messages,
                model=selected_model,
                temperature=temperature,
                max_tokens=max_tokens,
                system_prompt=custom_system_prompt,
                document_context=st.session_state.document_context
            )
            
            for chunk in stream_generator:
                full_response += chunk
                response_placeholder.markdown(full_response + "▌")
                
            if not full_response.strip():
                raise Exception("Received empty response from the AI model. Please check the model or try again.")
                
            end_time = time.time()
            elapsed_time = max(end_time - start_time, 0.001)
            
            token_count = len(full_response) / 4.0
            tokens_per_second = token_count / elapsed_time
            
            response_placeholder.markdown(full_response)
            
            metrics = {
                "speed": tokens_per_second,
                "time": elapsed_time,
                "model": selected_model
            }
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response,
                "metrics": metrics
            })
            
            save_session(
                session_id=st.session_state.current_session_id,
                messages=st.session_state.messages
            )
            
            st.rerun()
            
        except Exception as e:
            st.error(f"An error occurred while generating response: {str(e)}")

# 4. Text Input field with pre-fill capability
def submit_text():
    user_query = st.session_state.chat_input_text
    if user_query.strip():
        handle_chat_completion(user_query)
        st.session_state.chat_input_text = "" # clear textbox

col_input, col_submit = st.columns([8, 1])
with col_input:
    st.text_input(
        "Message AI Chatbot...",
        key="chat_input_text",
        label_visibility="collapsed",
        placeholder="Type your message here...",
        on_change=submit_text
    )
with col_submit:
    if st.button("🚀 Send", use_container_width=True):
        submit_text()
        st.rerun()