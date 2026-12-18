import json
import sys
import urllib.request
import urllib.error
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3.5:4b"                      # muss zu 'ollama list' passen
INPUT_FILE = BASE_DIR / "transcript.txt"
OUTPUT_FILE = BASE_DIR / "output.txt"
TIMEOUT = 1800


def ask_ollama(text):
    payload = {
        "model": MODEL,
        "system": (
            "Your Jarvis in english. "
            "Maximum 3 centences. "
            "Short answeres exept you are asked to."
        ),
        "prompt": text,
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {"num_ctx": 16384, "num_predict": 1024, "temperature": 0.7},
    }
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    answer = data.get("response", "").strip()
    if not answer:
        answer = data.get("thinking", "").strip()
    return answer


def write_output(text):
    # "w" überschreibt die alte Datei komplett
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    if not INPUT_FILE.exists():
        sys.exit(f"Error: {INPUT_FILE} doesnt exist.")

    text = INPUT_FILE.read_text(encoding="utf-8").strip()
    if not text:
        sys.exit(f"Error: {INPUT_FILE} is empty.")

    write_output("")                      # alte Antwort löschen
    print(f"Sending {len(text)} Figures on {MODEL} ...")

    try:
        answer = ask_ollama(text)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        sys.exit(f"HTTP-Fehler {e.code}: {body}")
    except Exception as e:
        sys.exit(f"Fehler: {e!r}")

    write_output(answer)                  # neue Antwort überschreibt die alte
    print("output.txt reloaded:", OUTPUT_FILE)


if __name__ == "__main__":
    main()