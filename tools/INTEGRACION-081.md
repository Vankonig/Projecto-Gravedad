# Borikén 0.8.1 (build 13) — integración escena/push

Contrato de la lógica pura para escena y push. Estado al escribir:
la escena ya integró casi todo en paralelo (splash Kukú, menú
limpio, hit box por rectángulo, pausa legible, medallones,
candado piedra+oro, hundimiento). Quedan **4 rojos exactos** en
`tools/auditoria_081.py` (40/44) listados en §8. Lógica probada en
`tools/test_081.py` (46/46). Sin toolchain iOS aquí: compilación,
smoke test e IPA son de CI/simulador/iPhone.

## 0. Reglas que no se rompen

- Bundle `com.vankonig.proyectogravedad`; versión 0.8.1 build 13
  ya en `project.yml`.
- **Progreso e idioma de la 0.8.0 se conservan: NO hay reseteo
  nuevo.** `Reset080` sigue con su marca; segunda apertura no
  toca nada (probado en test_081 §7).
- Menú A piedra monumental, panel contenido máx. 85% x 70%.
- Sin coquí/retrato/info de Caona en menús; en el splash sí Kukú.
- Checks verdes; Caos verde con filo violeta (`check-caos`).
- HP/balance 0.7.2 intactos; icono intacto.
- Kukú dice «co-quí» audible, nunca croa y nunca escrito.

## 1. Lógica pura nueva (qué consumir, no re-inventar)

- `ProyectoGravedad/MenuLogic.swift` (sin SpriteKit/UIKit):
  `MenuHitRect`/`MenuHitGeometry` (hit = rectángulo dibujado
  entero, bordes incluidos, mínimo táctil 44x44 simétrico,
  prioridad menor área, rotación por cuartos para las 4
  gravedades), `MenuTextMinimum` (título 25, display 32, botón
  16, pausa 19/17, cuerpo 14,5, nota 13,5, efectivo mínimo 15,
  xScale mínimo 0,80), `MainMenuLayout081`, `PauseLayout081`,
  `BestiaryArrowStyle`, `MenuPressFeedback` (-2 pt, escala 0,94,
  baja 0,05 s, sube 0,14 s, `button-stone` a 0,55).
- Espejo: `tools/menu_logic_mirror.py`. Si un número cambia en el
  Swift, cambia en el espejo y se corre test_081.
- `MenuStyle` expone los mínimos en CGFloat (`minButtonSize`,
  `pausePrimarySize`, `pauseSecondarySize`, `minBodySize`,
  `minNoteSize`) además de `buttonFontMin` 15 / `noteFontMin`
  13,5 / `buttonTextureMinWidth` 150 / texturas de flecha.
- `SplashKuku` en `CombatLogic.swift` (arte concepts/0.8.1):
  ancla x=0,500 y=0,639 desde arriba, brinco 0,60 del ancho,
  aterriza 0,48, espera 0,15 + arco 0,70 = aterriza 0,85,
  «co-quí» audible a **[0,85, 1,80]**, total 2,85 s, saltable
  tocando. Espejo en `combat_logic_mirror.SplashKuku`.
  `SplashHeart` ya no existe en lógica ni espejo.

## 2. Hit box completo (feedback: solo respondía la izquierda)

Causa raíz: `buttonHit` dependía de `nodes(at:)`, que acierta
contra lo dibujado (alfa de la losa 9-slice con rombos
transparentes, esquinas redondas, etiqueta encogida, sombra
desplazada); el contenedor no tenía geometría. Arreglo ya en
escena y auditado: cada botón registra su rectángulo entero
(`registerHit`, mínimo 44) y `buttonHit` convierte el punto a
coordenadas locales y comprueba `abs(x) <= w/2, abs(y) <= h/2`
(centro, derecha y esquinas dentro; fuera del rect, fuera),
ganando el de menor área (nodo sombra dentro de su fila).

Sitio por sitio, verificar que TODO botón registra hit:
`makeButton` (todos los menús + intro TOCA PARA EMPEZAR 300x56 +
+LÍNEA del HUD), `makeArrowButton` (64x64), `makeCircleButton`
(48x48: giro y pausa del HUD), nodos sombra del mapa (44x42) y
filas de tramo (248 x alto de fila). La intro además entra
tocando en cualquier parte. Lo visual vive en `btnInner`: el
hundimiento anima ese hijo y el rectángulo táctil no se mueve.

## 3. Texto legible y mínimos

Pausa re-maquetada con `PauseLayout081`: título y=222,
primarios 248x52 a 19 pt en y=160/102/44, secundarios
(Giro/Sonido/Vibración/Sensor · Turn/Sound/Vibration/Sensor)
248x44 a **17 pt** a ancho completo en y=-18/-66/-114/-162, sin
fragmentos abajo, panel 480 (560 visual, techo 590). Los 10
textos ES/EN caben sin encoger (test_081 §3).

Mínimos en todos los menús (auditoría §2): botón ≥16 pt,
etiqueta ≥13,5 pt (única excepción: versión 12 en la esquina de
la intro), efectivo tras auto-ajuste ≥15 pt reales
(`xScale >= buttonFontMin/fontSize`). Si un texto no cabe a ese
tamaño, se acorta o se re-maqueta; nunca se encoge a ilegible.

## 4. Menú principal limpio

`MainMenuLayout081`: título BORIKÉN 34 en y=196, cinco botones
normales centrados x=0 de 248x54 a 21 pt, paso 62, centros
y=132/70/8/-54/-116, orden Aventura / Modo Libre / Bestiario /
**Desafío Diario (botón normal, sin descripción: ni regla, ni
nodo, ni «locked» escrito; candado piedra+oro si está
bloqueado)** / Ajustes, panel 460 (540 visual). Fuera «Turn the
phone: gravity obeys» y su ES, fuera «Fragments 0 of 5» y la
fila de piedritas. Solo si hay récord, línea discreta
`minaRecord` 14,5 en y=-182.

## 5. Splash Kukú

Fuera el corazón cayendo y las esquirlas. Fondo `splash-fondo`
(selva nocturna, logo pintado, piedra vacía; respaldo
`splash-vankonig` si faltara), Kukú `kuku-splash-brinca` en arco
desde la izquierda, cae en la piedra (pies en el ancla), cambia
a `kuku-splash-aterriza` mirando a cámara, squash leve, sombra
de contacto y `coqui.wav` **dos veces** sincronizado
(0,85 al aterrizar, 1,80 mirando a cámara), sin texto «co-quí»
escrito en ninguna parte. Toque en cualquier momento salta al
selector de idioma (primera apertura) o al título. El splash
del sol (`concepts/0.8.1/splash-sol-guardado.webp`) queda
guardado y **no se usa** en este build.

## 6. Hundimiento + sonidito de piedra

`pressFeedback`: `btnInner` baja 2 pt y encoge a 0,94 en
0,05 s, la losa se enciende en oro (`boton-piedra-activo`) y
vuelve con rebote en 0,14 s; la acción espera el hundimiento
para que se vea. Sonidito `button-stone.wav` a 0,55 una vez por
acción aceptada (`playStone`); bloqueado: se hunde igual y
suena `denied`, no piedra. Aplica a menús, intro y HUD.

## 7. Localización: 193 -> 184 claves

Salen 9: `kukuCall` (co-quí solo audible), `dailyCard`,
`dailyLockedSuffix`, `dailyRuleRapid`, `dailyRuleDoubleGravity`,
`dailyRuleSlowAttacks` (diario sin descripción; la regla sigue
en la lógica y `DailyChallenge.ruleText` salió con ellas),
`caonaRole`, `menuHint`, `splashStudios` (logo pintado).
`developerLocked` sin emoji 🔒. Se quedan `minaRecord` y
`fragmentsCount`. Sin uso en escena, documentadas:
`gameTitle` (título pintado), `completedNormal/Hard/Chaos`
(los checks ya dicen completado) y `fragmentsCount` (ver §8).

## 8. Pendiente exacto para escena (4 rojos de auditoria_081)

1. **Caona en victoria**: `caona-celebra` sigue en
   `showCombatVictory` (GameSceneMenus). Regla 0.8.1: sin
   coquí/retrato/info de Caona en menús (Caona reacciona en el
   HUD de combate). Quitar el sprite de la pantalla de victoria
   o pedir excepción explícita a William.
2. **Dos botones a 15 pt** bajo el mínimo de botón 16: mapa
   «‹ Título» 92x44 (línea ~862) y victoria «Rejugar el nodo»
   120x48 (línea ~1266). Subir a 16 (ensanchar si hace falta).
3. **Fragmentos quedan en mapa/victoria/Bestiario**:
   `fragmentsCount` quedó sin uso tras limpiar principal, pausa
   y Bestiario. Enseñar contador/fila en Bestiario o mapa (no
   en el principal), o borrar la clave y decirlo.
4. **Sonidito en HUD**: `handleHUDButton` solo pone piedra en
   pausa; giro ↺ ↻ y +LÍNEA se hunden sin sonido. Añadir
   `playStone()` a las tres acciones aceptadas.

## 9. Push / CI / entrega

- Assets 0.8.1 instalados: `splash-fondo` (jpg),
  `kuku-splash-brinca`, `kuku-splash-aterriza`,
  `flecha-piedra-izquierda`, `flecha-piedra-derecha`
  (xcassets + AssetsBase64; verificar también `assets-b64/`
  chunks y decode completo como CI antes de subir; ojo con
  chunks obsoletos que el push por snapshot no borra, ver nota
  de subida 0.8.0 en NOTAS-0.8.0.md).
- Verificar en el IPA: icono en el bundle, assets y sonidos
  (`coqui.wav`, `button-stone.wav`) dentro, versión 0.8.1/13.
- Smoke test simulador: arranca, splash salta tocando, primer
  combate jugable y desbloqueado con instalación nueva y con
  progreso migrado de la 0.8.0 (sin reseteo, idioma conservado).
- Re-correr antes del push: test_logic 426, orientacion 30,
  giro 9, desbloqueo 55, test_072 41, test_080 67, test_081 46,
  auditoria_070 86, auditoria_080 55, auditoria_081 (44/44 tras
  §8). auditoria_060 sigue 42/56 histórica, no tocar.
- Reportar a William en español con números exactos y qué se
  verificó en dispositivo vs. maqueta; no prometer compilación
  sin CI verde.
