import os
import sys
import tempfile
from pathlib import Path

# Isolated data folder and no AI keys, before the app is imported.
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="voiceproof-test-")
for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
    os.environ.pop(key, None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
