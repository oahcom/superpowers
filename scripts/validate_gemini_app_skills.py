#!/usr/bin/env python3
"""Validate Gemini App skills under gemini-app-skills/ using Python 3 stdlib only."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Iterator

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "gemini-app-skills"
TOOL_MAPPING_SSOT = REPO_ROOT / "skills" / "using-superpowers" / "references" / "gemini-app-rmc-tools.md"
SKILL_TOOL_MAPPING_REL = "references/tool-mapping.md"

ALLOWED_FRONTMATTER_KEYS = frozenset({"name", "description", "allowed-tools"})
TEXT_SUFFIXES = frozenset({".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml"})

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_TOOL_PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]*$")
REF_RE = re.compile(r"references/(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+\.md")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")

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


def rel_display(path: Path, repo_root: Path) -> str:
    """Return a stable POSIX path relative to repo_root when possible."""
    try:
        return path.relative_to(repo_root).as_posix()
    except ValueError:
        return path.as_posix()


def read_utf8_text(file_path: Path, rel_path: str) -> tuple[str | None, str | None]:
    """Read a UTF-8 text file safely, turning decode errors into validation messages."""
    try:
        return file_path.read_text(encoding="utf-8"), None
    except UnicodeDecodeError as exc:
        return None, f"{rel_path}: invalid UTF-8 / binary content ({exc})"


def iter_non_fenced_lines(lines: list[str], start_idx: int = 0) -> Iterator[tuple[int, str, bool]]:
    """Yield (line_idx, line, fence_boundary) for lines outside CommonMark fenced blocks."""
    in_fence = False
    fence_char = ""
    fence_len = 0

    for idx in range(start_idx, len(lines)):
        line = lines[idx]
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            rest = match.group(2)
            char = marker[0]
            length = len(marker)
            if not in_fence:
                if not (char == "`" and "`" in rest):
                    in_fence = True
                    fence_char = char
                    fence_len = length
                    yield idx, line, True
                    continue
            else:
                if char == fence_char and length >= fence_len and not rest.strip():
                    in_fence = False
                    fence_char = ""
                    fence_len = 0
                    yield idx, line, True
                continue

        if in_fence:
            continue

        yield idx, line, False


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

        if key in data:
            errors.append(f"Duplicate frontmatter key {key!r} on line {idx + 1}")
        if key not in ALLOWED_FRONTMATTER_KEYS:
            allowed = ", ".join(sorted(ALLOWED_FRONTMATTER_KEYS))
            errors.append(f"Unknown frontmatter key {key!r} on line {idx + 1} (allowed: {allowed})")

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


def check_blank_line_before_lists(lines: list[str], start_idx: int) -> list[str]:
    """Ensure every Markdown list block outside code fences is preceded by a blank line."""
    errors: list[str] = []
    in_list = False

    for idx, line, is_fence_boundary in iter_non_fenced_lines(lines, start_idx):
        if is_fence_boundary:
            in_list = False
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


def extract_references(lines: list[str], start_idx: int = 0) -> list[str]:
    """Extract sorted unique references/*.md paths from non-fenced lines."""
    found: set[str] = set()
    for _idx, line, is_fence_boundary in iter_non_fenced_lines(lines, start_idx):
        if is_fence_boundary:
            continue
        found.update(REF_RE.findall(line))
    return sorted(found)


def check_text_hygiene(file_path: Path, rel_path: str, check_dashes: bool) -> list[str]:
    """Check forbidden dashes and uncleaned host-binding leftovers on UTF-8 text files."""
    content, decode_err = read_utf8_text(file_path, rel_path)
    if decode_err is not None:
        return [decode_err]
    assert content is not None

    errors: list[str] = []
    lines = content.splitlines()

    if check_dashes:
        for char, label in FORBIDDEN_DASHES.items():
            if char in content:
                for line_no, line in enumerate(lines, start=1):
                    if char in line:
                        errors.append(f"{rel_path}:{line_no}: forbidden {label} found")
                        break

    for token in BANNED_HOST_TOKENS:
        if token in content:
            for line_no, line in enumerate(lines, start=1):
                if token in line:
                    errors.append(f"{rel_path}:{line_no}: banned host-binding leftover {token!r}")
                    break

    return errors


def validate_allowed_tools(value: str) -> list[str]:
    """Validate optional frontmatter 'allowed-tools' as space-separated tool prefixes."""
    if not value.strip():
        return ["frontmatter 'allowed-tools' must not be empty when specified"]
    if ":" in value or "," in value:
        return [f"invalid frontmatter 'allowed-tools' {value!r} (must be space-separated prefixes without ':' or ',')"]
    errors: list[str] = []
    for token in value.split():
        if not ALLOWED_TOOL_PREFIX_RE.match(token):
            errors.append(f"invalid tool prefix {token!r} in frontmatter 'allowed-tools'")
    return errors


def validate_ssot(ssot_path: Path = TOOL_MAPPING_SSOT, repo_root: Path = REPO_ROOT) -> tuple[bytes | None, list[str]]:
    """Validate the tool-mapping SSOT file itself."""
    rel = rel_display(ssot_path, repo_root)
    if not ssot_path.is_file():
        return None, [f"{rel}: tool-mapping SSOT file is missing"]

    raw_bytes = ssot_path.read_bytes()
    text, decode_err = read_utf8_text(ssot_path, rel)
    if decode_err is not None:
        return None, [decode_err]
    assert text is not None

    errors: list[str] = []
    if not text.strip():
        errors.append(f"{rel}: tool-mapping SSOT file is empty")
        return raw_bytes, errors

    errors.extend(check_text_hygiene(ssot_path, rel, check_dashes=True))
    list_errors = check_blank_line_before_lists(text.splitlines(), 0)
    errors.extend(f"{rel}: {err}" for err in list_errors)
    return raw_bytes, errors


def validate_skill_dir(
    skill_dir: Path,
    repo_root: Path = REPO_ROOT,
    ssot_bytes: bytes | None = None,
) -> tuple[bool, list[str], dict[str, int]]:
    """Validate one skill directory under gemini-app-skills/."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    stats = {"lines": 0, "refs": 0}

    if not skill_md.is_file():
        return False, [f"{skill_dir.name}: missing SKILL.md"], stats

    text, decode_err = read_utf8_text(skill_md, rel_display(skill_md, repo_root))
    if decode_err is not None:
        return False, [decode_err], stats
    assert text is not None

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
                errors.append(
                    f"{skill_dir.name}/SKILL.md: invalid name {name!r} (must match ^[a-z0-9]+(-[a-z0-9]+)*$)"
                )
            word_count = len(name.split("-"))
            if not (1 <= word_count <= 5):
                errors.append(f"{skill_dir.name}/SKILL.md: name {name!r} has {word_count} words (must be 1-5)")
            if len(name) > 64:
                errors.append(f"{skill_dir.name}/SKILL.md: name length {len(name)} exceeds 64")
            if name != skill_dir.name:
                errors.append(
                    f"{skill_dir.name}/SKILL.md: name {name!r} does not match directory {skill_dir.name!r}"
                )

        if not description:
            errors.append(f"{skill_dir.name}/SKILL.md: missing or empty frontmatter 'description'")
        elif len(description) > 1024:
            errors.append(f"{skill_dir.name}/SKILL.md: description length {len(description)} exceeds 1024")

        if "allowed-tools" in frontmatter:
            for err in validate_allowed_tools(frontmatter["allowed-tools"]):
                errors.append(f"{skill_dir.name}/SKILL.md: {err}")

        if not any(line.strip() for line in lines[body_start_idx:]):
            errors.append(f"{skill_dir.name}/SKILL.md: body after frontmatter is empty")

    list_errors = check_blank_line_before_lists(lines, body_start_idx)
    errors.extend(f"{skill_dir.name}/SKILL.md: {err}" for err in list_errors)

    referenced = extract_references(lines, body_start_idx)
    stats["refs"] = len(referenced)
    if not referenced:
        errors.append(f"{skill_dir.name}/SKILL.md: no references/*.md files referenced in body")
    for rel_ref in referenced:
        ref_path = skill_dir / rel_ref
        if not ref_path.is_file():
            errors.append(f"{skill_dir.name}/SKILL.md: referenced file does not exist: {rel_ref}")
        else:
            ref_text, ref_err = read_utf8_text(ref_path, f"{skill_dir.name}/{rel_ref}")
            if ref_err is not None:
                errors.append(ref_err)
            elif not ref_text.strip():
                errors.append(f"{skill_dir.name}/SKILL.md: referenced file is empty: {rel_ref}")

    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        actual_files = sorted(p for p in refs_dir.rglob("*") if p.is_file())
        actual_rel_paths = [p.relative_to(skill_dir).as_posix() for p in actual_files]
        unreferenced = sorted(set(actual_rel_paths) - set(referenced))
        for orphan in unreferenced:
            errors.append(f"{skill_dir.name}: unreferenced file present in references/: {orphan}")

        for ref_file in actual_files:
            if ref_file.suffix.lower() != ".md":
                continue
            ref_rel = f"{skill_dir.name}/{ref_file.relative_to(skill_dir).as_posix()}"
            ref_text, ref_err = read_utf8_text(ref_file, ref_rel)
            if ref_err is not None:
                if ref_err not in errors:
                    errors.append(ref_err)
                continue
            assert ref_text is not None
            ref_lines = ref_text.splitlines()
            ref_list_errors = check_blank_line_before_lists(ref_lines, 0)
            errors.extend(f"{ref_rel}: {err}" for err in ref_list_errors)

            for inner_ref in extract_references(ref_lines, 0):
                inner_path = skill_dir / inner_ref
                if not inner_path.is_file():
                    errors.append(f"{ref_rel}: broken internal reference: {inner_ref}")
                else:
                    inner_text, inner_err = read_utf8_text(inner_path, f"{skill_dir.name}/{inner_ref}")
                    if inner_err is not None:
                        if inner_err not in errors:
                            errors.append(inner_err)
                    elif not inner_text.strip():
                        errors.append(f"{ref_rel}: referenced internal file is empty: {inner_ref}")

    if ssot_bytes is not None:
        tool_map_path = skill_dir / SKILL_TOOL_MAPPING_REL
        if not tool_map_path.is_file():
            errors.append(f"{skill_dir.name}: missing required {SKILL_TOOL_MAPPING_REL} matching SSOT")
        elif tool_map_path.read_bytes() != ssot_bytes:
            errors.append(
                f"{skill_dir.name}/{SKILL_TOOL_MAPPING_REL}: drifted from SSOT "
                f"(skills/using-superpowers/references/gemini-app-rmc-tools.md)"
            )

    for file_path in sorted(skill_dir.rglob("*")):
        if not file_path.is_file():
            continue
        if file_path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel_path = rel_display(file_path, repo_root)
        is_markdown = file_path.suffix.lower() == ".md"
        for err in check_text_hygiene(file_path, rel_path, check_dashes=is_markdown):
            if err not in errors:
                errors.append(err)

    return len(errors) == 0, errors, stats


def validate_all(
    skills_root: Path = SKILLS_ROOT,
    ssot_path: Path = TOOL_MAPPING_SSOT,
    repo_root: Path = REPO_ROOT,
) -> tuple[bool, list[str], list[tuple[str, bool, dict[str, int]]]]:
    """Validate SSOT and all skill directories under skills_root."""
    all_errors: list[str] = []
    results: list[tuple[str, bool, dict[str, int]]] = []

    ssot_bytes, ssot_errors = validate_ssot(ssot_path, repo_root=repo_root)
    all_errors.extend(ssot_errors)

    if not skills_root.is_dir():
        all_errors.append(f"skills directory not found: {skills_root}")
        return False, all_errors, results

    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    if not skill_dirs:
        all_errors.append(f"no skill directories found under {skills_root}")
        return False, all_errors, results

    for skill_dir in skill_dirs:
        ok, errors, stats = validate_skill_dir(skill_dir, repo_root=repo_root, ssot_bytes=ssot_bytes)
        results.append((skill_dir.name, ok, stats))
        all_errors.extend(errors)

    return len(all_errors) == 0, all_errors, results


def main() -> int:
    ok, all_errors, results = validate_all()
    for name, skill_ok, stats in results:
        status = "PASS" if skill_ok else "FAIL"
        print(f"[{status}] {name}: SKILL.md={stats['lines']} lines, references={stats['refs']} files")

    if not ok:
        print("\nValidation failures:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nAll {len(results)} Gemini App skills passed validation (including tool-mapping SSOT).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
