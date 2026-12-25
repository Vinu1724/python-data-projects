#!/bin/bash
cd "$(dirname "$0")"
(sleep 2; open http://localhost:8000 2>/dev/null || xdg-open http://localhost:8000) &
python3 app.py
