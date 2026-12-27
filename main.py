import os
import argparse
from pathlib import Path

IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
IGNORE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".exe", ".pyc"}


def build_tree(root: Path, prefix: str = "") -> list[str]:
    entries = sorted(
        [e for e in root.iterdir() if e.name not in IGNORE_DIRS],
        key=lambda x: (not x.is_dir(), x.name.lower()),
    )
    lines = []
    for i, entry in enumerate(entries):
        connector = "└── " if i == len(entries) - 1 else "├── "
        lines.append(f"{prefix}{connector}{entry.name}")
        if entry.is_dir():
            extension = "    " if i == len(entries) - 1 else "│   "
            lines.extend(build_tree(entry, prefix + extension))
    return lines


def pack_repo(root_dir: str, out_file: str | None = None, fmt: str = "markdown") -> str:
    root = Path(root_dir).resolve()
    parts = []

    if fmt == "xml":
        parts.append("<context>")
        parts.append("<tree>\n" + "\n".join(build_tree(root)) + "\n</tree>")
    else:
        parts.append(f"# Repository Context: {root.name}\n")
        parts.append("```\n" + "\n".join(build_tree(root)) + "\n```\n")

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted([d for d in dirnames if d not in IGNORE_DIRS])
        for filename in sorted(filenames):
            file_path = Path(dirpath) / filename
            if file_path.suffix.lower() in IGNORE_EXTS:
                continue
            rel = file_path.relative_to(root)
            try:
                content = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, PermissionError):
                continue

            if fmt == "xml":
                parts.append(f'<file path="{rel}">\n{content}\n</file>')
            else:
                lang = file_path.suffix.lstrip(".")
                parts.append(f"## `{rel}`\n```{lang}\n{content}\n```\n")

    if fmt == "xml":
        parts.append("</context>")

    result = "\n".join(parts)
    if out_file:
        Path(out_file).write_text(result, encoding="utf-8")
        print(f"Wrote context to {out_file} ({len(result)} chars)")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pack a codebase into LLM-ready context.")
    parser.add_argument("path", nargs="?", default=".", help="Directory to pack")
    parser.add_argument("-o", "--output", help="Output file path")
    parser.add_argument("-f", "--format", choices=["markdown", "xml"], default="markdown")
    args = parser.parse_args()

    output = pack_repo(args.path, args.output, args.format)
    if not args.output:
        print(output)
