#!/usr/bin/env python3
"""Añade todos los objetos evolutivos (Gen 1-9) a una tienda.
Por defecto: el primer dependiente de la 2.ª planta del Centro Comercial de Ciudad Calagua (Lilycove).
Incluye el Cordón Unión, que evoluciona a los Pokémon que normalmente lo hacen por intercambio.

Uso:  python3 tienda_evolutiva.py [--tienda SlateportCity_Mart]
      (el nombre es la carpeta dentro de data/maps)"""
import argparse, re, sys
ap = argparse.ArgumentParser()
ap.add_argument('--tienda', default='LilycoveCity_DepartmentStore_2F')
a = ap.parse_args()

OBJETOS = """FIRE_STONE WATER_STONE THUNDER_STONE LEAF_STONE MOON_STONE SUN_STONE SHINY_STONE DUSK_STONE
DAWN_STONE ICE_STONE OVAL_STONE LINKING_CORD KINGS_ROCK METAL_COAT DRAGON_SCALE UPGRADE DUBIOUS_DISC
PROTECTOR ELECTIRIZER MAGMARIZER REAPER_CLOTH RAZOR_CLAW RAZOR_FANG PRISM_SCALE DEEP_SEA_TOOTH
DEEP_SEA_SCALE SACHET WHIPPED_DREAM TART_APPLE SWEET_APPLE SYRUPY_APPLE CRACKED_POT CHIPPED_POT
UNREMARKABLE_TEACUP MASTERPIECE_TEACUP GALARICA_CUFF GALARICA_WREATH STRAWBERRY_SWEET BERRY_SWEET
LOVE_SWEET STAR_SWEET CLOVER_SWEET FLOWER_SWEET RIBBON_SWEET BLACK_AUGURITE PEAT_BLOCK
AUSPICIOUS_ARMOR MALICIOUS_ARMOR METAL_ALLOY SCROLL_OF_DARKNESS SCROLL_OF_WATERS GIMMIGHOUL_COIN""".split()

p = f'data/maps/{a.tienda}/scripts.inc'
try:
    s = open(p, encoding='utf-8').read()
except FileNotFoundError:
    sys.exit(f'No encuentro {p}. Ejecuta el script desde la carpeta del proyecto.')
m = re.search(r'(pokemart\s+(\w+).*?\n\2:\n)(.*?)(\tpokemartlistend)', s, re.S)
if not m:
    sys.exit('No encontré una lista de tienda en ' + p)
ya = set(re.findall(r'ITEM_\w+', m.group(3)))
nuevos = ''.join(f'\t.2byte ITEM_{o}\n' for o in OBJETOS if 'ITEM_' + o not in ya)
s = s[:m.start(4)] + nuevos + s[m.start(4):]
open(p, 'w', encoding='utf-8').write(s)
print(f'Añadidos {nuevos.count(chr(10))} objetos evolutivos a {a.tienda}.')
