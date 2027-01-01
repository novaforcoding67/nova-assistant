import os
from dotenv import load_dotenv

load_dotenv()


def get_settings():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    env_name = os.getenv("NOVA_ENV", "dev").strip()
    model_name = os.getenv("NOVA_MODEL", "gemini-2.5-flash").strip()
    settings = {
        "api_key": api_key,
        "env": env_name,
        "model": model_name,
    }
    return settings
