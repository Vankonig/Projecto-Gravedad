# Borikén 0.4.0 — arte: qué cambió, qué no y cómo se integra

Script: `python3 tools/boriken_040_assets.py` (procesado local reproducible;
la generación del icono está documentada en su cabecera). Lámina de
inspección: `preview-040-arte.png`. **Antes de subir a GitHub hay que correr
`python3 tools/make_assets_b64.py`** — el script ya dejó los
`AssetsBase64/*.b64` de lo que cambió/creó, pero `assets-b64/` (lo que el
workflow lee) se regenera desde ahí, y los `Contents.json` nuevos de
`cracks1-3` y `shard1-2` viajan como texto normal.

## 1. Icono nuevo

`AppIcon.appiconset/icon-1024.png` — 1024x1024, RGB **sin alfa**, cuadrado
completo a sangre (sin esquinas redondeadas quemadas ni bordes blancos;
esquinas en teal oscuro de la propia cueva), sin texto. Concepto final en
`concepts/boriken-040-icono-final-coqui-corazon-del-juego.png`, crudos en
`concepts/040-raw/`.

Cómo se hizo: el modelo de imágenes con **ambas** referencias — composición
y coquí del concepto 2 que escogió William, corazón de `heart.png` real —
y una segunda edición quirúrgica porque la primera pasada perdió el rombo
concéntrico bajo la grieta. Local: recorte al 90% (coquí y rombo más
grandes en chiquito), contraste/color/nitidez suaves.

Juicio honesto de parecido: **es el mismo corazón, no un primo**. Cuarzo
crema/dorado pálido pulido, forma regordeta, red de grietas doradas
brillantes, rombo concéntrico anidado al centro con su rombito, rayas
geométricas originales y conchitas incrustadas en sitios parecidos. Fuera
la piedra oscura, los soles con cara y las espirales del concepto. Lo que
difiere, a propósito o por ser arte regenerado y no el sprite pegado:

- En el juego el corazón está **entero** con grietas; en el icono está
  partido en dos mitades apenas separadas con luz oro/violeta saliendo
  (eso es el concepto que William escogió: el coquí aguantándolas).
- El rombo central es algo más grande y alargado que en el sprite, y la
  grieta principal lo parte por la mitad. Se lee mejor en chiquito así.
- Iluminación de cueva dramática: los filos se encienden en naranja más
  que en el sprite, que es más plano. Mismo material, otra luz.

Legibilidad comprobada en la lámina a 180/120/60/40 px reales: a 180 px
(60 pt @3x, el tamaño de la pantalla de inicio) se leen coquí con ojos,
corazón, rombo y grieta; a 60 px quedan corazón crema, grieta encendida y
la mancha marrón del coquí con los ojos; a 40 px, corazón y grieta. El
coquí va en bronce más oscuro que el cuarzo crema para no fundirse.

## 2. Resolución contra el tablero grande — gemas SIN tocar, panel nuevo

Peor caso de la 0.4.0: celda 61 pt @3x = 183 px; el código pinta
gemas/roca a **0.96 de celda = 176 px** y raíces a 1.08 = 198 px
(leído de `GameScene.swift`, no tocado). La fuente real de cada gema se
midió re-segmentando el concepto aprobado con los predicados de
`boriken_030_assets.py`:

| Asset | Lienzo | Fuente real (pieza) | Se pinta (peor caso) | Fuente/pintado | Veredicto |
|---|---|---|---|---|---|
| gem0 hematita | 192 | 152x154 | pieza 161 px | 0.96x | rinde |
| gem1 crisocola | 192 | 131x159 | pieza 167 px | 0.95x | rinde |
| gem2 serpentinita | 192 | 145x154 | pieza 157 px | 0.98x | rinde |
| gem3 guanín | 192 | 152x155 | pieza 165 px | 0.94x | rinde |
| gem4 amatista | 192 | 126x172 | pieza 168 px | 1.02x | rinde |
| rock | 224 | hoja 800 px/celda | 176 px | de sobra | rinde |
| roots | 224 | hoja 800 px/celda | 198 px | de sobra | rinde |
| heart | 384 | hoja 800 px/celda | 104 pt x1.07 @3x = 334 px (título) | 1.15x | rinde |
| spark | 128 | procedural | 12-30 pt = 36-90 px | 1.4x+ | rinde |
| enemy1-3 | 512 | — | 158-168 pt = 474-504 px | ~1.0x | justo, ver nota |
| **panel** | **628x818** | procedural 2x | **1164x1524** | **0.54x** | **rehacer** |

O sea: el lienzo de gema (192) ya es mayor que el sprite más grande que se
va a pintar (176), y el detalle de origen queda entre 0.94x y 1.02x de lo
pintado — como mucho un 6% de estirón en el triángulo, invisible en un
teléfono. Regenerarlas a 256+ habría sido arte nuevo con riesgo real de
deriva de estilo, siluetas y orientación canónica (punta de gota arriba,
vértice del triángulo arriba) a cambio de nada que se vea. **No se tocaron:
mismos archivos, mismos bytes, orientación y sombra centrada intactas.**
En la lámina van a los 176 px exactos del peor caso y se ven nítidas.

Nota retratos: 512 contra 474-504 px en la 0.3.0 ya iba justo. Si la 0.4.0
agranda el retrato más allá de ~170 pt, `enemy1-3` empezarán a suavizarse
y habría que regenerarlos más grandes (no se hizo: no se me dio el tamaño
nuevo del retrato y a 168 pt todavía rinden). Las grietas ya van a 768
para no ser ellas el límite.

**Panel nuevo: 1164x1524** (antes 628x818), mismo diseño procedural de la
0.3.0 redibujado con medidas en pt: diseño 388x508 pt = tablero 6x8 de
celda 60 (360x480) + 28 pt, @3x, marco de piedra de **14 pt** con filetes
de oro, rombos tallados originales, medallones de esquina con gema de cada
color, interior azul marino de losas calladas **sin rejilla de celdas
quemada**. La proporción es 0.764 con celda 58, 60 o 61 (376x492 / 388x508 /
394x516), así que el estirón a `tablero+28` del código no deforma nada en
ningún caso. Dos avisos para quien integre:

- Si el layout nuevo cambia el margen (ya no `+28`, p. ej. `+16` para ganar
  celda), el marco de 14 pt se estirará/encogerá con el panel y parte
  quedará bajo las celdas de los bordes. Dímelo y se redibuja en un minuto
  (`make_panel(frame_pt=...)`).
- Va a color completo, sin paleta de 256: la cuantización se comía las
  gemas de las esquinas (comprobado).

## 3. Grietas de cristal y fragmentos (nuevo)

| Asset | Tamaño | Qué es |
|---|---|---|
| `cracks1` | 768x768 RGBA | 3 grietas desde el borde, medio camino |
| `cracks2` | 768x768 RGBA | las mismas + 3 más, más largas y ramificadas |
| `cracks3` | 768x768 RGBA | red completa encendida + velo violeta en el borde |
| `shard1` | 192x192 RGBA | punta de cristal violeta quebrada, alargada |
| `shard2` | 192x192 RGBA | variante más corta y ancha |

Uso recomendado:

- **Overlay al mismo tamaño y centro que el retrato** (`enemyPortrait`),
  un nodo hijo encima de él (z mayor), sin recortar nada en código: el arte
  ya viene recortado al círculo interior del medallón (r = 0.432 del lado,
  el mismo `r_in` de `medallion()` en la 0.3.0) y transparente fuera.
  Como el retrato respira con escala, que la grieta sea hija del mismo nodo
  que respira o se desalineará un pelo en cada inhalación.
- Umbrales: `cracks1` a ≤75% del fragmento, `cracks2` a ≤50%, `cracks3` a
  ≤25%. La red es **acumulativa y determinista**: las mismas grietas crecen
  y se encienden, no salta un dibujo distinto en cada etapa. Nacen del
  borde hacia adentro y ninguna cruza el centro de frente, así la cara se
  sigue leyendo hasta el final (ver lámina sobre `enemy1`).
- Cada grieta lleva surco oscuro + violeta + núcleo casi blanco: se lee
  sobre animales claros y oscuros sin blend especial. Alfa normal, no
  aditivo (aditivo borraría el surco y se lavaría sobre fondos claros).
- Al cambiar de etapa queda bien un golpe de `shard1/shard2` (6-10
  fragmentos de 14-30 pt saliendo del retrato con rotación, gravedad del
  momento y fade, como las chispas) y la explosión grande al liberar.
  Los shards no tienen sombra con offset: rotan limpios. Punta hacia
  arriba en el arte, por si se quieren orientar según la velocidad.
- Si se quiere pulso en la última etapa, animar el alfa del overlay entre
  0.82 y 1.0 basta; no hace falta un cuarto asset.

## 4. HUD moderno: por código, sin asset

Píldoras y anillos de piedra+oro se ven **mejor por código** que como
textura: escalan a cualquier ancho sin estirar esquinas, el filo queda a
1 px de verdad en @3x y no hay que hacer 9-slice. Colores del panel y los
medallones para que todo sea la misma familia:

- Piedra oscura cálida: base RGB(74,62,51), en UI oscura RGB(26,22,20) a
  RGB(38,32,28) de relleno con alfa ~0.92.
- Oro: RGB(206,164,92); luz RGB(246,216,154); sombra RGB(96,72,34).
- Interior tablero: RGB(36,44,70). Violeta cristal: RGB(168,92,255) con
  núcleo RGB(240,222,255).
- Receta de píldora: `SKShapeNode` redondeado, relleno piedra, borde oro
  1.5 pt, y un segundo borde interior de luz a 2.5 pt con alfa 0.35 solo
  si se quiere el bisel. Sombra: nodo negro difuminado no hay en SpriteKit
  sin efecto; un duplicado negro a alfa 0.35 corrido 2 pt hacia abajo
  cumple (ojo: en el HUD que se reorienta, que el corrimiento vaya en
  coordenadas del jugador, no del aparato).

Solo haría asset si se quiere textura de piedra con grano dentro de las
píldoras grandes; a los tamaños de HUD el grano no se lee y ensucia el
texto. No se hizo.

## Archivos

- Cambiados: `AppIcon.appiconset/icon-1024.png`, `panel.imageset/panel.png`
  (+ sus `.b64`).
- Nuevos: `cracks1/2/3.imageset`, `shard1/2.imageset` (con `Contents.json`
  y `.b64`), `concepts/040-raw/` (2 crudos del icono),
  `concepts/boriken-040-icono-final-coqui-corazon-del-juego.png`,
  `tools/boriken_040_assets.py`, este archivo, `preview-040-arte.png`.
- Intactos: gemas, roca, raíces, corazón, spark, enemigos, fondos, sonidos,
  todo el Swift y el README.
