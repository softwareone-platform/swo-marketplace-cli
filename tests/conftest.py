"""Global test isolation: tests must never touch the developer's real home directory.

The home directory is redirected at import time of this module. pytest always imports the
root conftest before nested conftests and test modules, so it happens before anything imports
``cli``. ``JsonFileHandler`` resolves ``Path.home()`` at import time, so do not import ``cli``
at module level here.
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

_HOME_ENV_VARS = ("HOME", "USERPROFILE")


def _isolate_home() -> None:
    if "cli" in sys.modules:
        raise RuntimeError(
            "The 'cli' package was imported before the test home directory was isolated; "
            "the real ~/.swocli could be used. Do not import 'cli' in conftest module scope."
        )

    real_home = Path.home()
    fake_home = Path(tempfile.mkdtemp(prefix="swocli-test-home-"))
    for env_var in _HOME_ENV_VARS:
        os.environ[env_var] = str(fake_home)

    if Path.home() == real_home:
        raise RuntimeError("Failed to isolate the home directory for tests")


_isolate_home()


@pytest.fixture(autouse=True)
def isolated_accounts_file(mocker, tmp_path):
    """Give every test its own empty accounts file location."""
    from cli.core.accounts.handlers import JsonFileHandler  # ruff:ignore[import-outside-top-level]

    mocker.patch.object(
        JsonFileHandler, "_default_file_path", tmp_path / ".swocli" / "accounts.json"
    )
