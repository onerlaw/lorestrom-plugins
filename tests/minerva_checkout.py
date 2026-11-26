"""Where this repository's tests find minerva.

lorestrom ports minerva: three of its scripts are byte-identical copies of minerva's, its
runtime imports minerva's `plugin_guard`, its import converts entries exactly as minerva's
catalog reads them, and its skills keep minerva's contracts. The tests check all of that
against a checkout of honerlaw/agent-marketplace, which holds minerva:

- `MINERVA_ROOT`, when set, names that checkout. A set but wrong value is an error; it never
  falls back.
- Unset, a sibling `../agent-marketplace` is used.

CI checks out the commit in `tests/minerva.ref` (the pinned job) or agent-marketplace's
`main` (the daily drift job). No test skips for a missing minerva: `conftest.py` stops the
run instead, so a run is never green with these checks unrun.
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SET = "MINERVA_ROOT" in os.environ
ROOT = (Path(os.environ["MINERVA_ROOT"]).expanduser() if SET
        else REPO.parent / "agent-marketplace").resolve()
PLUGIN = ROOT / "plugins" / "minerva"
SCRIPTS = PLUGIN / "scripts"
SKILLS = PLUGIN / "skills"
CORPUS = ROOT / ".minerva" / "knowledge"
REF = (REPO / "tests" / "minerva.ref").read_text().strip()


def problem() -> str | None:
    """Why the checkout cannot be used, or None."""
    if SCRIPTS.is_dir() and SKILLS.is_dir():
        return None
    where = f"MINERVA_ROOT={ROOT}" if SET else f"no MINERVA_ROOT, and no sibling checkout at {ROOT}"
    return (f"these tests need a checkout of honerlaw/agent-marketplace, which holds minerva "
            f"({where} has no plugins/minerva/scripts). Clone it beside this repository, or "
            f"set MINERVA_ROOT to a checkout; CI uses commit {REF} (tests/minerva.ref).")
