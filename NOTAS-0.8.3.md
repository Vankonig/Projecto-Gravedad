# Borikén: El Corazón Roto 0.8.3 build 15

Feedback de William tras jugar la 0.8.2 (foto del mapa Adventure,
2026-12-12) + añadidos del mismo día. Contrato en
`tools/INTEGRACION-083.md`.

## Cambios

1. **Mapa Adventure limpio y centrado**: fuera los contadores
   blancos por animal ("Shadows freed: 0/10"); queda solo el
   amarillo global (0/50), centrado dentro del recuadro.
   ADVENTURE/AVENTURA bajado dentro del marco, centrado, sin
   botón tapándolo. "The boss opens at 10/10 shadows" centrado.
   Fila de Sapo Concho dentro del recuadro con aire.
2. **Back/Atrás en todos los menús secundarios** (mapa, Ajustes,
   Bestiario, dificultad, intro de nivel, derrota, fin de la
   Mina, tecla de cierre del teclado Desarrollador), estilo
   piedra monumental, hit completo, se hunde con sonidito.
   Fuera Title/Menu/Map de volver. La victoria conserva
   Mapa/Rejugar como acción; la pausa no se renombra.
3. **Nodos de sombras = tabletas de piedra** 46x40 (losa
   monumental, filo de oro/verde, número o candado de
   piedra+oro, 3 checks legibles), nada de circulitos negros.
   Checks de bosses sin circulitos viejos ni montados sobre el
   nombre; candados sobre el medallón, nunca sobre el nombre.
4. **Splash**: el brillo cruza solo el sol; fuera el brillo
   sobre VANKONIG STUDIOS (el nombre queda quieto). Silencio,
   saltable tocando.
5. **Sugerencias aprobadas**: iconitos de piedra en el menú
   principal (brújula, pico, huella, sol, engranaje);
   sonido sordo de piedra distinto al tocar nodo/boss/tramo
   bloqueado (`locked-stone.wav`, respeta mute); el boss
   despierta a 10/10 con resplandor violeta latiendo tras su
   medallón y RETAR centrado (sin puntitos de ojos: su sitio
   varía en los 5 retratos).
6. **Botones del juego en piedra**: ↺ ↻ y pausa como
   medallones de piedra tallada (filo de oro grueso, anillo
   interior, rombitos, glifo dorado); +LÍNEA sigue losa de
   piedra. **Marco para el portrait de Caona**: tableta
   arqueada de piedra con filo de oro, disco dorado pequeño,
   rombitos y plinto, en combate y Mina, las 3 reacciones
   intactas.

Progreso e idioma se conservan (sin reseteo). HP/balance
0.7.2 intactos. Icono intacto.

## Pruebas

test_083 66/66 · auditoria_083 47/47 · test_logic 426/426 ·
orientación 30/30 · giro 9/9 · desbloqueo 55/55 · test_072
41/41 · test_080 66/66 · test_081 46/46 · test_082 60/60 ·
auditoria_070 86/86 · auditoria_080 55/55 · auditoria_081
45/45 · auditoria_082 49/49.

Maquetas (no capturas): preview-083-mapa.png,
preview-083-mapa-es.png, preview-083-mapa-boss.png,
preview-083-menu.png, preview-083-ajustes.png,
preview-083-splash.png, preview-083-combate.png (+ láminas
-gravedades).

## Recortes honestos

- El marco expandido del mapa se solapa ~11 pt con la fila
  superior de tabletas en la esquina izquierda; las tabletas
  se dibujan encima y se lee como capa.
- El arco de Caona asoma ~3 pt sobre la tarjeta del jugador
  en combate vertical (no llega al tablero); en lateral se
  monta ~2 pt sobre píldora de escudo/chip de Corazón.
- Preexistente: en lateral ↺/↻ quedan parcialmente tras el
  chip de gravedad (hit completo sigue respondiendo).
- Assets del splash Kukú anterior siguen en el bundle.
- CI compila y empaqueta, no ejecuta: el iPhone de William
  es la primera corrida real. Sin probar en iPhone: centrado
  real del mapa, tabletas, Back, brillo solo-sol, iconitos,
  sonido bloqueado, resplandor del boss, medallones y marco
  de Caona en las 4 gravedades, migración desde 0.8.2.
