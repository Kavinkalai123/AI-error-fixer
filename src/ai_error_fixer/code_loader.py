from pathlib import Path
from typing import Any, Dict, Iterable, Optional

SKIP_DIR_NAMES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    "target",
    ".next",
    ".idea",
    ".vscode",
}

TEXT_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rb",
    ".php",
    ".c",
    ".cpp",
    ".cc",
    ".cs",
    ".swift",
    ".kt",
    ".rs",
    ".scala",
    ".sql",
    ".html",
    ".css",
    ".scss",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".env",
    ".md",
    ".txt",
    ".xml",
    ".sh",
    ".bat",
    ".ps1",
}

LANGUAGE_BY_EXTENSION = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rb": "ruby",
    ".php": "php",
    ".c": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cs": "csharp",
    ".swift": "swift",
    ".kt": "kotlin",
    ".rs": "rust",
    ".scala": "scala",
    ".sql": "sql",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "cfg",
    ".md": "markdown",
    ".txt": "text",
    ".xml": "xml",
    ".sh": "bash",
    ".bat": "batch",
    ".ps1": "powershell",
}


def _should_skip_path(path: Path) -> bool:
    return any(part in SKIP_DIR_NAMES for part in path.parts)


def _detect_language(path: Path) -> str:
    return LANGUAGE_BY_EXTENSION.get(path.suffix.lower(), "text")


def load_log_content(logs: Optional[str]) -> str:
    if not logs:
        return ""

    candidate = Path(logs).expanduser()
    if candidate.exists() and candidate.is_file():
        try:
            return candidate.read_text(encoding="utf-8", errors="ignore")
        except (OSError, UnicodeError):
            return logs

    return logs


def load_source_files(project_path: Optional[Path | str], extensions: Optional[Iterable[str]] = None) -> list[Dict[str, Any]]:
    if not project_path:
        return []

    root = Path(project_path).expanduser()
    if not root.exists():
        return []

    allowed_extensions = {ext.lower() for ext in (extensions or TEXT_EXTENSIONS)}

    if root.is_file():
        candidates = [root]
    else:
        candidates = [
            path for path in root.rglob("*")
            if path.is_file() and not _should_skip_path(path) and path.suffix.lower() in allowed_extensions
        ]

    source_files: list[Dict[str, Any]] = []
    for file_path in candidates:
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except (OSError, UnicodeError):
            continue

        if not content.strip():
            continue

        source_files.append(
            {
                "path": str(file_path),
                "language": _detect_language(file_path),
                "content": content,
            }
        )

    return source_files