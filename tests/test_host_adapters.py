"""Portable skill wiring and host-specific protections.

Ported from honerlaw/agent-marketplace's `tests/test_host_adapters.py` (its lorestrom half) when lorestrom
moved to this repository.
"""
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "plugins/lorestrom/skills"
OWNER = "using-lorestrom"
# The one file allowed to name Claude-only tools.
ALLOWED = {SKILLS / "using-lorestrom/references/claude.md"}
ALL_SKILLS = sorted(SKILLS.glob("*/SKILL.md"))


def test_skills_are_discovered():
    assert len(ALL_SKILLS) >= 13


@pytest.mark.parametrize("skill", ALL_SKILLS, ids=lambda p: f"lorestrom:{p.parent.name}")
def test_every_skill_requires_the_shared_runtime(skill):
    body = skill.read_text()
    pointer = "references/runtime.md" if skill.parent.name == OWNER else f"skills/{OWNER}/references/runtime.md"
    assert "## Runtime" in body
    assert pointer in body
    assert f"Read `{pointer}` before executing" in body


def test_only_host_adapter_names_claude_skill_and_question_tools():
    for path in SKILLS.rglob("*.md"):
        if path in ALLOWED:
            continue
        body = path.read_text()
        assert "AskUserQuestion" not in body, path
        assert "ScheduleWakeup" not in body, path
        assert "via the `Skill`" not in body, path


def test_the_allowed_adapter_exists():
    assert all(path.is_file() for path in ALLOWED)
