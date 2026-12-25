#!/bin/bash
cd "$(dirname "$0")"
python3 -m pip install pandas numpy matplotlib
python3 main.py
