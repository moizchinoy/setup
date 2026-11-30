#!/usr/bin/env python3
"""Automate the creation of tmux sessions, windows, and startup commands."""

import argparse
import os
import subprocess
from typing import Any

# Choose which session you want to land in when the script finishes
DEFAULT_SESSION = "backend"

# Define your sessions, windows, and commands here
TMUX_CONFIG: dict[str, dict[str, Any]] = {
    "backend": {
        "windows": [
            {
                "name": "editor",
                "cmd": "cd ~/launcher",
                "panes": [
                    { "cmd": "cd ~/launcher/runner", }
                ]
            },
            {"name": "server", "cmd": "cd ~/learning"},
        ],
    },
    "frontend": {
        "windows": [
            {"name": "code", "cmd": "cd ~/notes"},
            {"name": "shell"},
        ],
    },
}


def run_tmux(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    """Execute a tmux command safely."""
    return subprocess.run(
        ["tmux", *args],
        check=check,
        text=True,
        capture_output=True,
    )


def session_exists(session_name: str) -> bool:
    """Check if a tmux session already exists using exact name matching."""
    result = run_tmux(["has-session", "-t", f"={session_name}"], check=False)
    return result.returncode == 0


def get_existing_sessions() -> list[str]:
    """Return a list of all active tmux session names."""
    result = run_tmux(["list-sessions", "-F", "#{session_name}"], check=False)
    if result.returncode != 0:
        return []
    return result.stdout.strip().splitlines()


def get_existing_windows(session_name: str) -> set[str]:
    """Return a set of window names currently present in the session."""
    result = run_tmux(
        ["list-windows", "-t", f"={session_name}", "-F", "#{window_name}"],
        check=False,
    )
    if result.returncode != 0:
        return set()
    return set(result.stdout.strip().splitlines())


def kill_server() -> None:
    """Kill the entire tmux server if it is running."""
    result = run_tmux(["kill-server"], check=False)
    if result.returncode == 0:
        print("Killed tmux server.")
    else:
        print("No active tmux server to kill.")


def list_sessions() -> None:
    """Print active tmux sessions and mark whether they are in TMUX_CONFIG."""
    sessions = get_existing_sessions()
    if not sessions:
        print("No active tmux sessions.")
        return

    print("Active tmux sessions:")
    for name in sessions:
        status = "configured" if name in TMUX_CONFIG else "unconfigured"
        print(f"  - {name} ({status})")


def prune_sessions() -> None:
    """Kill any active sessions that are not defined in TMUX_CONFIG."""
    sessions = get_existing_sessions()
    unconfigured = [s for s in sessions if s not in TMUX_CONFIG]

    if not unconfigured:
        print("No unconfigured sessions to prune.")
        return

    for name in unconfigured:
        run_tmux(["kill-session", "-t", f"={name}"], check=False)
        print(f"Pruned session '{name}'.")


def create_window(
    session_name: str, win: dict[str, Any], is_new_session: bool = False
) -> None:
    """Create a session's first window or append a new window, then run its commands."""
    win_name = win["name"]
    win_cmd = win.get("cmd")
    target = f"={session_name}:={win_name}"

    if is_new_session:
        run_tmux(["new-session", "-d", "-s", session_name, "-n", win_name])
    else:
        run_tmux(["new-window", "-d", "-t", f"={session_name}", "-n", win_name])

    if win_cmd:
        run_tmux(["send-keys", "-t", target, win_cmd, "C-m"])

    for pane in win.get("panes", []):
        run_tmux(["split-window", "-v", "-t", target])
        if pane_cmd := pane.get("cmd"):
            run_tmux(["send-keys", "-t", target, pane_cmd, "C-m"])


def setup_session(session_name: str, config: dict[str, Any]) -> None:
    """Create a session if missing, and ensure all configured windows exist."""
    windows = config.get("windows", [])
    if not windows:
        print(f"Skipping '{session_name}': no windows defined.")
        return

    exists = session_exists(session_name)
    existing_windows = get_existing_windows(session_name) if exists else set()
    created_windows: list[str] = []

    for index, win in enumerate(windows):
        win_name = win["name"]

        if win_name in existing_windows:
            continue

        # Only the very first window of a brand-new session uses `new-session`
        is_first_in_new = not exists and index == 0
        create_window(session_name, win, is_new_session=is_first_in_new)
        created_windows.append(win_name)

    if not exists:
        first_window = windows[0]["name"]
        run_tmux(["select-window", "-t", f"={session_name}:={first_window}"])
        print(f"Created session '{session_name}' with {len(windows)} window(s).")
    elif created_windows:
        print(f"Updated '{session_name}': added {', '.join(created_windows)}.")
    else:
        print(f"Session '{session_name}' already has all configured windows.")


def attach_to_session(session_name: str) -> None:
    """Attach or switch the current terminal into the target tmux session."""
    if not session_exists(session_name):
        print(f"Cannot attach: session '{session_name}' does not exist.")
        return

    if os.environ.get("TMUX"):
        os.execvp("tmux", ["tmux", "switch-client", "-t", f"={session_name}"])
    else:
        os.execvp("tmux", ["tmux", "attach-session", "-t", f"={session_name}"])


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Manage and attach to configured tmux sessions."
    )
    parser.add_argument(
        "-k",
        "--kill",
        action="store_true",
        help="kill the tmux server and exit",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="kill the tmux server and recreate all sessions fresh",
    )
    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="list active tmux sessions and exit",
    )
    parser.add_argument(
        "-p",
        "--prune",
        action="store_true",
        help="remove active sessions that are not in TMUX_CONFIG",
    )
    return parser.parse_args()


def main() -> None:
    """Handle CLI flags, build/update configured sessions, and attach."""
    args = parse_args()

    if args.list:
        list_sessions()
        return

    if args.kill:
        kill_server()
        return

    if args.prune:
        prune_sessions()
        return

    if args.force:
        kill_server()

    for session_name, config in TMUX_CONFIG.items():
        setup_session(session_name, config)

    target = DEFAULT_SESSION or next(iter(TMUX_CONFIG))
    attach_to_session(target)


if __name__ == "__main__":
    main()

