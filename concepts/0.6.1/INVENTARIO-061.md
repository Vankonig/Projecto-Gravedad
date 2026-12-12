# Borikén: El Corazón Roto — Arte 0.6.1 (build 9) — Inventario

Carpeta: `~/workspace/game-development/proyecto-gravedad/concepts/0.6.1/`
Fecha: 2026-12-11. SOLO arte nuevo. NO se tocó código Swift ni `project.yml`
(la subida de versión la hace otro agente). Nada subido a GitHub (esta
copia ni siquiera es un repo git). Tampoco se crearon entradas en
`Assets.xcassets` ni `.b64`: este trabajo entrega solo los PNG en
`concepts/0.6.1/`; el enganche a xcassets/b64 lo hace el agente de
escenas cuando toque.
Estilo: piedra tallada con acabado moderno (el aprobado por William).
Patrones geométricos ORIGINALES (rombos/triángulos). Sin soles con cara,
sin caras en tallados, sin petroglifos reales. Caona 2/3 y Kukú marrón 3
sin collar NO se tocan — no se generó arte nuevo de Caona ni de Kukú, ni
se tocó el icono.

Scripts reproducibles: `tools/boriken_061_assets.py`
(`python3 tools/boriken_061_assets.py`),
`tools/boriken_061_boss_mira.py`
(`python3 tools/boriken_061_boss_mira.py`) y
`tools/boriken_061_preview.py` (lámina).
Crudos del modelo de imágenes, inspeccionados a ojo, en
`concepts/0.6.1/_raw/` (5 webp + sus JSON de prompt para las 9
primeras piezas; 5 webp de "el boss te mira", sin JSON guardado por
la herramienta).

## Archivos (15 PNG finales)

| Archivo | Dimensiones | Alfa | Bytes | Uso |
|---|---|---|---|---|
| `gema-sol.png` | 192×192 | sí | 83,313 | Gema del Sol para el tablero: disco de piedra con 16 rayos triangulares tallados, dorado y naranja, borde oscuro, SIN cara. Gema mayor 176 px, como gem0–4. A 59 px se distingue de las 5 de siempre por la silueta redonda con puntas y el borde oscuro (ver lámina). |
| `gema-sol-grande.png` | 512×512 | sí | 501,402 | Misma gema grande para Bestiario/tutorial. |
| `fondo-menu-noche.png` | 1170×2532 | no | 3,323,382 | Fondo de menús a pantalla completa: El Yunque de noche, cielo con estrellas, niebla, cucubanos con luz tenue, tronco y ramas de ceiba abajo. Brillo medio 33/255 (tercio superior 36, inferior 21): oscuro pero no negro plano. Zona del título (cielo despejado con brillo de luna) y zona baja oscura y lisa para botones de piedra. SIN texto quemado. El mock de la lámina muestra que «BORIKÉN» en oro se lee bien encima. |
| `check-dorado.png` | 256×256 | sí | 109,427 | Check ✓ dorado en círculo de piedra clara: nodo completado en Normal/Hard. Se lee a 60 px (ver lámina). |
| `check-violeta.png` | 256×256 | sí | 106,317 | Check ✓ violeta en círculo de piedra oscura: nodo completado en Caos. Se lee a 60 px. |
| `check-vacio.png` | 256×256 | sí | 104,946 | Círculo de piedra clara vacío, solo surco tallado: nodo sin completar. A 60 px se lee como disco vacío, distinto de los dos checks. |
| `caos-marca.png` | 512×512 | sí | 442,661 | Remolino violeta/negro con líneas de energía violeta y chispas doradas, para marcar nodos en dificultad Caos. Se eligió remolino (no calavera): a 60 px se lee como espiral violeta. |
| `tinte-caos.png` | 512×512 | sí | 24,442 | Vignette violeta oscuro procedural (PIL, no modelo): centro con alfa 0, bordes/esquinas violeta oscuro (48,12,96) con alfa hasta 175. Overlay reutilizable sobre nodos o pantallas Caos. |
| `liberacion.png` | 1024×1280 | no | 1,908,330 | Momento de liberación, **versión JUEY** (no genérica): el juey sano emerge del cristal violeta que se rompe en fragmentos, con luz dorada saliendo. La genérica no se entregó: el modelo dibujó el juey a la primera y quedó claro y reutilizable como imagen de victoria del boss 1; para los otros 4 bosses harían falta sus versiones (guabá, culebrón, múcaro, sapo) o una genérica aparte. |
| `boss-mira-juey.png` | 512×512 | no (fondo oscuro) | 297,963 | Juey corrupto en sombra: silueta de piedra casi negra con filo violeta, cristales violetas y los dos ojos de los pedúnculos brillando violetas, mirando al espectador. Nodo grande de mapa (boss te mira antes de pelear). |
| `boss-mira-guaba.png` | 512×512 | no (fondo oscuro) | 207,488 | Guabá corrupta en sombra: patas látigo apenas insinuadas, cristal violeta en el lomo y dos ojos violetas brillando. |
| `boss-mira-culebron.png` | 512×512 | no (fondo oscuro) | 256,807 | Culebrón corrupto en sombra: boa enroscada casi negra, escamas con filo violeta, cristales entre las vueltas y ojo violeta brillante (de frente se ve uno grande y el otro asomando al filo de la cabeza). |
| `boss-mira-mucaro.png` | 512×512 | no (fondo oscuro) | 280,684 | Múcaro corrupto en sombra: búho de frente, plumas negras con grietas violetas, collar tallado con cristal violeta y dos ojos violetas enormes brillando. |
| `boss-mira-sapo.png` | 512×512 | no (fondo oscuro) | 252,497 | Sapo Concho corrupto en sombra: sapo de frente, piel rugosa casi negra con filo violeta, collar tallado con cristal violeta y dos ojos violetas enormes brillando. |
| `preview-061-arte.png` | 1560×3120 | no | 2,503,908 | Lámina de contacto con las 14 piezas, revisada a ojo: sol a 59 px junto a gem0–4 y a 177 px, checks a 220 y 60 px, caos a 220 y 60 px, muestra del tinte sobre fondo oscuro, fondo con mock de título «BORIKÉN / El Corazón Roto», liberación, y sección 5 con las 5 boss-mira a 220 y 60 px. |

## Nombres de asset para el código (sin extensión, como los demás)

`gema-sol`, `gema-sol-grande`, `fondo-menu-noche`, `check-dorado`,
`check-violeta`, `check-vacio`, `caos-marca`, `tinte-caos`,
`liberacion`, `boss-mira-juey`, `boss-mira-guaba`,
`boss-mira-culebron`, `boss-mira-mucaro`, `boss-mira-sapo`.

**Enganche sugerido por pieza (el código lo decide; esto es solo el mapa):**
- Tablero: `gema-sol` como un tipo de gema más (192 px, sprite a 0.96
  de celda como gem0–4 y `gema-cemi`; el código la rota con la gravedad
  igual que las demás). `gema-sol-grande` para Bestiario/tutorial.
- Menús: `fondo-menu-noche` como fondo de menús (1170×2532, pantalla
  completa). El código sigue dibujando su propio título encima; no hay
  texto quemado que duplique nada.
- Mapa: `check-dorado` / `check-violeta` / `check-vacio` como sello de
  estado sobre el nodo (256 px, escalar a ~40–60 pt); `caos-marca`
  como marca de nodo Caos (512 px, escalar en código) y `tinte-caos`
  como overlay violeta donde haga falta (centro transparente: no tapa
  el contenido).
- Victoria de boss: `liberacion` como imagen de momento de liberación
  del juey (1024×1280, sin alfa: va a pantalla completa o en tarjeta).
- Mapa (nodos grandes): `boss-mira-*` como nodo de boss sin liberar
  (512 px, fondo oscuro, escalar en código a tamaño de nodo grande):
  el animal en sombra con los ojos violetas brillando es lo que se ve
  antes de pelear; al liberarlo, el nodo pasa a su versión sana
  (`bestiario-*-sano` / `*-sano`). Como el fondo es oscuro y no
  transparente, sobre el verde oscuro del mapa se lee como una losa
  oscura; si en el playtest el borde cuadrado se nota, la perilla es
  un recorte circular o un tinte en código, no regenerar el PNG.

## Decisiones y qué se corrigió

- **El boss te mira, desde el corrupto.** Las 5 boss-mira se editaron
  desde el interior corrupto de cada medallón 0.6.0
  (`concepts/0.6.0/_sanos_src/<animal>-corrupto-interior.png`):
  misma pose y composición, tragadas por la oscuridad, con los dos
  ojos brillando violetas mirando al espectador. Las sanas
  (`bestiario-*-sano.png`) NO se redibujaron ni se tocaron. Sin
  marco circular ni medallón en la versión sombra: composición
  cuadrada completa, fondo oscuro.
- **Fondo oscuro en vez de alfa.** El animal es casi negro, así que
  recortar por luminancia habría borrado la silueta junto con el
  fondo; se embarca RGB con fondo oscuro (como `intro-0.6.png` y
  `liberacion.png`). El borde cuadrado sobre el mapa es la perilla
  del agente de escenas (recorte circular o tinte en código).
- **Sol sin cara, a la primera.** El modelo generó el disco con rayos
  triangulares y motivos geométricos originales, sin cara y sin copiar
  petroglifos reales. Se verificó a ojo en grande, a 177 px y a 59 px
  junto a gem0–4.
- **Checks de una sola lámina.** Los tres discos se generaron juntos
  en una fila y se partieron en tercios por código, así los tres
  comparten piedra, luz y tamaño exactos; el vacío es el mismo disco
  sin check, de modo que los tres estados encajan píxel a píxel.
- **Remolino en vez de calavera.** La calavera de piedra a tamaño de
  nodo corría riesgo de verse infantil o ilegible; el remolino violeta
  se lee a 60 px por la espiral brillante y encaja con el cristal
  violeta del Quebrantador.
- **Tinte procedural, no generado.** El vignette lo dibuja PIL con
  alfa radial: centro 0, esquinas 175. Así no hay rectángulo visible
  ni borde de pegatina, y el agente de escenas puede reescalarlo o
  cambiarle la opacidad en código sin regenerar nada.
- **Liberación con juey.** Se entregó la versión del juey (boss 1)
  porque quedó bien a la primera; la genérica habría dejado un animal
  sin identidad. Queda pendiente decidir si los otros 4 bosses llevan
  su propia versión o una genérica.
- **Lámina rehecha dos veces.** La primera versión solapaba rótulos
  con las miniaturas de 60 px y el pie con la miniatura del fondo; se
  separaron las filas y se amplió la altura hasta quedar limpia
  (1560×2650, revisada a ojo).

## Verificación (corridas reales)

- `python3 tools/boriken_061_assets.py`: 10/10 emitidos.
- `python3 tools/boriken_061_boss_mira.py`: 5/5 emitidos.
- `python3 tools/boriken_061_preview.py`: lámina 1560×3120.
- Auditoría boss-mira (por script): brillo medio 6.3–12.5/255
  (sombra de verdad) y píxeles de brillo violeta en las 5
  (juey 12,321; guaba 3,648; culebrón 1,632; múcaro 3,035;
  sapo 5,044) — los ojos brillan en todas, verificados a ojo en
  grande, a 220 px y a 60 px en la lámina.
- Auditoría de recorte: gema-sol, los 3 checks y caos-marca tienen
  **0 píxeles casi-blancos con alfa** y las 4 esquinas con alfa 0.
- Dimensiones verificadas por script (ver tabla): fondo 1170×2532
  exactos, gema 192/512, checks 256, caos/tinte 512, liberación
  1024×1280, boss-mira 512×512.
- Texto: ningún archivo nuevo de `concepts/0.6.1/` ni de los scripts
  contiene la onomatopeya de rana que William prohibió; Kukú no
  aparece en este trabajo.

## No tocado (verificado)

- Ningún `.swift` fue editado por este trabajo (solo se crearon
  `tools/boriken_061_assets.py` y `tools/boriken_061_preview.py`).
  Los `.swift` de `ProyectoGravedad/` tienen mtimes de 17:39–23:21
  UTC del 2026-12-11, anteriores a esta sesión (00:05–00:07 UTC del
  2026-12-12): trabajo en paralelo de otros agentes, como ya pasó en
  la 0.6.0; no es un cambio mío ni lo revisé.
- `caona-retrato.png`, `kuku.png`, `kuku-salta.png`, `intro-0.5.png`,
  `intro-0.6.png`, `icon-1024.png`, `quebrantador-sombra.png`: no se
  tocaron ni se regeneraron.
- `project.yml` y GitHub: sin tocar, sin subir.

## Qué quedó flojo o pendiente

- **Gema del sol a 59 px:** se distingue bien de gem0–4 por silueta
  y borde oscuro, pero los motivos tallados del centro se pierden a
  ese tamaño (normal: a 59 px solo se lee disco + rayos). A 177 px y
  en grande se ve todo el tallado.
- **Check vacío a 60 px:** se lee como disco vacío, pero sobre el
  fondo verde oscuro del mapa un disco de piedra clara puede llamar
  más la atención que un nodo sin completar debería; si en el playtest
  distrae, la perilla es oscurecerlo en código o usarlo más pequeño.
- **Fondo de menús:** la esquina superior izquierda tiene follaje
  denso que oscurece esa zona; el centro (título) y la parte baja
  (botones) quedan limpios. Si un botón cae arriba a la izquierda,
  conviene moverlo al centro.
- **Liberación solo del juey:** falta decidir (y generar, si se
  quiere) la imagen de liberación de guabá, culebrón, múcaro y sapo,
  o una genérica reutilizable para los 5 bosses.
- **Sin música ni sonidos nuevos.** Solo arte.
- **Boss-mira a 60 px:** múcaro y sapo se leen por los dos ojos
  grandes; juey por ojos + cristales; guabá por el cristal y los
  ojos pequeños; culebrón es el más flojo a 60 px (la cabeza de
  perfil deja un solo ojo grande bien visible). Son para nodos
  GRANDES del mapa, donde a 220 px las 5 se leen bien; a 60 px solo
  queda el destello de los ojos, que es justo el chiste.
- **Boss-mira con borde cuadrado:** al ser fondo oscuro sin alfa, el
  cuadrado puede notarse sobre el verde del mapa; perilla del
  agente de escenas (recorte circular o tinte en código).
- Pendiente fuera de este trabajo: subir versión a 0.6.1 build 9 en
  `project.yml`, enganchar los 14 nombres en el código (xcassets +
  base64, como hizo la 0.6.0), push a GitHub, CI/IPA y playtest en
  iPhone.
