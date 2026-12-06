import sys
from pathlib import Path

# Tests run with `python -I`, which leaves the working directory off sys.path.
# Put this folder (make_fixtures, make_arms) and the skill's scripts/ folder
# (compile_font, regress) on it so the tests can import them.
HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2] / "skills" / "producing-web-fonts"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL / "scripts"))
