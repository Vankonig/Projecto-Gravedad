# Borikén: El Corazón Roto — Arte 0.6.0 (build 8) — Inventario

Carpeta: `~/workspace/game-development/proyecto-gravedad/concepts/0.6.0/`
Fecha: 2026-12-11. SOLO arte nuevo. NO se tocó código Swift ni `project.yml`
(sigue en 0.5.0 build 7; la subida de versión la hace otro agente). Nada
subido a GitHub (esta copia ni siquiera es un repo git).
Estilo: piedra tallada con acabado moderno (el aprobado por William).
Patrones geométricos ORIGINALES (rombos/triángulos). Sin soles con cara,
sin caras en tallados, sin petroglifos reales. La piedra cemí se trata con
respeto: piedra sagrada vieja, SIN cara. Caona 2/3 y Kukú marrón 3 sin
collar NO se tocan — verificados intactos (ver "No tocado"). Kukú dice
«co-quí».

Script reproducible: `tools/boriken_060_assets.py`
(`python3 tools/boriken_060_assets.py`, luego
`python3 tools/make_assets_b64.py`). Crudos del modelo de imágenes,
inspeccionados a ojo, en `concepts/0.6.0/_raw/` (6 webp, sin JSON de
prompt guardado por la herramienta).

## Archivos (13 PNG finales)

| Archivo | Dimensiones | Alfa | Bytes | Uso |
|---|---|---|---|---|
| `mucaro-retrato.png` | 760×760 | sí | 916,223 | Retrato grande del Múcaro (búho): piedra oscura, ojos ámbar grandes, vetas violetas, cristal violeta en el pecho, medallón piedra+oro (misma función `medallion` de la 0.3.0 que enemy/bestiario). |
| `mucaro-mapa.png` | 256×256 | sí | 124,491 | Nodo pequeño de mapa: recorte circular limpio + filete de oro fino (sin los 16 rombos del medallón: a 40–60 pt estorbarían). |
| `sapo-retrato.png` | 760×760 | sí | 904,472 | Retrato grande del Sapo Concho: piel rugosa oscura con lodo, ojos ámbar, cristal violeta en el pecho, medallón piedra+oro. |
| `sapo-mapa.png` | 256×256 | sí | 121,491 | Nodo pequeño de mapa, igual que `mucaro-mapa`. |
| `sombra-spawn.png` | 512×512 | sí | 145,663 | Sombra del Quebrantador: humo negro y violeta sin forma, solo dos ojos dorados, sin rostro. Spawns y nodos pequeños del mapa (escalar en código). Sin halo horneado (ver "Decisiones"). |
| `gema-cemi.png` | 192×192 | sí | 56,141 | Gema Cemí para el tablero: piedra de tres puntas (una arriba, dos abajo), oscura con vetas violetas e incrustación dorada, SIN cara. Gema mayor 176 px, como gem0–4. A 59 px se lee distinta a las 5 de siempre por la silueta. |
| `gema-cemi-grande.png` | 512×512 | sí | 329,147 | Misma cemí grande para Bestiario/tutorial. |
| `intro-0.6.png` | 1170×2532 | no | 4,935,837 | Intro nueva: misma escena (Caona de espaldas y Kukú mirando El Yunque al atardecer), SIN corazón y SIN fragmentos de corazón en ninguna parte. Cielo limpio arriba para el título, zona baja oscura para PRESS START. SIN texto quemado. Además arregla lo pendiente de la 0.5.0: Kukú ahora es MARRÓN (dorado-marrón, barriga crema, ojos ámbar, sin collar) y más grande; Caona lleva diadema tejida con disco de oro liso y top de paja (el look final). Los cristales violetas flotantes se quedan: son amatistas, no fragmentos de corazón. |
| `titulo-boriken.png` | 1245×490 | sí | 183,809 | Título aparte, transparente: "BORIKÉN" grande en letras de piedra tallada con filete dorado, "El Corazón Roto" más pequeño debajo en oro, borde geométrico original de rombos y triángulos. Dibujado por código (PIL + DejaVu Serif Bold), no por el modelo de imágenes, para que el texto salga exacto. |
| `corazon-rojo.png` | 192×192 | sí | 48,884 | Corazón rojo de piedra tallada para el HUD (los 10 corazones de Caona): rubí con vetas doradas y rombo de oro al centro. Se lee a 48 px y a 24 px (ver lámina). |
| `corazon-rojo-vacio.png` | 192×192 | sí | 28,000 | Misma silueta, apagada: piedra oscura sin brillo, rombo dorado apenas insinuado. Procedural desde el lleno. |
| `bestiario-mucaro.png` | 512×512 | sí | 451,570 | Medallón del Bestiario para el Múcaro, mismo `medallion` 0.3.0 que `bestiario-juey/guaba/culebron` (acento violeta). |
| `bestiario-sapo.png` | 512×512 | sí | 444,727 | Medallón del Bestiario para el Sapo Concho (acento ámbar/dorado). |
| `preview-060-arte.png` | 1560×3040 | no | 2,969,064 | Lámina de contacto con los 13, revisada a ojo: retratos, medallones, nodos a 60 px, cemí a 177 px junto a gem0–4 y a 59 px, 10 corazones llenos/vacíos a 48 y 24 px, intro + título y mock del título sobre la intro. |

## Rutas exactas para el agente de escenas

Finales (fuente): `concepts/0.6.0/<nombre>.png`.
Copias en el catálogo: `ProyectoGravedad/Assets.xcassets/<nombre>.imageset/<nombre>.png`
+ `Contents.json` (creado donde no existía; los 13 tienen PNG local, a
diferencia de los 12 de la 0.5.0, que solo tienen `Contents.json` y viven
en `concepts/0.5.0/`).
Base64: `AssetsBase64/<nombre>.png.b64` (primera línea = ruta destino).
Chunks: `assets-b64/<nombre>/` — 81 assets en total (68 + 13), cero
huérfanos (ver "Verificación").

Nombres de asset para el código (sin extensión, como los demás):
`mucaro-retrato`, `mucaro-mapa`, `sapo-retrato`, `sapo-mapa`,
`sombra-spawn`, `gema-cemi`, `gema-cemi-grande`, `intro-0.6`,
`titulo-boriken`, `corazon-rojo`, `corazon-rojo-vacio`,
`bestiario-mucaro`, `bestiario-sapo`.

**Enganche del título — decisión para el agente de escenas (leer antes de
tocar `GameSceneMenus.swift`):** `intro-0.6.png` va LIMPIA, sin título
quemado, porque el código actual ya dibuja su propio label `BORIKÉN` de
54 pt en oro encima de la intro (`GameSceneMenus.swift:171`). Hay dos
opciones, nunca las dos a la vez:
- A (recomendada, sin tocar texto): seguir con el label de código sobre
  `intro-0.6` y dejar `titulo-boriken.png` sin usar (o usarlo solo en
  otro sitio, p. ej. Bestiario).
- B: usar `titulo-boriken.png` como sprite (transparente, 1245×490, poner
  a ~330 pt de ancho arriba, como en el mock de la lámina) y QUITAR u
  ocultar el label de código en la intro, o el título saldrá duplicado.
La intro vieja `intro-0.5.png` NO se borra ni se sustituye: el código
sigue referenciándola hasta que el agente de escenas cambie el nombre a
`intro-0.6`.

**Enganche sugerido por pieza (el código lo decide; esto es solo el mapa):**
- Retratos: `mucaro-retrato` / `sapo-retrato` como `enemy1/2/3` y
  `caona-retrato` (tarjeta de enemigo / intro de nivel / victoria).
  Tamaño de referencia: 760 px ≈ 90 pt como Caona.
- Mapa: `mucaro-mapa` / `sapo-mapa` como nodos (256 px, escalar a
  ~40–60 pt); `sombra-spawn` como nodo de spawn pequeño (512 px,
  escalar en código, sin medallón: es humo sin forma).
- Tablero: `gema-cemi` como un tipo de gema más (192 px, sprite a 0.96
  de celda como gem0–4; el código la rota con la gravedad igual que las
  demás). `gema-cemi-grande` para Bestiario/tutorial.
- HUD: `corazon-rojo` / `corazon-rojo-vacio` para la fila de 10
  corazones de Caona (192 px, a 24–48 px por corazón). NO sustituyen a
  `heart.png` (el corazón crema del juego, usado en intro/menú/HUD de
  Corazón y Bestiario): son otro asset, para otra fila.
- Bestiario: `bestiario-mucaro` / `bestiario-sapo` en la misma lista que
  `bestiario-juey/guaba/culebron` (`GameSceneMenus.swift:313`).

## Decisiones y qué se corrigió

- **Sombra sin halo horneado.** Dos intentos de halo violeta detrás del
  humo dejaron borde visible: el radial dejaba ver el rectángulo del
  recorte; el halo por alfa dejaba un contorno de pegatina. Se embarca
  el humo limpio (croma verde + despill, 0 píxeles verdes residuales,
  bordes del lienzo con alfa 0). Si hace falta brillo sobre fondos
  oscuros, que lo ponga el código (tinte/pulso), no el PNG.
- **Cemí sin cara, por partida doble.** El modelo la generó sin cara a
  la primera; se verificó a ojo en grande y a 59 px. La forma de tres
  puntas es la que la distingue: no se le añadió símbolo alguno.
- **Título por código, no por el modelo.** El modelo de imágenes no
  deletrea fiable; "BORIKÉN" con É, el subtítulo y el borde se dibujaron
  en PIL. El mock de la lámina muestra que cae bien sobre la intro.
- **Nodos de mapa sin rombos.** `map_node` es un círculo limpio con
  filete de oro fino, distinto del medallón completo: a 60 px los 16
  rombos del medallón serían ruido.
- **Corazón vacío procedural.** No se generó una segunda imagen: es la
  misma silueta del lleno en piedra oscura. Así lleno/vacío encajan
  píxel a píxel en la fila del HUD.

## Verificación (corridas reales)

- `python3 tools/boriken_060_assets.py`: 13/13 emitidos.
- `python3 tools/make_assets_b64.py`: **81 assets** en `assets-b64/`
  (68 viejos + 13 nuevos).
- Decode simulado como CI: **81/81 `.b64` decodifican byte a byte**
  (69 contra `Assets.xcassets`, 12 de la 0.5.0 contra
  `concepts/0.5.0/`); los 13 nuevos verificados además contra
  `concepts/0.6.0/` y contra `xcassets` (triple igualdad).
- Chunks: cero huérfanos (`assets-b64/` tiene exactamente los 81 dirs
  de los 81 `.b64`). Chunks de datos por asset nuevo: mucaro-retrato
  11, sapo-retrato 11, mucaro-mapa 2, sapo-mapa 2, sombra-spawn 2,
  gema-cemi 1, gema-cemi-grande 4, intro-0.6 55, titulo-boriken 3,
  corazon-rojo 1, corazon-rojo-vacio 1, bestiario-mucaro 6,
  bestiario-sapo 5 (más `chunk-000` con la ruta en cada uno).
- Auditoría de recorte: sombra 0 píxeles verdes residuales; cemí y
  corazón rojo 0 píxeles casi-blancos con alfa; esquinas con alfa 0.
- Texto: ningún archivo nuevo de `concepts/0.6.0/` ni
  `tools/boriken_060_assets.py` contiene la onomatopeya de rana que
  William prohibió (grep, 0 coincidencias); Kukú dice «co-quí».
- Lámina `preview-060-arte.png` revisada a ojo (ver "Qué quedó flojo").

## No tocado (verificado)

- `caona-retrato.png`, `kuku.png`, `kuku-salta.png`, `intro-0.5.png`,
  `icon-1024.png`, `quebrantador-sombra.png`: sus `.b64` siguen siendo
  byte a byte iguales a sus fuentes. Ningún `.swift` fue editado por
  este trabajo (solo se creó `tools/boriken_060_assets.py`).
- OJO: `ProyectoGravedad/BoardLogic.swift` cambió de mtime durante esta
  sesión (22:36 UTC) sin que este trabajo lo tocara — trabajo en
  paralelo de otro agente; no es un cambio mío ni lo revisé.

## Qué quedó flojo o pendiente

- **Sombra a 60 px en el mapa**: se lee sobre todo por los ojos dorados;
  el humo negro sobre el verde oscuro del mapa es discreto. Es lo propio
  de una sombra; si en el playtest se pierde, la perilla es el tinte o
  un pulso en código, no regenerar el PNG.
- **Corazón vacío a 24 px**: se lee como corazón oscuro, pero el rombo
  dorado casi no se distingue a ese tamaño. A 48 px sí se ve. Si el HUD
  usa 24 px, el contraste lleno/vacío sigue funcionando por color.
- **Intro 0.6**: Caona de espaldas ahora lleva el look final taíno, pero
  el resto de la escena es la misma composición de la 0.5.0 (árbol,
  cascada, islas flotantes, cristales). No se tocó `bg_title.jpg`.
- **Sin variante Hard** de los retratos nuevos: como en la 0.5.0, se
  supone que `hard-marco.png` + `hard-cristal.png` cubren ese uso por
  composición en código.
- **No hay `mucaro-accion` / `sapo-accion` ni enemigos `enemy4/5`**: no
  se crearon porque ningún código los referencia; si el agente de
  escenas los quiere, que pida los nombres exactos antes de generarlos
  para no dejar huérfanos.
- **Sin música ni sonidos nuevos.** Solo arte.
- Pendiente fuera de este trabajo: subir versión a 0.6.0 build 8 en
  `project.yml`, enganchar los 13 nombres en el código, push a GitHub,
  CI/IPA y playtest en iPhone.
