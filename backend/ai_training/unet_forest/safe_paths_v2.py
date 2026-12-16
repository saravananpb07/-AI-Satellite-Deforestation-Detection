"""Path guards for versioned U-Net outputs."""

import os
from pathlib import Path


def ensure_absent(path: Path) -> None:
    if os.path.lexists(str(path)):
        raise FileExistsError(f"Refusing to overwrite existing path: {path}")


def require_within(path: Path, root: Path) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"Path must remain inside {root}: {path}") from exc
    return resolved
