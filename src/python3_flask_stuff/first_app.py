#!/usr/bin/python3

import atexit
import threading
from pathlib import Path
from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)

RELAY_PATH = Path("/sys/class/leds/relay-jp1/brightness")
file_lock = threading.Lock()


def write_relay(value: str):
    with file_lock:
        RELAY_PATH.write_text(value)


def read_relay() -> bool:
    with file_lock:
        # Returns True if brightness is greater than 0 (typically "1" or "255")
        return int(RELAY_PATH.read_text().strip()) > 0


def cleanup():
    try:
        write_relay("0")
    except OSError:
        pass


atexit.register(cleanup)


@app.route("/", methods=["GET"])
def index():
    is_on = read_relay()
    return render_template("index.html", is_on=is_on, relay_name="relay-jp1")


@app.route("/relay/<state>", methods=["POST"])
def set_relay(state):
    if state == "on":
        write_relay("1")
    elif state == "off":
        write_relay("0")

    return redirect(url_for("index"))


if __name__ == "__main__":
    # Initialize relay to OFF on startup
    write_relay("0")
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
