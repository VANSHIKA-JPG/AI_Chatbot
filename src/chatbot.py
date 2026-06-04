import os
from groq import Groq

class GroqChatbot:
    """Wrapper class for managing Groq API interactions and chat configuration."""
    
    # Standard fallback models if the API model listing fails or is empty
    DEFAULT_MODELS = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "gemma2-9b-it",
        "deepseek-r1-distill-llama-70b",
    ]

    def __init__(self, api_key=None):
        """Initializes the Groq client. Uses environment variables if api_key is None."""
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key not found. Please set GROQ_API_KEY in your .env file or input it in the app.")
        
        self.client = Groq(api_key=self.api_key)

    def get_available_models(self):
        """Fetches the list of active models from the Groq API, falling back to defaults on failure."""
        try:
            model_data = self.client.models.list()
            # Extract IDs and sort alphabetically
            models = [m.id for m in model_data.data]
            
            # Simple sorting/filtering to put main LLM models first
            # Groq returns whisper and other models too, so we keep text models mostly
            text_models = [
                m for m in models 
                if any(x in m.lower() for x in ["llama", "gemma", "deepseek"])
                and not any(x in m.lower() for x in ["whisper", "vision", "guard"])
            ]
            
            return text_models if text_models else self.DEFAULT_MODELS
        except Exception:
            return self.DEFAULT_MODELS

    def generate_stream(self, messages, model, temperature, max_tokens, system_prompt=None, document_context=None):
        """
        Builds the chat prompt payload and yields stream chunks from the Groq completions endpoint.
        
        Args:
            messages (list): List of dicts representing conversation history: [{'role': 'user', 'content': '...'}]
            model (str): The Groq model name to use.
            temperature (float): API temperature setting.
            max_tokens (int): Maximum tokens to generate.
            system_prompt (str): Optional system prompt customization.
            document_context (str): Optional text context from an uploaded file to inject.
        
        Yields:
            str: Token chunks from the Groq response stream.
        """
        # Construct the API messages list
        api_messages = []
        
        # Build the system prompt, including any uploaded document context
        base_system = system_prompt or "You are a helpful, smart, and friendly AI assistant."
        
        if document_context:
            base_system += (
                "\n\n"
                "[SYSTEM NOTE: The user has uploaded a context document. Utilize the information inside this "
                "document to answer user queries accurately and detail-oriented where relevant. If the answer cannot "
                "be derived from the document and the user specifically asks about the document, inform them. "
                "Otherwise, answer to the best of your knowledge.]\n"
                f"--- START CONTEXT DOCUMENT ---\n"
                f"{document_context}\n"
                f"--- END CONTEXT DOCUMENT ---\n"
            )
            
        api_messages.append({"role": "system", "content": base_system})
        
        # Append the ongoing chat history
        # We strip any frontend-only attributes if they exist
        for msg in messages:
            api_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
            
        # Call Groq completions with streaming enabled
        response_stream = self.client.chat.completions.create(
            model=model,
            messages=api_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )
        
        for chunk in response_stream:
            if chunk.choices and chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
