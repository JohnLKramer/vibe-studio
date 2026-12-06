import sys
from pathlib import Path

# Tests run with `python -I`, which leaves the working directory off sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
