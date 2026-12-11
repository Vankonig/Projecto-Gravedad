# Borikén: El Corazón Roto — Arte 0.5.0 — Inventario

Carpeta: `~/workspace/game-development/proyecto-gravedad/concepts/0.5.0/`
Fecha: 2026-12-11. Nada subido a GitHub, no se tocó código. El icono de la 0.4.1 no se tocó.
Estilo: piedra tallada moderna (0.3.0/0.4.0). Patrones geométricos originales (rombos/espirales). Sin soles, sin caras tipo petroglifo, sin símbolos sagrados reales. Nombres: CAONA, KUKÚ, EL QUEBRANTADOR.

## Arte final 2026-12-11 (build 7, elecciones de William)

- **caona-retrato.png, kuku.png, kuku-salta.png REEMPLAZADOS** por el arte final taíno/marrón elegido por William (ver "Origen" abajo). Los 3 PNG finales se inspeccionaron a ojo: sin soles con cara, sin colgantes con cara, sin collar en Kukú. Los `.b64` y los chunks se regeneraron con `tools/make_assets_b64.py`; decode simulado como CI: 68/68 assets, sin chunks huérfanos (ver NOTAS-0.5.0.md, addendum).
- **intro-0.5.png SIN CAMBIO**: no muestra cara (Caona de espaldas, sin rostro visible) y el código la usa solo como fondo de título. Queda una incoherencia menor conocida: la ranita junto a Caona en la rama sigue siendo VERDE y diminuta (~13 pt en pantalla); no se regeneró toda la intro por una rana de 13 pt — si William lo pide, se recolorea esa zona o se regenera la intro.
- **caona-accion.png NO EXISTE (a propósito)**: ningún código referencia `caona-accion`; crear el asset sería un huérfano que CI decodificaría sin uso. La V2 elegida por William queda como fuente documentada en `concepts/media-generation-use-the-first-image-as-the-out-0-3c033154-11ee-4604-8886-50305aa5f48b.webp`. OJO si se usa algún día: en la V2 flotan piedras talladas CON CARA — habría que limpiarlas a rombos lisos antes de embarcarla.
- **«co-quí», no «croa»**: los 4 «croa» (2 comentarios en `GameSceneMenus.swift`, `README.md`, `NOTAS-0.5.0.md`) pasaron a «Kukú dice «co-quí» dos veces». `coqui.wav` NO se tocó: su envolvente (1,5 s, dos ráfagas ~0,05–0,15 s y ~0,25–0,55 s) es compatible con dos notas, pero el timbre no se puede verificar desde el WAV; si suena a croak genérico, hay que regrabarlo/sustituirlo — no se inventó un WAV nuevo.

## Archivos

| Archivo | Dimensiones | Alfa | Uso |
|---|---|---|---|
| `intro-0.5.png` | 1170×2532 | no | Fondo de intro/title. Caona de espaldas + Kukú mirando el corazón del juego sobre El Yunque, islas flotantes. Cielo superior despejado para el título, zona baja oscura despejada para PRESS START y menú. |
| `caona-retrato.png` | 760×760 | sí (esquinas) | Retrato FINAL de Caona taína (V3): cabeza/hombros, diadema tejida con disco de oro liso, pintura roja/blanca, aretes de concha, collares de conchas y cuentas, colgante de piedra en rombo liso, top de paja tejida; medallón circular de piedra oscura + filete dorado + 8 rombitos. Legible a ~90 pt. |
| `kuku.png` | 899×750 | sí | Kukú FINAL marrón 3: coquí dorado-marrón, barriga crema, ojos ámbar grandes, sobre hoja, saludando, SIN collar ni medallón ni nada en el cuello. Guía/diálogos. Legible a ~60 pt. |
| `kuku-salta.png` | 969×805 | sí | Kukú FINAL marrón en pose de salto, misma paleta, SIN collar. Animación de salto/celebración y pista en pelea. |
| `quebrantador-sombra.png` | 997×1481 | sí | Silueta del Quebrantador: piedra negra, cristales violeta, ojos dorados. Intro, mapa, victoria. |
| `splash-vankonig.png` | 1170×2532 | no | Fondo de splash: piedra oscura tallada con marco de rombos/espirales, centro despejado para el logo VANKONIG STUDIOS en oro (el logo lo pone el código). |
| `fragmento-corazon.png` | 221×247 | sí | Esquirla del corazón del juego (cuarzo crema, grieta dorada, rombo concéntrico, conchitas). Animación de liberación y contador del mapa. |
| `hard-marco.png` | 1024×1024 | sí | Overlay violeta para tarjetas de nivel Hard y retratos enemigos en Hard: viñeta + filete violeta + 4 amatistas en las esquinas, centro transparente. |
| `hard-cristal.png` | 720×720 | sí | Cristal poseído grande (amatista del juego ampliada ×3 con brillo violeta). Retratos enemigos en Hard / sello Hard. |
| `bestiario-juey.png` | 512×512 | sí | Juey (cangrejo) con cristales violeta, medallón piedra+oro. Reutilizado del arte existente. |
| `bestiario-guaba.png` | 512×512 | sí | Guabá con cristal violeta, medallón piedra+oro. Reutilizado del arte existente. |
| `bestiario-culebron.png` | 512×512 | sí | Culebrón con cristales violeta, medallón piedra+oro. Reutilizado del arte existente. |
| `preview-050-arte.png` | 1560×2640 | no | Lámina de contacto con los 12 assets etiquetados. |

Los generados intermedios (webp) y sus JSON de prompt están en `_raw/`.

## Origen de cada asset y qué se limpió/cambió

- **intro-0.5.png** — Sin cambio en el arte final (ver arriba): Caona de espaldas sin rostro; composición original intacta. Origen previo: edición del concepto `media-generation-vertical-iphone-game-title-scr-0-6f6a1dfe-da69-4414-9de6-c4f49194951a.webp`; corazón rosa/violeta sustituido por EL corazón del juego (`heart.png`): cuarzo crema pulido, grieta dorada, rombo concéntrico, conchitas.
- **caona-retrato.png (FINAL)** — Edición con el modelo de imágenes de la V3 elegida por William (`concepts/media-generation-use-the-first-image-as-the-out-0-b2892bc1-7568-4d0d-ad72-05fede82bfaa.webp`, cuerpo completo con Kukú): retrato cabeza/hombros, misma cara/look, fondo oscuro liso. **Limpieza**: el disco de la diadema en la V3 es un sol con cara → disco de oro LISO, sin cara ni rayos; el colgante de piedra con cara de la V3 → rombo de piedra LISO, sin cara ni tallado; solo rombos/líneas geométricas. La rana verde del hombro de la V3 NO aparece (fuera de encuadre). Medallón recompuesto en PIL igual que el anterior (piedra oscura + filete dorado + 8 rombitos, 760×760, alfa en esquinas). Intermedio en `concepts/0.5.0/_gen/media-generation-edit-the-first-image-into-a-sq-0-660d4056-a977-4eae-ab4d-69d7a54c4958.webp`. La V2 de acción (`...-out-0-3c033154-...webp`) se usó solo como referencia de look; NO se embarcó como asset (sin uso en código; sus piedras flotantes con cara quedarían pendientes de limpiar).
- **kuku.png / kuku-salta.png (FINAL)** — Generación nueva con el modelo de imágenes desde Kukú marrón 3 (`concepts/media-generation-use-the-first-image-as-the-pos-0-da3bcf0b-3463-4282-b3c3-15fc222d3a93.webp`): mismo coquí dorado-marrón, barriga crema, ojos ámbar grandes; `kuku.png` sentado sobre hoja saludando, `kuku-salta.png` en salto con las 4 patas extendidas. **Limpieza**: SIN collar, SIN medallón, SIN amuleto, cuello desnudo en ambas (el arte viejo era verde con medallón de espiral). Fondo blanco eliminado por chroma-key en PIL (umbral ajustado; segundo pase para quitar el velo blanco bajo la hoja), bordes suavizados, recorte al contenido y lienzo 899×750 / 969×805 con alfa. Intermedios en `concepts/0.5.0/_gen/` (2 webp + sus JSON).
- **quebrantador-sombra.png** — Generación nueva sobre fondo verde puro (el concepto de villano `media-generation-vertical-iphone-game-villain-c-0-c89f80af-54d1-4c1e-ba07-bd2e0a7c8c82.webp` sirvió de referencia: piedra negra + amatistas + ojos dorados; NO se reutilizaron sus animales poseídos). Chroma-key verde + despill en PIL; ojos dorados intactos, sin franja verde visible.
- **splash-vankonig.png** — Generación nueva: piedra basalto oscura, marco tallado de rombos/espirales, luz dorada superior, centro libre.
- **fragmento-corazon.png** — Recorte directo de `heart.png` (el corazón del juego, `AssetsBase64/heart.png.b64`, 384×384): esquirla con rombo concéntrico, grieta dorada y conchitas. Primera versión descartada por parecer un canto sin forma; la final es una esquirla alargada y puntiaguda.
- **hard-marco.png / hard-cristal.png** — Construidos por código (PIL) a partir de `gem4.png` (amatista del juego). Alternativa por código: teñir el retrato enemigo con tinte violeta (multiply ~#7A2BD8) y escalar el cristal ×1.15–×1.3; el overlay ya hace ese trabajo sin tocar el sprite.
- **bestiario-*.png** — Copias directas de `enemy1.png` (juey), `enemy2.png` (guabá), `enemy3.png` (culebrón) de `AssetsBase64/`. Ya eran medallones de piedra+oro con cristales violeta; no se regeneró nada.

## Qué quedó flojo o sin hacer

- **fragmento-corazon.png es el asset más flojo**: es un recorte fiel del corazón del juego, pero a 221×247 es pequeño; a tamaño de contador (~40–60 pt) se leerá bien, pero para una animación de liberación a pantalla completa conviene escalarlo con suavizado o regenerar una esquirla más grande.
- **kuku.png**: queda un velo blanco tenuísimo bajo la punta izquierda de la hoja (resto del chroma-key, 2–3 px); invisible a ~60 pt, no se persiguió más para no comerle los dedos de la pata.
- **intro-0.5.png**: la ranita de la rama sigue verde (ver "Arte final" arriba); el corazón quedó algo más grande y luminoso que en el concepto original; funciona como foco, pero si el título va encima del corazón, conviene bajarlo o reducirlo en código.
- **caona-retrato.png (viejo, sustituido)**: el arte anterior (túnica turquesa/oro, sin pintura taína) queda fuera del juego; no se conserva copia en `concepts/0.5.0/` (el `.b64` viejo se sobrescribió; la fuente original sigue en `concepts/media-generation-vertical-iphone-game-intro-cha-0-bb5781b3-af0a-4894-8bcd-496de849640a.webp`).
- No se hizo variante Hard de los retratos del bestiario como archivos separados: `hard-marco.png` + `hard-cristal.png` cubren ese uso por composición en código.
- El icono de la 0.4.1 no se tocó, como se pidió.
