import sys
from pathlib import Path

ROOT_SRC = Path(__file__).resolve().parents[1] / "src"
if str(ROOT_SRC) not in sys.path:
    sys.path.insert(0, str(ROOT_SRC))

from nova.router import handle_command


def test_mode_switch_valid():
    new_mode, reply = handle_command("/mode friday", "jarvis")
    assert new_mode == "friday"
    assert "friday" in reply.lower()


def test_mode_switch_invalid():
    new_mode, reply = handle_command("/mode unknown", "jarvis")
    assert new_mode == "jarvis"
    assert "unknown mode" in reply.lower()


def test_status_command():
    new_mode, reply = handle_command("/status", "jarvis")
    assert new_mode == "jarvis"
    assert "Nova" in reply
