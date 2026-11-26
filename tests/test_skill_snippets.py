"""Executable regression tests for the shell/python snippets embedded in SKILL.md files.

Ported from honerlaw/agent-marketplace's `tests/test_skill_snippets.py` when lorestrom moved to
this repository: its read-only extractor, and the lorestrom runtime helper-block tests. The
extractor guard is kept whole because this module executes what it extracts.

These snippets are runnable code that happens to live in markdown, and until now nothing
ran them. The declarative contract layer (`tests/test_skill_contracts.py`) checks
`anchors`, which are substring-PRESENCE assertions — the exact shape
`2026-08-10-pattern-presence-assertions-rot-into-green-lies` warns rots into a green lie:
an assertion that a snippet contains some string cannot fail when the snippet's LOGIC is
wrong, and both defects covered here shipped under passing anchors.

So each test EXTRACTS the snippet from the SKILL.md it ships in and RUNS it against a
fixture. A rewrite that reintroduces the bug fails CI; a rewrite that keeps the behaviour
while changing the wording still passes.
"""
import re
import subprocess
import textwrap
import sys
from pathlib import Path

import pytest

from tests import minerva_checkout

REPO = Path(__file__).resolve().parent.parent


# This module EXECUTES what it extracts, so a block carrying a mutating command would
# have CI creating labels, opening issues, or pushing branches against whatever repo the
# runner is authenticated to — which has already cost a real label that had to be deleted
# by hand (`2026-08-22-pattern-verifying-a-side-effecting-snippet-mutates-real-state`).
#
# `gh` is checked by ALLOWLIST, not denylist. A denylist of the commands its author
# happened to recall is the wrong shape for a safety guard: `gh` grows subcommands, and
# every one not thought of fails open. An allowlist fails closed — a new read-only verb
# has to be added deliberately, and the cost of that is a red test, not a mutated repo.
GH_READ_ONLY_VERBS = {
    "list", "view", "status", "diff", "log", "checks", "search", "browse",
}
GH_COMMAND_RE = re.compile(r"\bgh\s+([a-z-]+)\s+([a-z-]+)")

# `gh api` takes no resource/verb pair, so it is judged separately: a plain GET is
# read-only, anything carrying a method flag or a GraphQL mutation is not.
GH_API_RE = re.compile(r"\bgh\s+api\b")
GH_API_MUTATING_RE = re.compile(r"--method\s+(?!GET\b)|-X\s+(?!GET\b)|mutation\s*[({]")

# git has a small, stable mutating surface — enumerating it is honest here in a way it
# is not for `gh`.
MUTATING_GIT_RE = re.compile(
    r"\bgit\s+(push|commit|merge|rebase|reset|clean|rm|mv|tag|checkout|switch|branch\s+-[dD]|"
    r"worktree\s+(add|remove)|cherry-pick|revert|stash|apply|am|filter-branch)\b"
)

# Non-git, non-gh commands that destroy state.
MUTATING_SHELL_RE = re.compile(r"\brm\s+-[rf]|\bmv\s+|\btruncate\b|>\s*/dev/sd")


def mutating_commands(body: str) -> list:
    """Every command in `body` that would change state outside the test process."""
    found = []
    for resource, verb in GH_COMMAND_RE.findall(body):
        if resource == "api":
            continue  # judged by GH_API_RE below
        if verb not in GH_READ_ONLY_VERBS:
            found.append(f"gh {resource} {verb}")
    if GH_API_RE.search(body) and GH_API_MUTATING_RE.search(body):
        found.append("gh api (non-GET / GraphQL mutation)")
    found += [f"git {m}" for m in
              (mm.group(1) for mm in MUTATING_GIT_RE.finditer(body))]
    found += [m.group(0).strip() for m in MUTATING_SHELL_RE.finditer(body)]
    return found


def assert_read_only(body: str, where: str) -> None:
    """Refuse to hand back a snippet that would mutate state if executed.

    This lives INSIDE `fenced_blocks` rather than beside it deliberately. A guard a
    future author must remember to call is the same defect shape as a comment asking
    six files to stay in sync — it protects only the call sites someone thought of.
    Guarding the extractor covers every extraction, present and future.
    """
    bad = mutating_commands(body)
    assert not bad, (
        f"{where} extracts a fenced block containing {bad}, and this module EXECUTES "
        "what it extracts — CI would mutate real state. Assert on the snippet's text "
        "instead of running it, or stub the command."
    )


def fenced_blocks(md: Path, lang: str, contains: str | None = None) -> list:
    """Every ```<lang> fenced block in `md`, dedented, as a list of block bodies.

    Fences are matched with a leading-whitespace allowance because a snippet nested in a
    list item is indented, and its body is dedented by the fence's own indent so the
    extracted program is runnable as-is.

    Every returned block is checked read-only first — see `assert_read_only`.
    """
    blocks = re.findall(rf"^([ \t]*)```{lang}\n(.*?)^[ \t]*```",
                        md.read_text(), re.S | re.M)
    bodies = [textwrap.dedent(body) if not indent else
              "".join(ln[len(indent):] if ln.startswith(indent) else ln
                      for ln in body.splitlines(keepends=True))
              for indent, body in blocks]
    if contains is not None:
        bodies = [body for body in bodies if contains in body]
    for body in bodies:
        assert_read_only(body, str(md))
    return bodies


# --- lorestrom: the runtime contract's helper block, executed ---------------------

LORESTROM = REPO / "plugins" / "lorestrom"


def lorestrom_helper_block() -> str:
    """The helper block from lorestrom's runtime contract (read-only: it resolves)."""
    blocks = fenced_blocks(LORESTROM / "skills" / "using-lorestrom" / "references" / "runtime.md",
                           "bash", contains="lorestrom_backend.py")
    assert len(blocks) == 1, f"expected one helper block, found {len(blocks)}"
    return blocks[0]


@pytest.mark.parametrize("shell", ["bash", "zsh"])
def test_the_lorestrom_helper_block_resolves_a_scratch_repository(tmp_path, shell):
    import json
    import os
    import shutil
    if not shutil.which(shell):
        pytest.skip(f"{shell} not installed")
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                    "git@example.com:acme/api.git"], check=True)
    env = {**os.environ, "LORESTROM_PLUGIN_ROOT": str(LORESTROM),
           "LORESTROM_SKILL_FILE": str(LORESTROM / "skills" / "init" / "SKILL.md")}
    env.pop("LORESTROM_SCRIPTS", None)
    result = subprocess.run([shell, "-c", lorestrom_helper_block()], cwd=repo, env=env,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"state": "discover", "link": None, "source": None,
                                         "remote": "example.com/acme/api"}


def test_the_lorestrom_helper_block_stops_on_a_foreign_skill_file(tmp_path):
    import os
    env = {**os.environ, "LORESTROM_PLUGIN_ROOT": str(LORESTROM),
           "LORESTROM_SKILL_FILE": str(minerva_checkout.SKILLS / "init" / "SKILL.md")}
    result = subprocess.run(["bash", "-c", lorestrom_helper_block()], cwd=tmp_path, env=env,
                            capture_output=True, text=True)
    assert result.returncode != 0 and result.stdout == ""
