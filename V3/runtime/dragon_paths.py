"""Portable path resolution shared by DRAGON runtime entry points.

Resolution order for the installation root:
  1. ``DRAGON_ROOT`` environment variable (repository root).
  2. The repository root inferred from this file (``V3/runtime/dragon_paths.py``).
  3. The current working directory or one of its parents.

No personal drive, user name or virtual-environment path is required.
"""
import os
import pathlib
import sys


def _looks_like_root(path):
    return (path / "V3" / "runtime" / "dragon_checkpoint.py").is_file()


def dragon_root():
    env = os.environ.get("DRAGON_ROOT")
    if env:
        return pathlib.Path(env).expanduser().resolve()
    inferred = pathlib.Path(__file__).resolve().parents[2]
    if _looks_like_root(inferred):
        return inferred
    start = pathlib.Path.cwd().resolve()
    for candidate in (start, *start.parents):
        if _looks_like_root(candidate):
            return candidate
    return inferred


def v3_root():
    env = os.environ.get("DRAGON_V3_ROOT")
    if env:
        return pathlib.Path(env).expanduser().resolve()
    root = dragon_root()
    candidate = root / "V3"
    return candidate if candidate.is_dir() else root


def python_executable():
    return os.environ.get("DRAGON_PYTHON") or sys.executable


def command(*parts):
    """Render a portable command string using the current Python interpreter."""
    return " ".join(_quote(p) for p in parts)


def _quote(value):
    text = str(value)
    return f'"{text}"' if " " in text else text


def grasp_mcp_cli():
    """Locate the GRASP MCP build without assuming a personal install path."""
    env = os.environ.get("DRAGON_GRASP_MCP")
    if env:
        return pathlib.Path(env).expanduser()
    candidates = [
        v3_root() / "frameworks" / "grasp" / "mcp" / "dist" / "index.js",
        v3_root() / "tools" / "grasp" / "mcp" / "dist" / "index.js",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


def tools_root():
    env = os.environ.get("DRAGON_TOOLS_ROOT")
    if env:
        return pathlib.Path(env).expanduser().resolve()
    return v3_root() / "tools"
