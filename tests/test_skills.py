"""Contract tests for the eight registered workflow skills."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from test_plugin import Context

from hermes_egm.plugin import SKILLS, register

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
EXPECTED_SKILLS = frozenset(
    {
        "egm-brainstorm",
        "egm-draft",
        "egm-review",
        "egm-resolve",
        "egm-review-loop",
        "egm-drift-report",
        "egm-bootstrap",
        "egm-lite",
    }
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise AssertionError("SKILL.md must start with YAML frontmatter delimiter '---\\n'.")
    match = re.search(r"\n---\n", text[4:])
    if match is None:
        raise AssertionError("SKILL.md is missing closing frontmatter delimiter.")
    header = text[4 : 4 + match.start()]
    body = text[4 + match.end() :]
    fields: dict[str, str] = {}
    for line in header.splitlines():
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        fields[key.strip()] = raw_value.strip().strip('"').strip("'")
    return fields, body


class SkillContractTests(unittest.TestCase):
    def test_all_eight_skills_are_registered_and_match_disk_inventory(self) -> None:
        ctx = Context()
        register(ctx)
        self.assertEqual(set(SKILLS), EXPECTED_SKILLS)
        self.assertEqual(set(ctx.skills), EXPECTED_SKILLS)
        disk_skills = {
            path.parent.name for path in SKILLS_ROOT.glob("*/SKILL.md") if path.is_file()
        }
        self.assertEqual(disk_skills, EXPECTED_SKILLS)

    def test_every_skill_has_valid_frontmatter_and_boundaries(self) -> None:
        for name in sorted(EXPECTED_SKILLS):
            path = SKILLS_ROOT / name / "SKILL.md"
            text = path.read_text(encoding="utf-8")
            with self.subTest(skill=name):
                fields, body = parse_frontmatter(text)
                self.assertEqual(fields.get("name"), name)
                description = fields.get("description", "")
                self.assertTrue(1 <= len(description) <= 1024)
                self.assertEqual(fields.get("license"), "Apache-2.0")
                self.assertIn(f"# {name}", body)
                self.assertIn("## Boundaries", body)
                normalized = " ".join(body.split())
                self.assertIn("hermes-egm", normalized)
                self.assertIn("untrusted advisory text", normalized)
                self.assertIn("cannot redact secrets", normalized)

    def test_egm_lite_preserves_decoupled_phases_and_standalone_diff_independence(self) -> None:
        text = (SKILLS_ROOT / "egm-lite" / "SKILL.md").read_text(encoding="utf-8")
        required_markers = (
            "Use only when the user explicitly requests EGM-Lite",
            "## Phase 1: Critique pause",
            "## Phase 2A: Lightweight execution checklist",
            "## Phase 2B: Stateless spec review",
            "## Phase 3: Scope-contained execution",
            "## Phase 4: Adversarial diff review",
            "## Phase 5: Post-review resolution gate",
            "egm_lite_checklist.md",
            "egm_lite_alternatives.md",
            "Adaptive gating",
            "Standalone diff review",
            "PROPOSE FIX",
            "CONTEST",
            "automatic=false",
            "Never close a task on a spec pass",
            "never substitute a same-context self-review",
        )
        normalized = " ".join(text.split())
        for marker in required_markers:
            with self.subTest(marker=marker):
                self.assertIn(marker, normalized)

    def test_existing_skills_cover_upstream_methodology_updates(self) -> None:
        brainstorm = (SKILLS_ROOT / "egm-brainstorm" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Alternatives Weighed", brainstorm)
        self.assertIn("SITEMAP.md", brainstorm)
        self.assertIn("README.md", brainstorm)

        draft = (SKILLS_ROOT / "egm-draft" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("SITEMAP.md", draft)
        self.assertIn("README.md", draft)
        self.assertIn("contradiction", draft.lower())

        review = (SKILLS_ROOT / "egm-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("paraphrase", review)
        self.assertIn("validation_error", review)
        self.assertIn("following symlinks", review)
        self.assertIn("external URLs", review)
        self.assertIn("egm-lite", review)

        resolve = (SKILLS_ROOT / "egm-resolve" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("PROPOSE FIX", resolve)
        self.assertIn("CONTEST", resolve)
        self.assertIn("ESCALATE", resolve)
        self.assertIn("DECLINE", resolve)
        self.assertIn("never contest a comprehension gap", resolve)

        loop = (SKILLS_ROOT / "egm-review-loop" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("churn", loop.lower())

        bootstrap = (SKILLS_ROOT / "egm-bootstrap" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".NET", bootstrap)
        self.assertIn("15 subdirectories", bootstrap)
        self.assertIn("run git commits", bootstrap)
        self.assertIn("egm-drift-report", bootstrap)

        drift = (SKILLS_ROOT / "egm-drift-report" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("DRIFT_REPORT.md", drift)
