# Borikén: El Corazón Roto 0.8.5 build 17

Feedback de William tras jugar la 0.8.4 (foto del mapa Adventure,
2026-12-12) + añadidos del mismo día y 3 sugerencias aprobadas.
Contrato en `tools/INTEGRACION-085.md`. La 0.9.0 grande (El Tiempo
Quieto + Cuatro Cielos, amuletos, música por tramo, sombras con
truco, pantalla del cemí) está aprobada pero guardada hasta que
William diga «lanza la 0.9.0»: nada de ella va en esta versión.

## Cambios

1. **ADVENTURE/AVENTURA dentro del cuadro** (`MapLayout085`):
   título 26 pt centrado en y=192, completo dentro del marco
   interior (±231) con aire y sin pisar el adorno superior.
   Filas desde y=168 (expandida 180, cerradas 38, hueco 2, fondo
   -172); Back/Atrás 160x40 en y=-202. Todo centrado y dentro.
2. **Fuera las bolitas del mapa**: ni en las tabletas de sombra ni
   junto a los nombres de bosses. Los checks de Normal/Hard/Caos
   se ven solo al escoger el nivel, en la pantalla de dificultad
   (fila de checks centrada + check en cada botón; Caos verde con
   filo violeta). Victoria conserva su check grande. El progreso
   guardado no se toca.
3. **Número/candado centrado** en cada tableta (15/17 pt, x=0 y=0).
4. **Fuera los botones de virar ↺ ↻** en Aventura, Free Mode y
   Daily Challenge. La gravedad vira solo girando el celular
   (sensor), más el viraje forzado del culebrón. Sin offset
   manual. «Centrar sensor» queda en pausa como calibración: al
   volver, la gravedad se pone como diga el sensor. HUD
   reacomodado sin huecos (chips a todo ancho en combate, grupo
   +LÍNEA/pausa/Caona centrado en la Mina).
5. **Pausa en piedra evidente** (`PauseStone085`): medallón radio
   23, filo de oro 3,5, anillo tallado, rombitos, glifo ❚❚ de
   22 pt, hit 52x52, se hunde con sonidito, en los tres modos.
6. **Portrait de Caona en piedra evidente** (`CaonaFrame085`):
   filo de oro del arco 0,06x, anillo 0,035x, disco 0,07x;
   reacciones normal/dolor/celebración intactas.
7. **Sugerencias aprobadas**: borde de tableta según mejor dificultad ganada
   (Normal verde, Hard rojo, Caos dorado con filo violeta por
   dentro y brillo suave; progreso sin bolitas); ayudita «Gira el
   celular» / «Turn your phone» con telefonito virando, solo en
   la primera pelea, desaparece al primer giro efectivo del
   sensor y se persiste (`ayudaGiroVista085`); boss liberado se
   nota en el mapa con resplandor dorado tras el marco elemental
   y nombre dorado vivo, sin bolitas.

Progreso e idioma se conservan (sin reseteo). HP/balance 0.7.2
intactos. Icono intacto. Splash sol con brillo solo en el sol.

## Pruebas y maquetas

Ver el reporte de entrega. Maquetas (no capturas):
preview-085-mapa.png, preview-085-mapa-es.png,
preview-085-mapa-boss.png, preview-085-dificultad.png,
preview-085-combate.png (+ láminas -gravedades).

## Recortes honestos

- CI compila y empaqueta, no ejecuta (sin simulador): el iPhone
  de William es la primera corrida real.
- Arrancar una pelea con el celular de lado asienta el tablero a
  esa gravedad sin cascada inicial.
- Assets del splash Kukú anterior siguen en el bundle.
