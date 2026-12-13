# Integración 0.8.5 (build 17) — mapa limpio, sin botones de virar

Feedback de William tras jugar la 0.8.4 (foto del mapa Adventure,
2026-12-12 18:52 CST) + añadido de combate (18:53) + 3 sugerencias
aprobadas (18:54). La 0.9.0 grande está aprobada pero guardada
hasta que William diga «lanza la 0.9.0»: nada de ella aquí.

## 1. Título dentro del cuadro y mapa sin bolitas

`MapLayout085` (panel 510, marco interior ±231 x ±124): título
26 pt centrado y=192 (techo ~210, aire hasta el filo, fondo ~174);
filas desde 168 (expandida 180, cerradas 38, hueco 2, fondo -172);
Back 160x40 y=-202. Fuera los checks de tabletas y de bosses en el
mapa (`hasChecksOnMap = false`); `checksRow` solo se invoca en
`showDifficulty`. Número/candado de tableta centrado (x=0, y=0,
15/17 pt, hit 46x42). Nombre expandido centrado con el medallón;
fila cerrada recentrada como grupo (-111,5..111,5) sin checks.

## 2. Sin botones de virar

Fuera `btnCCW`/`btnCW` y `manualOffset` de la escena.
`effectiveGravity = physicalGravity.rotated(by: bossOffset)`:
sensor + culebrón, nada más. `syncGravityWithSensor(atStart:)`
adopta la orientación física al empezar (asienta el tablero y
pone el HUD derecho) y al volver de pausa vira como giro del
sensor. «Centrar sensor» queda en pausa como calibración.
HUD sin huecos: chips Corazón/gravedad a todo ancho en combate
vertical; Mina vertical con grupo +LÍNEA/pausa/Caona centrado
(-113..113); lateral sin fila de virar. Textos ya decían «Vira el
teléfono» / «Turn the phone»; clave nueva `turnPhoneHint` para la
ayudita y fuera `sensorCentered` (sin uso): 175 claves.

## 3. Pausa y Caona en piedra evidente

`PauseStone085`: único botón redondo, radio 23, filo oro 3,5,
anillo 19/1,4, glifo 22, hit 52x52. `CaonaFrame085`: filo del
arco 0,06x, anillo 0,035x, disco 0,07x, mismo marco 1,22x1,24.

## 4. Sugerencias aprobadas

- Borde según mejor dificultad (`MapBorder085`): Normal
  verde, Hard rojo, Caos dorado con filo violeta interior y
  brillo suave; disponible pulsa, bloqueada candado centrado.
  El resplandor del boss usa el mismo color.
- Ayudita primera pelea: `showTurnHintIfFirstFight()` en
  `beginCombat`, letrero de piedra/oro con telefonito virando en
  la franja inferior del aparato, sin tapar tablero;
  `dismissTurnHint()` al primer giro efectivo del sensor,
  persistido en `ayudaGiroVista085`. Si sale sin girar, no se
  persiste y vuelve en la próxima pelea.
- Boss liberado en el mapa: resplandor dorado tras el marco
  elemental y nombre dorado vivo, expandido y cerrado, sin
  bolitas.

## 5. Pruebas y maquetas

Suite completa + `test_085.py` / `auditoria_085.py`. Maquetas
(no capturas): preview-085-{mapa,mapa-es,mapa-boss,dificultad,
combate}.png + láminas de 4 gravedades. Sin assets nuevos: un
solo push de código.
