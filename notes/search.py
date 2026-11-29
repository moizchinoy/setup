#!/usr/bin/env python3
"""Interactive CLI note searcher using ripgrep, fzf, and bat."""

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


def check_dependencies() -> None:
    """Ensure required external CLI tools are available in PATH."""
    missing = [tool for tool in ("rg", "fzf", "batcat") if not shutil.which(tool)]
    if missing:
        sys.exit(
            f"Error: Missing required tool(s): {', '.join(missing)}.\n"
            "Please install them and ensure they are in your PATH."
        )


def open_in_editor(file_path: Path, line_num: str | None = None) -> None:
    """Open the selected file in $EDITOR, jumping to line_num if provided."""
    editor_env = os.environ.get("EDITOR") or os.environ.get("VISUAL") or "nvim"
    editor_cmd = shlex.split(editor_env)
    editor_bin = Path(editor_cmd[0]).name
    target = str(file_path)

    if line_num:
        if editor_bin in {"code", "code-insiders", "codium", "cursor"}:
            editor_cmd.extend(["--goto", f"{target}:{line_num}"])
        elif editor_bin in {"subl", "sublime_text", "zed", "hx"}:
            editor_cmd.append(f"{target}:{line_num}")
        else:
            # Works for vim, nvim, nano, emacs, micro, etc.
            editor_cmd.extend([f"+{line_num}", target])
    else:
        editor_cmd.append(target)

    try:
        subprocess.run(editor_cmd, check=False)
    except FileNotFoundError:
        sys.exit(f"Error: Editor '{editor_cmd[0]}' not found.")


def search_by_filename(notes_dir: Path, initial_query: str = "") -> None:
    """Fuzzy-find notes by relative filename."""
    rg_cmd = ["rg", "--files", "--glob", "*.md"]
    fzf_cmd = [
        "fzf",
        "--height=60%",
        "--min-height=15",
        "--layout=reverse",
        "--border",
        "--query", initial_query,
        "--preview", "batcat --style=numbers --color=always --line-range :500 {}",
        "--preview-window", "down,60%,border-top",
        "--header", "Enter: Open note | Ctrl-/: Toggle preview",
        "--bind", "ctrl-/:toggle-preview",
    ]

    rg_proc = subprocess.Popen(rg_cmd, cwd=notes_dir, stdout=subprocess.PIPE)
    try:
        fzf_proc = subprocess.run(
            fzf_cmd, cwd=notes_dir, stdin=rg_proc.stdout, stdout=subprocess.PIPE, text=True
        )
    finally:
        if rg_proc.stdout:
            rg_proc.stdout.close()
        rg_proc.wait()

    selection = fzf_proc.stdout.strip()
    if selection:
        open_in_editor(notes_dir / selection)


def search_by_content(notes_dir: Path, initial_query: str = "") -> None:
    """Live content search returning one relative entry per matching file."""
    rg_base = (
        "rg --fixed-strings --line-number --smart-case --glob '*.md' -- {q} "
        "| awk -F: '!seen[$1]++ {print $1 \":\" $2}'"
    )
    rg_reload = f"{rg_base} || true"
    initial_cmd = ["sh", "-c", rg_reload.replace("{q}", shlex.quote(initial_query))]

    preview_cmd = (
        "[ -n {1} ] && batcat --style=numbers --color=always --highlight-line {2} {1} "
        "| rg --fixed-strings --passthru --smart-case --color=always -- {q} || true"
    )

    fzf_cmd = [
        "fzf",
        "--delimiter", ":",
        "--with-nth", "1",
        "--height=60%",
        "--min-height=15",
        "--layout=reverse",
        "--border",
        "--disabled",
        "--print-query",
        "--query", initial_query,
        "--bind", f"change:reload:{rg_reload}",
        "--preview", preview_cmd,
        "--preview-window", "down,60%,border-top,+{2}-/2",
        "--header", "Type to search content | Enter: Open at match | Ctrl-/: Toggle preview",
        "--bind", "ctrl-/:toggle-preview",
    ]

    rg_proc = subprocess.Popen(initial_cmd, cwd=notes_dir, stdout=subprocess.PIPE)
    try:
        fzf_proc = subprocess.run(
            fzf_cmd, cwd=notes_dir, stdin=rg_proc.stdout, stdout=subprocess.PIPE, text=True
        )
    finally:
        if rg_proc.stdout:
            rg_proc.stdout.close()
        rg_proc.wait()

    lines = fzf_proc.stdout.splitlines()
    if len(lines) < 2 or not lines[1].strip():
        return

    rel_path, _, line_num = lines[1].strip().rpartition(":")
    full_path = notes_dir / rel_path
    open_in_editor(full_path, line_num or None)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search and open Markdown notes using ripgrep, fzf, and bat."
    )
    parser.add_argument(
        "query",
        nargs="?",
        default="",
        help="Optional initial search query.",
    )
    parser.add_argument(
        "-d", "--dir",
        type=Path,
        default=Path(os.environ.get("NOTES_DIR", Path.home() / "notes")),
        help="Directory containing notes (default: $NOTES_DIR or ~/notes).",
    )
    parser.add_argument(
        "-f", "--files",
        action="store_true",
        help="Search by filename instead of full-text content.",
    )
    args = parser.parse_args()

    check_dependencies()

    target_dir = args.dir.expanduser().resolve()
    if not target_dir.is_dir():
        sys.exit(f"Error: Notes directory '{target_dir}' does not exist.")

    try:
        if args.files:
            search_by_filename(target_dir, args.query)
        else:
            search_by_content(target_dir, args.query)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
