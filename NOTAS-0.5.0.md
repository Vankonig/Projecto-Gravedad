# Borikén: El Corazón Roto — Notas de la 0.5.0 (build 7)

Versión 0.5.0, build 7 (`project.yml`: MARKETING_VERSION 0.5.0,
CURRENT_PROJECT_VERSION 7). Código local, sin subir a GitHub, sin tocar
el icono de la 0.4.1, sin compilar en CI. La primera compilación real es
la de GitHub Actions (otro agente hace push/CI/IPA).

## Nombres (decisión de William)

- Heroína: **CAONA** (taíno documentado: oro, la del corazón de guanín).
- Coquí: **KUKÚ**.
- Villano: **EL QUEBRANTADOR**.
- Todo lo que decía Turey / El Quebrador se cambió: código, textos,
  nombres de asset (`caona-retrato.png`, `quebrantador-sombra.png`,
  con sus `.b64` e `.imageset`), inventario de arte y README.

## Qué se hizo, punto por punto

### A. Líneas más rápido + rebalance

- Combate Normal: 7.5/7.0/6.5 → **5.5/5.0/4.5 s** (lateral ×1.5).
  Gracia tras girar 3.5 → **3.0 s**. Mina Libre: 8.0 → **7.0 s** al salir,
  suelo 3.5 → **3.0 s** (mismo −1 s por minuto).
- Modelo `tools/balance_050.py`, 60 partidas por celda, semilla 20261211.
  Jugador medio (piensa 4.6 s, ve el 88%): **juey 50.3 s (60/60),
  guabá 70.3 s (58/60), culebrón 90.2 s (57/60)**. Objetivos ~60/90/120:
  se cumplen por debajo, como en la 0.4.0 a propósito (el bot enumera
  todos los swaps; una mano real virando es más lenta).
- El lento pierde más que en la 0.4.0: juey 46/60, guabá 21/60, culebrón
  18/60, sobre todo por expulsadas (12–18 por partida). Si en la mano se
  siente castigo, la primera perilla es la línea, no el HP. Dormido cae
  en ~50 s en los tres (victorias pasivas raras: 1–4/60).

### B. Giro más fluido

- Transición **0.42 s** (`CombatBalance.turnTransitionSeconds`, entre
  0.35 y 0.5) con easing: HUD rota por el camino corto Y se desliza a su
  sitio (`moveHUD` con la misma duración), panel que respira (×1.015 y
  vuelve), gemas que ya rodaban por arco con aceleración.
- Sensor suavizado: confirmación 0.07/0.13 → **0.10/0.16 s** (normal/alta
  sensibilidad), con el umbral + histéresis + deadzone que ya tenía
  `sensedGravity`.
- La LÓGICA no cambia: el tablero se asienta determinista
  (`snapGemsToLogic`), giros a mitad de cascada encolados en
  `pendingGravity` (el último manda), dos giros seguidos y el viraje del
  culebrón pasan por el mismo camino. Prueba: `tools/test_giro_050.py`
  (9 casos: constantes leídas del Swift + determinismo del espejo).

### C. Menos texto

- Tutoriales de dos párrafos fuera. Cada nivel abre con UNA línea de
  misterio: juey "Algo brilla bajo el agua.", guabá "Las raíces se mueven
  solas.", culebrón "Algo respira dentro de la cueva." La intro enseña
  además solo los números (fragmento, ataque, línea). La pista de 5 s
  sigue. Victoria sin spoilers + una línea corta del Quebrantador.

### D. Hard por nivel

- Desbloqueo: SOLO al completar ESE nivel en Normal. En el mapa, el
  botón HARD muestra 🔒 y "Completa el Normal" hasta entonces; al tocar
  un nivel se elige Normal/Hard en un panel aparte.
- Hard: HP **500/800/1100**, líneas **4.5/4.0/3.5 s**, ataques **+2 cada
  1.5 s menos** (10/12/14 cada 10.5/9.5/9.5 s), rocas 3 / raíces 6 (el
  culebrón Hard tira 1 roca y 2 raíces por ataque, novedad de Hard),
  viraje del culebrón cada **15 s** (era 20), gracia **2.5 s**.
- Progreso separado: `borikenHardLiberados`, estrellas por dificultad.
  Mismo fragmento (no se duplica la historia). Visual violeta
  (`hard-marco` + `hard-cristal` sobre el retrato) + sello "HARD" en la
  intro.
- Modelo Hard (60 por celda): bueno **91/121/134 s** (60/60, 54/60,
  52/60); medio 90/117/135 s (55/60, 19/60, 25/60). Objetivo 120/150/180:
  **no se llega del todo** — la primera subida de HP (290/470/700) dejaba
  al bueno en 54/74/93 s; con 500/800/1100 se acerca, pero subir más
  dejaría al medio por debajo del 30% en Hard 2 y 3. Perilla anotada:
  HP de Hard, a decidir con el playtest de William.

### E. Sugerencias

1. **Fragmentos que se sienten: sí.** Al liberar, el fragmento vuela
   desde el corazón hasta arriba de la pantalla de victoria y se va; la
   fila de 3 fragmentos (llenos/tenues) vive en intro, menú y mapa: el
   corazón se va cosiendo a la vista. Sin texto largo.
2. **Estrellas: sí.** 1–3 por nivel Y dificultad (3: ≥70 de vida y
   ≤ objetivo ×1.15; 2: ≥40 y ≤ objetivo ×1.6; 1: ganar). Objetivos
   Normal 60/90/120 s, Hard 120/150/180 s. Guardadas en
   `borikenEstrellas` (clave "nivel-dificultad"), visibles en el mapa y
   en la victoria. El mejor resultado manda.
3. **Desafío diario: sí, simple.** Rotación por fecha, sin servidor:
   nivel = día del año mod 3 + 1; regla = día del mes mod 3 (líneas ×0.65,
   Golpes ×2, ataques ×1.5 de intervalo). Si el nivel del día está
   bloqueado, no se juega (se dice, no se salta la progresión).
   Completado del día en `borikenDaily` ("yyyy-MM-dd").
4. **Kukú guía silencioso: sí.** En intro, menú y mapa (quieto, con
   saltito ambiental); en pelea salta a la gema de la pista
   (`kuku-salta.png`). Tutorial sin texto. En peligro (tablero alto) no
   hay gesto propio de Kukú: el borde de gravedad ya pulsa en rojo.
5. **Música/ambiente por zona: RECORTADO.** Sin música nueva. El ambiente
   de siempre (`ambience.wav`) sigue igual en los tres niveles. No se
   compuso nada nuevo y no se puso sonido barato. Queda pendiente si
   William quiere música por zona de verdad.

### F. Personajes / splash / intro / menú

- **Caona:** retrato (`caona-retrato.png`) en la tarjeta del jugador del
  menú principal, en la intro de nivel (pequeña) y en la victoria. **No
  está dentro de la tarjeta de combate**: la tarjeta del jugador ya va
  llena (vida, escudo, pausa, ↺, Corazón, multiplicador, ↻) y meter el
  retrato pedía recortar barras. Compromiso documentado, no olvido.
- **Kukú:** visible en intro, menú, mapa y pelea (ver E.4).
- **El Quebrantador:** sombra (`quebrantador-sombra.png`) en intro y
  mapa, y una línea corta en victorias ("En la oscuridad, El
  Quebrantador ríe. Esto no ha terminado."). No es jefe jugable.
- **Splash:** reactivado (`Arranque.splashVankonigActivo = true`) con
  `splash-vankonig.png`: logo VANKONIG STUDIOS en oro que se enciende,
  Kukú dice «co-quí» dos veces, un fragmento cae y se parte en dos esquirlas;
  ~2 s, toque para saltar.
- **Intro:** `intro-0.5.png`, título BORIKÉN — El Corazón Roto en oro,
  PRESS START latiendo; al tocarlo el corazón se ilumina (late) y abre
  el menú. Flujo: splash → intro → PRESS START → menú.
- **Menú:** Aventura (mapa 3 niveles Normal/Hard + estrellas), Modo
  Libre (solo Mina Libre), Desafío Diario, Bestiario, Ajustes (sonido,
  vibración, sensibilidad del giro, borrar progreso con confirmación en
  dos toques; borra liberados/Hard/estrellas/diario, NO el récord de la
  Mina). Contador de fragmentos visible en intro, menú y mapa.
- **Modo Caos: ELIMINADO por decisión de William.** No existe en el
  juego: ni botón, ni "próximamente", ni texto en menús. Modo Libre es
  solo la Mina Libre. La Aventura sigue con swaps solo perpendiculares
  a la gravedad.
- **Bestiario:** 3 medallones (`bestiario-juey/guaba/culebron.png`),
  se llena DESPUÉS de liberar a cada animal (nombre, truco en una línea,
  fragmento). Antes, "???" y "Libera al animal para verlo."

## Archivos tocados

- `project.yml`: 0.5.0, build 7.
- `ProyectoGravedad/CombatLogic.swift`: líneas 5.5/5.0/4.5, gracia
  3.0/2.5, giro 0.42 s, Mina 7.0/3.0, `LevelSpec` con dificultad y
  misterio, `hardSpec`, `starsFor`, `DailyChallenge`, `GameProgress`
  con Hard/estrellas/diario/bestiario.
- `ProyectoGravedad/BoardLogic.swift`: sin cambios de reglas (Caos
  eliminado antes de quedar; el archivo vuelve a su estado 0.4.0).
- `ProyectoGravedad/GameScene.swift`: estados de menú nuevos, progreso
  ampliado al arrancar, giro fluido (0.42 s + respiro del panel),
  sensor con confirmación más larga, nodos Hard.
- `ProyectoGravedad/GameSceneCombat.swift`: `startCombat(level:hard:daily:)`,
  overlay Hard, estrellas/Hard/diario al ganar, intro con dificultad.
- `ProyectoGravedad/GameSceneMenus.swift`: splash nuevo, intro con
  PRESS START, menú principal, Ajustes, Bestiario, selector de
  dificultad, mapa con estrellas, intro de una línea, victoria con
  estrellas/fragmento/Quebrantador, borrar progreso.
- `ProyectoGravedad/GameSceneEffects.swift`: Kukú salta a la pista.
- `tools/combat_logic_mirror.py`, `tools/board_logic_mirror.py`:
  espejos de todo lo anterior.
- `tools/test_logic.py`: sección 15 actualizada (líneas/Mina 0.5.0) +
  sección 19 nueva (Hard, estrellas, diario, misterio, gracia, sin Caos).
- `tools/test_giro_050.py` (nuevo, 9 casos), `tools/balance_050.py`
  (nuevo: Normal + Hard + Mina), `tools/test_orientacion.py`: el test
  del splash ahora exige activo (decisión 0.5.0, no regreso de la 0.3.0).
- `AssetsBase64/` + `assets-b64/` + 12 `.imageset/Contents.json` nuevos:
  12 assets 0.5.0 (68 en total). `tools/make_assets_b64.py` ya corrido.
- `concepts/0.5.0/INVENTARIO-0.5.0.md`: nombres Caona/Quebrantador.
- `README.md`: sección 0.5.0 + nota de assets.

## Pruebas (locales, sin Swift en la máquina)

- `python3 tools/test_logic.py`: **228/228** (209 viejos + 19 nuevos de
  la sección 19; la 0.4.0 tenía 209).
- `python3 tools/test_orientacion.py`: **30/30**.
- `python3 tools/test_giro_050.py`: **9/9**.
- `python3 tools/balance_050.py 60 20261211`: Normal medio 50/70/90 s;
  Hard bueno 91/121/134 s (ver D).
- Decode de assets simulado como el workflow de CI: 68 assets
  reconstruidos, 12 nuevos con PNG íntegro y dimensiones exactas.

## Qué se recortó (honesto)

1. **Modo Caos**: eliminado por decisión de William (no recorte mío).
2. **Música por zona**: sin música nueva; ambiente de siempre.
3. **Retrato de Caona en la tarjeta de combate**: no cabe sin recortar
   barras; está en menú, intro y victoria.
4. **Gesto de Kukú en peligro**: no hay animación propia; el borde de
   gravedad ya avisa en rojo.

## Qué queda pendiente para el build (lo hace otro agente)

1. Push a GitHub (repo privado Vankonig/Projecto-Gravedad).
2. CI: GitHub Actions decodifica `assets-b64/`, genera con XcodeGen y
   compila sin firmar; el IPA sale en `ci-output/`.
3. **Primera compilación real**: no hay toolchain de Swift en esta
   máquina. Si falla, `ci-output/error-log.txt` trae el log. Puntos de
   riesgo conocidos: el `hard ? "hard" : "normal"` dentro de la
   interpolación de `GameProgress.starKey`, el `LevelSpec` con 17 campos
   en sus inits de Hard/diario, y los nodos nuevos del HUD
   (`hardMarcoNode`/`hardCristalNode`).
4. Playtest en iPhone (orden sugerido): splash saltado e intro, menú y
   Ajustes, mapa con Hard bloqueado/desbloqueado, una pelea Normal de
   cada nivel con el ritmo nuevo, una Hard, estrellas, diario, Bestiario
   antes/después de liberar, borrar progreso, giro a mitad de cascada,
   pausa de lado.

## Addendum 2026-12-11 — Arte final + «co-quí» + re-verificación (build 7, sin subir)

### Arte final (elecciones de William)

- `caona-retrato.png` (760×760): retrato nuevo desde la V3 elegida
  (`concepts/media-generation-use-the-first-image-as-the-out-0-b2892bc1-...webp`).
  Disco de la diadema: sol con cara → disco de oro LISO; colgante de
  piedra con cara → rombo LISO; sin soles ni caras en ningún colgante
  (inspeccionado a ojo). Medallón de piedra + filete dorado + 8 rombitos
  recompuesto en PIL, igual que el anterior.
- `kuku.png` (899×750) y `kuku-salta.png` (969×805): Kukú marrón 3
  (`concepts/media-generation-use-the-first-image-as-the-pos-0-da3bcf0b-...webp`),
  dorado-marrón, barriga crema, ojos ámbar, SIN collar/medallón/amuleto
  en ambas; chroma-key blanco en PIL. El arte viejo (verde con medallón)
  queda fuera del juego.
- `caona-accion.png` NO se creó: ningún código lo referencia; la V2
  (`...-out-0-3c033154-...webp`) queda como fuente documentada, con sus
  piedras flotantes con cara pendientes de limpiar si se usa algún día.
- `intro-0.5.png` SIN CAMBIO: Caona de espaldas, sin rostro visible.
  Resta menor: la ranita de la rama sigue verde y diminuta (~13 pt).
- Icono 0.4.1 intacto (`.b64` de AppIcon/icon-1024 sin tocar; mtimes
  19:37/20:16 del 11-dic, anteriores a este trabajo).
- Regenerados los `.b64` de los 3 assets y `assets-b64/` entero con
  `tools/make_assets_b64.py`: 68 assets; decode simulado como CI:
  68/68 decodifican (46 PNG verificados, 22 WAV decodifican bien);
  caona 8 chunks de datos, kuku 8, salta 6; **cero chunks huérfanos**
  (el script reconstruye `assets-b64/` desde cero a partir de los 68
  `.b64`; ningún asset viejo dejó restos). `preview-050-arte.png`
  regenerada con los 12 finales.

### «co-quí», no «croa»

- Cambiados los 4 «croa» del árbol: `GameSceneMenus.swift:58,101`
  (comentarios del splash), `README.md:64`, `NOTAS-0.5.0.md:115` →
  «Kukú dice «co-quí» dos veces». Verificado: ya no queda «croa» ni
  «croak» en ningún `.swift/.md/.py` del proyecto, y nunca estuvo en un
  texto visible al jugador (solo comentarios/docs).
- `coqui.wav` NO se tocó ni se inventó uno nuevo. Es el WAV previo
  (mono 44,1 kHz, 1,5 s): su envolvente muestra dos ráfagas
  (~0,05–0,15 s y ~0,25–0,55 s), compatible con dos notas «co-quí»,
  pero el timbre no se verifica desde el archivo; si en el iPhone suena
  a croak genérico, hay que regrabarlo/sustituirlo.

### Re-verificación (corridas reales, 2026-12-11)

- `python3 tools/test_logic.py`: **228/228**.
- `python3 tools/test_orientacion.py`: **30/30**.
- `python3 tools/test_giro_050.py`: **9/9**.
- `python3 tools/balance_050.py 60 20261211`: Normal medio
  50,3/70,3/90,2 s (60/60, 58/60, 57/60); lento 46/21/18 de 60;
  Hard bueno 90,6/121,4/133,7 s (60/60, 54/60, 52/60), medio
  90,4/116,5/135,1 s (55/60, 19/60, 25/60). Idéntico a lo anotado en
  la sección A/D: nada que corregir, y ningún test exige algo contrario
  a las decisiones de William.
- Confirmado: Modo Caos no existe en ningún texto visible (las 2
  menciones de «Caos» son comentarios que explican su ausencia);
  Caona/Kukú/El Quebrantador en todo; splash activo
  (`Arranque.splashVankonigActivo = true`); `project.yml` 0.5.0 build 7.

### Auditoría de crash (lectura, sin compilar Swift)

Sin `try!`/`as!`/force-unwraps en el juego (solo `fatalError` en los
`required init?(coder:)` de las vistas HUD creadas por código, que
nunca se instancian desde nib: riesgo despreciable). `SoundEngine.play`
y `safeSprite`/`safeTexture` devuelven silencio/fallback si falta un
archivo: un asset ausente no tumba el juego.
- Giro a mitad de cascada: `applyGravity` encola en `pendingGravity`
  si `busy` (`GameScene.swift:1513-1516`); `finishAction` lo drena
  solo con `state == .playing` (`:1485`); `checkCombatEnd` ya pone
  `pendingGravity = nil` (`GameSceneCombat.swift:841`). Sin camino
  que deje un giro colgado ni doble aplicación.
- Hard: `startCombat` guarda `canPlayHard` y `spec` nil
  (`GameSceneCombat.swift:520-527`); `hardSpec`/`spec` con nivel
  inválido → retorno silencioso, no crash. `starKey` es interpolación
  válida (`CombatLogic.swift:717-719`).
- Splash saltado: el avance automático a los 2 s está guardado por
  `state == .splash` (`GameSceneMenus.swift:108-112`); tocar en splash
  va directo a título sin doble transición. La secuencia de sonido
  «co-quí» sigue sonando aunque se salte rápido: solo audio, no crash.
- Intro/menú/Bestiario/selector: `showDifficulty` guarda `spec` nil
  (`:339-341`); `showBestiary` indexa `LevelSpec.all[0..<3]` con
  medallones fijos (`:297-336`); `handleMenuButton` guarda
  `canPlay`/`canPlayHard` antes de cada `startCombat`, y el diario
  bloqueado muestra texto en vez de jugar (`:761-770`). `btnNext`
  replays el nivel 3 con `min(3, …+1)`.
- Riesgos residuales (no crashes probados, a vigilar en el playtest):
  (1) el viraje del culebrón (`startBossTurn` → `applyGravity`,
  `:697-709`) si el tablero sigue `busy` deja el viraje encolado
  mientras `bossWindow` no descuenta (los temporizadores solo corren
  con el tablero quieto): el viraje puede llegar tarde, no romper;
  (2) `didChangeSize` está blindado por `didBuildLayout`
  (`GameScene.swift:346-350`), así que una rotación antes de construir
  el layout no toca nada — verificado, no es riesgo; (3) la primera
  compilación real sigue siendo el punto de riesgo mayor (ver §3 arriba).
