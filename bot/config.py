import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
OPERATOR_CHAT_ID = int(os.getenv("OPERATOR_CHAT_ID", "0"))

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "t-tech/T-lite-it-2.1:q4_K_M")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

RAG_TOP_K = int(os.getenv("RAG_TOP_K", "8"))
RAG_CONFIDENCE_THRESHOLD = float(os.getenv("RAG_CONFIDENCE_THRESHOLD", "0.65"))
CHROMA_PATH = os.getenv("CHROMA_PATH", str(BASE_DIR / "data" / "chroma"))

ESCALATION_KEYWORDS = (
    "гарантия",
    "возврат",
    "брак",
    "компенсация",
    "претензия",
    "оператор",
    "человек",
    "менеджер",
)
