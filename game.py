
import json
import random
import time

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
        "Issheka, your smile could improve a Monday. That's basically magic.",
        "Here's to more little dates, big laughs, and arguing over what to eat. 🌹",
    ],
    "heart": [
        "Isshu chan, the fireworks are lovely, but they're clearly trying to compete with you. 💖",
        "New year, same favourite person. Extremely good continuity.",
        "Kasiru chan sends a hug so big it may require a calendar invite.",
    ],
}

SPECIAL_MESSAGE = (
    "Isshu chan, my Strawberry—somehow, every ordinary day gets a little "
    "more magical with you in it. Here's to another year of laughing, "
    "dreaming, and making our own little traditions. Happy New Year to my "
    "favourite person. ♡"
)

busy_until = 0.0
last_message = {name: None for name in MESSAGES}


def launch(cracker_type):
    """Choose a wish and return animation settings."""

    global busy_until

    if cracker_type not in CRACKERS:
        return json.dumps({
            "error": "Unknown firecracker"
        }, ensure_ascii=False)

    now = time.monotonic()

    remaining_ms = max(
        0,
        int((busy_until - now) * 1000)
    )

    if remaining_ms > 0:
        return json.dumps({
            "error": "busy",
            "retry_after_ms": remaining_ms
        }, ensure_ascii=False)

    cracker = CRACKERS[cracker_type]

    flight_ms = cracker["flight_ms"]
    locked_for_ms = flight_ms + 2900

    if cracker_type == "special":
        message = SPECIAL_MESSAGE
        locked_for_ms += 2000

    else:
        choices = [
            item for item in MESSAGES[cracker_type]
            if item != last_message[cracker_type]
        ]

        message = random.choice(
            choices or MESSAGES[cracker_type]
        )

        last_message[cracker_type] = message

    # Apply the complete cooldown, including special extension.
    busy_until = now + locked_for_ms / 1000

    return json.dumps({
        "type": cracker_type,
        "message": message,
        "flight_ms": flight_ms,
        "height": cracker["height"],
        "locked_for_ms": locked_for_ms
    }, ensure_ascii=False)
