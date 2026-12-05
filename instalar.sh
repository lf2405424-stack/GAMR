#!/bin/bash
# Alternativa sin GitHub (Ubuntu / WSL). Ejecutar desde la carpeta pokeemerald-expansion:
#   bash ../esmeralda_completa/instalar.sh
set -e
DIR="$(cd "$(dirname "$0")" && pwd)/scripts"
python3 "$DIR/repartir_pokemon.py"
python3 "$DIR/activar_dexnav.py"
python3 "$DIR/tienda_evolutiva.py"
python3 "$DIR/dificultad.py"
make -j"$(nproc)"
echo; echo "¡Listo! Tu juego es: $(pwd)/pokeemerald.gba"
