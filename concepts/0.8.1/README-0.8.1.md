# Borikén 0.8.1 (build 13) — arte splash Kukú

Solo arte. No se tocó código Swift, no se subió nada a GitHub y **no se integró
nada en `Assets.xcassets`** (la integración la hace el frente de escenas: el
pipeline del proyecto inyecta assets desde `assets-b64/` + `AssetsBase64/`, así
que copiar solo a `.imageset` dejaría el asset a medias).

Referencia aprobada por William: splash del coquí (Vankonig Studios piedra y
oro, Kukú marrón dorado barriga crema ojos ámbar **sin collar** sobre la
piedra, selva nocturna, cucubanos). El splash del corazón cayendo queda fuera.
En vez de palabras escritas, Kukú brinca, cae en la piedra y hace "co-quí" dos
veces **audible** (sonido `coqui.wav`, lo pone la escena). Ningún asset lleva
texto "co-quí" ni globo de diálogo. Splash saltable tocando (escena).

## Inventario exacto (archivos finales)

| Archivo | Dimensiones | Modo | Peso | Uso |
|---|---|---|---|---|
| `splash-fondo.png` | 1170×2532 | RGB | 3,771,287 B | Fondo completo: selva nocturna, logo VANKONIG STUDIOS piedra/oro, piedra tallada vacía. **Sin Kukú pintado, sin globo, sin texto extra.** |
| `kuku-splash-brinca.png` | 880×639 | RGBA | 479,762 B | Kukú en el aire brincando hacia la piedra, patas delanteras hacia abajo, boca cerrada. Sin collar/amuleto. |
| `kuku-splash-aterriza.png` | 880×717 | RGBA | 685,393 B | Kukú aterrizado sentado de frente mirando a la cámara (saludo), patas delanteras plantadas. Sin collar/amuleto. |
| `flecha-piedra-izquierda.png` | 384×384 | RGBA | 138,953 B | Botón `<` del Bestiary: medallón piedra monumental + chevron oro. |
| `flecha-piedra-derecha.png` | 384×384 | RGBA | 139,060 B | Botón `>` del Bestiary, espejo de la izquierda. |
| `splash-sol-guardado.webp` | 1152×2048 | RGB | 422,738 B | **NO se usa en este build.** Segundo favorito de William, guardado listo por si lo pide. Copia byte a byte del original. |

Apoyo (no van al bundle): `preview-081-splash.png` (1194×844, composición de
3 tiempos), `check-081-sprites-oscuro.png` (halo sobre oscuro),
`check-081-flechas.png`, `procesar_081.py` (reproducible), `_raw/` (fuentes
generadas 1152×2048 fondo y 1024×1024 sprites sobre magenta).

La piedra donde aterriza **va integrada en el fondo** (superficie vacía y
limpia), no como sprite separado: así Kukú animado encima no pelea con bordes
de recorte y la sombra de contacto la puede dibujar la escena.

## Cómo se compone la animación (para la escena)

- Fondo a pantalla completa (1170×2532 ya es proporción iPhone; no recorta el
  logo). Ancla de aterrizaje sobre la piedra: **x = 0.500, y = 0.639** del
  fondo (centro de la superficie de la piedra; pies de Kukú ahí, con sombra
  suave de contacto que dibuja la escena).
- Tiempo 1 — brinco: `kuku-splash-brinca` entra en arco (desde fuera a la
  izquierda o desde arriba) hacia el ancla. Ancho sugerido en pantalla
  ≈ 700/1170 del ancho (≈ 0.60 × ancho). Rotación leve siguiendo el arco.
- Tiempo 2 — caída: mismo sprite descendiendo al ancla, squash leve al tocar.
- Tiempo 3 — saludo: cambio a `kuku-splash-aterriza`, ancho ≈ 560/1170
  (≈ 0.48 × ancho; más estrecho que el brinco para que el cuerpo no salte de
  tamaño, porque el sprite de brinco incluye las patas estiradas), pies en el
  ancla (y ≈ 0.651 con el pequeño hundimiento de la preview), mirando a la
  cámara. Ahí suena `coqui.wav` dos veces. Sin texto en pantalla.
- Toque en cualquier momento salta el splash (escena).

La preview `preview-081-splash.png` muestra esos 3 tiempos compuestos con
esas medidas — es una composición de referencia, no una captura del juego.

## Flechas Bestiary

Medallones redondos con la textura real del panel piedra monumental 0.8.0
(menú A), aro oro, chevron oro tallado y rombitos como los del botón piedra.
384×384 = 128 pt @3x; a tamaño de botón (≈48–64 pt) se leen claras. Reemplazan
los `< >` viejos oscuros. No hizo falta generar arte nuevo: salen de la
textura existente, así combinan exacto con el menú.

## Recortes honestos / revisión a ojo (uno por uno)

- Fondo: sin Kukú, sin globo, único texto VANKONIG STUDIOS, sin corazón.
  La fuente era 1152×2048 (9:16); para llegar a 1170×2532 sin recortar el
  logo se extendió arriba (190 px) y abajo (262 px) con espejo oscurecido y
  desenfocado. Abajo se lee como follaje desenfocado en primer plano; arriba
  queda una costura horizontal muy tenue en el cielo/follaje. A tamaño de
  teléfono y con Kukú animado encima no distrae, pero existe.
- `splash-fondo.png` pesa 3.6 MB. Si el frente de escenas quiere aligerar el
  bundle, convertir a JPG calidad ~88 al integrar (el fondo no necesita alfa).
- Sprites: chroma magenta con despill + erosión de borde; sobre fondo oscuro
  (check incluido) no se ve halo magenta ni borde feo. Kukú marrón dorado,
  barriga crema, ojos ámbar grandes, sin collar ni amuleto en ambas poses.
  El de brinco mira hacia la derecha/cámara con boca cerrada (no croa).
- Nombres sugeridos al integrar: `splash-fondo`, `kuku-splash-brinca`,
  `kuku-splash-aterriza`, `flecha-piedra-izquierda`, `flecha-piedra-derecha`
  (registrar también en `assets-b64/` + `AssetsBase64/` según el pipeline).
- `splash-sol-guardado.webp`: guardado, **no usar en 0.8.1**; queda listo si
  William lo pide en un build futuro.
