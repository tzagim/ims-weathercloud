"""Fail unless the latest stable Home Assistant release is installed.

pip quietly picks an older release when dependencies conflict, and the tests
would then pass against a version users have already moved on from.
"""
from __future__ import annotations

import json
import sys
from importlib.metadata import version
from urllib.request import urlopen

PYPI_URL = "https://pypi.org/pypi/homeassistant/json"


def main() -> int:
    """Compare the installed Home Assistant with the latest on PyPI."""
    with urlopen(PYPI_URL, timeout=30) as response:
        latest = json.load(response)["info"]["version"]
    installed = version("homeassistant")
    if installed != latest:
        print(
            f"::error::Home Assistant {installed} is installed, but {latest} is "
            "the latest release. Check for a dependency holding it back."
        )
        return 1
    print(f"Testing against the latest Home Assistant release, {installed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
