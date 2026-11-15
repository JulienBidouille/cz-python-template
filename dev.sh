#!/bin/sh
# Lance l'appli directement depuis les sources (sans paquet), pour developper en SSH.
# Le lanceur est mis en pause pendant l'execution puis relance.
cd "$(dirname "$0")/src"
systemctl --user stop APPLaunch
trap 'systemctl --user start APPLaunch' EXIT INT TERM
python3 main.py "$@"
