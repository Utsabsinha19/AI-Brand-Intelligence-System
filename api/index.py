import os
import sys
from pathlib import Path

# Ensure project root is on sys.path for Vercel Python serverless runtime
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("DEBUG", "false")

from backend.api.main import app  # noqa: E402, F401
