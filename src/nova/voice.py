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
        print("[Calibrating mic for ambient noise...]")
        recognizer.adjust_for_ambient_noise(source, duration=1)

    speak_text(engine, "Nova voice listener is online. Say Hey Nova to wake me.")

    while True:
        try:
            print("[Listening...]")
            with microphone as source:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
            heard = recognizer.recognize_google(audio).strip()
            print("[Heard]: " + heard)
            lowered = heard.lower()
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            print("[Could not understand audio]")
            continue
        except sr.RequestError as error:
            print("[Speech API error]: " + str(error))
            continue
        except KeyboardInterrupt:
            speak_text(engine, "Nova voice listener standing by.")
            break

        if "hey nova" not in lowered and "nova" not in lowered:
            continue

        wake = "hey nova" if "hey nova" in lowered else "nova"
        after_wake = lowered.split(wake, 1)[1].strip()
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
