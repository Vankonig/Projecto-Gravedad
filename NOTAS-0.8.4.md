# Borikén: El Corazón Roto 0.8.4 build 16

Feedback de William tras jugar la 0.8.3 (fotos del menú
principal con iconitos y del mapa Adventure, 2026-12-12).
Contrato en `tools/INTEGRACION-084.md`. La 0.9.0 grande
(El Tiempo Quieto + Cuatro Cielos, amuletos, música por
tramo, sombras con truco, pantalla del cemí) está aprobada
pero guardada hasta que William diga «lanza la 0.9.0»:
nada de ella va en esta versión.

## Cambios

1. **Fuera la sombra negra**: eliminada la placa/rectángulo
   oscuro detrás del panel de menús, las franjas negras
   detrás de los botones, el rectángulo tras Back, y la
   sombra de flechas, medallones del juego, marco de Caona
   y tarjetas/píldoras del HUD (`MenuShadow084`). Se ve la
   escena y la piedra limpias. El velo `dim` de pantalla
   completa en pausa/victoria no es una placa y se queda.
2. **Menú principal sin iconos ni candado**: fuera los
   iconitos de piedra de la 0.8.3 y el candado del Daily
   Challenge. Botones de piedra limpios, texto centrado.
   Daily aún bloqueado = botón más oscuro (alfa 0,55,
   `MainMenuLayout084`); al tocarlo, golpe sordo
   `locked-stone` sin entrar. Desbloqueado, normal.
3. **Adventure de verdad centrado** (`MapLayout084`):
   título centrado dentro del marco; cabecera expandida
   centrada como grupo (-111,5..111,5) con el marco ya sin
   montarse sobre la tableta 1; rejilla de 10 tabletas
   centrada; filas cerradas centradas como grupo
   (-121,5..121,5) con el nombre centrado en su columna;
   Back dentro del recuadro con aire (y=-202).
4. **Sin textos de sombras en el mapa**: fuera «The boss
   opens at 10/10 shadows» y fuera el «Shadows freed: 0/50»
   amarillo. Ya no queda ningún contador de sombras en el
   mapa; la regla 10/10 y el boss que despierta siguen igual.
5. **Botones de menú en piedra en los tres modos** (Free
   Mode, Adventure, Daily Challenge): medallones de piedra
   para pausa y girar, +LÍNEA losa de piedra, pausa y
   Back/Atrás en piedra, todo sin sombra negra detrás.

Progreso e idioma se conservan (sin reseteo). HP/balance
0.7.2 intactos. Icono intacto. Splash sol con brillo solo
en el sol, como en la 0.8.3.

## Pruebas y maquetas

Ver el reporte de entrega. Maquetas (no capturas):
preview-084-menu.png, preview-084-mapa.png,
preview-084-mapa-es.png, preview-084-mapa-boss.png,
preview-084-combate.png (+ láminas -gravedades).

## Recortes honestos

- CI compila y empaqueta, no ejecuta (sin simulador): el
  iPhone de William es la primera corrida real.
- Assets del splash Kukú anterior siguen en el bundle.
