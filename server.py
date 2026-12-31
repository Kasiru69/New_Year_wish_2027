import json
import random
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
busy_until = 0.0

CRACKERS = {
    "spark":   {"flight_ms": 1450, "height": 0.40},
    "rose":    {"flight_ms": 1450, "height": 0.40},
    "heart":   {"flight_ms": 1450, "height": 0.40},
    "special": {"flight_ms": 1900, "height": 0.29},
}

MESSAGES = {
    "spark": [
        "Isshu chan, you make even a quiet night look like it has plans. ✨",
        "Wishing you a year full of soft days, good snacks, and suspiciously good luck.",
        "A tiny firework for my favourite human. Please accept it before it gets dramatic.",
    ],
    "rose": [
        "To my Strawberry: may your year be sweet, your tea stay hot, and your plans actually happen. 🍓",
        "Issheka, your smile could improve a Monday. That’s basically magic.",
        "Here’s to more little dates, big laughs, and arguing over what to eat. 🌹",
    ],
    "heart": [
        "Isshu chan, the fireworks are lovely, but they’re clearly trying to compete with you. 💖",
        "New year, same favourite person. Extremely good continuity.",
        "Kasiru chan sends a hug so big it may require a calendar invite.",
    ],
}

SPECIAL_MESSAGE = (
    "Isshu chan, my Strawberry—somehow, every ordinary day gets a little "
    "more magical with you in it. Here’s to another year of laughing, "
    "dreaming, and making our own little traditions. Happy New Year to my "
    "favourite person. ♡"
)

last_message = {name: None for name in MESSAGES}


class GameHandler(SimpleHTTPRequestHandler):
    def send_json(self, status_code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/state":
            with LOCK:
                remaining_ms = max(
                    0, int((busy_until - time.monotonic()) * 1000)
                )
            self.send_json(200, {"remaining_ms": remaining_ms})
            return

        # Serve index.html and other local files.
        super().do_GET()

    def do_POST(self):
        global busy_until

        if self.path != "/api/launch":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            request = json.loads(self.rfile.read(length) or b"{}")
            cracker_type = request.get("type")
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid request"})
            return

        if cracker_type not in CRACKERS:
            self.send_json(400, {"error": "Unknown firecracker"})
            return

        with LOCK:
            now = time.monotonic()
            remaining_ms = max(0, int((busy_until - now) * 1000))

            if remaining_ms > 0:
                response = {
                    "error": "busy",
                    "retry_after_ms": remaining_ms,
                }
                status_code = 409
            else:
                cracker = CRACKERS[cracker_type]
                flight_ms = cracker["flight_ms"]
                locked_for_ms = flight_ms + 2900

                # Keep the game locked during the flight and message display.
                busy_until = now + locked_for_ms / 1000

                if cracker_type == "special":
                    message = SPECIAL_MESSAGE
                    locked_for_ms = locked_for_ms + 2000
                else:
                    choices = [
                        item for item in MESSAGES[cracker_type]
                        if item != last_message[cracker_type]
                    ]
                    message = random.choice(choices or MESSAGES[cracker_type])
                    last_message[cracker_type] = message

                response = {
                    "type": cracker_type,
                    "message": message,
                    "flight_ms": flight_ms,
                    "height": cracker["height"],
                    "locked_for_ms": locked_for_ms,
                }
                status_code = 200

        self.send_json(status_code, response)


if __name__ == "__main__":
    print("Open http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), GameHandler).serve_forever()