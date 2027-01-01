import subprocess
from google import genai
from nova.persona import build_persona_prompt
from nova.tools import get_current_time, get_kingdom_status, list_workspace_notes

cached_client = None
cached_key = ""


def get_client(api_key):
    global cached_client, cached_key
    if cached_client is None or cached_key != api_key:
        cached_client = genai.Client(api_key=api_key)
        cached_key = api_key
    return cached_client


def get_battery_status():
    command = "(Get-CimInstance Win32_Battery | Select-Object -First 1).EstimatedChargeRemaining"
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        check=False,
    )
    percent = result.stdout.strip()
    if percent:
        return "Your battery is currently at " + percent + " percent."
    return "I could not read your laptop battery status."


def handle_command(user_input, mode):
    cleaned = user_input.strip()
    lowered = cleaned.lower()

    if "battery" in lowered:
        return mode, get_battery_status()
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
    if cleaned == "/time" or "what time" in lowered:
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

    try:
        client = get_client(api_key)
        model_name = settings.get("model") or "gemini-3.5-flash-lite"
        prompt = (
            persona_prompt
            + "\n\nKeep the reply concise (1 to 2 short sentences for voice output). "
            + "If you do not have live access to system hardware or real-time data, say so instead of guessing.\nUser: "
            + user_input
        )
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        reply_text = response.text.strip()
        if not reply_text:
            return mode, "I did not get a response from Gemini."
        return mode, reply_text
    except Exception as error:
        return mode, "API error: " + str(error)
