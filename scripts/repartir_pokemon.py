#!/usr/bin/env python3
"""
Reparte TODOS los Pokémon de la Gen 1 a la 9 por las rutas de Pokémon Emerald
(proyecto pokeemerald-expansion).

Uso (desde la carpeta del proyecto):
    python3 repartir_pokemon.py            -> modifica src/data/wild_encounters.json
    python3 repartir_pokemon.py --seed 7   -> otra distribución distinta

Qué hace:
  * Toma la forma base de cada familia (Bulbasaur, Charmander, Pichu y Pikachu, ...).
    El resto se consigue evolucionando.
  * Los de tipo Agua van a Surf y a las cañas; el resto a hierba, cuevas y Golpe Roca.
  * Cada zona prefiere ciertos tipos (Monte Pírico -> Fantasma, Nueva Malvalona -> Eléctrico,
    Camino Ígneo -> Fuego, cuevas -> Roca/Tierra/Acero, etc.).
  * Los más fuertes (más estadísticas base) salen en zonas de nivel más alto.
  * Legendarios, singulares, ultraentes y paradoja salen en los huecos más raros
    (1-5 %) de las zonas del final del juego, a nivel 45-50.
  * Mantiene los niveles originales de cada hueco, así la curva de dificultad no cambia.
  * Solo toca las tablas de Emerald (no las de RojoFuego/VerdeHoja).
  * Escribe donde_encontrar.csv con la lista de dónde aparece cada Pokémon.
"""
import argparse, csv, glob, json, os, random, re, sys

LEGEND_FLAGS = {'isRestrictedLegendary', 'isSubLegendary', 'isMythical', 'isUltraBeast', 'isParadox'}

# ---------------------------------------------------------------- lectura de especies
MANUAL = {  # familias definidas con macros (formas múltiples)
 'SPECIES_UNOWN':     ('NATIONAL_DEX_UNOWN', 336, ['TYPE_PSYCHIC'], ['EGG_GROUP_NO_EGGS_DISCOVERED'], [], []),
 'SPECIES_MOTHIM':    ('NATIONAL_DEX_MOTHIM', 424, ['TYPE_BUG','TYPE_FLYING'], ['EGG_GROUP_BUG'], [], []),
 'SPECIES_ARCEUS':    ('NATIONAL_DEX_ARCEUS', 720, ['TYPE_NORMAL'], ['EGG_GROUP_NO_EGGS_DISCOVERED'], [], ['isMythical']),
 'SPECIES_GENESECT':  ('NATIONAL_DEX_GENESECT', 600, ['TYPE_BUG','TYPE_STEEL'], ['EGG_GROUP_NO_EGGS_DISCOVERED'], [], ['isMythical']),
 'SPECIES_SCATTERBUG':('NATIONAL_DEX_SCATTERBUG', 200, ['TYPE_BUG'], ['EGG_GROUP_BUG'], ['SPECIES_SPEWPA'], []),
 'SPECIES_SPEWPA':    ('NATIONAL_DEX_SPEWPA', 213, ['TYPE_BUG'], ['EGG_GROUP_BUG'], ['SPECIES_VIVILLON'], []),
 'SPECIES_VIVILLON':  ('NATIONAL_DEX_VIVILLON', 411, ['TYPE_BUG','TYPE_FLYING'], ['EGG_GROUP_BUG'], [], []),
 'SPECIES_FLABEBE':   ('NATIONAL_DEX_FLABEBE', 303, ['TYPE_FAIRY'], ['EGG_GROUP_FAIRY'], ['SPECIES_FLOETTE'], []),
 'SPECIES_FLORGES':   ('NATIONAL_DEX_FLORGES', 552, ['TYPE_FAIRY'], ['EGG_GROUP_FAIRY'], [], []),
 'SPECIES_FURFROU':   ('NATIONAL_DEX_FURFROU', 472, ['TYPE_NORMAL'], ['EGG_GROUP_FIELD'], [], []),
 'SPECIES_SILVALLY':  ('NATIONAL_DEX_SILVALLY', 570, ['TYPE_NORMAL'], ['EGG_GROUP_NO_EGGS_DISCOVERED'], [], ['isSubLegendary']),
 'SPECIES_MINIOR':    ('NATIONAL_DEX_MINIOR', 440, ['TYPE_ROCK','TYPE_FLYING'], ['EGG_GROUP_MINERAL'], [], []),
 'SPECIES_OGERPON':   ('NATIONAL_DEX_OGERPON', 550, ['TYPE_GRASS'], ['EGG_GROUP_NO_EGGS_DISCOVERED'], [], ['isSubLegendary']),
}

def _num(expr):
    m = re.search(r'\?\s*(\d+)', expr)  # "(P_UPDATED_STATS >= GEN_6) ? 90 : 80" -> 90
    if m: return int(m.group(1))
    m = re.search(r'(\d+)', expr)
    return int(m.group(1)) if m else 0

def load_species(root):
    files = sorted(glob.glob(os.path.join(root, 'src/data/pokemon/species_info/gen_*_families.h')))
    if not files:
        sys.exit('No encuentro src/data/pokemon/species_info. Ejecuta el script desde la carpeta del proyecto.')
    blk = re.compile(r'^\s{4}\[(SPECIES_[A-Z0-9_]+)\]\s*=\s*\n\s{4}\{(.*?)^\s{4}\},', re.S | re.M)
    allsp, seen = {}, set()
    for f in files:
        text = open(f, encoding='utf-8').read()
        for m in blk.finditer(text):
            sp, body = m.group(1), m.group(2)
            def field(n):
                mm = re.search(r'\.' + n + r'\s*=\s*([^\n]*)', body)
                return mm.group(1) if mm else ''
            dex = field('natDexNum').strip().rstrip(',')
            bst = sum(_num(field(k)) for k in ['baseHP', 'baseAttack', 'baseDefense', 'baseSpeed', 'baseSpAttack', 'baseSpDefense'])
            tf = field('types')
            for mac in re.findall(r'\b([A-Z0-9_]+_TYPES?\d?)\b', tf):  # macros tipo CLEFAIRY_FAMILY_TYPES
                md = re.search(r'#define\s+' + mac + r'\s+([^\n]*)', text)  # la 1.ª versión es la moderna
                if md: tf = tf.replace(mac, md.group(1))
            tf = re.sub(r'\([^()?]*\?\s*(TYPE_[A-Z]+)\s*:\s*TYPE_[A-Z]+\s*\)', r'\1', tf)
            types = list(dict.fromkeys(re.findall(r'TYPE_[A-Z]+', tf)))
            egg = re.findall(r'EGG_GROUP_[A-Z_]+', field('eggGroups'))
            eb = re.search(r'\.evolutions\s*=\s*EVOLUTION\((.*?)\),\s*\n', body, re.S)
            evos = re.findall(r'\{EVO_[A-Z_]+,\s*[^,]*,\s*(SPECIES_[A-Z0-9_]+)', eb.group(1)) if eb else []
            flags = re.findall(r'\.(is[A-Za-z]+)\s*=\s*TRUE', body)
            allsp[sp] = dict(dex=dex, bst=bst, types=types, egg=egg, evos=evos, flags=flags, default=dex not in seen)
            seen.add(dex)
    for sp, (dex, bst, types, egg, evos, flags) in MANUAL.items():
        if dex not in seen:
            allsp[sp] = dict(dex=dex, bst=bst, types=types, egg=egg, evos=evos, flags=flags, default=True)
            seen.add(dex)
    return allsp

def split_pools(allsp, dexnames):
    def dex_of(sp):  # SPECIES_ALCREMIE_STRAWBERRY_... -> NATIONAL_DEX_ALCREMIE
        if sp in allsp: return allsp[sp]['dex']
        n = sp.replace('SPECIES_', '')
        while n:
            if 'NATIONAL_DEX_' + n in dexnames: return 'NATIONAL_DEX_' + n
            n = n.rsplit('_', 1)[0] if '_' in n else ''
        return None
    pre = {}  # especie -> preevoluciones (por número de Pokédex, así cuentan todas las formas)
    for k, v in allsp.items():
        for e in v['evos']:
            d = dex_of(e)
            if d: pre.setdefault(d, set()).add(k)
    pre_sp = {k: pre.get(v['dex'], set()) for k, v in allsp.items()}
    def is_baby(k):
        v = allsp[k]
        return (not pre_sp[k] and 'EGG_GROUP_NO_EGGS_DISCOVERED' in v['egg'] and v['evos']
                and not (set(v['flags']) & LEGEND_FLAGS))
    base, legends = [], []
    for k, v in allsp.items():
        if not v['default'] or v['dex'] in ('NATIONAL_DEX_NONE', ''):
            continue
        if re.search(r'_(MEGA|GMAX|TOTEM)', k):  # formas de batalla: nunca salvajes
            continue
        if set(v['flags']) & LEGEND_FLAGS:
            legends.append(k)
            continue
        p = pre_sp[k]
        if not p or all(is_baby(x) for x in p):  # sin preevolución, o solo de un bebé (Pikachu, Marill...)
            base.append(k)
    return base, legends

# ---------------------------------------------------------------- zonas
ENV_TYPES = {
    'ruta':     {'TYPE_NORMAL': 2, 'TYPE_GRASS': 2, 'TYPE_BUG': 2, 'TYPE_FLYING': 2, 'TYPE_FAIRY': 1, 'TYPE_ELECTRIC': 1,
                 'TYPE_FIGHTING': 1, 'TYPE_POISON': 1, 'TYPE_PSYCHIC': 1, 'TYPE_DARK': 1, 'TYPE_DRAGON': 0.5, 'TYPE_FIRE': 0.5},
    'bosque':   {'TYPE_BUG': 3, 'TYPE_GRASS': 3, 'TYPE_FAIRY': 2, 'TYPE_POISON': 1, 'TYPE_NORMAL': 1},
    'cueva':    {'TYPE_ROCK': 3, 'TYPE_GROUND': 3, 'TYPE_STEEL': 2, 'TYPE_DARK': 1.5, 'TYPE_POISON': 1, 'TYPE_DRAGON': 1.5, 'TYPE_FIGHTING': 1},
    'cueva_hielo': {'TYPE_ICE': 4, 'TYPE_ROCK': 1, 'TYPE_STEEL': 1},
    'fantasma': {'TYPE_GHOST': 4, 'TYPE_PSYCHIC': 2, 'TYPE_DARK': 2, 'TYPE_FAIRY': 1},
    'electrico': {'TYPE_ELECTRIC': 4, 'TYPE_STEEL': 2},
    'fuego':    {'TYPE_FIRE': 4, 'TYPE_ROCK': 1.5, 'TYPE_GROUND': 1.5, 'TYPE_POISON': 1},
    'desierto': {'TYPE_GROUND': 4, 'TYPE_ROCK': 2, 'TYPE_BUG': 1, 'TYPE_FIRE': 1},
    'cielo':    {'TYPE_DRAGON': 4, 'TYPE_FLYING': 2, 'TYPE_PSYCHIC': 1.5, 'TYPE_STEEL': 1},
    'safari':   {'TYPE_NORMAL': 2, 'TYPE_GRASS': 2, 'TYPE_BUG': 1.5, 'TYPE_FAIRY': 1.5, 'TYPE_FIGHTING': 1, 'TYPE_ELECTRIC': 1},
    'golpe_roca': {'TYPE_ROCK': 4, 'TYPE_GROUND': 2, 'TYPE_STEEL': 1},
    # agua: se decide por grupo huevo (peces -> caña; anfibios/mamíferos marinos -> Surf)
    'surf':  {'EGG_GROUP_WATER_1': 3, 'EGG_GROUP_FIELD': 2, 'EGG_GROUP_MONSTER': 2, 'EGG_GROUP_FAIRY': 2,
              'EGG_GROUP_FLYING': 2, 'EGG_GROUP_WATER_3': 1.5, 'EGG_GROUP_DRAGON': 1.5},
    'pesca': {'EGG_GROUP_WATER_2': 4, 'EGG_GROUP_WATER_3': 2, 'EGG_GROUP_AMORPHOUS': 1},
}

def map_env(m):
    if 'PETALBURG_WOODS' in m: return 'bosque'
    if 'MT_PYRE' in m: return 'fantasma'
    if 'NEW_MAUVILLE' in m: return 'electrico'
    if any(x in m for x in ('FIERY_PATH', 'MAGMA_HIDEOUT', 'JAGGED_PASS')): return 'fuego'
    if any(x in m for x in ('ROUTE111', 'MIRAGE_TOWER', 'DESERT_UNDERPASS')): return 'desierto'
    if 'ICE_ROOM' in m: return 'cueva_hielo'
    if 'SKY_PILLAR' in m: return 'cielo'
    if 'SAFARI' in m: return 'safari'
    if any(x in m for x in ('CAVE', 'TUNNEL', 'METEOR_FALLS', 'VICTORY_ROAD', 'SEAFLOOR', 'ARTISAN')): return 'cueva'
    return 'ruta'

# Tablas que no se pueden visitar en Emerald (mapas sin usar y variantes de la Cueva Cambiante)
SKIP_LABELS = re.compile(r'^gCaveOfOrigin_UnusedRubySapphireMap|^gAlteringCave[2-9]$')

def affinity(env, sp):
    w = ENV_TYPES[env]
    return max((w.get(t, 0) for t in sp['types'] + sp['egg']), default=0)

# ---------------------------------------------------------------- reparto
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--seed', type=int, default=2026)
    ap.add_argument('--nivel-legendarios', default='45-50')
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    root = a.root
    jpath = os.path.join(root, 'src/data/wild_encounters.json')
    data = json.load(open(jpath, encoding='utf-8'))

    allsp = load_species(root)
    hdr = open(os.path.join(root, 'include/constants/pokedex.h'), encoding='utf-8').read()
    dexlist = re.findall(r'^\s*(NATIONAL_DEX_[A-Z0-9_]+)', hdr, re.M)
    dexorder = {d: i for i, d in reversed(list(enumerate(dexlist)))}
    base, legends = split_pools(allsp, set(dexlist))
    water = [s for s in base if 'TYPE_WATER' in allsp[s]['types']]
    land = [s for s in base if s not in water]
    lmin, lmax = map(int, a.nivel_legendarios.split('-'))

    group = next(g for g in data['wild_encounter_groups'] if g['label'] == 'gWildMonHeaders')
    tables = []  # (encounter, kind, env)
    for enc in group['encounters']:
        lab = enc['base_label']
        if not lab.startswith('g') or SKIP_LABELS.match(lab):
            continue
        env = map_env(enc['map'])
        for kind in ('land_mons', 'rock_smash_mons', 'water_mons', 'fishing_mons'):
            if kind in enc:
                e = {'rock_smash_mons': 'golpe_roca', 'water_mons': 'surf', 'fishing_mons': 'pesca'}.get(kind, env)
                tables.append(dict(enc=enc, kind=kind, env=e,
                                   mons=enc[kind]['mons'], map=enc['map']))

    def avg_level(t):
        L = [(m['min_level'] + m['max_level']) / 2 for m in t['mons']]
        return sum(L) / len(L)

    def percentile(items, key):
        s = sorted(items, key=key)
        n = max(len(s) - 1, 1)
        return {id(x) if isinstance(x, dict) else x: i / n for i, x in enumerate(s)}

    placed = {}  # especie -> lista de (mapa, tipo)

    def assign(pool, tabs, slot_order_fn):
        """Coloca cada especie del pool al menos una vez y rellena el resto de huecos."""
        if not tabs or not pool:
            return
        ptab = percentile(tabs, avg_level)
        pspe = percentile(pool, lambda s: (allsp[s]['bst'], s))
        cap = {id(t): 0 for t in tabs}
        chosen = {id(t): [] for t in tabs}
        limit = {id(t): len(t['mons']) for t in tabs}
        per = -(-len(pool) // len(tabs)) + 1  # reparto equilibrado en la 1.ª pasada
        order = sorted(pool, key=lambda s: -max(affinity(t['env'], allsp[s]) for t in tabs))
        for s in order:
            def score(t):
                return (affinity(t['env'], allsp[s]) * 0.6
                        - abs(pspe[s] - ptab[id(t)]) * 4 + rnd.random() * 0.3)
            cands = sorted(tabs, key=score, reverse=True)
            for lim in (per, None):
                t = next((t for t in cands if cap[id(t)] < (lim if lim else limit[id(t)])), None)
                if t: break
            if t is None:
                print('AVISO: no hay hueco para', s); continue
            cap[id(t)] += 1
            chosen[id(t)].append(s)
        # rellenar huecos libres con especies que encajan en esa zona (repetidas, sin abusar de ninguna)
        uses = {}
        for t in tabs:
            for s in chosen[id(t)]: uses[s] = uses.get(s, 0) + 1
        for t in tabs:
            need = limit[id(t)] - len(chosen[id(t)])
            if need <= 0: continue
            cands = sorted((s for s in pool if s not in chosen[id(t)]),
                           key=lambda s: -(affinity(t['env'], allsp[s]) * 0.6
                                           - abs(pspe[s] - ptab[id(t)]) * 4 + rnd.random() * 0.5
                                           - uses.get(s, 0) * 0.35))
            for s in cands[:need]: uses[s] = uses.get(s, 0) + 1
            chosen[id(t)] += cands[:need]
        for t in tabs:
            sp = chosen[id(t)]
            for slot, s in zip(slot_order_fn(t, sp), sp):
                t['mons'][slot]['species'] = s
                placed.setdefault(s, []).append((t['map'], t['kind']))

    def by_rate(t, sp):
        """Las más débiles en los huecos comunes, las más fuertes en los raros."""
        sp.sort(key=lambda s: allsp[s]['bst'])
        return list(range(len(t['mons'])))

    land_tabs = [t for t in tables if t['kind'] in ('land_mons', 'rock_smash_mons')]
    water_tabs = [t for t in tables if t['kind'] in ('water_mons', 'fishing_mons')]

    # Reservar los huecos raros de las zonas del final para los legendarios
    late = sorted((t for t in land_tabs if t['kind'] == 'land_mons'), key=avg_level, reverse=True)
    legend_slots = []
    for slots in ((11, 10), (9, 8)):
        for t in late:
            for i in slots:
                if len(legend_slots) < len(legends):
                    legend_slots.append((t, i))
    reserved = {}
    for t, i in legend_slots:
        reserved.setdefault(id(t), set()).add(i)

    # Tablas "virtuales" sin los huecos reservados
    def strip(t):
        keep = [m for i, m in enumerate(t['mons']) if i not in reserved.get(id(t), ())]
        return dict(t, mons=keep)
    land_virtual = [strip(t) for t in land_tabs]
    assign(land, land_virtual, by_rate)
    assign(water, water_tabs, by_rate)

    legends_sorted = sorted(legends, key=lambda s: allsp[s]['bst'])
    legend_slots.sort(key=lambda x: avg_level(x[0]))
    for (t, i), s in zip(legend_slots, legends_sorted):
        t['mons'][i].update(species=s, min_level=lmin, max_level=lmax)
        placed.setdefault(s, []).append((t['map'], t['kind'] + ' (raro)'))

    json.dump(data, open(jpath, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    open(jpath, 'a').write('\n')

    missing = [s for s in base + legends if s not in placed]
    with open(os.path.join(root, 'donde_encontrar.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['pokemon', 'dex', 'tipos', 'lugares'])
        for s in sorted(placed, key=lambda s: dexorder.get(allsp[s]['dex'], 9999)):
            lugares = sorted(set(f"{m.replace('MAP_', '')} [{k.replace('_mons', '')}]" for m, k in placed[s]))
            w.writerow([s.replace('SPECIES_', ''), dexorder.get(allsp[s]['dex'], ''),
                        '/'.join(t.replace('TYPE_', '') for t in allsp[s]['types']), '; '.join(lugares)])
    print(f'Formas base: {len(base)} ({len(land)} terrestres, {len(water)} acuáticas). Legendarios/especiales: {len(legends)}.')
    print(f'Colocados: {len(placed)}. Sin colocar: {len(missing)} {missing[:10]}')
    print('Listo: src/data/wild_encounters.json actualizado y donde_encontrar.csv creado.')

if __name__ == '__main__':
    main()
