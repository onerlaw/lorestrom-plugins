"""The run needs minerva, and says so instead of skipping."""
import os
import re
import subprocess
import sys

from tests import minerva_checkout


def test_the_pin_is_a_full_commit_id():
    assert re.fullmatch(r"[0-9a-f]{40}", minerva_checkout.REF)


def test_a_run_without_minerva_stops_with_how_to_fix_it(tmp_path):
    env = {**os.environ, "MINERVA_ROOT": str(tmp_path)}
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                             "tests/test_minerva_checkout.py::test_the_pin_is_a_full_commit_id"],
                            cwd=minerva_checkout.REPO, env=env, capture_output=True, text=True)
    out = result.stdout + result.stderr
    assert result.returncode == 4, out
    assert "set MINERVA_ROOT" in out and minerva_checkout.REF in out
    assert "passed" not in out and "skipped" not in out


def test_the_checkout_in_use_holds_minerva():
    assert minerva_checkout.problem() is None
    assert (minerva_checkout.SCRIPTS / "knowledge_catalog.py").is_file()
