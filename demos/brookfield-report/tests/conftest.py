from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> dict[str, Path]:
    from build import build

    return build(tmp_path_factory.mktemp("out"))
