import logging
from langchain_groq import ChatGroq
from backend.config.config import settings

logger = logging.getLogger(__name__)

def get_llm(temperature: float = 0.0) -> ChatGroq:
    """Instantiate and return the ChatGroq model based on current configuration."""
    api_key = settings.GROQ_API_KEY
    if not api_key:
        logger.warning("GROQ_API_KEY is not set. LLM calls will fail unless API key is set in environment.")
    
    return ChatGroq(
        api_key=api_key if api_key else "dummy_key_for_startup",
        model=settings.GROQ_MODEL,
        temperature=temperature
    )
