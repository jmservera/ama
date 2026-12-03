"""Write the self-contained job script: python3 build_apply.py OUT.py (run from the repo root)."""

import sys
from pathlib import Path

here = Path(__file__).parent
seed = Path("src/core/src/zava_forward/core/demo_document_seed.py").read_text()
mix = Path("tools/demo_consent_mix.py").read_text()
text = (here / "apply_live.py").read_text()
text = text.replace('"__SEED_SRC__"', repr(seed)).replace('"__MIX_SRC__"', repr(mix))
Path(sys.argv[1]).write_text(text)
