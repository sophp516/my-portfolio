import os
from langchain_ollama.chat_models import ChatOllama

# Get Ollama URL from environment variable
ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')

llm = ChatOllama(
    model="mistral",  # Use mistral for now - it's already available
    base_url=ollama_url
)