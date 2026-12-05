# Pokémon Esmeralda Completa (Gen 1–9 + dificultad estilo Run & Bun)

## Cómo conseguir el juego sin instalar nada (unos 15 minutos)

GitHub compila el juego gratis en la nube, dentro de tu propia cuenta. Tú solo descargas el `.gba`.

1. **Crea una cuenta** gratis en https://github.com (si ya tienes una, sáltate este paso).
2. Arriba a la derecha pulsa **+** → **New repository**.
   Ponle de nombre `esmeralda-completa`, marca **Private** y pulsa **Create repository**.
3. En la página que aparece, pulsa el enlace **"uploading an existing file"**.
4. Descomprime `esmeralda_completa.zip`, entra en la carpeta `esmeralda_completa` y
   **arrastra todo lo que hay dentro** (las carpetas `.github` y `scripts` y los archivos)
   a la ventana del navegador. Pulsa **Commit changes**.
   > Es importante que la carpeta `.github` también se suba: es la que da la orden de compilar.
5. Ve a la pestaña **Actions**. Verás "Compilar juego" en marcha (si te pide activarlo, pulsa el
   botón verde). Tarda unos 10 minutos.
6. Cuando salga el **✓ verde**, entra en esa ejecución, baja hasta **Artifacts** y pulsa
   **Pokemon-Esmeralda-Completa**. Se descarga un .zip con:
   - `Pokemon Esmeralda Completa.gba` → el juego
   - `donde_encontrar.csv` → dónde sale cada Pokémon (ábrelo con Excel)
7. Abre el `.gba` con cualquier emulador de GBA (en PC recomiendo **mGBA**).

Si algo sale con ✗ roja, abre la ejecución, copia el texto del error y pásamelo.

---

## Qué tiene el juego

**Pokédex completa**
- Los 1025 Pokémon se pueden conseguir: las formas base salen en estado salvaje y el resto evolucionando.
- Cada zona tiene sus tipos (Fantasma en Monte Pírico, Eléctrico en Nueva Malvalona, Fuego en
  Camino Ígneo, peces con caña, etc.). Los Pokémon más fuertes salen en las zonas avanzadas.
- Legendarios, singulares, ultraentes y paradoja: en los huecos más raros (1–5 %) de las zonas
  del final del juego, a nivel 45–50.
- **DexNav** en el menú START desde que recibes la Pokédex.
- **Objetos evolutivos** a la venta en la 2.ª planta del Centro Comercial de Ciudad Calagua
  (el dependiente de la izquierda). El **Cordón Unión** evoluciona a los que normalmente lo
  hacen por intercambio.

**Dificultad**
- **Límite de nivel por medalla.** Al llegar al límite tus Pokémon dejan de ganar experiencia,
  y los Caramelos Raros tampoco sirven para pasarlo:

  | Antes de... | Límite |
  |---|---|
  | Medalla 1 (Petra) | 15 |
  | Medalla 2 (Marcial) | 19 |
  | Medalla 3 (Erico) | 24 |
  | Medalla 4 (Candela) | 29 |
  | Medalla 5 (Norman) | 31 |
  | Medalla 6 (Alana) | 33 |
  | Medalla 7 (Vito y Leti) | 42 |
  | Medalla 8 (Plubio) | 46 |
  | Liga Pokémon | 58 |

- **Todos los entrenadores tienen equipos nuevos** con Pokémon de la Gen 1 a la 9, del mismo
  tipo que usaban, evolucionados según su nivel y con movimientos elegidos con criterio.
  Todos sus Pokémon tienen IVs perfectos.
- **IA inteligente** para todos los entrenadores. Los jefes además predicen tus cambios y ataques.
- **Líderes, Alto Mando, Campeón, rivales y jefes de Magma/Aqua** llevan equipos más grandes
  (3 en el 1.er gimnasio, hasta 6 al final) con sets competitivos: objeto (Baya Aranja, Baya
  Zidra, Mineral Evolutivo, Restos, Vidasfera, Banda Focus, objetos Elección…), mejor habilidad,
  naturaleza adecuada, EVs y MTs. Siguen usando su Pokémon emblema (Nosepass, Makuhita,
  Manectric, Torkoal, Slaking, Altaria, Milotic…).

**No cambia:** la historia, los mapas y los iniciales (Treecko, Torchic, Mudkip).

---

## Alternativa: compilar en tu PC (Windows con WSL)

Si prefieres no usar GitHub:
```
wsl --install -d Ubuntu          (en PowerShell como administrador; luego reinicia)
sudo apt update
sudo apt install build-essential binutils-arm-none-eabi gcc-arm-none-eabi libnewlib-arm-none-eabi git libpng-dev python3 unzip
git clone https://github.com/rh-hideout/pokeemerald-expansion
cd pokeemerald-expansion
git checkout 5591baff84eb961bd57d77476b7971b8df0a57f3
unzip /mnt/c/Users/TU_USUARIO/Downloads/esmeralda_completa.zip -d ..
bash ../esmeralda_completa/instalar.sh
explorer.exe .
```
