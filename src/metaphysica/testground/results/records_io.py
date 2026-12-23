"""Reading build files for publishing, and the error that stops one path."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Optional


class PathFailed(Exception):
    """A path that cannot be published as a patch; the text is the reason."""


def load_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def previous_dir(out: Path, published_auto: Path) -> Optional[Path]:
    """The folder of the index being replaced: ``out``, else the published one."""
    for folder in (Path(out), Path(published_auto) / "paths"):
        if (folder / "index.json").is_file():
            return folder
    return None


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
