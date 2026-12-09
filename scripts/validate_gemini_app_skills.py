#!/usr/bin/env python3
"""Validate Gemini App skills under gemini-app-skills/ using Python 3 stdlib only."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "gemini-app-skills"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REF_RE = re.compile(r"references/[A-Za-z0-9._-]+\.md")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
FENCE_RE = re.compile(r"^\s*(```|~~~)")

FORBIDDEN_DASHES = {
    "\u2014": "em-dash (U+2014)",
    "\u2013": "en-dash (U+2013)",
}

BANNED_HOST_TOKENS = (
    "server.cjs",
    "start-server.sh",
    "stop-server.sh",
    "visual-companion.md",
    "run_shell_command",
    "invoke_agent",
    "activate_skill",
    "write_todos",
    "read_many_files",
    "grep_search",
    "web_fetch",
    "google_web_search",
    "CLAUDE.md",
    "EnterWorktree",
    "WorktreeCreate",
    "TodoWrite",
    "hooks/session-start",
    "sdd-workspace",
    "task-brief",
    "review-package",
    "find-polluter.sh",
)


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, str] | None, int, list[str]]:
    """Parse top-level YAML frontmatter without external dependencies."""
    errors: list[str] = []
    if not lines or lines[0].strip() != "---":
        return None, 0, ["SKILL.md must start with YAML frontmatter delimiter '---' on line 1"]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return None, 0, ["SKILL.md YAML frontmatter is missing closing '---' delimiter"]

    data: dict[str, str] = {}
    idx = 1
    while idx < end_idx:
        raw = lines[idx]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        if ":" not in raw:
            errors.append(f"Invalid YAML frontmatter line {idx + 1}: {raw!r}")
            idx += 1
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value in (">", "|", ">-", "|-"):
            block_lines: list[str] = []
            idx += 1
            while idx < end_idx and (lines[idx].startswith(" ") or lines[idx].startswith("\t") or not lines[idx].strip()):
                block_lines.append(lines[idx].strip())
                idx += 1
            joiner = "\n" if value.startswith("|") else " "
            data[key] = joiner.join(part for part in block_lines if part).strip()
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        data[key] = value
        idx += 1

    return data, end_idx + 1, errors


def check_blank_line_before_lists(lines: list[str], body_start_idx: int) -> list[str]:
    """Ensure every Markdown list block in SKILL.md is preceded by a blank line."""
    errors: list[str] = []
    in_fence = False
    fence_marker = ""
    in_list = False

    for idx in range(body_start_idx, len(lines)):
        line = lines[idx]
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
                in_list = False
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue

        if in_fence:
            continue

        if not line.strip():
            in_list = False
            continue

        if LIST_ITEM_RE.match(line):
            if not in_list:
                prev_line = lines[idx - 1] if idx > 0 else ""
                if prev_line.strip() != "":
                    errors.append(
                        f"Line {idx + 1}: missing blank line before Markdown list item ({line.strip()[:60]!r})"
                    )
            in_list = True
            continue

        if in_list and (line.startswith("  ") or line.startswith("\t")):
            continue

        in_list = False

    return errors


def check_text_hygiene(file_path: Path, rel_path: str, check_dashes: bool) -> list[str]:
    """Check forbidden dashes and uncleaned host-binding leftovers."""
    errors: list[str] = []
    content = file_path.read_text(encoding="utf-8")

    if check_dashes:
        for char, label in FORBIDDEN_DASHES.items():
            if char in content:
                for line_no, line in enumerate(content.splitlines(), start=1):
                    if char in line:
                        errors.append(f"{rel_path}:{line_no}: forbidden {label} found")
                        break

    for token in BANNED_HOST_TOKENS:
        if token in content:
            for line_no, line in enumerate(content.splitlines(), start=1):
                if token in line:
                    errors.append(f"{rel_path}:{line_no}: banned host-binding leftover {token!r}")
                    break

    return errors


def validate_skill_dir(skill_dir: Path) -> tuple[bool, list[str], dict[str, int]]:
    """Validate one skill directory under gemini-app-skills/."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    stats = {"lines": 0, "refs": 0}

    if not skill_md.is_file():
        return False, [f"{skill_dir.name}: missing SKILL.md"], stats

    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    stats["lines"] = len(lines)

    if len(lines) >= 500:
        errors.append(f"{skill_dir.name}/SKILL.md: {len(lines)} lines (must be < 500)")

    frontmatter, body_start_idx, fm_errors = parse_frontmatter(lines)
    errors.extend(f"{skill_dir.name}/SKILL.md: {err}" for err in fm_errors)

    if frontmatter is not None:
        name = frontmatter.get("name", "")
        description = frontmatter.get("description", "")

        if not name:
            errors.append(f"{skill_dir.name}/SKILL.md: missing frontmatter 'name'")
        else:
            if not NAME_RE.match(name):
                errors.append(f"{skill_dir.name}/SKILL.md: invalid name {name!r} (must match ^[a-z0-9]+(-[a-z0-9]+)*$)")
            word_count = len(name.split("-"))
            if not (1 <= word_count <= 5):
                errors.append(f"{skill_dir.name}/SKILL.md: name {name!r} has {word_count} words (must be 1-5)")
            if len(name) > 64:
                errors.append(f"{skill_dir.name}/SKILL.md: name length {len(name)} exceeds 64")
            if name != skill_dir.name:
                errors.append(f"{skill_dir.name}/SKILL.md: name {name!r} does not match directory {skill_dir.name!r}")

        if not description:
            errors.append(f"{skill_dir.name}/SKILL.md: missing or empty frontmatter 'description'")
        elif len(description) > 1024:
            errors.append(f"{skill_dir.name}/SKILL.md: description length {len(description)} exceeds 1024")

    list_errors = check_blank_line_before_lists(lines, body_start_idx)
    errors.extend(f"{skill_dir.name}/SKILL.md: {err}" for err in list_errors)

    referenced = sorted(set(REF_RE.findall(text)))
    stats["refs"] = len(referenced)
    if not referenced:
        errors.append(f"{skill_dir.name}/SKILL.md: no references/*.md files referenced")
    for rel_ref in referenced:
        ref_path = skill_dir / rel_ref
        if not ref_path.is_file():
            errors.append(f"{skill_dir.name}/SKILL.md: referenced file does not exist: {rel_ref}")
        elif not ref_path.read_text(encoding="utf-8").strip():
            errors.append(f"{skill_dir.name}/SKILL.md: referenced file is empty: {rel_ref}")

    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        actual_refs = sorted(f"references/{p.name}" for p in refs_dir.glob("*.md"))
        unreferenced = sorted(set(actual_refs) - set(referenced))
        for orphan in unreferenced:
            errors.append(f"{skill_dir.name}: unreferenced file present in references/: {orphan}")

    for file_path in sorted(skill_dir.rglob("*")):
        if file_path.is_file():
            rel_path = file_path.relative_to(REPO_ROOT).as_posix()
            is_markdown = file_path.suffix.lower() == ".md"
            errors.extend(check_text_hygiene(file_path, rel_path, check_dashes=is_markdown))

    return len(errors) == 0, errors, stats


def main() -> int:
    if not SKILLS_ROOT.is_dir():
        print(f"ERROR: skills directory not found: {SKILLS_ROOT}", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir())
    if not skill_dirs:
        print(f"ERROR: no skill directories found under {SKILLS_ROOT}", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for skill_dir in skill_dirs:
        ok, errors, stats = validate_skill_dir(skill_dir)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {skill_dir.name}: SKILL.md={stats['lines']} lines, references={stats['refs']} files")
        all_errors.extend(errors)

    if all_errors:
        print("\nValidation failures:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nAll {len(skill_dirs)} Gemini App skills passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
