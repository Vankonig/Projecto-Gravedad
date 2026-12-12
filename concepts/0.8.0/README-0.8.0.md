# Borikén 0.8.0 (build 12) — arte nuevo, menú Opción A piedra monumental

Solo arte. No se tocó código Swift, ni `Assets.xcassets`, ni GitHub.
Hojas fuente generadas en `fuentes/` (croma magenta); proceso reproducible
con `procesar_080.py`. Lámina revisada a ojo: `lamina/lamina-0.8.0.png`.

## 1. Marcos/medallones elementales x5 (`marcos/`)

Anillo de piedra tallada + oro con alfa; el centro es transparente
(verificado: alfa 0 en el centro y en las esquinas).

| Archivo | Juego | Grande | Elemento |
|---|---|---|---|
| `marco-juey.png` | 576x512 | 1152x1024 | piedras y guijarros, vetas de oro |
| `marco-guaba.png` | 576x512 | 1152x1024 | raíces retorcidas y musgo |
| `marco-culebron.png` | 576x512 | 1152x1024 | ramas, hojas y enredaderas |
| `marco-mucaro.png` | 576x512 | 1152x1024 | noche azul-violeta, plumas, luna creciente de oro sin cara, estrellas |
| `marco-sapo.png` | 576x512 | 1152x1024 | lodo húmedo, guijarros de río, hojas mojadas, gotas |

**Composición (decisión):** marco como sprite superpuesto, no medallón
completo, para reutilizar los retratos existentes (`*-sano`, `boss-mira-*`).

- Lienzo 576x512 (juego) / 1152x1024 (grande); apertura alfa Ø300 / Ø600.
- Retrato del animal **debajo, centrado, Ø340 (juego) / Ø680 (grande)**:
  su borde y su anillo fino actual quedan bajo el filo de oro interior.
- En puntos: si el retrato mide D pt de diámetro, el marco mide
  1,694·D x 1,506·D pt. Si se fija el alto del marco en H pt, el retrato
  es 0,664·H. Ojo: el marco es grueso; para el nodo grande actual
  (retrato 68 pt) el marco saldría 115x102 pt. Recomendado: dar al marco
  el alto del nodo y aceptar el retrato algo menor, o subir el nodo ~30%.

## 2. Caona retrato de combate x3 (`caona/`)

Busto circular en medallón de piedra y oro, misma cara/atuendo que
`caona-retrato` actual (diadema tejida con disco de oro, pintura roja y
blanca, aretes de concha, collares en capas, colgante de piedra, plumas).

| Archivo | Juego | Grande | Uso |
|---|---|---|---|
| `caona-normal.png` | 512x512 | 1024x1024 | HUD normal |
| `caona-dolor.png` | 512x512 | 1024x1024 | al recibir golpe (ojos cerrados, mueca, sin sangre) |
| `caona-celebra.png` | 512x512 | 1024x1024 | victoria (sonrisa, puño alzado) |

Revisadas a 160 px (≈80 pt @2x) y 90 px en la lámina: las tres
expresiones se leen.

## 3. Checks verdes (`checks/`)

Procedurales (piedra + oro + remaches), supersample x4. Juego 256x256
(como los `check-*` actuales, se muestran a 16 pt), grande 1024x1024.

| Archivo | Uso |
|---|---|
| `check-verde.png` | completado en Normal/Hard |
| `check-caos.png` | completado en Caos |
| `check-vacio.png` | no completado (surco tallado sin rellenar) |

**Decisión Caos: verde con filo violeta.** El check sigue verde (se lee
«completado» igual que Normal/Hard en la fila de 3 a 16 pt) y el anillo
exterior violeta con resplandor lo distingue, en la línea de los ojos
violetas de Caos. Un check todo violeta se confundía con «no verde = no
completado» a tamaño pequeño.

## 4. Panel y botón piedra monumental (`panel/`)

El código actual dibuja los paneles con `SKShapeNode` (relleno plano +
filo de oro): eso **no** reproduce la piedra tallada con ornamentos de la
Opción A, así que sí hacía falta textura. Generada en blanco, sin texto:

| Archivo | Tamaño | Uso |
|---|---|---|
| `panel-piedra.png` | 768x1321 | panel de menú (proporción 0,581 ≈ 336x578 pt) |
| `boton-piedra.png` | 1024x432 | botón normal |
| `boton-piedra-activo.png` | 1024x432 | botón activo/destacado (oro encendido) |

- Botón: 9-slice con `centerRect` ≈ (0,17, 0,24, 0,66, 0,52); los rombos
  laterales quedan en las columnas de borde.
- Panel: mejor a **proporción fija** (0,581); en 9-slice el rombo
  ornamental superior/inferior se estiraría en horizontal. Si se usa
  9-slice, `centerRect` ≈ (0,14, 0,14, 0,72, 0,72) y aceptar ese estirón
  o taparlo con el título.

## Qué no quedó perfecto

- Las hojas fuente nativas miden ~610-720 px por pieza: los «grande»
  1024/1152 son ampliación suave, no detalle nuevo. El tamaño de juego
  (512/576) sí sale de fuente real.
- Guabá (raíces) y culebrón (ramas) se parecen en marrón; los separan las
  hojas verdes del culebrón y el musgo de la guabá.
- El anillo del múcaro es algo más fino y más azul que los demás (noche);
  consistente en construcción, distinto en tono a propósito.
- Caona lleva un aro de nariz pequeño que no estaba en la descripción
  fijada; se ve en las tres expresiones por igual.
- Los checks son procedurales: a tamaño grande se notan más «vector» que
  el arte pintado de marcos/Caona; a 16 pt leen mejor que una versión
  pintada.
- El marco es grueso: compuesto, el animal ocupa menos que en el medallón
  actual. Hay que decidir tamaño de nodo al integrar (ver §1).
