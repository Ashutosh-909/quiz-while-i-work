#!/usr/bin/env python3
"""
quiz-while-i-work installer.

Reads the canonical behavior spec (skill/quiz-while-you-work.md) and writes it
into the native customization format for whichever AI coding assistant you target.

Usage:
    python install.py                 # auto-detect platform(s) in the target repo
    python install.py --platform vscode
    python install.py --platform claude
    python install.py --platform cursor
    python install.py --platform agents      # generic AGENTS.md (Codex/Aider/Trae/etc.)
    python install.py --platform all         # write every supported format
    python install.py --target /path/to/repo # default: current directory
    python install.py --uninstall            # remove blocks this tool added
    python install.py --list                 # show supported platforms
    python install.py --skill-url <url>      # fetch the canonical skill from a URL

No third-party dependencies. Python 3.8+. When run standalone (without the
skill/ folder next to it, e.g. via the curl one-liner), it fetches the canonical
skill from SKILL_URL over HTTPS.
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

MARKER_BEGIN = "<!-- BEGIN quiz-while-i-work (managed block, do not edit by hand) -->"
MARKER_END = "<!-- END quiz-while-i-work -->"

HERE = Path(__file__).resolve().parent
SKILL_PATH = HERE / "skill" / "quiz-while-you-work.md"

# Fallback source used when the local skill file is absent (standalone/one-liner
# runs). Point this at the raw canonical skill in your published repo.
SKILL_URL = (
    "https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/"
    "skill/quiz-while-you-work.md"
)


def _extract_body(text: str) -> str:
    """Return the behavior spec, dropping the file's own explanatory header."""
    # Everything up to and including the first horizontal rule "---" line is the
    # file's explanatory header; the behavior spec follows it.
    parts = text.split("\n---\n", 1)
    body = parts[1] if len(parts) == 2 else text
    return body.strip() + "\n"


def load_skill_body(skill_url: str | None = None) -> str:
    """Load the canonical skill body from the local file, or fetch it remotely."""
    if SKILL_PATH.exists():
        return _extract_body(SKILL_PATH.read_text(encoding="utf-8"))
    url = skill_url or SKILL_URL
    if not url.lower().startswith("https://"):
        raise ValueError(f"Refusing to fetch skill over non-HTTPS URL: {url}")
    with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 (https-only, checked above)
        return _extract_body(resp.read().decode("utf-8"))


# ---------------------------------------------------------------------------
# Per-platform renderers: each returns (relative_path, full_file_or_block_text,
# is_standalone_file). Standalone files are overwritten wholesale; non-standalone
# blocks are spliced into a shared file (AGENTS.md, copilot-instructions.md) using
# the managed markers so we never clobber the user's other content.
# ---------------------------------------------------------------------------


def render_vscode(body: str):
    frontmatter = (
        "---\n"
        'description: "Always-on: turn long agent analysis into short trivia/quiz '
        "checkpoints so the developer learns the repo during wait time, and treat "
        "developer disagreement as a signal to re-examine before committing to a "
        'wrong path."\n'
        'applyTo: "**"\n'
        "---\n"
    )
    content = frontmatter + "# Quiz-While-You-Work\n\n" + body
    return (".github/instructions/quiz-while-you-work.instructions.md", content, True)


def render_cursor(body: str):
    frontmatter = (
        "---\n"
        'description: "Turn long analysis into trivia/quiz checkpoints; treat '
        'disagreement as a signal to re-examine."\n'
        "alwaysApply: true\n"
        "---\n"
    )
    content = frontmatter + "# Quiz-While-You-Work\n\n" + body
    return (".cursor/rules/quiz-while-you-work.mdc", content, True)


def _managed_block(body: str) -> str:
    return (
        f"{MARKER_BEGIN}\n"
        "## Quiz-While-You-Work\n\n"
        + body
        + f"\n{MARKER_END}\n"
    )


def render_agents(body: str):
    return ("AGENTS.md", _managed_block(body), False)


def render_claude(body: str):
    return ("CLAUDE.md", _managed_block(body), False)


def render_copilot_cli(body: str):
    return (".github/copilot-instructions.md", _managed_block(body), False)


PLATFORMS = {
    "vscode": render_vscode,
    "cursor": render_cursor,
    "agents": render_agents,
    "claude": render_claude,
    "copilot": render_copilot_cli,
}

# Detection hints: if any of these paths exist in the target repo, we assume the
# matching platform is in use.
DETECT = {
    "vscode": [".github", ".vscode"],
    "cursor": [".cursor"],
    "claude": ["CLAUDE.md", ".claude"],
    "copilot": [".github/copilot-instructions.md"],
    "agents": ["AGENTS.md", ".codex", ".aider.conf.yml"],
}


def write_standalone(path: Path, content: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    existed = path.exists()
    path.write_text(content, encoding="utf-8")
    return "updated" if existed else "created"


def splice_block(path: Path, block: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(block, encoding="utf-8")
        return "created"
    existing = path.read_text(encoding="utf-8")
    if MARKER_BEGIN in existing and MARKER_END in existing:
        pre = existing.split(MARKER_BEGIN, 1)[0].rstrip("\n")
        post = existing.split(MARKER_END, 1)[1].lstrip("\n")
        merged = (pre + "\n\n" + block + ("\n" + post if post else "")).strip() + "\n"
        path.write_text(merged, encoding="utf-8")
        return "updated"
    merged = existing.rstrip("\n") + "\n\n" + block
    path.write_text(merged, encoding="utf-8")
    return "appended"


def remove_block(path: Path) -> str:
    if not path.exists():
        return "absent"
    existing = path.read_text(encoding="utf-8")
    if MARKER_BEGIN not in existing:
        return "no-block"
    pre = existing.split(MARKER_BEGIN, 1)[0].rstrip("\n")
    post = existing.split(MARKER_END, 1)[1].lstrip("\n")
    remaining = (pre + ("\n\n" + post if post else "")).strip()
    if remaining:
        path.write_text(remaining + "\n", encoding="utf-8")
        return "block-removed"
    path.unlink()
    return "file-removed"


def detect_platforms(target: Path) -> list[str]:
    found = []
    for name, hints in DETECT.items():
        if any((target / h).exists() for h in hints):
            found.append(name)
    # Sensible default when a bare repo has none of the hints.
    return found or ["agents"]


def do_install(target: Path, platforms: list[str], skill_url: str | None = None) -> None:
    body = load_skill_body(skill_url)
    for name in platforms:
        rel, content, standalone = PLATFORMS[name](body)
        dest = target / rel
        action = write_standalone(dest, content) if standalone else splice_block(dest, content)
        print(f"  [{name}] {action}: {rel}")


def do_uninstall(target: Path) -> None:
    # Uninstall only needs each renderer's destination path, not the skill body.
    for name, render in PLATFORMS.items():
        rel, _, standalone = render("")
        dest = target / rel
        if standalone:
            if dest.exists():
                dest.unlink()
                print(f"  [{name}] file-removed: {rel}")
        else:
            result = remove_block(dest)
            if result not in ("absent", "no-block"):
                print(f"  [{name}] {result}: {rel}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install quiz-while-i-work into a repo.")
    parser.add_argument("--target", default=".", help="Repo directory (default: current).")
    parser.add_argument(
        "--platform",
        choices=list(PLATFORMS) + ["all"],
        help="Which platform to install for. Omit to auto-detect.",
    )
    parser.add_argument("--uninstall", action="store_true", help="Remove what this tool added.")
    parser.add_argument("--list", action="store_true", help="List supported platforms.")
    parser.add_argument(
        "--skill-url",
        default=None,
        help="Fetch the canonical skill from this HTTPS URL when no local skill/ folder exists.",
    )
    args = parser.parse_args()

    if args.list:
        print("Supported platforms:")
        for name, render in PLATFORMS.items():
            rel = render("")[0]
            print(f"  {name:8s} -> {rel}")
        return 0

    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"ERROR: target is not a directory: {target}", file=sys.stderr)
        return 1

    if args.uninstall:
        print(f"Uninstalling quiz-while-i-work from {target}")
        do_uninstall(target)
        print("Done.")
        return 0

    if args.platform == "all":
        platforms = list(PLATFORMS)
    elif args.platform:
        platforms = [args.platform]
    else:
        platforms = detect_platforms(target)
        print(f"Auto-detected platform(s): {', '.join(platforms)}")

    print(f"Installing quiz-while-i-work into {target}")
    try:
        do_install(target, platforms, args.skill_url)
    except Exception as exc:  # noqa: BLE001 - surface a clean message to the user
        print(f"ERROR: could not load the canonical skill: {exc}", file=sys.stderr)
        return 1
    print("Done. Open your AI assistant in this repo and it will quiz you at checkpoints.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
