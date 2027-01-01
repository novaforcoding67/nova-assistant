import speech_recognition as sr
import pyttsx3
from nova.config import get_settings
from nova.router import generate_reply


def speak_text(engine, text):
    print("Nova> " + text)
    engine.say(text)
    engine.runAndWait()


def run_voice_loop():
    settings = get_settings()
    mode = "jarvis"
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    engine = pyttsx3.init()

    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)

    speak_text(engine, "Nova voice listener is online. Say Hey Nova to wake me.")

    while True:
        try:
            with microphone as source:
                audio = recognizer.listen(source, phrase_time_limit=6)
            heard = recognizer.recognize_google(audio).strip()
            lowered = heard.lower()
        except sr.UnknownValueError:
            continue
        except sr.RequestError:
            continue
        except KeyboardInterrupt:
            speak_text(engine, "Nova voice listener standing by.")
            break

        if "hey nova" not in lowered:
            continue

        after_wake = lowered.split("hey nova", 1)[1].strip()
        if not after_wake:
            speak_text(engine, "Yes, I am listening.")
            continue

        if after_wake in {"exit", "stop", "quit", "sleep"}:
            speak_text(engine, "Standing by.")
            break

        mode, reply = generate_reply(after_wake, mode, settings)
        speak_text(engine, reply)


if __name__ == "__main__":
    run_voice_loop()
