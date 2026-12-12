# Borikén: El Corazón Roto — 0.8.2 (build 14), feedback de William

Alcance: integración de escenas + maquetas. Arte (`splash-sol`) y
lógica pura/localización ya venían hechos; contrato en
`tools/INTEGRACION-082.md`, arte en `concepts/0.8.2/README-0.8.2.md`.
Sin push: push/CI/IPA lo hace otro agente. Bundle
`com.vankonig.proyectogravedad`; **progreso e idioma se conservan,
sin reseteo nuevo**. HP/balance 0.7.2 e icono intactos.

## Qué cambió (escena)

1. **Todos los menús centralizados, título dentro del marco** —
   cada pantalla aplica su layout 082 de `MenuLogic` tal cual
   (marco interior conservador: 64 pt arriba/abajo, ±124 a los
   lados; bloque centrado en y=0, x=0 salvo conjuntos):
   - **Principal**: SIN título (el nombre va pintado en la intro),
     5 botones 248x54 a 21 pt en 124/62/0/-62/-124, récord de la
     Mina en su hueco y=-178 sin mover los botones.
   - **Ajustes**: título y=173 dentro del marco, 6 botones 248x48
     paso 56 en 112/56/0/-56/-112/-168, **sin nota inferior** y
     **un solo borrado**: fuera el borrado normal (`btnDelete`,
     `deleteArmed` y su caso en `handleMenuButton`); queda el de
     Desarrollador («Borrar todo/Delete everything», armado
     «¿Seguro? Toca otra vez/Sure? Tap again» a 16 pt dentro del
     botón). Teclado de Desarrollador también centralizado como
     bloque (título y=160, puntos 118, teclas 64/-44 paso 54,
     nota y=-150, todo dentro de ±231).
   - **Bestiario**: título y=192 a 30 pt, página 164, retratos D=72 en
     x=±62 y=104, nombre 28, fragmento 4, info -30, truco -66,
     pista -94, fila del sol -124, fragmentos -154, fila nav
     y=-190 (medallones x=±94, Menú 128x50 a 17 pt).
   - **Pausa** (panel 510): título 192, primarios 128/70/12,
     secundarios -46/-94/-142/-190; legibilidad 19/17 intacta.
   - **Idioma** (panel 340): títulos 91/55, botones -3/-77.
   - **Dificultad** (panel 500): retrato 176, título 116,
     subtítulo 90, checks 64, botones 18/-42/-102, nota -148,
     Mapa 160x48 en -198.
   - **Mapa**: cabecera y=204 como conjunto ±124 (Título 104x44
     en x=-72, AVENTURA en x=58), contador 174, filas desde 160,
     expandida 186 con el interior comprimido 12 pt (arriba -6,
     abajo +6), cerradas 48, hueco 3, fondo en -230.
   - **Victoria**: título 196, check 140, retrato+corazón como
     conjunto centrado en y=48, líneas -28/-60/-90, primario
     -140, pareja Mapa/Rejugar 120x48 en x=±64, y=-194.
   - **Derrota** (panel 510): título 196, retrato 112, línea 16,
     OTRA VEZ -56, Mapa 160x48 en -120, ánimo -176.
   - **Intro de nivel**: lugar 206, nombre 180, retrato D=92 en
     102, sello 18, misterio -14, sol/tutorial -52, números
     -86/-52, A LIBERARLO -134, Mapa 150x48 en -190.
   - **Fin de Mina** (panel 340): título 119, puntos 71, cadena
     31, récord 3, Otra vez -53, Título -109.
2. **Botón de volver como los demás** — causa de la foto de
   William: el Menú 128x50 del Bestiario caía en la losa dibujada,
   que era azul oscuro del menú viejo. Dos arreglos en el
   componente común (`makeButton`/`drawnSlab`): (a) un botón
   estrecho con texto corto usa la textura `boton-piedra` igual
   que los anchos (desde 110 pt si el texto medido cabe en
   ancho-70; el Menú de 128 la lleva), y (b) la losa dibujada que
   queda (pareja de victoria, Título 104 del mapa, teclas, HUD)
   es piedra **marrón monumental** — el color `piedra` pasa de
   azul (0.10,0.09,0.16) al marrón del centro de la textura
   medido en el asset (53,47,38), con filo y rombos de oro. La
   pareja Mapa/Rejugar va en la misma losa dibujada
   (`forceDrawnSlab`): «Rejugar» no cabe con rombos a 120 pt y la
   pareja se lee igual. Volver sin «‹» en todas: Menú/Menu,
   Mapa/Map, Título/Title. Hit box completo, hundimiento y
   sonidito de piedra de la 0.8.1 intactos.
3. **Splash del sol dorado** — fondo `splash-sol` a pantalla
   completa, sin Kukú y **en silencio** (ningún sonido; fuera el
   co-quí del splash, Kukú sigue en el juego). Una pasada de
   brillo según `SplashSol`: fade in 0.25 s, banda inclinada -18°
   que cruza de izquierda a derecha 0.45+1.10 s, quieto hasta
   2.35, fade out 0.35, total 2.70 s, saltable tocando. La banda
   va recortada con `SKCropNode`: sobre el disco a alfa pico 0.55
   (círculo centro/radio de `SplashSol.layout`) y sobre el nombre
   pintado más tenue (0.30, elipse sobre su caja y 0.588-0.688),
   misma pasada y tiempos; blend alfa normal para no quemar el
   oro a blanco. El fade vive en un velo del overlay (el fondo se
   reutiliza en la pantalla siguiente; si se salta, el velo muere
   con el overlay). Sin el asset: fondo `splash-vankonig` sin
   brillo, sin crash. Los assets viejos del splash anterior
   siguen en el bundle (quitarlos ahorra ~1.7 MB; decisión aparte).
4. Fallback de versión en la intro: `?? "0.8.2"`. Checks verdes
   (Caos verde con filo violeta) intactos.

## Pruebas (todo verde)

- `tools/auditoria_082.py`: **49/49** (los 17 rojos de escena del
  contrato, cerrados).
- `tools/test_082.py` 60/60, `test_logic.py` 426/426,
  `test_orientacion.py` 30/30, `test_giro_050.py` 9/9,
  `test_desbloqueo_071.py` 55/55, `test_072.py` 41/41,
  `test_080.py` 67/67, `test_081.py` 46/46.
- `tools/auditoria_070.py` 86/86, `auditoria_080.py` 55/55,
  `auditoria_081.py` 45/45. Dos chequeos de auditorías viejas
  ajustados solo donde la 0.8.2 supersede: pausa
  `PauseLayout081`→`PauseLayout082` (081) y confirmación del
  borrado total dentro del botón sin nota inferior (070, y el
  mismo chequeo en la 060, que sigue 42/56 histórica).

Maquetas (no capturas) con `tools/preview_082.py`:
`preview-082-{menu,ajustes,ajustes-armado,bestiario,splash}.png`
más lámina `-gravedades` de cada una, revisadas a ojo (menú sin
título con récord ilustrativo, Ajustes en English como la foto de
William con un solo borrado y su estado armado, Bestiario con
Menú de piedra, splash con el brillo a mitad de pasada). Ajustes
y Bestiario giran con el jugador solo en gravedad hacia arriba y
de lado van derechos del aparato, como en el juego; menú y splash
van derechos siempre.

## Pendiente

Compilación real, smoke test en simulador (arranque, splash sol
salta tocando y sin tocar dura 2.70 s, primer combate desbloqueado
con instalación nueva y con progreso migrado sin reseteo ni
pérdida de idioma, Ajustes con un solo borrado y sin nota, títulos
dentro del marco) e IPA: CI/otro agente. Sin probar en iPhone.
Recortes: la pareja de victoria va en losa dibujada marrón (no
textura) para que Mapa y Rejugar se lean iguales; el brillo sobre
el nombre es más tenue que sobre el disco a propósito; assets del
splash anterior siguen en el bundle.
