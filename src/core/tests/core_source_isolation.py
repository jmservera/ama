"""Source-first import bootstrap shared by core tests that must run on this checkout (#1847)."""

from __future__ import annotations

import sys
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parents[1]
SRC_ROOT = CORE_DIR.parent


def foreign_zava_modules(src_root: Path = SRC_ROOT) -> list[str]:
    """Loaded zava_forward modules whose file is outside src_root (read-only scan)."""
    return sorted(
        name
        for name, mod in list(sys.modules.items())
        if (name == "zava_forward" or name.startswith("zava_forward."))
        and isinstance(mod_file := getattr(mod, "__file__", None), str)
        and not Path(mod_file).resolve().is_relative_to(src_root)
    )


def prepare_source_paths(label: str) -> None:
    """Put this checkout's source roots first, or reject a foreign layout without purging.

    Foreign modules already imported (for example a noneditable install loaded by an earlier
    test module) cannot be replaced without splitting exception and patch identities, so the
    layout is rejected before any sys.path change instead of purging sys.modules.
    """
    foreign = foreign_zava_modules()
    if foreign:
        raise ImportError(
            "unsupported layout: zava_forward modules were loaded from outside "
            f"{SRC_ROOT} before {label}; use an editable install or the source roots on "
            f"sys.path (foreign: {', '.join(foreign[:5])})"
        )
    for target in (SRC_ROOT / "agents" / "src", CORE_DIR / "tests", CORE_DIR / "src"):
        path_str = str(target)
        if path_str in sys.path:
            sys.path.remove(path_str)
        sys.path.insert(0, path_str)


def assert_source_isolated() -> None:
    """Post-import check that nothing resolved outside this checkout's src."""
    foreign = foreign_zava_modules()
    if foreign:
        raise ImportError(f"zava_forward resolved outside {SRC_ROOT}: {foreign[:5]}")
