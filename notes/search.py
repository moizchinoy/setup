#!/usr/bin/env python3
"""Interactive CLI note searcher using ripgrep, fzf, and bat."""

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


def get_bat_binary() -> str | None:
    """Return the available bat binary name (`bat` or Debian's `batcat`)."""
    if shutil.which("bat"):
        return "bat"
    if shutil.which("batcat"):
        return "batcat"
    return None


def check_dependencies() -> str:
    """Ensure required external CLI tools are available in PATH and return bat binary."""
    missing = [tool for tool in ("rg", "fzf") if not shutil.which(tool)]
    bat_bin = get_bat_binary()
    if not bat_bin:
        missing.append("bat")

    if missing:
        sys.exit(
            f"Error: Missing required tool(s): {', '.join(missing)}.\n"
            "Please install them and ensure they are in your PATH."
        )
    return bat_bin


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


def _run_filename_fzf(notes_dir: Path, query: str, bat_bin: str) -> str:
    """Run fzf in fuzzy filename mode and return raw stdout."""
    rg_cmd = ["rg", "--files", "--glob", "*.md"]
    fzf_cmd = [
        "fzf",
        "--height=80%",
        "--min-height=15",
        "--layout=reverse",
        "--border",
        "--print-query",
        "--expect=ctrl-/",
        "--prompt", "Files > ",
        "--query", query,
        "--preview", f"{bat_bin} --style=numbers --color=always --line-range :500 {{}}",
        "--preview-window", "down,60%,border-top",
        "--header", "Type to filter filenames | Enter: Open note | Ctrl-/: Switch to content search",
    ]

    rg_proc = subprocess.Popen(rg_cmd, cwd=notes_dir, stdout=subprocess.PIPE)
    try:
        fzf_proc = subprocess.run(
            fzf_cmd,
            cwd=notes_dir,
            stdin=rg_proc.stdout,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
    finally:
        if rg_proc.stdout:
            rg_proc.stdout.close()
        rg_proc.wait()

    return fzf_proc.stdout


def _run_content_fzf(notes_dir: Path, query: str, bat_bin: str) -> str:
    """Run fzf in live full-text content mode and return raw stdout."""
    rg_base = "rg --fixed-strings --line-number --smart-case -m 1 --glob *.md -- {q}"
    noop = "rem" if sys.platform == "win32" else "true"
    rg_reload = f"{rg_base} || {noop}"

    preview_cmd = (
        f"{bat_bin} --style=numbers --color=always --highlight-line={{2}} {{1}} "
        f"| rg --fixed-strings --passthru --smart-case --color=always -- {{q}} || {noop}"
    )

    initial_cmd = [
        "rg",
        "--fixed-strings",
        "--line-number",
        "--smart-case",
        "-m",
        "1",
        "--glob",
        "*.md",
        "--",
        query,
    ]

    fzf_cmd = [
        "fzf",
        "--delimiter", ":",
        "--with-nth", "1",
        "--height=80%",
        "--min-height=15",
        "--layout=reverse",
        "--border",
        "--disabled",
        "--print-query",
        "--expect=ctrl-/",
        "--prompt", "Content > ",
        "--query", query,
        "--bind", f"change:reload:{rg_reload}",
        "--preview", preview_cmd,
        "--preview-window", "down,60%,border-top,+{2}-/2",
        "--header", "Type to search content | Enter: Open at match | Ctrl-/: Switch to filename search",
    ]

    rg_proc = subprocess.Popen(initial_cmd, cwd=notes_dir, stdout=subprocess.PIPE)
    try:
        fzf_proc = subprocess.run(
            fzf_cmd,
            cwd=notes_dir,
            stdin=rg_proc.stdout,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
    finally:
        if rg_proc.stdout:
            rg_proc.stdout.close()
        rg_proc.wait()

    return fzf_proc.stdout


def interactive_search(notes_dir: Path, initial_query: str = "", bat_bin: str = "bat") -> None:
    """Search notes interactively, toggling between content and filename modes on Ctrl-/."""
    mode = "content"
    query = initial_query

    while True:
        if mode == "content":
            raw_output = _run_content_fzf(notes_dir, query, bat_bin)
        else:
            raw_output = _run_filename_fzf(notes_dir, query, bat_bin)

        lines = raw_output.split("\n")
        query = lines[0] if len(lines) > 0 else ""
        key = lines[1].strip() if len(lines) > 1 else ""
        selection = lines[2].strip() if len(lines) > 2 else ""

        if key == "ctrl-/":
            mode = "files" if mode == "content" else "content"
            continue

        if not selection:
            break

        if mode == "content":
            rel_path, line_num, _ = selection.split(":", 2)
            open_in_editor(notes_dir / rel_path, line_num or None)
        else:
            open_in_editor(notes_dir / selection)
        break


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
    args = parser.parse_args()

    bat_bin = check_dependencies()

    target_dir = args.dir.expanduser().resolve()
    if not target_dir.is_dir():
        sys.exit(f"Error: Notes directory '{target_dir}' does not exist.")

    try:
        interactive_search(target_dir, args.query, bat_bin)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
