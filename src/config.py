"""All tunable settings in one place. Environment variables override the defaults."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
DATA_DIR = Path(os.getenv("EKC_DATA_DIR", ROOT / "data"))
SAMPLE_DIR = ROOT / "sample_data"

EMBED_MODEL = os.getenv("EKC_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
LLM_MODEL = os.getenv("EKC_LLM_MODEL", "qwen2.5:1.5b")
OLLAMA_URL = os.getenv("EKC_OLLAMA_URL", "http://localhost:11434")

CHUNK_WORDS = 180
CHUNK_OVERLAP = 40
TOP_K = 5
# Minimum cosine similarity. Rule: the highest dev-split value that drops no expected passage (0.66),
# less a 0.02 margin. Re-run `python evals/run_evals.py --calibrate` after changing the embedder or corpus.
THRESHOLD = float(os.getenv("EKC_THRESHOLD", "0.64"))

# Second model call that withholds answers the cited passages do not state.
CHECK_GROUNDING = os.getenv("EKC_CHECK_GROUNDING", "1") == "1"

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
SESSION_MINUTES = 30  # idle time before the web app signs a user out

ROLES = ("employee", "manager", "hr", "finance", "it_security", "product")
ADMIN_ROLE = "it_security"
REFUSAL = "I can't find this in your documents."
