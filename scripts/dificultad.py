#!/usr/bin/env python3
"""
Dificultad estilo Run & Bun para pokeemerald-expansion.

  * Todos los entrenadores reciben equipos nuevos con Pokémon de la Gen 1 a la 9,
    evolucionados según su nivel y con el mismo tema de tipos que tenían.
  * Movimientos elegidos con criterio (STAB, cobertura, un movimiento de apoyo).
  * Líderes, Alto Mando, Campeón, rivales y jefes/admins de Magma y Aqua:
    equipos más grandes, sets competitivos (objeto, habilidad, naturaleza, EVs,
    MTs incluidas) y conservan su Pokémon emblema.
  * IA inteligente para todos (Smart Trainer). Los jefes además predicen cambios y ataques.
  * IVs 31 en todos los Pokémon rivales.
  * Límite de nivel duro por medalla (15/19/24/29/31/33/42/46/58) y Caramelos Raros limitados.

Uso (desde la carpeta del proyecto):  python3 dificultad.py [--seed N]
"""
import argparse, glob, os, random, re, sys

LEGEND_FLAGS = {'isRestrictedLegendary', 'isSubLegendary', 'isMythical', 'isUltraBeast', 'isParadox'}
BOSS_CLASSES = {'Leader', 'Elite Four', 'Champion', 'Magma Leader', 'Aqua Leader', 'Magma Admin', 'Aqua Admin', 'Rival'}
SKIP_CLASSES = {'Salon Maiden', 'Pyramid King', 'Pike Queen', 'Palace Maven', 'Factory Head', 'Dome Ace',
                'Arena Tycoon', 'Pkmn Trainer 1'}
KEEP_LINES = {'TREECKO', 'GROVYLE', 'SCEPTILE', 'TORCHIC', 'COMBUSKEN', 'BLAZIKEN', 'MUDKIP', 'MARSHTOMP',
              'SWAMPERT', 'RALTS', 'KIRLIA', 'GARDEVOIR', 'GALLADE'}

# Movimientos que la IA usa mal o que son trampa sin estrategia
BAD_EFFECTS = {'EFFECT_TWO_TURNS_ATTACK', 'EFFECT_SEMI_INVULNERABLE', 'EFFECT_EXPLOSION', 'EFFECT_OHKO',
               'EFFECT_SOLAR_BEAM', 'EFFECT_FOCUS_PUNCH', 'EFFECT_DREAM_EATER', 'EFFECT_LAST_RESORT',
               'EFFECT_SNORE', 'EFFECT_SLEEP_TALK', 'EFFECT_FUTURE_SIGHT', 'EFFECT_SYNCHRONOISE', 'EFFECT_BELCH',
               'EFFECT_NATURAL_GIFT', 'EFFECT_FLING', 'EFFECT_SPIT_UP', 'EFFECT_FIXED_HP_DAMAGE', 'EFFECT_LEVEL_DAMAGE',
               'EFFECT_FIXED_PERCENT_DAMAGE', 'EFFECT_SUPER_FANG', 'EFFECT_COUNTER', 'EFFECT_MIRROR_COAT',
               'EFFECT_METAL_BURST', 'EFFECT_BIDE', 'EFFECT_FAKE_OUT', 'EFFECT_FIRST_TURN_ONLY', 'EFFECT_UPPER_HAND',
               'EFFECT_SKY_DROP', 'EFFECT_STEEL_ROLLER', 'EFFECT_HIT_SET_REMOVE_TERRAIN', 'EFFECT_POLTERGEIST',
               'EFFECT_RAGE', 'EFFECT_ROLLOUT', 'EFFECT_UPROAR', 'EFFECT_THRASH', 'EFFECT_MIND_BLOWN',
               'EFFECT_FINAL_GAMBIT', 'EFFECT_MAX_HP_50_RECOIL', 'EFFECT_SHELL_TRAP', 'EFFECT_BEAK_BLAST',
               'EFFECT_DOUBLE_SHOCK', 'EFFECT_BURN_UP', 'EFFECT_AURA_WHEEL', 'EFFECT_DRAGON_TAIL',
               'EFFECT_STRUGGLE', 'EFFECT_SPLINTERED_STORMSHARDS', 'EFFECT_PHOTON_GEYSER', 'EFFECT_RECOIL_IF_MISS'}
BAD_MOVES = {'MOVE_HYPER_BEAM', 'MOVE_GIGA_IMPACT', 'MOVE_BLAST_BURN', 'MOVE_HYDRO_CANNON', 'MOVE_FRENZY_PLANT',
             'MOVE_ROCK_WRECKER', 'MOVE_ROAR_OF_TIME', 'MOVE_PRISMATIC_LASER', 'MOVE_ETERNABEAM', 'MOVE_METEOR_ASSAULT',
             'MOVE_SELF_DESTRUCT', 'MOVE_EXPLOSION', 'MOVE_MISTY_EXPLOSION', 'MOVE_STEEL_BEAM', 'MOVE_CHLOROBLAST',
             'MOVE_SHADOW_FORCE', 'MOVE_PHANTOM_FORCE', 'MOVE_THOUSAND_WAVES', 'MOVE_HYPERSPACE_FURY',
             'MOVE_DRAGON_RAGE', 'MOVE_SONIC_BOOM', 'MOVE_NIGHT_SHADE', 'MOVE_SEISMIC_TOSS', 'MOVE_PSYWAVE',
             'MOVE_STRUGGLE', 'MOVE_REVELATION_DANCE', 'MOVE_JUDGMENT', 'MOVE_MULTI_ATTACK', 'MOVE_TECHNO_BLAST',
             'MOVE_STEEL_ROLLER', 'MOVE_DYNAMAX_CANNON', 'MOVE_BEHEMOTH_BLADE', 'MOVE_BEHEMOTH_BASH'}
# Movimientos de apoyo buenos (uno por Pokémon como máximo)
GOOD_STATUS = ['MOVE_SWORDS_DANCE', 'MOVE_DRAGON_DANCE', 'MOVE_NASTY_PLOT', 'MOVE_CALM_MIND', 'MOVE_QUIVER_DANCE',
               'MOVE_SHELL_SMASH', 'MOVE_BULK_UP', 'MOVE_SHIFT_GEAR', 'MOVE_VICTORY_DANCE', 'MOVE_TIDY_UP',
               'MOVE_WILL_O_WISP', 'MOVE_THUNDER_WAVE', 'MOVE_TOXIC', 'MOVE_STEALTH_ROCK', 'MOVE_SPIKES',
               'MOVE_TOXIC_SPIKES', 'MOVE_STICKY_WEB', 'MOVE_LEECH_SEED', 'MOVE_SPORE', 'MOVE_SLEEP_POWDER',
               'MOVE_YAWN', 'MOVE_RECOVER', 'MOVE_ROOST', 'MOVE_SLACK_OFF', 'MOVE_SOFT_BOILED', 'MOVE_MOONLIGHT',
               'MOVE_SYNTHESIS', 'MOVE_MORNING_SUN', 'MOVE_SHORE_UP', 'MOVE_MILK_DRINK', 'MOVE_STRENGTH_SAP',
               'MOVE_AGILITY', 'MOVE_COIL', 'MOVE_HONE_CLAWS', 'MOVE_WORK_UP', 'MOVE_GROWTH', 'MOVE_IRON_DEFENSE',
               'MOVE_COSMIC_POWER', 'MOVE_AMNESIA', 'MOVE_STUN_SPORE', 'MOVE_GLARE', 'MOVE_HYPNOSIS',
               'MOVE_CURSE', 'MOVE_PROTECT', 'MOVE_REFLECT', 'MOVE_LIGHT_SCREEN']
GOOD_ABILITIES = ['ABILITY_HUGE_POWER', 'ABILITY_PURE_POWER', 'ABILITY_SPEED_BOOST', 'ABILITY_INTIMIDATE',
                  'ABILITY_DROUGHT', 'ABILITY_DRIZZLE', 'ABILITY_SAND_STREAM', 'ABILITY_SNOW_WARNING',
                  'ABILITY_PROTEAN', 'ABILITY_LIBERO', 'ABILITY_MAGIC_GUARD', 'ABILITY_REGENERATOR',
                  'ABILITY_ADAPTABILITY', 'ABILITY_TECHNICIAN', 'ABILITY_TOUGH_CLAWS', 'ABILITY_SHEER_FORCE',
                  'ABILITY_MOXIE', 'ABILITY_GUTS', 'ABILITY_LEVITATE', 'ABILITY_MULTISCALE', 'ABILITY_SHADOW_TAG',
                  'ABILITY_ARENA_TRAP', 'ABILITY_POISON_HEAL', 'ABILITY_MAGIC_BOUNCE', 'ABILITY_UNAWARE',
                  'ABILITY_SAND_RUSH', 'ABILITY_SWIFT_SWIM', 'ABILITY_CHLOROPHYLL', 'ABILITY_SLUSH_RUSH',
                  'ABILITY_STRONG_JAW', 'ABILITY_IRON_FIST', 'ABILITY_SKILL_LINK', 'ABILITY_SERENE_GRACE',
                  'ABILITY_THICK_FAT', 'ABILITY_STURDY', 'ABILITY_FUR_COAT', 'ABILITY_PRANKSTER',
                  'ABILITY_STORM_DRAIN', 'ABILITY_LIGHTNING_ROD', 'ABILITY_WATER_ABSORB', 'ABILITY_VOLT_ABSORB',
                  'ABILITY_FLASH_FIRE', 'ABILITY_SAP_SIPPER', 'ABILITY_MOTOR_DRIVE', 'ABILITY_DOWNLOAD',
                  'ABILITY_SNIPER', 'ABILITY_SUPER_LUCK', 'ABILITY_HUSTLE', 'ABILITY_ROUGH_SKIN',
                  'ABILITY_IRON_BARBS', 'ABILITY_FLAME_BODY', 'ABILITY_STATIC', 'ABILITY_POISON_POINT',
                  'ABILITY_EFFECT_SPORE', 'ABILITY_NATURAL_CURE', 'ABILITY_SHED_SKIN', 'ABILITY_MARVEL_SCALE']

# ---------------------------------------------------------------- lectura de datos
def num(expr):
    m = re.search(r'\?\s*(\d+)', expr or '')
    if m: return int(m.group(1))
    m = re.search(r'(\d+)', expr or '')
    return int(m.group(1)) if m else 0

def load_species(root):
    blk = re.compile(r'^\s{4}\[(SPECIES_[A-Z0-9_]+)\]\s*=\s*\n\s{4}\{(.*?)^\s{4}\},', re.S | re.M)
    out, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(root, 'src/data/pokemon/species_info/gen_*_families.h'))):
        text = open(f, encoding='utf-8').read()
        for m in blk.finditer(text):
            sp, body = m.group(1), m.group(2)
            def field(n):
                mm = re.search(r'\.' + n + r'\s*=\s*([^\n]*)', body)
                return mm.group(1) if mm else ''
            dex = field('natDexNum').strip().rstrip(',')
            st = {k: num(field(k)) for k in ['baseHP', 'baseAttack', 'baseDefense', 'baseSpeed', 'baseSpAttack', 'baseSpDefense']}
            tf = field('types')
            for mac in re.findall(r'\b([A-Z0-9_]+_TYPES?\d?)\b', tf):
                md = re.search(r'#define\s+' + mac + r'\s+([^\n]*)', text)
                if md: tf = tf.replace(mac, md.group(1))
            tf = re.sub(r'\([^()?]*\?\s*(TYPE_[A-Z]+)\s*:\s*TYPE_[A-Z]+\s*\)', r'\1', tf)
            types = list(dict.fromkeys(re.findall(r'TYPE_[A-Z]+', tf)))
            eb = re.search(r'\.evolutions\s*=\s*EVOLUTION\((.*?)\),\s*\n', body, re.S)
            evos = re.findall(r'\{(EVO_[A-Z_]+),\s*([^,]*),\s*(SPECIES_[A-Z0-9_]+)', eb.group(1)) if eb else []
            ab = re.findall(r'ABILITY_[A-Z0-9_]+', field('abilities'))
            name = re.search(r'_\("([^"]*)"\)', field('speciesName'))
            lu = re.search(r's\w+LevelUpLearnset', field('levelUpLearnset'))
            te = re.search(r's\w+TeachableLearnset', field('teachableLearnset'))
            out[sp] = dict(dex=dex, stats=st, bst=sum(st.values()), types=types, evos=evos,
                           abilities=[a for a in ab if a != 'ABILITY_NONE'],
                           flags=set(re.findall(r'\.(is[A-Za-z]+)\s*=\s*TRUE', body)),
                           name=name.group(1) if name else None, lvl=lu.group(0) if lu else None,
                           teach=te.group(0) if te else None, default=dex not in seen)
            seen.add(dex)
    return out

def load_learnsets(root):
    lvl = {}
    t = open(os.path.join(root, 'src/data/pokemon/level_up_learnsets/gen_9.h'), encoding='utf-8').read()
    for m in re.finditer(r'(s\w+LevelUpLearnset)\[\]\s*=\s*\{(.*?)\};', t, re.S):
        lvl[m.group(1)] = [(int(a), b) for a, b in re.findall(r'LEVEL_UP_MOVE\(\s*(\d+),\s*(MOVE_[A-Z0-9_]+)\)', m.group(2))]
    teach = {}
    tp = os.path.join(root, 'src/data/pokemon/teachable_learnsets.h')
    if not os.path.exists(tp):  # se genera al compilar; si aún no existe, lo creamos
        import subprocess
        subprocess.run(['make', 'src/data/pokemon/teachable_learnsets.h'], cwd=root, check=True,
                       stdout=subprocess.DEVNULL)
    t = open(tp, encoding='utf-8').read()
    for m in re.finditer(r'(s\w+TeachableLearnset)\[\]\s*=\s*\{(.*?)\};', t, re.S):
        teach[m.group(1)] = [x for x in re.findall(r'MOVE_[A-Z0-9_]+', m.group(2)) if x != 'MOVE_UNAVAILABLE']
    return lvl, teach

def load_moves(root):
    t = open(os.path.join(root, 'src/data/moves_info.h'), encoding='utf-8').read()
    moves = {}
    for m in re.finditer(r'^\s{4}\[(MOVE_[A-Z0-9_]+)\]\s*=\s*\n\s{4}\{(.*?)^\s{4}\},', t, re.S | re.M):
        mv, body = m.group(1), m.group(2)
        def field(n):
            mm = re.search(r'\.' + n + r'\s*=\s*([^\n]*)', body)
            return mm.group(1).strip().rstrip(',') if mm else ''
        cat = re.search(r'DAMAGE_CATEGORY_[A-Z]+', field('category'))
        typ = re.search(r'TYPE_[A-Z]+', field('type'))
        moves[mv] = dict(effect=field('effect'), power=num(field('power')), acc=num(field('accuracy')) or 100,
                         type=typ.group(0) if typ else '', cat=cat.group(0) if cat else '',
                         prio=num(field('priority')) if '-' not in field('priority') else -1,
                         recharge='MOVE_EFFECT_RECHARGE' in body, strikes=num(field('strikeCount')) or 1,
                         selfdrop='MOVE_EFFECT_SP_ATK_MINUS_2' in body or 'MOVE_EFFECT_ATK_DEF_DOWN' in body)
    return moves

def load_items(root):
    t = open(os.path.join(root, 'include/constants/items.h'), encoding='utf-8').read()
    return set(re.findall(r'\b(ITEM_[A-Z0-9_]+)\s*=', t))

# ---------------------------------------------------------------- utilidades de especies
def evo_level(method, param):
    if method.startswith('EVO_LEVEL'):
        return num(param) or 30
    if method.startswith('EVO_FRIENDSHIP'): return 22
    if method.startswith('EVO_ITEM'): return 30
    if method.startswith('EVO_TRADE'): return 36
    return 32

def build_pool(allsp):
    pre = set()
    for v in allsp.values():
        for _, _, e in v['evos']:
            if e in allsp: pre.add(allsp[e]['dex'])
    bases = [k for k, v in allsp.items() if v['default'] and v['dex'] not in pre and v['dex'] not in ('', 'NATIONAL_DEX_NONE')
             and not (v['flags'] & LEGEND_FLAGS) and not re.search(r'_(MEGA|GMAX|TOTEM)', k) and v['types']]
    return bases

def evolve(sp, level, allsp, rnd):
    """Evoluciona sp todo lo que permita el nivel."""
    while True:
        opts = [e for m, p, e in allsp[sp]['evos'] if e in allsp and evo_level(m, p) <= level
                and not re.search(r'_(MEGA|GMAX|TOTEM)', e) and allsp[e]['types']]
        if not opts: return sp
        sp = rnd.choice(sorted(set(opts)))

def fully_evolved(sp, allsp):
    return not any(e in allsp for _, _, e in allsp[sp]['evos'])

# ---------------------------------------------------------------- movimientos
def pick_moves(sp, level, boss, allsp, lvl, teach, moves, rnd):
    s = allsp[sp]
    learn = [mv for l, mv in lvl.get(s['lvl'], []) if l <= level]
    if boss and level >= 20:
        learn += teach.get(s['teach'], [])
    learn = [m for m in dict.fromkeys(learn) if m in moves]
    phys = s['stats']['baseAttack'] >= s['stats']['baseSpAttack']
    want = 'DAMAGE_CATEGORY_PHYSICAL' if phys else 'DAMAGE_CATEGORY_SPECIAL'

    def dmg(m):
        d = moves[m]
        if d['cat'] not in ('DAMAGE_CATEGORY_PHYSICAL', 'DAMAGE_CATEGORY_SPECIAL') or d['power'] <= 1: return 0
        if m in BAD_MOVES or d['effect'] in BAD_EFFECTS or d['recharge']: return 0
        v = d['power'] * d['strikes'] * min(d['acc'], 100) / 100
        if d['type'] in s['types']: v *= 1.5
        if d['cat'] != want: v *= 0.55
        if d['selfdrop']: v *= 0.85
        if d['prio'] > 0: v *= 1.1
        return v
    attacks = sorted((m for m in learn if dmg(m) > 0), key=dmg, reverse=True)
    chosen, types = [], set()
    for m in attacks:  # el mejor ataque de cada tipo propio
        t = moves[m]['type']
        if t in s['types'] and t not in types:
            chosen.append(m); types.add(t)
    for m in attacks:  # cobertura de otros tipos
        if len(chosen) >= 3: break
        t = moves[m]['type']
        if t not in types and dmg(m) >= 45:
            chosen.append(m); types.add(t)
    PHYS_SETUP = {'MOVE_SWORDS_DANCE', 'MOVE_DRAGON_DANCE', 'MOVE_BULK_UP', 'MOVE_SHIFT_GEAR', 'MOVE_VICTORY_DANCE',
                  'MOVE_HONE_CLAWS', 'MOVE_COIL', 'MOVE_CURSE', 'MOVE_TIDY_UP'}
    SPEC_SETUP = {'MOVE_NASTY_PLOT', 'MOVE_CALM_MIND', 'MOVE_QUIVER_DANCE'}
    status = [m for m in GOOD_STATUS if m in learn
              and not (m in PHYS_SETUP and not phys) and not (m in SPEC_SETUP and phys)]
    if status and len(chosen) >= 2:
        chosen.append(status[0] if boss else rnd.choice(status[:3]))
    for m in attacks:  # completar
        if len(chosen) >= 4: break
        if m not in chosen: chosen.append(m)
    if not chosen:  # Pokémon sin ataques (Magikarp, Wynaut...): sus movimientos normales
        return []
    for m in reversed(learn):  # si aún faltan, los últimos que aprendió
        if len(chosen) >= 4: break
        if m not in chosen and m not in BAD_MOVES and moves[m]['effect'] not in BAD_EFFECTS:
            chosen.append(m)
    return chosen[:4]

# ---------------------------------------------------------------- sets de jefe
def boss_extras(sp, level, mvs, allsp, moves, items, rnd, used_items):
    s = allsp[sp]; st = s['stats']
    phys = st['baseAttack'] >= st['baseSpAttack']
    fast = st['baseSpeed'] >= 85
    bulky = st['baseHP'] + st['baseDefense'] + st['baseSpDefense'] > 1.6 * (max(st['baseAttack'], st['baseSpAttack']) + st['baseSpeed'])
    nature = ('NATURE_JOLLY' if phys else 'NATURE_TIMID') if fast else ('NATURE_ADAMANT' if phys else 'NATURE_MODEST')
    if bulky: nature = 'NATURE_IMPISH' if phys else 'NATURE_BOLD'
    has_status = any(moves[m]['cat'] == 'DAMAGE_CATEGORY_STATUS' for m in mvs)
    if level < 20: item = 'ITEM_ORAN_BERRY'
    elif not fully_evolved(sp, allsp) and level >= 22: item = 'ITEM_EVIOLITE'
    elif level < 28: item = 'ITEM_SITRUS_BERRY'
    elif bulky: item = 'ITEM_LEFTOVERS'
    elif fast and not has_status and 'ITEM_CHOICE_SCARF' not in used_items and level >= 35:
        item = 'ITEM_CHOICE_SCARF'
    elif fast and 'ITEM_FOCUS_SASH' not in used_items and st['baseHP'] + st['baseDefense'] < 140:
        item = 'ITEM_FOCUS_SASH'
    elif level >= 35 and not has_status:
        item = 'ITEM_CHOICE_BAND' if phys else 'ITEM_CHOICE_SPECS'
        if item in used_items: item = 'ITEM_LIFE_ORB'
    else: item = 'ITEM_LIFE_ORB' if level >= 30 else 'ITEM_SITRUS_BERRY'
    if item not in items: item = 'ITEM_SITRUS_BERRY'
    used_items.add(item)
    ab = s['abilities']
    good = [a for a in GOOD_ABILITIES if a in ab]
    ability = good[0] if good else (ab[0] if ab else None)
    if level < 20: evs = None
    elif level < 35: evs = ('128 Atk' if phys else '128 SpA') + ' / 128 ' + ('Spe' if fast else 'HP')
    else:
        evs = ('252 HP / 252 Def / 4 SpD' if phys else '252 HP / 252 SpD / 4 Def') if bulky else \
              ('252 Atk' if phys else '252 SpA') + ' / 252 Spe / 4 HP'
    return item, ability, nature, evs

# ---------------------------------------------------------------- trainers.party
def parse_party(text):
    parts = re.split(r'(?m)^(?==== )', text)
    return parts[0], parts[1:]

def species_from_line(line, byname):
    m = re.match(r'^([^@(]+?)(?:\s*\(([^)]+)\))?(?:\s*\((?:M|F)\))?(?:\s*@\s*(.*))?$', line.strip())
    if not m: return None
    a, b = m.group(1).strip(), m.group(2)
    for cand in (b, a):
        if not cand: continue
        if cand.startswith('SPECIES_'): return cand
        k = cand.upper().replace(' ', '').replace('-', '').replace('.', '').replace("'", '')
        if k in byname: return byname[k]
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--seed', type=int, default=777)
    a = ap.parse_args()
    root = a.root
    rnd = random.Random(a.seed)
    path = os.path.join(root, 'src/data/trainers.party')
    if not os.path.exists(path): sys.exit('Ejecuta el script desde la carpeta del proyecto.')
    allsp = load_species(root)
    lvl, teach = load_learnsets(root)
    moves = load_moves(root)
    items = load_items(root)
    byname = {}
    for k, v in allsp.items():
        if v['name'] and v['default']:
            byname.setdefault(v['name'].upper().replace(' ', '').replace('-', '').replace('.', '').replace("'", ''), k)
    bases = build_pool(allsp)

    head, blocks = parse_party(open(path, encoding='utf-8').read())
    out, changed = [head], 0
    for b in blocks:
        hdr_end = b.find('\n\n')
        header, body = (b, '') if hdr_end < 0 else (b[:hdr_end], b[hdr_end + 2:])
        tid = header.split('\n', 1)[0].strip('= \n')
        cls = re.search(r'(?m)^Class:\s*(.*)$', header)
        cls = cls.group(1).strip() if cls else ''
        mons = [m for m in re.split(r'\n\s*\n', body.strip()) if m.strip()]
        if tid == 'TRAINER_NONE' or cls in SKIP_CLASSES or not mons:
            out.append(b); continue
        orig = []
        for m in mons:
            lines = m.strip().split('\n')
            sp = species_from_line(lines[0], byname)
            lv = re.search(r'(?m)^Level:\s*(\d+)', m)
            orig.append((sp, int(lv.group(1)) if lv else 5))
        if any(sp is None for sp, _ in orig):
            print('AVISO: no entendí el equipo de', tid, '- se deja igual'); out.append(b); continue
        boss = cls in BOSS_CLASSES
        maxlv = max(l for _, l in orig)
        doubles = re.search(r'(?m)^(Double Battle:\s*Yes|Battle Type:\s*Doubles)', header) is not None
        # tamaño del equipo
        size = len(orig)
        if boss and maxlv >= 10:
            size = max(size, 3 if maxlv <= 15 else 4 if maxlv <= 24 else 5 if maxlv <= 31 else 6)
        if doubles: size = max(size, 2)
        size = min(size, 6)
        # tema de tipos
        tcount = {}
        for sp, _ in orig:
            for t in allsp[sp]['types']: tcount[t] = tcount.get(t, 0) + 1
        theme = max(tcount, key=tcount.get) if cls in ('Leader', 'Elite Four') else None
        cap = 260 + 7 * maxlv + (50 if boss else 0)
        cap = min(cap, 680 if boss else 600)
        ace = orig[-1][0] if cls in ('Leader', 'Elite Four', 'Champion', 'Magma Leader', 'Aqua Leader') else None
        team = []
        used = {sp for sp, _ in orig if sp == ace or (allsp[sp]['name'] or '').upper() in KEEP_LINES}
        slots = list(orig) + [(None, maxlv)] * (size - len(orig))
        for i, (sp, lv) in enumerate(slots):
            if boss and sp is not None and i == len(orig) - 1:
                lv = maxlv
            elif boss:
                lv = max(2, maxlv - rnd.choice([1, 2, 2, 3]))
            keep = sp is not None and (sp == ace or allsp[sp]['name'] and allsp[sp]['name'].upper() in KEEP_LINES)
            if keep and not any(t[0] == sp for t in team):
                new = sp
            else:
                want_types = {theme} if theme else set(allsp[sp]['types']) if sp else set(tcount)
                cands = []
                for base in bases:
                    e = evolve(base, lv, allsp, rnd)
                    if e in used or e in cands or e in [t[0] for t in team]: continue
                    if allsp[e]['bst'] > cap: continue
                    if not (set(allsp[e]['types']) & want_types): continue
                    cands.append(e)
                if not cands:
                    new = sp or orig[0][0]
                else:
                    cands.sort(key=lambda e: -allsp[e]['bst'])
                    top = cands[:max(4, len(cands) // 4)] if boss else cands[:max(6, len(cands) // 3)]
                    new = rnd.choice(top)
            used.add(new)
            team.append((new, lv))
        if ace:  # el emblema siempre al final
            team.sort(key=lambda x: x[0] == ace)
        # escribir
        header_lines = [l for l in header.split('\n') if not l.startswith('AI:')]
        header_lines.append('AI: Smart Trainer' + (' / Prediction' if boss else ''))
        txt = '\n'.join(header_lines) + '\n\n'
        used_items = set()
        for sp, lv in team:
            mvs = pick_moves(sp, lv, boss, allsp, lvl, teach, moves, rnd)
            line = sp
            extra = []
            if boss:
                item, ability, nature, evs = boss_extras(sp, lv, mvs, allsp, moves, items, rnd, used_items)
                line += ' @ ' + item
                if ability: extra.append('Ability: ' + ability)
                extra.append('Level: %d' % lv)
                if evs: extra.append('EVs: ' + evs)
                extra.append('IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe')
                extra.append('Nature: ' + nature)
            else:
                extra.append('Level: %d' % lv)
                extra.append('IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe')
            txt += line + '\n' + '\n'.join(extra) + '\n' + ''.join('- %s\n' % m for m in mvs) + '\n'
        out.append(txt)
        changed += 1
    open(path, 'w', encoding='utf-8').write(''.join(out).rstrip('\n') + '\n')
    print('Entrenadores rehechos:', changed)

    # límite de nivel
    cp = os.path.join(root, 'include/config/caps.h')
    c = open(cp, encoding='utf-8').read()
    c = re.sub(r'(#define B_EXP_CAP_TYPE\s+)\S+', r'\1EXP_CAP_HARD', c)
    c = re.sub(r'(#define B_LEVEL_CAP_TYPE\s+)\S+', r'\1LEVEL_CAP_FLAG_LIST', c)
    c = re.sub(r'(#define B_RARE_CANDY_CAP\s+)\S+', r'\1TRUE', c)
    open(cp, 'w', encoding='utf-8').write(c)
    print('Límite de nivel activado (15/19/24/29/31/33/42/46/58).')

if __name__ == '__main__':
    main()
