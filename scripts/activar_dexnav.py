#!/usr/bin/env python3
"""Activa el DexNav en pokeemerald-expansion (include/config/dexnav.h).
Aparece en el menú START en cuanto recibes la Pokédex."""
import re, sys
p = 'include/config/dexnav.h'
try:
    s = open(p, encoding='utf-8').read()
except FileNotFoundError:
    sys.exit('No encuentro include/config/dexnav.h. Ejecuta el script desde la carpeta del proyecto.')
cambios = {
    'DEXNAV_ENABLED': 'TRUE',
    'DN_FLAG_SEARCHING': 'FLAG_UNUSED_0x020',
    'DN_FLAG_DEXNAV_GET': 'FLAG_SYS_POKEDEX_GET',
    'DN_FLAG_DETECTOR_MODE': 'FLAG_UNUSED_0x021',
    'DN_VAR_SPECIES': 'VAR_UNUSED_0x404E',
    'DN_VAR_STEP_COUNTER': 'VAR_UNUSED_0x4083',
}
for k, v in cambios.items():
    s, n = re.subn(r'(#define\s+' + k + r'\s+)\S+', lambda m: m.group(1) + v, s, count=1)
    if n == 0:
        sys.exit('No encontré ' + k + ' en ' + p)
open(p, 'w', encoding='utf-8').write(s)
print('DexNav activado.')
