import wave
import json
import time
import shutil
import subprocess
from pathlib import Path

import edge_tts
import pygame
import numpy as np


# =====================================
# DATEIEN
# =====================================

BASE_DIR = Path(__file__).resolve().parent

QUESTION_FILE = BASE_DIR / "transcript.txt"
ANSWER_FILE = BASE_DIR / "output.txt"
AUDIO_FILE = BASE_DIR / "output.mp3"
STATUS_FILE = BASE_DIR / "jarvis_status.json"

SAMPLE_RATE = 16000
UPDATE_INTERVAL = 0.05


# =====================================
# TEXTE LESEN
# =====================================

def read_file(path):
    if not path.exists():
        return ""

    return path.read_text(encoding="utf-8").strip()


# =====================================
# STATUS FÜR DASHBOARD SCHREIBEN
# =====================================

def update_status(status, question, answer, level=0):

    data = {
        "status": status,
        "question": question,
        "answer": answer,
        "is_speaking": status == "speaking",
        "audio_level": round(float(level), 3),
        "updated_at": time.time()
    }

    # Sicher schreiben, damit das Dashboard
    # keine unvollständige JSON-Datei liest.
    temp_file = STATUS_FILE.with_suffix(".tmp")

    temp_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    temp_file.replace(STATUS_FILE)


# =====================================
# MP3 IN PCM UMWANDELN
# =====================================


def load_audio_samples():

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        print("FFmpeg wurde nicht gefunden.")
        return None

    temp_wav = BASE_DIR / "_output_analysis.wav"

    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-i", str(AUDIO_FILE),
        "-vn",
        "-ac", "1",
        "-ar", str(SAMPLE_RATE),
        "-c:a", "pcm_s16le",
        str(temp_wav)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print("FFmpeg-Fehler:")
            print(result.stderr)
            return None

        with wave.open(str(temp_wav), "rb") as wav:
            audio_data = wav.readframes(wav.getnframes())

        return np.frombuffer(
            audio_data,
            dtype=np.int16
        ).copy()

    except Exception as error:
        print("Audio-Analyse fehlgeschlagen:", error)
        return None

    finally:
        temp_wav.unlink(missing_ok=True)



# =====================================
# AUDIO-LEVEL BERECHNEN
# =====================================

def get_audio_level(samples, position_ms):

    if samples is None:
        return 0.0

    start = int(position_ms * SAMPLE_RATE / 1000)
    end = start + int(SAMPLE_RATE * UPDATE_INTERVAL)

    segment = samples[start:end]

    if len(segment) == 0:
        return 0.0

    rms = np.sqrt(
        np.mean(segment.astype(np.float32) ** 2)
    ) / 32768.0

    # Für die Dashboard-Animation etwas verstärken
    return min(1.0, rms * 3.0)


# =====================================
# SPRAchausgabe
# =====================================

def speak(question, answer):

    # Status während der TTS-Erzeugung
    update_status("preparing", question, answer)

    print("Erzeuge Sprachausgabe...")

    communicate = edge_tts.Communicate(
        answer,
        "en-US-ChristopherNeural"
    )

    communicate.save_sync(str(AUDIO_FILE))

    # MP3 für Lautstärkeanalyse laden
    samples = load_audio_samples()

    pygame.mixer.init()

    pygame.mixer.music.load(str(AUDIO_FILE))

    # Erst hier beginnt die eigentliche Wiedergabe
    pygame.mixer.music.play()

    print("Jarvis spricht!")

    update_status("speaking", question, answer)

    previous_level = 0.0

    while pygame.mixer.music.get_busy():

        position = pygame.mixer.music.get_pos()

        if position < 0:
            position = 0

        target_level = get_audio_level(samples, position)

        # Leichte Glättung der Animation
        level = (
            previous_level * 0.65
            + target_level * 0.35
        )

        previous_level = level

        update_status(
            "speaking",
            question,
            answer,
            level
        )

        pygame.time.Clock().tick(20)

    # Wiedergabe abgeschlossen
    update_status("idle", question, answer, 0)

    pygame.mixer.music.unload()
    pygame.mixer.quit()

    print("Sprachausgabe beendet.")


# =====================================
# HAUPTPROGRAMM
# =====================================

def main():

    question = read_file(QUESTION_FILE)
    answer = read_file(ANSWER_FILE)

    if not answer:
        print("Fehler: output.txt ist leer.")
        update_status("error", question, answer)
        return

    try:
        speak(question, answer)

    except Exception as error:
        update_status("error", question, answer)
        print("Fehler bei der Sprachausgabe:", error)
        raise


if __name__ == "__main__":
    main()
