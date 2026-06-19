"""MediClaw 路径约定：PROJECT_ROOT 默认为 MediClaw 目录。"""

from __future__ import annotations

import os
from pathlib import Path


def get_project_root() -> Path:
    env = os.getenv("PROJECT_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parent.parent


def get_repo_parent() -> Path:
    """openclaw（医学复习）目录，含 医学书/ 与 workspace/。"""
    return get_project_root().parent


def resolve_path(*parts: str) -> Path:
    return get_project_root().joinpath(*parts)


def ensure_data_dirs() -> None:
    for name in ("summary", "link", "feedback", "main"):
        (get_project_root() / "data" / name).mkdir(parents=True, exist_ok=True)
