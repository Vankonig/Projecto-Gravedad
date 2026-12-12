# Borikén 0.8.0 (build 12) — Integración para la escena

Alcance ya hecho (lógica pura, sin tocar `GameScene*.swift`): idioma
ES/EN completo, reseteo único, checks verdes, parámetros de splash,
sonido de botón de piedra y versión. Este documento es el contrato
para la escena: qué llamar, dónde, y qué debe cambiar en cada
pantalla. HP/balance de la 0.7.2 intactos. Bundle
`com.vankonig.proyectogravedad` intacto. `project.yml` ya dice
`MARKETING_VERSION: "0.8.0"`, `CURRENT_PROJECT_VERSION: "12"`.

**Puerta de calidad (igual que la 0.7.0): no se sube el IPA si una
pantalla se ve vieja** — texto en español con English elegido, check
dorado, menú con coquí/retrato de Caona, o primera apertura sin
selector de idioma. Se corrige primero y se vuelve a mirar.

## 1. Arranque: reseteo + idioma, en este orden exacto

En `GameScene.didMove`, ANTES de construir `GameProgress` y antes de
leer ajustes (hoy carga progreso en las líneas ~312-330):

```swift
Reset080.applyIfNeeded()              // una sola vez en la vida de la 0.8.0
let idioma = LanguageStore.current()  // .es mientras no se elija
```

- `Reset080.applyIfNeeded()` borra, solo la primera apertura de la
  0.8.0: nodos/checks Normal/Hard/Caos, fragmentos, Bestiario,
  sombras, Desafío Diario, récord de Mina Libre y su cadena (11
  claves) y la clave de idioma. Conserva sonido, vibración,
  sensibilidad y desbloqueo de Desarrollador. Pone la marca
  `borikenReseteo080`; la segunda apertura no toca nada.
- Guarda el idioma en una propiedad de la escena (`var language:
  GameLanguage`) y úsala en TODAS las pantallas. Nada de textos
  visibles escritos a mano en la escena: todo sale de `L10n.t`.
- Flujo de pantallas: splash → si `LanguageStore.needsChoice()`,
  selector de idioma → título. Saltar el splash con un toque va al
  selector si toca, no directo al título. El splash no lleva texto
  que dependa del idioma (`VANKONIG` + `.splashStudios`).
- Tras el reseteo el progreso cargado es vacío: el mapa abre en el
  tramo 0 con el nodo 1 desbloqueado y brillando
  (`progress.availableNode(inSegment: 0, difficulty: .normal) == 1`).
  Si el nodo 1 no brilla tras actualizar, es bug de integración.

### Selector de idioma (primera apertura)

- Panel contenido como los demás menús (máx. 85% x 70%), fondo
  `fondo-menu-noche`. Título bilingüe fijo: «Elige tu idioma ·
  Choose your language» (`.chooseLanguage` en los dos idiomas, uno
  por línea o con `·`). Dos botones grandes de piedra:
  `btnLangES` con `.languageSpanish` («Español») y `btnLangEN` con
  `.languageEnglish` («English») — cada idioma en su propio nombre,
  siempre. Sin botón de volver: hay que elegir.
- Al tocar: `LanguageStore.save(.es/.en)`, `language =` lo elegido,
  sonido de piedra (§6) y `showTitle()`. El título ya sale en el
  idioma elegido (`.pressStart`).

## 2. API de textos

```swift
L10n.t(.adventure, language)                       // "AVENTURA" / "ADVENTURE"
L10n.t(.dailyCard, language, [regla, "\(nodo)"])   // {0} · Nodo {1}
L10n.t(.fragmentsCount, language, ["\(n)"])
spec.placeName(in: language)     // La Vereda Mojada / The Wet Trail
spec.enemyName(in: language)     // spawn: Sombras… / Shadows of El Quebrantador
spec.mysteryLine(in: language)
spec.freedLine(in: language)
LevelSpec.bossName(level: 1, in: language)
LevelSpec.difficultyName(.chaos, in: language)     // CAOS / CHAOS
reto.ruleText(in: language)
VictoryText.title(in: language)                    // ¡Completado! / Completed!
progress.bestiaryEntry(nivel, in: language)        // dato del animal incluido
BestiaryEntry.sunLine(in: language)
progress.shadowsFreedText(in: language)
progress.segmentShadowsText(seg, in: language)
DeveloperWipe.confirmationText(in: language)
```

- **PRESS START se localiza** (decisión 0.8.0): ES «TOCA PARA
  EMPEZAR», EN «TAP TO START», clave `.pressStart`. En un teléfono
  se toca, no se presiona. Ancho del botón: «TOCA PARA EMPEZAR» a
  23 pt no cabe en los 232 pt actuales; ensancha a ~300 pt o baja
  a 20 pt y comprueba en 390 de ancho.
- Nombres propios sin traducir: Borikén, Caona, Kukú,
  El Quebrantador, Vankonig Studios. Kukú dice «co-quí» en los dos
  idiomas (`.kukuCall`), ningún otro sonido. Los nombres de animal
  de raíz (juey, guabá, culebrón, múcaro, sapo concho, cemí, ceiba)
  se quedan también en English; se traduce todo lo que los rodea.
- La versión de la esquina del título: lee
  `CFBundleShortVersionString` del bundle (dirá 0.8.0) en vez del
  «0.7.2» escrito a mano que hay hoy en `showTitle`.
- El arte `intro-0.7.2` trae el título pintado en español; no se
  toca (arte fuera de alcance). `.gameTitle` existe para texto.

### Las 193 claves (todas en `Localization.swift`)

`.gameTitle`, `.pressStart`, `.splashStudios`, `.kukuCall`,
`.chooseLanguage`, `.languageSpanish`, `.languageEnglish`,
`.languageSetting`, `.adventure`, `.freeMode`, `.bestiary`,
`.settings`, `.dailyChallenge`, `.dailyCard`, `.dailyLockedSuffix`,
`.dailyRuleRapid`, `.dailyRuleDoubleGravity`, `.dailyRuleSlowAttacks`,
`.caonaRole`, `.minaRecord`, `.menuHint`, `.fragmentsCount`,
`.fragmentOf`, `.settingsTitle`, `.soundSetting`,
`.vibrationSetting`, `.sensitivitySetting`, `.yes`, `.no`,
`.sensitivityHigh`, `.sensitivityNormal`, `.deleteProgress`,
`.deleteProgressConfirm`, `.deleteProgressNote`, `.developer`,
`.developerLocked`, `.developerWipe`, `.developerWipeConfirm`,
`.developerWipeNote`, `.developerCodeNote`, `.backToMenu`,
`.bestiaryTitle`, `.bestiaryLockedInfo`, `.sunLine`, `.bestiaryPage`,
`.bestiaryInfo1`, `.bestiaryInfo2`, `.bestiaryInfo3`,
`.bestiaryInfo4`, `.bestiaryInfo5`, `.bestiaryTrick1`,
`.bestiaryTrick2`, `.bestiaryTrick3`, `.bestiaryTrick4`,
`.bestiaryTrick5`, `.bestiaryHint1`, `.bestiaryHint2`,
`.bestiaryHint3`, `.bestiaryHint4`, `.bestiaryHint5`,
`.difficultyNormal`, `.difficultyHard`, `.difficultyChaos`,
`.shadowsOfQuebrantador`, `.nodeSegment`, `.bossSuffix`,
`.chaosUnlockNote`, `.hardUnlockNote`, `.chaosBossNote`,
`.chaosShadowNote`, `.backToMap`, `.backToTitle`, `.adventureTitle`,
`.shadowsFreedSegment`, `.shadowsFreedGlobal`, `.bossFreed`,
`.challengeBoss`, `.bossNeedsShadows`, `.lockedSegmentMessage`,
`.completeShadowsFirst`, `.freePreviousNode`, `.dailyLockedMessage`,
`.completeNormalFirst`, `.completeHardFirst`, `.completedNormal`,
`.completedHard`, `.completedChaos`, `.place1`, `.place2`,
`.place3`, `.place4`, `.place5`, `.enemy1`, `.enemy2`, `.enemy3`,
`.enemy4`, `.enemy5`, `.mystery1`, `.mystery2`, `.mystery3`,
`.mystery4`, `.mystery5`, `.freed1`, `.freed2`, `.freed3`,
`.freed4`, `.freed5`, `.shadowStats`, `.bossStats`, `.startLevel`,
`.mapButton`, `.pauseTitle`, `.resume`, `.restartLevel`, `.restart`,
`.exitToMap`, `.exitToTitle`, `.turnSetting`, `.sensorCentered`,
`.centerSensor`, `.minaFell`, `.points`, `.maxChain`, `.noChains`,
`.newRecord`, `.recordLine`, `.playAgain`, `.titleButton`,
`.victoryTitle`, `.viewInBestiary`, `.nextNode`, `.replayNode`,
`.allFragments`, `.fragmentAlready`, `.nodeFreedLine`,
`.threatBoss`, `.threatShadow`, `.defeatBossTitle`,
`.defeatShadowTitle`, `.defeatBossLine`, `.defeatShadowLine`,
`.retryNow`, `.caonaNoGiveUp`, `.lineLabel`, `.addLineButton`,
`.scoreLine`, `.chainText`, `.levelText`, `.heartsLostOne`,
`.heartsLostMany`, `.shieldPlus`, `.gravityHit`, `.cemiHit`,
`.sunHit`, `.crossLightning`, `.lightning`, `.fiveInLine`,
`.heartBlast`, `.multiplierOnTurn`, `.crystalIntact`,
`.crystalCracked`, `.crystalFractured`, `.crystalShattering`,
`.crystalFree`, `.crystalCracksPhrase`, `.crystalBreakingPhrase`,
`.crystalAlmostPhrase`, `.crystalFreePhrase`, `.hintTurn`,
`.rockHint`, `.tangledHint`, `.muddyHint`, `.rootsAndMudFree`,
`.rootsFree`, `.mudFree`, `.rockOut`, `.mudWarning`,
`.rootsWarning`, `.rootsShort`, `.culebronCoils`, `.mucaroDark`,
`.gravityTurnCW`, `.gravityTurnCCW`, `.gravityReturns`,
`.turnWindow`, `.coilingWarning`, `.incoming`, `.incomingRocks`,
`.incomingRoots`, `.crystalTurnIn`, `.attacksIn`, `.rocksSuffix`,
`.rootsSuffix`.

La prueba automática (`tools/test_080.py`, 68 casos) lee la tabla
real y garantiza: claves del enum = tabla, `{n}` iguales en ES/EN,
y en English no queda español fuera de la lista blanca explícita
(nombres propios + animal de raíz + «Español»/«English» + «co-quí»).

## 3. Checks verdes

Completado = check **verde** en Normal y Hard; Caos se distingue
con check **violeta** (el del cristal de El Quebrantador). Sin
estrellas en ningún texto, en ningún idioma.

```swift
CheckStyle.assetName(done: difficulty:)  // check-verde / check-violeta / check-vacio
CheckStyle.tintRGB(done: difficulty:)    // verde (0.22,0.78,0.38) · violeta (0.62,0.35,0.95) · gris (0.45,0.45,0.50)
progress.checkMark(node:difficulty:)     // (done, "verde"/"violeta")
```

- `checkSprite(done:chaos:size:)` pasa a recibir la dificultad (o
  el nombre de asset ya resuelto) y usa `CheckStyle`. Hoy elige
  `check-dorado`: eso desaparece de la escena.
- `check-verde` es asset nuevo que debe crear arte. Mientras no
  esté en el bundle: tiñe `check-dorado` con el verde exacto
  (`color` + `colorBlendFactor = 1`) — se ve verde, no dorado — y
  si falta todo, respaldo con `tintRGB`. No dejes el dorado «por
  ahora»: es exactamente lo que William pidió cambiar.
- Aplica a: checks pequeños del mapa (3 por nodo), check del botón
  de dificultad, check del nodo grande completado y check GRANDE
  de victoria (verde, o violeta si la victoria fue en Caos; el
  título `.victoryTitle` en verde/violeta a juego, no dorado).
- `.completedNormal/.completedHard/.completedChaos` existen por si
  una pantalla necesita decirlo en texto.

## 4. Splash: corazón más grande y más abajo

Constantes en `SplashHeart` (CombatLogic), coordenadas del jugador:

| Parámetro | Antes (0.7.2) | 0.8.0 |
|---|---|---|
| Corazón | 44 x 49 pt fijo | `0.24 x playerW` (93.6 pt en 390), alto x247/221 |
| Caída desde | `+H/2 + 60` | `startY = +0.58 x playerH` |
| Aterriza en | `y = -90` | `landY = -0.30 x playerH` (-253 en 844) |
| Espera / caída | 0.55 s / 0.9 s | 0.45 s / **1.35 s** easeIn |
| Splash total | 2.0 s | **2.6 s** (toque salta igual) |
| Esquirlas | 30 pt, ±34 x, -18 y, 0.35 s | `0.13 x playerW`, ±52 x, -24 y, 0.4 s |
| Kukú «co-quí» | 0.45 s y 1.0 s | 0.45 s y 1.05 s (`kukuCallSeconds`) |

`SplashHeart.layout(playerW:playerH:)` da las medidas hechas. Sin
salirse, probado en 375x667, 390x844 y 430x932: el borde inferior
del corazón aterrizado y las esquirlas quedan dentro. El nombre
VANKONIG/STUDIOS se queda donde está; el corazón ahora cae por
debajo de él y se parte más abajo.

## 5. Sonido de botón de piedra

`button-stone.wav` ya está en `ProyectoGravedad/Sounds/` (golpe
corto de piedra generado proceduralmente, 0.14 s, 44100 Hz, mono
16-bit, pico 0.50; generador `tools/make_button_stone.py`, b64 y
chunks en su sitio). En los botones de menú, sustituye
`SoundEngine.shared.play("click")` por:

```swift
SoundEngine.shared.play(ButtonStoneSound.resourceName,
                        volume: Float(ButtonStoneSound.volume))  // 0.55
```

«denied», «warning», «coqui» y los sonidos de combate se quedan
como están. Verifica que el wav va DENTRO del IPA (como el icono).

## 6. Qué cambia en cada pantalla

### Menú principal (menú A: sin coquí, sin retrato, sin info de Caona)
- Fuera el sprite de Kukú de la esquina, fuera el retrato de Caona,
  fuera «CAONA» y «La que cose el corazón» (`.caonaRole` queda en
  la tabla por si vuelve, pero el menú A no lo enseña). La fila de
  fragmentos puede quedarse como progreso, sin cabecera de Caona.
- Con la cabecera fuera, sube los 4 botones y la tarjeta del
  Desafío Diario o acorta el panel: nada de hueco vacío arriba.
  Panel contenido como siempre (máx. 85% x 70%), escena visible.
- Textos: `.adventure`, `.freeMode`, `.bestiary`, `.settings`,
  tarjeta `.dailyChallenge` + `.dailyCard` con
  `reto.ruleText(in:)` y `.dailyLockedSuffix` si está bloqueado,
  `.minaRecord` o `.menuHint` abajo.

### Ajustes (con idioma)
- Fila nueva `btnLanguage` con
  `L10n.t(.languageSetting, language, [language.nativeName])`
  («Idioma: Español» / «Language: English»). Al tocar: alterna a
  `language.other`, `LanguageStore.save`, repinta Ajustes entero
  en el idioma nuevo (y refresca `lineLabel`/`btnLine` del HUD).
- El panel crece una fila (470 -> ~518 pt, sigue bajo el techo de
  590). Orden sugerido: Sonido, Vibración, Sensibilidad, Idioma,
  Borrar progreso, Desarrollador, ‹ Menú.
- Textos: `.settingsTitle`, `.soundSetting`, `.vibrationSetting`,
  `.sensitivitySetting` con `.yes/.no`, `.sensitivityHigh`,
  `.sensitivityNormal`; `.deleteProgress`,
  `.deleteProgressConfirm`, `.deleteProgressNote`;
  `.developerLocked`, `.developerWipe`, `.developerWipeConfirm`,
  nota `DeveloperWipe.confirmationText(in:)`; teclado
  `.developer` + `.developerCodeNote`; `.backToMenu`.
- Borrar progreso y borrado de desarrollador: igual que hoy
  (9 y 17 claves). Tras borrado total se vuelve al intro y, en la
  siguiente apertura, se pide idioma otra vez (la marca de reseteo
  también se borra: comportamiento buscado).

### Bestiario
- `progress.bestiaryEntry(nivel, in: language)`: nombre, truco,
  fragmento, pista y **dato del animal** ya localizados. Bloqueado:
  `.bestiaryLockedInfo`. Título `.bestiaryTitle`, página
  `.bestiaryPage`, sol `BestiaryEntry.sunLine(in:)`, fragmentos
  `.fragmentsCount`, volver `.backToMenu`.

### Dificultad y mapa
- Título: jefe `LevelSpec.bossName(level:in:)` o
  `.shadowsOfQuebrantador`; subtítulo `.nodeSegment` +
  `.bossSuffix`; botones `LevelSpec.difficultyName` (+ 🔒 si
  bloqueado) con su check de `CheckStyle`; notas
  `.chaosUnlockNote`, `.hardUnlockNote`, `.chaosBossNote`,
  `.chaosShadowNote`; volver `.backToMap`.
- Mapa: `.adventureTitle`, `progress.shadowsFreedText(in:)`,
  nombres `bossName(level:in:)`,
  `progress.segmentShadowsText(seg, in:)`, `.bossFreed`,
  `.challengeBoss`, `.bossNeedsShadows`, `.backToTitle`, checks
  verdes/violetas. Mensajes flotantes: `.lockedSegmentMessage`,
  `.completeShadowsFirst`, `.freePreviousNode`,
  `.dailyLockedMessage`, `.completeNormalFirst`,
  `.completeHardFirst`.

### Intro de nivel
- `spec.placeName(in:)`, `spec.enemyName(in:)`,
  `spec.mysteryLine(in:)`, estadísticas `.shadowStats` /
  `.bossStats` (con los mismos números de hoy), sello
  `difficultyName`, `.startLevel`, `.mapButton`, línea del sol en
  el nodo 1. Fuera el retrato pequeño de Caona de la esquina
  (menús sin retrato, §6 menú A).

### Pausa, Mina Libre, victoria y derrota
- Pausa: `.pauseTitle`, `.resume`, `.restartLevel`/`.restart`,
  `.exitToMap`/`.exitToTitle`, `.turnSetting`, `.soundSetting`,
  `.vibrationSetting`, `.sensorCentered`/`.centerSensor`,
  `.fragmentsCount`.
- Fin de la Mina: `.minaFell`, `.points`, `.maxChain`/`.noChains`,
  `.newRecord`/`.recordLine`, `.playAgain`, `.titleButton`.
- Victoria: `VictoryText.title(in:)` + check grande verde/violeta,
  `spec.freedLine(in:)`, `.allFragments`/`.fragmentOf`/
  `.fragmentAlready`/`.nodeFreedLine`, `.threatBoss`/`.threatShadow`,
  `.viewInBestiary`/`.nextNode`, `.mapButton`, `.replayNode`.
- Derrota: `.defeatBossTitle`/`.defeatShadowTitle`,
  `.defeatBossLine` (con `spec.placeName(in:)`) /
  `.defeatShadowLine`, `.retryNow`, `.mapButton`,
  `.caonaNoGiveUp`. Fuera el sprite de Kukú de la derrota (menú A).

### HUD y combate (textos flotantes incluidos)
- `lineLabel` = `.lineLabel`, `btnLine` = `.addLineButton`,
  marcador `.scoreLine`, `.chainText`, `.levelText`.
- Estado del enemigo: `.turnWindow`, `.coilingWarning`,
  `.incoming` / `.incomingRocks` / `.incomingRoots`,
  `.crystalTurnIn`, `.attacksIn` + `.rocksSuffix`/`.rootsSuffix`.
  Nombre del enemigo: `spec.enemyName(in:)` (+ ×vivas igual).
- Cristal: etapas `.crystalIntact/.crystalCracked/
  .crystalFractured/.crystalShattering/.crystalFree` y frases
  `.crystalCracksPhrase/.crystalBreakingPhrase/
  .crystalAlmostPhrase/.crystalFreePhrase`.
- Flotantes: `.gravityHit`, `.cemiHit`, `.sunHit`, `.shieldPlus`,
  `.crossLightning`/`.lightning`, `.fiveInLine`, `.heartBlast`,
  `.multiplierOnTurn`, `.heartsLostOne`/`.heartsLostMany`,
  `.rootsAndMudFree`/`.rootsFree`/`.mudFree`, `.rockOut`,
  `.mudWarning`, `.rootsWarning`/`.rootsShort`, `.culebronCoils`,
  `.mucaroDark`, `.gravityTurnCW`/`.gravityTurnCCW`,
  `.gravityReturns`, pista `.hintTurn`, ayudas `.rockHint`/
  `.tangledHint`/`.muddyHint`.

### Caona reacciona en combate (dolor y celebración)
Caona sale de los menús y vive en el combate: retrato pequeño en
la tarjeta del jugador (junto a corazones/escudo), siempre visible
en combate y en Mina Libre, sin texto.
- **Dolor**: cuando el jugador pierde corazones de verdad
  (`hpLost > 0` en el ataque del jefe o gemas expulsadas que
  cobran): el retrato se sacude (desplazamiento corto ±4 pt,
  0.18 s), destello rojizo y encoge un pelo (escala 0.92 y
  vuelve). Si el escudo absorbe todo, no hay dolor: nada.
- **Celebra**: cadena x2 o más, el cristal cambia de etapa, o
  victoria: saltito (sube 8 pt y vuelve, 0.3 s) con destello
  dorado. En victoria se queda celebrando junto al check verde.
- Sin diálogo nuevo y sin sonido nuevo: es gesto, no novela. No
  bloquea input ni retrasa cascadas (acciones en el nodo, como el
  resto de efectos).

## 7. Verificación antes de entregar el IPA

1. Actualizar sobre la 0.7.2 con progreso: primera apertura borra
   progreso y récord, pide idioma, nodo 1 brillando; segunda
   apertura no borra lo nuevo. Ajustes conservados (sonido,
   vibración, sensibilidad).
2. English de principio a fin: splash, selector, título, menú,
   mapa, dificultad, intro, combate, pausa, victoria, derrota,
   Bestiario con dato, Ajustes, Desafío Diario. Cero español fuera
   de nombres propios. Cambiar a Español en Ajustes repinta todo.
3. Checks verdes en mapa/dificultad/victoria; Caos violeta.
4. Splash: corazón grande cayendo hasta abajo sin salirse, 2.6 s,
   «co-quí» dos veces, toque salta (al selector si toca idioma).
5. Botones de menú con sonido de piedra discreto; `button-stone.wav`
   y el icono dentro del IPA.
6. Smoke test en simulador: arranca, elige idioma, primer combate
   jugable hasta el final. Versión 0.8.0 build 12 en la esquina.
