import sys,json,importlib
sys.path.insert(0,"tests")
from unittest.mock import patch
import test_generated_dataset as t
b=t.builder
with patch.object(b,"load_register",return_value=t.register()):
    with patch.object(sys,"argv",["b","--seed","20260901","--as-of","2026-10-13","--out","/tmp/seed2782.json"]):
        b.main()
