import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))


@pytest.fixture(autouse=True)
def stay_inside_the_test(monkeypatch, tmp_path):
    """No network, and no way to write to the real game folder by forgetting --game-dir."""

    def refuse(*_):
        raise RuntimeError("tests must not use the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr("twwh3_tools.cli.DEFAULT_GAME_DIR", str(tmp_path / "no game here"))
