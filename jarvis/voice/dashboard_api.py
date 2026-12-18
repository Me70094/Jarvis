
import json
import webbrowser

from pathlib import Path
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler


# =====================================
# CONFIGURATION
# =====================================

PROJECT_DIR = Path(__file__).resolve().parent
VOICE_DIR = PROJECT_DIR / "voice"

HOST = "127.0.0.1"
PORT = 8765

DASHBOARD_URL = f"http://{HOST}:{PORT}/jarvis.html"


# =====================================
# FILE MANAGEMENT
# =====================================

def find_file(filename):

    candidates = [
        VOICE_DIR / filename,
        PROJECT_DIR / filename
    ]

    for path in candidates:
        if path.is_file():
            return path

    return None


def read_text_file(filename):

    path = find_file(filename)

    if path is None:
        return ""

    try:
        return path.read_text(encoding="utf-8").strip()

    except Exception as error:
        print(f"Error reading {filename}: {error}")
        return ""


# =====================================
# HTTP SERVER
# =====================================

class JarvisHandler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(
            *args,
            directory=str(PROJECT_DIR),
            **kwargs
        )

    def do_GET(self):

        route = urlsplit(self.path).path

        if route == "/api/files":

            data = {
                "answer": read_text_file("output.txt"),
                "question": read_text_file("transcript.txt")
            }

            response = json.dumps(
                data,
                ensure_ascii=False
            ).encode("utf-8")

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8"
            )
            self.send_header(
                "Cache-Control",
                "no-store"
            )
            self.send_header(
                "Content-Length",
                str(len(response))
            )

            self.end_headers()
            self.wfile.write(response)

            return

        super().do_GET()

    def log_message(self, format, *args):
        pass


# =====================================
# START SERVER
# =====================================

def main():

    server = ThreadingHTTPServer(
        (HOST, PORT),
        JarvisHandler
    )

    print("============================")
    print("      JARVIS API")
    print("============================")
    print(f"API: {HOST}:{PORT}/api/files")
    print(f"Dashboard: {DASHBOARD_URL}")

    webbrowser.open(DASHBOARD_URL)

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("Server stopped.")

    finally:
        server.server_close()


if __name__ == "__main__":
    main()
