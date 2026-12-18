
import asyncio
import subprocess
import time
import sys
from pathlib import Path

import numpy as np
import sounddevice as sd


# =====================================
# SETTINGS
# =====================================

BASE_DIR = Path(__file__).resolve().parent

BAT_FILE = BASE_DIR.parent / "start.bat"
API_SCRIPT = BASE_DIR / "dashboard_api.py"

MODEL_NAME = "hey_jarvis"
THRESHOLD = 0.5

SAMPLE_RATE = 16000
FRAME_SIZE = 1280

dashboard_process = None


# =====================================
# START DASHBOARD API
# =====================================

def start_dashboard():

    global dashboard_process

    if not API_SCRIPT.exists():
        print(f"Dashboard API not found: {API_SCRIPT}")
        return

    print("Starting Dashboard API...")

    dashboard_process = subprocess.Popen(
        [sys.executable, str(API_SCRIPT)],
        cwd=str(BASE_DIR)
    )

    print("Dashboard API running in background.")


# =====================================
# WAKE WORD DETECTOR
# =====================================

class WakeWordDetector:

    def __init__(
        self,
        model=MODEL_NAME,
        threshold=THRESHOLD,
        cooldown_seconds=2.0
    ):
        import openwakeword
        from openwakeword.model import Model

        print("Loading Wake-Word Model...")

        try:
            openwakeword.utils.download_models(
                model_names=[f"{model}_v0.1"]
            )
        except TypeError:
            openwakeword.utils.download_models()

        model_paths = openwakeword.get_pretrained_model_paths("onnx")

        matches = [
            path for path in model_paths
            if model in Path(path).name.lower()
        ]

        if not matches:
            raise RuntimeError("Hey-Jarvis model not found.")

        self.model = Model(
            wakeword_models=[matches[0]],
            inference_framework="onnx"
        )

        self.threshold = threshold
        self.cooldown = cooldown_seconds
        self.last_trigger = 0.0

        print("Wake-Word Model ready!")

    def process(self, frame):

        scores = self.model.predict(frame)
        score = max(scores.values()) if scores else 0.0

        if (
            score >= self.threshold
            and time.monotonic() - self.last_trigger > self.cooldown
        ):
            self.last_trigger = time.monotonic()
            self.model.reset()
            return score

        return None

    def reset(self):
        self.model.reset()


# =====================================
# GREETING
# =====================================

def speak_greeting():

    import edge_tts
    import pygame

    greeting_file = BASE_DIR / "greeting.mp3"

    async def create_audio():

        communicate = edge_tts.Communicate(
            "Hello Sir.",
            "en-US-ChristopherNeural"
        )

        await communicate.save(str(greeting_file))

    asyncio.run(create_audio())

    if not pygame.mixer.get_init():
        pygame.mixer.init()

    pygame.mixer.music.load(str(greeting_file))
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        time.sleep(0.05)

    pygame.mixer.music.unload()
    greeting_file.unlink(missing_ok=True)


# =====================================
# START JARVIS
# =====================================

def start_jarvis():

    if not BAT_FILE.exists():
        print(f"Start file not found: {BAT_FILE}")
        return

    print("\nStarting Jarvis System...")

    result = subprocess.run(
        ["cmd.exe", "/c", str(BAT_FILE)],
        cwd=str(BAT_FILE.parent),
        check=False
    )

    print(f"Jarvis finished. Exit code: {result.returncode}")


# =====================================
# LISTEN FOR WAKE WORD
# =====================================

def listen(detector):

    print("\nWaiting for 'Hey Jarvis'...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=FRAME_SIZE
    ) as stream:

        while True:

            audio, overflowed = stream.read(FRAME_SIZE)

            frame = np.asarray(audio).flatten()

            score = detector.process(frame)

            if score is not None:

                print(
                    f"\nHey Jarvis detected! Score: {score:.2f}"
                )

                return


# =====================================
# MAIN
# =====================================

def main():

    global dashboard_process

    try:

        # 1. Start API in background
        start_dashboard()

        # 2. Load Wake-Word Model
        detector = WakeWordDetector()

        # 3. Permanent listening loop
        while True:

            listen(detector)

            # 4. Fixed greeting
            print("Greeting user...")
            speak_greeting()

            # 5. Start the complete Jarvis pipeline
            start_jarvis()

            # 6. Reset detector
            detector.reset()

            print("\nJarvis is ready again.")

    except KeyboardInterrupt:

        print("\nJarvis stopped by user.")

    except Exception as error:

        print(f"Jarvis error: {error}")

    finally:

        # 7. Stop API when Jarvis exits
        if dashboard_process is not None:

            if dashboard_process.poll() is None:

                print("Stopping Dashboard API...")

                dashboard_process.terminate()

                try:
                    dashboard_process.wait(timeout=5)

                except subprocess.TimeoutExpired:
                    dashboard_process.kill()

        print("Jarvis shutdown complete.")


if __name__ == "__main__":
    main()
