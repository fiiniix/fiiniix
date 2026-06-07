#!/bin/bash
# Start Daphne under the project's virtualenv
VENV="/path/to/venv"
APP_DIR="/path/to/fiiniix"
$VENV/bin/python -m daphne fiiniixtech.asgi:application --bind 0.0.0.0 --port 8000 &
