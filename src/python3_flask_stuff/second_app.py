import atexit
import threading
from flask import Flask, jsonify, render_template_string
import gpiod
from gpiod.line import Bias, Direction, Value

# For the BBBW, use GPIOINFO and find your available pins that route
# to the Relay Cape relay one. You will need to find the correct
# chip too.

CHIP_PATH = "/dev/gpiochip0"
LED_LINE = 20
BUTTON_LINE = 7

app = Flask(__name__)
gpio_lock = threading.Lock()

line_request = gpiod.request_lines(
    CHIP_PATH,
    consumer="flask-gpio-server",
    config={
        LED_LINE: gpiod.LineSettings(
            direction=Direction.OUTPUT,
            output_value=Value.INACTIVE,
        ),
        BUTTON_LINE: gpiod.LineSettings(
            direction=Direction.INPUT,
            bias=Bias.PULL_UP,
        ),
    },
)

atexit.register(line_request.release)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GPIO Control Panel</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #121212;
      color: #f0f0f0;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      margin: 0;
    }
    .card {
      background: #1e1e1e;
      padding: 2rem;
      border-radius: 12px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
      width: 320px;
      text-align: center;
    }
    h1 { font-size: 1.4rem; margin-top: 0; }
    .status-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #2a2a2a;
      padding: 0.75rem 1rem;
      border-radius: 8px;
      margin-bottom: 1rem;
    }
    .badge {
      padding: 0.25rem 0.6rem;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 600;
    }
    .on { background: #22c55e; color: #052e16; }
    .off { background: #4b5563; color: #f3f4f6; }
    .btn-group {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 0.5rem;
      margin-top: 1rem;
    }
    button {
      padding: 0.65rem;
      border: none;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      background: #3b82f6;
      color: white;
      transition: opacity 0.15s;
    }
    button:hover { opacity: 0.85; }
    button.secondary { background: #4b5563; }
  </style>
</head>
<body>
  <div class="card">
    <h1>GPIO Control Panel</h1>

    <div class="status-row">
      <span>LED (GPIO {{ led_line }})</span>
      <span id="led-badge" class="badge off">OFF</span>
    </div>

    <div class="status-row">
      <span>Button (GPIO {{ btn_line }})</span>
      <span id="btn-badge" class="badge off">RELEASED</span>
    </div>

    <div class="btn-group">
      <button onclick="setLed('on')">Turn On</button>
      <button class="secondary" onclick="setLed('off')">Turn Off</button>
      <button onclick="setLed('toggle')">Toggle</button>
    </div>
  </div>

  <script>
    function updateUI(data) {
      const ledBadge = document.getElementById("led-badge");
      const btnBadge = document.getElementById("btn-badge");

      if (data.led !== undefined) {
        const isOn = data.led === "on";
        ledBadge.textContent = isOn ? "ON" : "OFF";
        ledBadge.className = "badge " + (isOn ? "on" : "off");
      }

      if (data.button_pressed !== undefined) {
        btnBadge.textContent = data.button_pressed ? "PRESSED" : "RELEASED";
        btnBadge.className = "badge " + (data.button_pressed ? "on" : "off");
      }
    }

    async function setLed(state) {
      const res = await fetch(`/led/${state}`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        updateUI({ led: data.state });
      }
    }

    async function pollStatus() {
      try {
        const res = await fetch("/status");
        if (res.ok) {
          const data = await res.json();
          updateUI(data);
        }
      } catch (err) {
        console.error("Status poll failed:", err);
      }
    }

    // Poll every 500 ms so physical button presses appear live
    pollStatus();
    setInterval(pollStatus, 500);
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE, led_line=LED_LINE, btn_line=BUTTON_LINE)


@app.route("/led/<state>", methods=["POST"])
def set_led(state: str):
    state = state.lower()
    if state not in ("on", "off", "toggle"):
        return jsonify({"error": "Invalid state. Use 'on', 'off', or 'toggle'."}), 400

    with gpio_lock:
        if state == "on":
            target = Value.ACTIVE
        elif state == "off":
            target = Value.INACTIVE
        else:
            current = line_request.get_value(LED_LINE)
            target = Value.INACTIVE if current == Value.ACTIVE else Value.ACTIVE

        line_request.set_value(LED_LINE, target)

    return jsonify({
        "line": LED_LINE,
        "state": "on" if target == Value.ACTIVE else "off",
    })


@app.route("/status", methods=["GET"])
def get_status():
    with gpio_lock:
        led_val = line_request.get_value(LED_LINE)
        btn_val = line_request.get_value(BUTTON_LINE)

    return jsonify({
        "led": "on" if led_val == Value.ACTIVE else "off",
        "button_pressed": btn_val == Value.INACTIVE,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
