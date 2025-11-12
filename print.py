#!/usr/bin/env python3
from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

# Path to your printer device
PRINTER_DEVICE = "/dev/usb/lp0"

def print_to_usb(text):
    """Send text to the USB printer using tee (no sudo for full script needed)."""
    try:
        subprocess.run(
            ['bash', '-c', f'echo -e "{text}" | sudo tee {PRINTER_DEVICE} > /dev/null'],
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print("Printing error:", e)
        return False

@app.route("/print", methods=["POST"])
def print_receipt():
    data = request.get_json(force=True)

    # Required fields
    title = data.get("title", "Untitled")
    time_str = data.get("time", "Unknown time")
    content = data.get("content", "")

    # Build formatted output
    output = (
        f"==============================\n"
        f"{title}\n"
        f"------------------------------\n"
        f"Time: {time_str}\n"
        f"------------------------------\n"
        f"{content}\n"
        f"==============================\n\n\n"
    )

    success = print_to_usb(output)
    if success:
        return jsonify({"status": "Printed successfully"}), 200
    else:
        return jsonify({"error": "Failed to print"}), 500

if __name__ == "__main__":
    # Run Flask on all interfaces
    app.run(host="0.0.0.0", port=5000)
