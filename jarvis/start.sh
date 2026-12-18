#!/usr/bin/env bash

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/voice" || exit 1

echo "=========================="
echo "       JARVIS START"
echo "=========================="

run_step() {
    local name="$1"
    local script="$2"

    echo
    echo "$name wird gestartet..."

    python3 "$script"

    local status=$?

    if [ "$status" -ne 0 ]; then
        echo
        echo "FEHLER: $script wurde nicht erfolgreich beendet."
        exit "$status"
    fi
}

run_step "[1/4] Recorder" "recorder.py"
run_step "[2/4] Bridge" "bridge.py"
run_step "[3/4] Delivery" "delivery.py"
run_step "[4/4] Output" "output.py"

echo
echo "Jarvis-Durchlauf abgeschlossen."
exit 0
