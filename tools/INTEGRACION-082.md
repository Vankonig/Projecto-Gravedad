# Borikén 0.8.2 (build 14) — integración escena/push

Contrato de la lógica pura + localización para escena y push.
Feedback de William (fotos Bestiary/Settings): botón Menu viejo,
letras de abajo en Settings, 2 opciones de borrar (dejar 1),
centralizar todos los menús (títulos SETTINGS/BESTIARY fuera del
recuadro), quitar BORIKÉN del menú principal, splash del sol
dorado con brillo que cruza.

Estado al escribir: lógica/localización/espejos/pruebas hechos
(`test_082.py` 60/60; `auditoria_082.py` secciones 1-2 verdes).
**La escena aún no integra nada de esto**: cada rojo de la
sección 3 de `auditoria_082.py` es un punto exacto de §8. Arte
del splash ya instalado por el agente de arte (`splash-sol`,
concepts/0.8.2/README-0.8.2.md). Sin toolchain iOS aquí:
compilación, smoke test e IPA son de CI/simulador/iPhone.

## 0. Reglas que no se rompen

- Bundle `com.vankonig.proyectogravedad`; versión **0.8.2 build
  14** ya en `project.yml`. **Fallback en escena pendiente**:
  `showTitle` sigue con `?? "0.8.1"` → cambiar a `"0.8.2"`.
- **Progreso e idioma se conservan: NO hay reseteo nuevo.**
  `Reset080` sigue con su marca.
- Menú A piedra monumental, panel contenido máx. 85% x 70%.
- Sin coquí/retrato/info de Caona en menús **ni en el splash**
  (Kukú sigue en el juego; su «co-quí» audible donde ya sonaba).
- Checks verdes; Caos verde con filo violeta. HP/balance 0.7.2 e
  icono intactos. Hit box completo, hundimiento y sonidito de
  piedra de la 0.8.1 intactos.

## 1. Geometría: panel y marco interior (referencia 390x844)

Números en `MenuLogic.swift` (`MenuPanel082`, `MenuCentering082`,
un layout `*082` por pantalla) y espejo `tools/menu_logic_mirror.py`.
La escena aplica estos números tal cual, sin re-inventar:

- Panel visual máx. **331,5 x 590,8** (85% x 70%). La escena pide
  alto de contenido; visual = `min(contenido + 80, 590,8)`.
- Marco tallado: ~40 pt/lado (contenido útil **±124**, botones
  248) y ~52 arriba/abajo. **Marco interior conservador 082:
  64 pt arriba/abajo** (52 + 12 de respiro) y ±124 a los lados.
  - contenido 510 → visual 590 → interior **±231**
  - contenido 500 → visual 580 → interior **±226**
  - contenido 460 → visual 540 → interior **±206**
  - contenido 340 → visual 420 → interior **±146**
- Regla general (`MenuCentering082`): título y contenido dentro
  del marco interior, **x=0**, bloque de la pantalla centrado
  verticalmente en **y=0**. Excepciones que se centran como
  conjunto: cabecera del mapa, fila del sol del Bestiario,
  pareja Mapa/Rejugar de victoria, retrato+corazón de victoria.
- Si un bloque no cabe: se comprime el bloque o crece el panel
  hasta el techo; nunca fuera del marco ni texto bajo mínimos
  (botón ≥16, efectivo ≥15, nota ≥13,5).

## 2. Números exactos por pantalla

Todo en coordenadas del jugador, origen en el centro del panel.

### Menú principal — `MainMenuLayout082`, panel 460 (interior ±206)
- **Sin título BORIKÉN** (quitar el `makeLabel("BORIKÉN")`).
- 5 botones 248x54 a 21 pt, paso 62, centros **124/62/0/-62/-124**
  (Aventura/Modo Libre/Bestiario/Desafío Diario/Ajustes, Diario
  botón normal con candado piedra+oro si bloqueado, como 0.8.1).
- Récord de Mina solo si existe: y=**-178**, 14,5 pt, **sin mover
  los botones** (con o sin récord, bloque idéntico).

### Ajustes — `SettingsLayout082`, panel 510 (interior ±231)
- Título AJUSTES/SETTINGS 32 pt en y=**173** (dentro del marco).
- **6 botones** 248x48, paso 56, centros
  **112/56/0/-56/-112/-168**: Sonido, Vibración, Sensibilidad,
  Idioma, Desarrollador, Menú. Bloque [192,-192] centrado.
- **Sin nota inferior** (quitar el `makeLabel` de abajo) y **sin
  borrado normal** (quitar `btnDelete` de la lista).
- Quinto hueco: bloqueado = `btnDevLock` «Desarrollador/Developer»
  + candado dibujado; desbloqueado = `btnDevWipe` «Borrar todo /
  Delete everything» a 17 pt; armado = «¿Seguro? Toca otra vez /
  Sure? Tap again» a **16 pt** (a 17 la estimación Georgia-Bold
  da ~179 pt > 178 útiles de la losa de 248 con rombos; a 16 da
  ~168 y cabe sin encoger — `MenuTextWidth082`).
- Menú = `tx(.backToMenu)` = «Menú/Menu», sin «‹», a 17 pt.
- Teclado de desarrollador (`devCodeMode`): mismo panel; título
  y=210 queda dentro de ±231, no tocar salvo centralizar si se
  quiere (no es parte del feedback).

### Bestiario — `BestiaryLayout082`, panel 510 (interior ±231)
- Título 30 pt en y=**192** (borde 210; el 216 de la 0.8.1 caía
  sobre el tallado). Página y=170.
- Retratos **D=72** (marco ~122x108) en x=**±62**, y=**104**
  (conjunto ±123). Nombre y=28, fragmento y=4, info y=-30,
  truco y=-66, pista y=-94, fila del sol y=-124, fragmentos
  y=-154.
- Fila nav y=**-190**: medallones `flecha-piedra-*` 56 dibujados
  / 64 hit en x=**±94** (borde exterior ±122) y **Menú 128x50 a
  17 pt** en el centro, texto «Menú/Menu» sin «‹».
  - Por qué 128 y no 150 (mínimo de textura): 150/2 + 56 = 131
    > 124, no cabe en la fila ni con hueco cero; medallones de
    44 harían solapar su hit de 64 con el botón. El Menú va en
    losa de piedra dibujada de 128 (como teclas y pareja de
    victoria), piedra monumental igual.

### Pausa — `PauseLayout082`, panel **510** (antes 480)
- Título 34 pt y=**192**; primarios 248x52 a 19 pt en
  **128/70/12**; secundarios 248x44 a 17 pt en
  **-46/-94/-142/-190**. Mismos textos legibles de la 0.8.1.

### Idioma — `LanguageLayout082`, panel 340 (interior ±146)
- Títulos ES/EN 24 pt en y=**91/55**; botones 248x58 a 24 pt en
  y=**-3/-77**. Bloque [106,-106] centrado.

### Dificultad — `DifficultyLayout082`, panel 500 (interior ±226)
- Retrato D=58 y=**176**; título y=116; subtítulo y=90; checks
  y=64; dificultades 248x52 a 20 pt en **18/-42/-102**; nota
  y=-148; **Mapa 160x48 a 17 pt** y=**-198** («Mapa/Map» sin «‹»,
  con textura por pasar de 150).

### Mapa — `MapLayout082`, panel 510 (interior ±231)
- Cabecera y=**204** como conjunto ±124: botón **Título 104x44 a
  16 pt** en x=**-72** (borde -124) y título AVENTURA 24 pt en
  x=**58**. Única pantalla con título fuera de x=0: comparte
  fila con el botón de volver y el conjunto queda centrado.
- Contador de sombras y=**174**. Filas desde y=**160**:
  expandida **186** (antes 198; comprimir su interior 12 pt),
  cerradas 48, hueco 3; total 390, fondo en -230.

### Victoria — `VictoryLayout082`, panel 510
- Título 34 pt y=**196**; check 80 y=140; retrato D=84 y corazón
  y=48; líneas y=-28/-60/-90; primario 248x52 y=-140; pareja
  Mapa/Rejugar **120x48 a 16 pt** en x=**±64**, y=**-194**
  (conjunto ±124 exacto). Sin Caona en la pantalla.

### Derrota — `DefeatLayout082`, panel **510** (antes 470)
- Título 25 pt y=**196**; retrato D=84 y=112; línea y=16;
  OTRA VEZ 248x52 y=-56; Mapa 160x48 y=-120; ánimo y=-176.

### Intro de nivel — `LevelIntroLayout082`, panel 510
- Lugar y=**206**; nombre y=180; retrato D=92 y=102; sello y=18;
  misterio y=-14; sol/tutorial y=-52; números y=-86 (nodo 1) o
  -52; A LIBERARLO 248x54 y=-134; Mapa 150x48 y=-190.

### Fin de Mina Libre — `GameOverLayout082`, panel 340 (±146)
- Título 26 pt y=**119**; puntos 38 pt y=71; cadena y=31; récord
  y=3; Otra vez 248x52 y=-53; Título 248x48 y=-109.

### Desafío Diario
- Sin pantalla propia: botón normal del principal (como 0.8.1).
  Su flujo entra por dificultad/mapa, ya centralizados arriba.

## 3. Un solo borrado

- Queda **solo el de Desarrollador**, doble confirmación dentro
  del botón (§2 Ajustes). Fuera el borrado normal de Ajustes.
- Escena: quitar `btnDelete` de `showSettings`, su `case
  "btnDelete"` en `handleMenuButton`, la nota inferior y la
  variable **`deleteArmed`** (declaración en GameScene y sus
  reseteos). `devWipeArmed` se queda tal cual.
- `GameKeys.normalWipeKeys` **no se borra**: `Reset080` lo usa
  como base de `progressKeys` (9 + récord/cadena = 11). Ya no es
  un borrado de UI; el comentario en lógica ya lo dice.
- `DeveloperWipe.confirmationText(in:)` ahora devuelve el texto
  corto armado (`.developerWipeConfirm`); la nota larga murió
  con la clave `developerWipeNote`.

## 4. Localización: 184 -> 180 claves

- Salen 4: `deleteProgress`, `deleteProgressConfirm`,
  `deleteProgressNote`, `developerWipeNote`.
- Volver sin «‹»: `backToMenu` Menú/Menu, `backToMap` Mapa/Map,
  `backToTitle` Título/Title. Ningún «‹» queda en la tabla.
- `developerWipe` = «Borrar todo»/«Delete everything» (el
  «Desarrollador: borrar todo» no cabía: ~198 pt estimados >
  178 útiles; ya estás dentro de la sección desbloqueada).
- `developerWipeConfirm` = «¿Seguro? Toca otra vez»/«Sure? Tap
  again» (a 16 pt, §2).
- ES/EN completos; barrida «sin español en EN» en test_080.

## 5. Splash sol dorado — `SplashSol` en CombatLogic.swift

- Fondo `splash-sol` (instalado, 1170x2532, pantalla completa
  aspect fill; en iPhone no recorta). Disco del sol en el arte:
  centro (0,503, 0,430 desde arriba), radio 0,178 del ancho;
  con rayos 0,336 (`SplashSol.layout` lo da en puntos, origen
  centro: en 390x844 centro ≈ (1, 59), r disco ≈ 69).
- Línea de tiempo (constantes que consume la escena):
  - fade in **0,25 s**
  - **brillo: `shineStartSeconds` 0,45 + `shineDurationSeconds`
    1,10 = termina 1,55**, UNA pasada de izquierda a derecha
  - quieto hasta **2,35**, fade out **0,35**, total
    **`totalSeconds` 2,70 s**, **saltable tocando**
    (`skippableByTap`) al selector de idioma o al título.
- Banda: entra en `shineFromXFraction` -0,15 y sale en
  `shineToXFraction` 1,15 del ancho (en 390: -253,5 → 253,5),
  ancho `shineWidthFraction` 0,22 del ancho (85,8 pt),
  inclinación `shineAngleDegrees` -18°, pico de alfa
  `shinePeakAlpha` 0,55 a mitad de pasada.
  `SplashSol.shineProgress(atSeconds:)` da 0→1 lineal; alfa
  sugerida = pico · sin(π·progreso). Enmascarar la banda al
  círculo del disco (centro/radio de `layout`) si se quiere el
  brillo solo sobre el sol.
- **Sin Kukú y sin co-quí en el splash**: fuera
  `kuku-splash-brinca/aterriza`, `splash-fondo` y los dos
  `play("coqui")` de `showSplash`. Kukú sigue en el juego.
  Los assets viejos del splash quedan en el bundle (quitarlos
  ahorra ~1,7 MB; decisión aparte, no de este build).

## 6. Pruebas

- `tools/test_082.py`: **60/60** (lógica + localización).
- Actualizadas solo donde la 0.8.2 supersede: test_080/test_081
  (SplashKuku→SplashSol, 180 claves, versión 0.8.2/14),
  auditoria_080/auditoria_081 (splash sol, menú sin título,
  versión), y la confirmación corta en test_logic/auditoria_070.
- `tools/auditoria_082.py`: secciones 1-2 verdes; sección 3 =
  rojos exactos de escena (§8).

## 7. Push / CI / entrega

- Verificar en el IPA: icono, `splash-sol` y sonidos dentro,
  versión 0.8.2/14, decode completo de assets-b64 como CI
  (ojo chunks obsoletos que el push por snapshot no borra).
- Smoke test simulador: arranca, splash sol salta tocando y sin
  tocar dura 2,70 s, primer combate jugable y desbloqueado con
  instalación nueva y con progreso migrado (sin reseteo, idioma
  conservado), Ajustes con un solo borrado y sin nota, títulos
  dentro del marco en Ajustes/Bestiario/pausa.
- Reportar a William en español con números exactos; no prometer
  compilación sin CI verde.

## 8. Pendiente exacto para escena

1. `showMenu`: quitar título BORIKÉN; centros `MainMenuLayout082`
   (124/62/0/-62/-124), récord y=-178.
2. `showSettings`: `SettingsLayout082` (título 173, 6 botones
   112…-168), fuera `btnDelete` y nota inferior; confirmación
   armada a 16 pt.
3. `handleMenuButton` + GameScene: fuera `case "btnDelete"` y
   variable `deleteArmed` (y sus reseteos).
4. `showBestiary`: `BestiaryLayout082` (título 192, retratos
   D=72 x=±62 y=104, fila nav y=-190, Menú 128x50).
5. `showSplash`: `SplashSol` + `splash-sol` + banda de brillo
   (§5); fuera Kukú/co-quí del splash.
6. Resto de pantallas a sus layouts 082: pausa (panel 510),
   idioma, dificultad, mapa (cabecera 204, expandida 186),
   victoria, derrota (panel 510), intro de nivel, fin de Mina.
7. `showTitle`: fallback de versión `?? "0.8.2"`.
