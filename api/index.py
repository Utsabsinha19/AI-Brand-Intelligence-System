import os
import sys
import tempfile
from pathlib import Path

# Ensure project root is on sys.path for Vercel Python serverless runtime
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Serverless read-only filesystem guard: redirect all cache/temp dirs to writable /tmp
if os.getenv("VERCEL"):
    tmp_dir = tempfile.gettempdir()
    os.environ.setdefault("NLTK_DATA", os.path.join(tmp_dir, "nltk_data"))
    os.environ.setdefault("MPLCONFIGDIR", os.path.join(tmp_dir, "matplotlib"))
    os.environ.setdefault("XDG_CACHE_HOME", os.path.join(tmp_dir, ".cache"))
    os.environ.setdefault("HF_HOME", os.path.join(tmp_dir, "hf_cache"))
    for d in (
        os.environ["NLTK_DATA"],
        os.environ["MPLCONFIGDIR"],
        os.environ["XDG_CACHE_HOME"],
        os.environ["HF_HOME"],
    ):
        os.makedirs(d, exist_ok=True)

os.environ.setdefault("DEBUG", "false")

from backend.api.main import app  # noqa: E402, F401
