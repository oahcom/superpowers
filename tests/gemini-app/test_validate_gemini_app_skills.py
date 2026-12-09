#!/usr/bin/env python3
"""Unit tests for scripts/validate_gemini_app_skills.py using Python stdlib only."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate_gemini_app_skills.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_gemini_app_skills", VALIDATOR_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATOR = load_validator()

DEFAULT_SSOT = """# Tool Mapping SSOT

Use `@Rmc` for remote host actions.

- Read files with `read`.
- Edit files with `apply_patch`.
"""

DEFAULT_SKILL_MD = """---
name: sample-skill
description: Sample valid Gemini App skill for unit testing.
---

# Sample Skill

Read `references/tool-mapping.md` and `references/guide.md`.

- First item.
- Second item.
"""

DEFAULT_GUIDE_MD = """# Guide

Follow these steps:

- Step one.
- Step two.
"""


class ValidateGeminiAppSkillsTests(unittest.TestCase):
    def _build_fixture(
        self,
        tmp_dir: Path,
        *,
        skill_name: str = "sample-skill",
        skill_md: str = DEFAULT_SKILL_MD,
        guide_md: str = DEFAULT_GUIDE_MD,
        ssot_text: str = DEFAULT_SSOT,
        tool_mapping_text: str | None = None,
    ) -> tuple[Path, Path, Path]:
        repo_root = tmp_dir
        ssot_path = repo_root / "skills" / "using-superpowers" / "references" / "gemini-app-rmc-tools.md"
        ssot_path.parent.mkdir(parents=True, exist_ok=True)
        ssot_path.write_text(ssot_text, encoding="utf-8")

        skills_root = repo_root / "gemini-app-skills"
        skill_dir = skills_root / skill_name
        refs_dir = skill_dir / "references"
        refs_dir.mkdir(parents=True, exist_ok=True)

        (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
        (refs_dir / "guide.md").write_text(guide_md, encoding="utf-8")
        (refs_dir / "tool-mapping.md").write_text(
            ssot_text if tool_mapping_text is None else tool_mapping_text,
            encoding="utf-8",
        )
        return skills_root, ssot_path, repo_root

    def test_real_repo_passes(self) -> None:
        ok, errors, results = VALIDATOR.validate_all()
        self.assertTrue(ok, f"Expected real repo to pass, got errors: {errors}")
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(results), 2)

    def test_invalid_name_and_missing_description(self) -> None:
        bad_skill = """---
name: Bad_Name
---

# Body

See `references/tool-mapping.md` and `references/guide.md`.
"""
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=bad_skill)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            joined = "\n".join(errors)
            self.assertIn("invalid name 'Bad_Name'", joined)
            self.assertIn("missing or empty frontmatter 'description'", joined)

    def test_unknown_frontmatter_key(self) -> None:
        bad_skill = """---
name: sample-skill
description: Valid description.
version: 1.0.0
---

# Body

See `references/tool-mapping.md` and `references/guide.md`.
"""
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=bad_skill)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            self.assertTrue(any("Unknown frontmatter key 'version'" in err for err in errors), errors)

    def test_duplicate_frontmatter_key(self) -> None:
        bad_skill = """---
name: sample-skill
description: First description.
description: Duplicate description.
---

# Body

See `references/tool-mapping.md` and `references/guide.md`.
"""
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=bad_skill)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            self.assertTrue(any("Duplicate frontmatter key 'description'" in err for err in errors), errors)

    def test_allowed_tools_validation(self) -> None:
        valid_skill = """---
name: sample-skill
description: Valid description.
allowed-tools: Rmc google memory_save
---

# Body

See `references/tool-mapping.md` and `references/guide.md`.
"""
        colon_skill = valid_skill.replace("Rmc google memory_save", "google:search Rmc")
        comma_skill = valid_skill.replace("Rmc google memory_save", "Rmc, google")

        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=valid_skill)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertTrue(ok, f"Expected valid allowed-tools to pass, got: {errors}")

        for bad_md in (colon_skill, comma_skill):
            with tempfile.TemporaryDirectory() as tmp:
                skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=bad_md)
                ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
                self.assertFalse(ok)
                self.assertTrue(any("invalid frontmatter 'allowed-tools'" in err for err in errors), errors)

    def test_empty_body_skill_md(self) -> None:
        empty_body_skill = """---
name: sample-skill
description: Description mentioning references/tool-mapping.md and references/guide.md.
---

"""
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=empty_body_skill)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            joined = "\n".join(errors)
            self.assertIn("body after frontmatter is empty", joined)
            self.assertIn("no references/*.md files referenced in body", joined)

    def test_forbidden_dashes_rejected(self) -> None:
        em_dash_guide = "# Guide\n\nAvoid em-dash \u2014 here.\n"
        en_dash_guide = "# Guide\n\nAvoid en-dash \u2013 here.\n"

        for bad_guide, expected in ((em_dash_guide, "em-dash"), (en_dash_guide, "en-dash")):
            with tempfile.TemporaryDirectory() as tmp:
                skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), guide_md=bad_guide)
                ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
                self.assertFalse(ok)
                self.assertTrue(any(expected in err for err in errors), errors)

    def test_four_backtick_nested_fence_and_post_fence_bad_list(self) -> None:
        # Inside the 4-backtick fence, a 3-backtick fence and an unspaced list must NOT trigger errors.
        # Immediately after the 4-backtick fence closes, an unspaced list MUST be caught.
        skill_with_nested_fence = (
            "---\n"
            "name: sample-skill\n"
            "description: Valid description.\n"
            "---\n\n"
            "# Sample Skill\n\n"
            "See `references/tool-mapping.md` and `references/guide.md`.\n\n"
            "````markdown\n"
            "```bash\n"
            "echo nested\n"
            "```\n"
            "Heading without blank line inside outer fence:\n"
            "- this list item is still inside the 4-backtick fence\n"
            "````\n\n"
            "Paragraph right before a bad list:\n"
            "- caught post-fence bad list\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), skill_md=skill_with_nested_fence)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            list_errs = [err for err in errors if "missing blank line before Markdown list item" in err]
            self.assertEqual(len(list_errs), 1, f"Expected exactly 1 post-fence list error, got: {list_errs}")
            self.assertIn("caught post-fence bad list", list_errs[0])

    def test_subdirectory_and_non_md_orphans_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp))
            nested_dir = skills_root / "sample-skill" / "references" / "nested"
            nested_dir.mkdir(parents=True, exist_ok=True)
            (nested_dir / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
            (skills_root / "sample-skill" / "references" / "stray.txt").write_text("stray\n", encoding="utf-8")

            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            joined = "\n".join(errors)
            self.assertIn("references/nested/orphan.md", joined)
            self.assertIn("references/stray.txt", joined)

    def test_reference_list_spacing_and_broken_internal_link(self) -> None:
        bad_guide = """# Guide

Missing blank line below:
- item one

See `references/does-not-exist.md` for details.
"""
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), guide_md=bad_guide)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            joined = "\n".join(errors)
            self.assertIn("missing blank line before Markdown list item", joined)
            self.assertIn("broken internal reference: references/does-not-exist.md", joined)

    def test_binary_and_invalid_utf8_files_handled_gracefully(self) -> None:
        # 1) Non-text binary file under skill root should be skipped by text scanner without crashing.
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp))
            (skills_root / "sample-skill" / "asset.bin").write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe\x00")
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertTrue(ok, f"Non-text binary file outside references/ should be skipped cleanly, got: {errors}")

        # 2) Invalid UTF-8 bytes in a known text suffix (.txt) must produce an explicit validation error, not crash.
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp))
            (skills_root / "sample-skill" / "corrupt.txt").write_bytes(b"\xff\xfe\x00invalid-utf8")
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            self.assertTrue(any("invalid UTF-8 / binary content" in err for err in errors), errors)

    def test_tool_mapping_ssot_drift_detected(self) -> None:
        drifted_copy = DEFAULT_SSOT + "\nExtra drifted line.\n"
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), tool_mapping_text=drifted_copy)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            self.assertTrue(any("drifted from SSOT" in err for err in errors), errors)

    def test_ssot_hygiene_enforced(self) -> None:
        bad_ssot = DEFAULT_SSOT + "\nContains forbidden em-dash \u2014 here.\n"
        with tempfile.TemporaryDirectory() as tmp:
            skills_root, ssot_path, repo_root = self._build_fixture(Path(tmp), ssot_text=bad_ssot)
            ok, errors, _ = VALIDATOR.validate_all(skills_root, ssot_path, repo_root)
            self.assertFalse(ok)
            self.assertTrue(
                any("gemini-app-rmc-tools.md" in err and "em-dash" in err for err in errors),
                errors,
            )


if __name__ == "__main__":
    unittest.main()
