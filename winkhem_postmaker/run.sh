#!/bin/sh
export WINKHEM_DIR=/share/winkhem WINKHEM_LICHT=1 PORT=8080
mkdir -p /share/winkhem/inbox /share/winkhem/uitvoer
cd /app && exec python3 server.py
