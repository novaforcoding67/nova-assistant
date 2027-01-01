import sys
from pathlib import Path

ROOT_SRC = Path(__file__).resolve().parents[1]
if str(ROOT_SRC) not in sys.path:
    sys.path.insert(0, str(ROOT_SRC))

from nova.config import get_settings
from nova.router import generate_reply


def run_cli():
    settings = get_settings()
    mode = "jarvis"
    print("Nova CLI online. Commands: /mode <jarvis|friday|ultron>, /status, /time, /notes, exit")
    while True:
        try:
            user_input = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nNova standing by.")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("Nova standing by.")
            break
        mode, reply = generate_reply(user_input, mode, settings)
        print("Nova> " + reply)


if __name__ == "__main__":
    run_cli()
