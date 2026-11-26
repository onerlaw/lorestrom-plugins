"""Put minerva's scripts, and this repository's, on the import path, or stop the run.

Plain-name imports in the tests and in lorestrom's runtime (`knowledge_catalog`,
`plugin_guard`) bind minerva's copies, as they do in agent-marketplace, whose root
`conftest.py` puts its `scripts/` symlinks first. `lorestrom_scripts` loads lorestrom's own
copies by file path whatever this puts on the path.
"""
import sys

import pytest

from tests import minerva_checkout

if minerva_checkout.problem() is None:
    sys.path.insert(0, str(minerva_checkout.SCRIPTS))
# This repository's own scripts (the installer), which share no name with minerva's.
sys.path.insert(0, str(minerva_checkout.REPO / "scripts"))


def pytest_configure(config):
    problem = minerva_checkout.problem()
    if problem is not None:
        pytest.exit(problem, returncode=4)
