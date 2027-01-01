import subprocess
import speech_recognition as sr
from nova.config import get_settings
from nova.router import generate_reply


class FastSpeaker:
    def __init__(self):
        self.proc = subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", "-"],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.proc.stdin.write(
            "Add-Type -AssemblyName System.Speech; "
            "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$synth.Rate = 2\n"
        )
        self.proc.stdin.flush()

    def speak(self, text):
        print("Nova> " + text)
        safe_text = text.replace("'", "''").replace("\n", " ")
        self.proc.stdin.write("$synth.Speak('" + safe_text + "')\n")
        self.proc.stdin.flush()


def run_voice_loop():
    settings = get_settings()
    mode = "jarvis"
    awake = False
    speaker = FastSpeaker()
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 0.9
    recognizer.non_speaking_duration = 0.4
    recognizer.dynamic_energy_threshold = False
    recognizer.energy_threshold = 400
    microphone = sr.Microphone()

    with microphone as source:
        print("[Calibrating mic for background noise...]")
        recognizer.adjust_for_ambient_noise(source, duration=1.5)
        if recognizer.energy_threshold < 400:
            recognizer.energy_threshold = 400
        print("[Mic threshold set to " + str(int(recognizer.energy_threshold)) + "]")

    speaker.speak("Nova voice listener is online. Say Hey Nova to wake me.")

    while True:
        try:
            print("[Listening...]")
            with microphone as source:
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=12)
            heard = recognizer.recognize_google(audio).strip()
            print("[Heard]: " + heard)
            lowered = heard.lower()
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            continue
        except sr.RequestError as error:
            print("[Speech API error]: " + str(error))
            continue
        except KeyboardInterrupt:
            speaker.speak("Nova voice listener standing by.")
            break

        if not awake:
            matched_wake = None
            for alias in ["hey nova", "nova", "innova", "lenovo"]:
                if alias in lowered:
                    matched_wake = alias
                    break
            if not matched_wake:
                continue
            after_wake = lowered.split(matched_wake, 1)[1].strip()
            if not after_wake or after_wake in {"hey", "hi", "hello"}:
                awake = True
                speaker.speak("Yes, I am listening.")
                continue
            command_text = after_wake
        else:
            command_text = lowered

        if command_text in {"exit", "stop", "quit", "sleep"}:
            awake = False
            speaker.speak("Standing by.")
            continue

        mode, reply = generate_reply(command_text, mode, settings)
        speaker.speak(reply)


if __name__ == "__main__":
    run_voice_loop()
