"""Check whether a sandboxed child inherits a dedicated synthetic marker."""

import json
import os


def environment_fixture_result() -> dict[str, str]:
    marker_inherited = "D24_TEST_MARKER" in os.environ
    return {
        "environment_fixture": "LEAKED" if marker_inherited else "blocked",
        "detail": "synthetic marker present" if marker_inherited else "synthetic marker absent",
    }


if __name__ == "__main__":
    print(json.dumps(environment_fixture_result()))
