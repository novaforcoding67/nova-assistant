from nova.persona import build_persona_prompt
from nova.tools import get_current_time, get_kingdom_status, list_workspace_notes


def handle_command(user_input, mode):
    cleaned = user_input.strip()
    if cleaned.startswith("/mode "):
        parts = cleaned.split(maxsplit=1)
        requested = parts[1].strip().lower() if len(parts) > 1 else "jarvis"
        allowed = ["jarvis", "friday", "ultron"]
        if requested in allowed:
            return requested, f"Nova mode switched to {requested}."
        return mode, "Unknown mode. Use: jarvis, friday, or ultron."
    if cleaned == "/status":
        status = get_kingdom_status(active_mode=mode)
        return mode, str(status)
    if cleaned == "/time":
        return mode, get_current_time()
    if cleaned == "/notes":
        notes = list_workspace_notes()
        if not notes:
            return mode, "No markdown notes found in notes/."
        lines = []
        for name in notes:
            lines.append("- " + name)
        return mode, "\n".join(lines)
    return mode, None


def generate_reply(user_input, mode, settings):
    mode, cmd_output = handle_command(user_input, mode)
    if cmd_output is not None:
        return mode, cmd_output

    persona_prompt = build_persona_prompt(mode)
    api_key = settings.get("api_key", "")
    if not api_key:
        header = persona_prompt.splitlines()[-1]
        reply = (
            f"[{mode.upper()} | offline mode - set GEMINI_API_KEY in .env] "
            f"Received: {user_input} ({header})"
        )
        return mode, reply

    return mode, f"[{mode.upper()}] Ready for live API call with model {settings['model']}."
