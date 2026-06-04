import os
import json
import re
from datetime import datetime

# Directory where session files will be stored
SESSIONS_DIR = os.path.join("data", "sessions")

def load_custom_css():
    """Returns a CSS string designed to style Streamlit for a premium look."""
    css = """
    <style>
    /* Import modern typography */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Clean glassmorphism header */
    .glass-header {
        background: rgba(17, 25, 40, 0.65);
        backdrop-filter: blur(16px) saturate(180%);
        -webkit-backdrop-filter: blur(16px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        text-align: center;
        background-image: radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.15) 0px, transparent 50%),
                          radial-gradient(at 100% 100%, rgba(168, 85, 247, 0.15) 0px, transparent 50%);
    }
    
    .glass-header h1 {
        background: linear-gradient(135deg, #a5b4fc 0%, #818cf8 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0 0 8px 0;
        letter-spacing: -0.025em;
    }
    
    .glass-header p {
        color: #94a3b8;
        font-size: 1.05rem;
        margin: 0;
        font-weight: 400;
    }
    
    /* Quick Action Card Grid */
    .quick-action-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 16px;
        margin-bottom: 30px;
    }
    
    .quick-action-card {
        background: rgba(30, 41, 59, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-align: left;
        position: relative;
        overflow: hidden;
    }
    
    .quick-action-card:hover {
        background: rgba(30, 41, 59, 0.7);
        border-color: rgba(99, 102, 241, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 10px 20px -10px rgba(99, 102, 241, 0.2);
    }
    
    .quick-action-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), transparent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .quick-action-card:hover::before {
        opacity: 1;
    }
    
    .quick-action-card .card-icon {
        font-size: 1.5rem;
        margin-bottom: 8px;
        display: inline-block;
    }
    
    .quick-action-card .card-title {
        color: #f1f5f9;
        font-weight: 600;
        font-size: 1rem;
        margin-bottom: 4px;
    }
    
    .quick-action-card .card-desc {
        color: #94a3b8;
        font-size: 0.85rem;
        line-height: 1.4;
    }
    
    /* Metrics Badge */
    .metrics-container {
        display: flex;
        gap: 12px;
        margin-top: 6px;
        margin-bottom: 12px;
        flex-wrap: wrap;
    }
    
    .metric-badge {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 6px;
        padding: 4px 10px;
        font-size: 0.75rem;
        font-family: monospace;
        color: #cbd5e1;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    .metric-badge span.highlight {
        color: #818cf8;
        font-weight: 600;
    }
    
    /* Custom chat styling enhancements */
    div[data-testid="stChatMessage"] {
        background: rgba(30, 41, 59, 0.25) !important;
        border: 1px solid rgba(255, 255, 255, 0.04) !important;
        border-radius: 12px !important;
        padding: 16px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05) !important;
        transition: border-color 0.2s ease;
    }
    
    div[data-testid="stChatMessage"]:hover {
        border-color: rgba(255, 255, 255, 0.08) !important;
    }
    
    /* User chat avatar/bubble visual shift */
    div[data-testid="stChatMessage"][data-test-user="user"] {
        background: rgba(99, 102, 241, 0.06) !important;
        border-left: 3px solid #6366f1 !important;
    }
    
    /* Assistant avatar/bubble visual shift */
    div[data-testid="stChatMessage"][data-test-user="assistant"] {
        background: rgba(168, 85, 247, 0.06) !important;
        border-left: 3px solid #a855f7 !important;
    }
    
    /* Custom style for active document upload alert */
    .doc-success-alert {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.2);
        color: #34d399;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 16px;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Hide Streamlit default menus if possible for a clean app feel */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}
    
    </style>
    """
    return css

def parse_document(uploaded_file):
    """
    Parses uploaded text, markdown, or PDF files.
    Returns the text content or raises an Exception.
    """
    file_name = uploaded_file.name
    file_ext = os.path.splitext(file_name)[1].lower()
    
    if file_ext in [".txt", ".md"]:
        try:
            return uploaded_file.read().decode("utf-8")
        except UnicodeDecodeError:
            try:
                return uploaded_file.read().decode("latin-1")
            except Exception as e:
                raise Exception(f"Failed to read text file due to encoding: {str(e)}")
                
    elif file_ext == ".pdf":
        try:
            import pypdf
            reader = pypdf.PdfReader(uploaded_file)
            text_parts = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"--- Page {i+1} ---\n{page_text}")
            
            full_text = "\n\n".join(text_parts)
            if not full_text.strip():
                raise Exception("No text could be extracted from this PDF. It might be scanned or image-only.")
            return full_text
        except ImportError:
            raise Exception("PDF parsing library 'pypdf' is not installed. Please contact administrator.")
        except Exception as e:
            raise Exception(f"Error parsing PDF file: {str(e)}")
            
    else:
        raise Exception(f"Unsupported file format: '{file_ext}'. Only .txt, .md, and .pdf are supported.")

def ensure_sessions_dir():
    """Creates the data/sessions/ folder if it doesn't exist."""
    if not os.path.exists(SESSIONS_DIR):
        os.makedirs(SESSIONS_DIR, exist_ok=True)

def save_session(session_id, messages, metadata=None):
    """Saves session messages and metadata to data/sessions/<session_id>.json."""
    ensure_sessions_dir()
    file_path = os.path.join(SESSIONS_DIR, f"{session_id}.json")
    
    if metadata is None:
        metadata = {}
        
    # Generate a auto-title from the first message if not present
    if "title" not in metadata or not metadata["title"]:
        title = "New Chat"
        for msg in messages:
            if msg.get("role") == "user":
                user_msg = msg.get("content", "")
                # Truncate and strip markdown
                clean_msg = re.sub(r'[#*`_\[\]]', '', user_msg)
                title = clean_msg[:30].strip() + ("..." if len(clean_msg) > 30 else "")
                break
        metadata["title"] = title
        
    metadata["updated_at"] = datetime.now().isoformat()
    
    data = {
        "metadata": metadata,
        "messages": messages
    }
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
    return metadata["title"]

def load_sessions():
    """Loads all saved sessions and returns a dict mapping session_id -> metadata."""
    ensure_sessions_dir()
    sessions = {}
    
    if not os.path.exists(SESSIONS_DIR):
        return sessions
        
    for filename in os.listdir(SESSIONS_DIR):
        if filename.endswith(".json"):
            session_id = os.path.splitext(filename)[0]
            file_path = os.path.join(SESSIONS_DIR, filename)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    sessions[session_id] = data.get("metadata", {"title": "Untitled Chat", "updated_at": ""})
            except Exception:
                # Corrupted files are skipped
                pass
                
    # Sort sessions by last updated descending
    sorted_sessions = dict(sorted(
        sessions.items(),
        key=lambda item: item[1].get("updated_at", ""),
        reverse=True
    ))
    return sorted_sessions

def load_session_messages(session_id):
    """Loads a specific session's messages and metadata."""
    file_path = os.path.join(SESSIONS_DIR, f"{session_id}.json")
    if not os.path.exists(file_path):
        return [], {}
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("messages", []), data.get("metadata", {})
    except Exception:
        return [], {}

def delete_session(session_id):
    """Deletes a session file."""
    file_path = os.path.join(SESSIONS_DIR, f"{session_id}.json")
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False
