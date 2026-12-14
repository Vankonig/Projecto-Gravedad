# Borikén 1.0.1 — QoL (plan guardado 2026-12-14)

Estado: **LANZADA 2026-12-14** por William (1.0.1 build 31), con todos los fixes de la 1.0.0 build 30 y el mapa por páginas. Solo QoL/accesibilidad: ya hay suficiente contenido. Todo con estética piedra y oro, centralizado, texto sin tapar y ES/EN correcto, como siempre.

## Tutorial nuevo (idea de William)
- Quitar el tutorial actual.
- Tutorial con fotos y texto escrito debajo, con detalles de todos los mecanismos: desde lo más básico hasta cómo funcionan los poderes y Kukú, incluyendo gemas, enemigos y sus debilidades.
- Sale en el nivel 1: al empezar el nivel pausa todo el juego y aparece un popup centralizado, estético con el resto del juego.
- El mismo tutorial queda disponible en el menú (Ajustes) para repasarlo.
- Saltable, con botón "ver otra vez" en Ajustes.
- Una foto por mecanismo: gravedad, gemas, Kukú, supers, amuletos, debilidades.
- Texto corto: 2-3 líneas centradas por foto, ES/EN.
- Flechas de piedra siguiente/anterior y cerrar con X de piedra.
- Mini tutorial igual la primera vez en Challenges y en multijugador.

## QoL escogido por William (por número, 2026-12-14)
- Vibración ajustable: suave / fuerte / apagada.
- Pausa automática si sales de la app en pelea.
- Botón repetir en victoria sin volver al mapa.
- Sonido separado: música y efectos.
- Confirmar salir de pelea para no perder progreso por error.
- Texto siempre centrado y sin tapar, con auditoría (aplica siempre, no solo en este update).
- Guardar idioma y ajustes: nunca se resetean.
- Carga rápida: menos espera entre pantallas.
- Ayuda en pausa: ver el tutorial completo en pausa en medio de un juego, para refrescar qué hace cada gema, los poderes, los enemigos y sus debilidades, sin salir de la pelea. Todo eso también va en el tutorial.

## No escogido en estas rondas (no añadir sin que William lo pida)
- Velocidad de texto de la historia, recordatorio de amuleto sin escoger, letra grande, modo daltónico, más opciones de sensibilidad de giro, reducir efectos/destellos, botones grandes como item nuevo, buscar en el Diario por nombre (William: el Diario no es tan grande, no hace falta).

## Añadido al lanzar (William aprobó todo)
- Mapa por páginas de 5 animales (1-5, 6-10) y última página
  Sombras finales (grid 5x4, 20 niveles) + El Quebrantador
  (131-133), sin crash; portrait+nombre+dificultad (Normal/Hard/
  Caos con check) en cada fila, grid de niveles centrado,
  flechas de página y contador 1/3 junto a Atrás.
- Fixes 1.0.0 b30 incluidos: amuletos grid, Los100/BossRush
  corrido, Contra el Reloj timer/HUD/gema reloj, récord fuera
  del menú y dentro de Free Mode, contadores derrotados.
Verificación poderes: barra Caona 90/mitad45, Kukú 8 gemas,
Tiempo Quieto toque gasta solo mitad (también llena),
Cuatro Cielos mantener gasta completa, cada super 1 vez/pelea,
auto-match Cuatro Cielos arreglado (copia por referencia lo
deshacía; ahora findHint en copia), multiplicador gravedad
3/6/9 cargas = x1.5/x2/x2.5, solo se gasta si el golpe cobra.
Sensor/FPS: deviceMotion 100Hz, umbral giro 0.68/0.55 (antes
0.74/0.60), ratio 1.30/1.12, confirmación 0.08/0.05s, plano
z>0.82; FPS ya al máximo de pantalla (ProMotion 120) con
culling de nodos no visibles.
Multijugador REAL (GameSceneMulti.swift): Guerra negra abajo
vs violeta arriba, pantalla dividida, tableros 6x6 propios,
sin gravedad/giro, swaps en cualquier dirección (sin match
se devuelve), matches atacan a la contraria, verde 4+ cura,
dos dedos simultáneos. Cooperativo: dos tableros vs
Quebrantador 3 fases vida x3 compartida (900/1200/1500),
corazones de equipo 10, ataque periódico, verde 4+ cura.
Salir ✕, rejugar/menú al terminar. Sin logros en MP.
