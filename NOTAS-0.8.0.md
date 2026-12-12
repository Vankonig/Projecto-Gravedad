# Borikén: El Corazón Roto — 0.8.0 (build 12), lógica: idioma, reseteo, checks verdes

Alcance de esta entrega: lógica pura, textos, sonido generado y
pruebas. `GameScene*.swift` sin tocar; la escena consume el contrato
de `tools/INTEGRACION-080.md` (selector de idioma, menú A sin
coquí/retrato/info de Caona, Ajustes con idioma, Caona reacciona en
combate, checks verdes, splash y sonido de piedra). Sin arte nuevo
salvo el wav; el asset `check-verde` lo debe crear arte (mientras
tanto la escena tiñe `check-dorado` de verde exacto). HP/balance de
la 0.7.2 intactos. Bundle `com.vankonig.proyectogravedad` intacto.

## Qué hay

1. **Idioma ES/EN** (`ProyectoGravedad/Localization.swift`, nuevo):
   193 claves para todos los textos visibles (menús, HUD, pausa,
   victoria/derrota, Bestiario con dato del animal, tutorial/ayudas,
   Desafío Diario, dificultades, Ajustes, flotantes de combate).
   Primera apertura sin clave `borikenIdioma` = selector; luego se
   cambia en Ajustes; elección guardada (`LanguageStore`). Nombres
   propios sin traducir: Borikén, Caona, Kukú, El Quebrantador,
   Vankonig Studios; Kukú dice «co-quí» en ambos. PRESS START se
   localiza: ES «TOCA PARA EMPEZAR» / EN «TAP TO START».
2. **Reseteo único 0.8.0** (`Reset080` en CombatLogic): primera
   apertura borra progreso (11 claves: nodos/checks, fragmentos,
   Bestiario, sombras, diario, récord Mina Libre + cadena) e idioma;
   conserva sonido, vibración, sensibilidad y Desarrollador; marca
   `borikenReseteo080` para no repetirse. Nodo 1 desbloqueado y
   brillando tras el reseteo. Borrado normal 9 claves (sin tocar
   idioma/marca); borrado de desarrollador 17 claves, sigue.
3. **Checks verdes** (`CheckStyle`): completado verde
   (0.22/0.78/0.38) en Normal/Hard, violeta (0.62/0.35/0.95) en
   Caos, gris vacío. Sin estrellas en textos ES ni EN.
4. **Splash** (`SplashHeart`): corazón 0.24 del ancho (93.6 pt en
   390, antes 44), aterriza en -0.30 del alto (-253 en 844, antes
   -90), caída 1.35 s (antes 0.9), splash 2.6 s (antes 2.0), sin
   salirse en 375x667/390x844/430x932.
5. **Sonido piedra botón**: `button-stone.wav` generado
   proceduralmente (0.14 s, 44100 Hz, mono 16-bit, pico 0.50,
   12.392 bytes) en Sounds + b64 + chunks; generador
   `tools/make_button_stone.py`; volumen sugerido 0.55.
6. **Versión**: `project.yml` 0.8.0 / build 12.

## Pruebas (todo verde)

- `tools/test_080.py`: **68/68** (nuevo; lee la tabla real de
  Localization.swift: en English no queda español fuera de la lista
  blanca explícita; reseteo una vez; segunda apertura conserva
  progreso nuevo; nodo 1 jugable y brillando; checks; splash;
  sonido; versión/bundle/HP).
- `tools/test_logic.py`: 426/426. `tools/test_orientacion.py`:
  30/30. `tools/test_giro_050.py`: 9/9.
  `tools/test_desbloqueo_071.py`: 55/55. `tools/test_072.py`: 41/41.
  `tools/auditoria_070.py`: 86/86.
- `tools/auditoria_060.py` sigue en 42/56, igual que antes de esta
  entrega (auditoría histórica de la 0.6.0, superada por la 070);
  no se tocó.
- Expectativas actualizadas en pruebas viejas solo donde la 0.8.0
  cambia la regla: check dorado -> verde, borrado total 15 -> 17
  claves, versión 0.7.2/11 -> 0.8.0/12.

## Integración de escenas (hecha después, mismo build 12)

Menú A piedra monumental en todas las pantallas (panel contenido
máx. 85% x 70%, escena visible, Georgia-Bold dorada en
títulos/botones, fuera coquí/retrato/info de Caona de los menús);
selector Español/English la primera vez (panel contenido, sin
volver) y fila de idioma en Ajustes; todos los textos visibles vía
L10n; checks verdes y Caos verde con filo violeta (`check-caos` del
arte; el color interno de lógica sigue llamándose «violeta»);
splash con SplashHeart; marcos elementales x5 en mapa (nodo grande
D=52, cerrado D=30), Bestiario D=80, dificultad D=58, intro de
nivel D=92, combate, victoria/derrota D=84, siempre marco
1,694D x 1,506D; Caona en HUD de combate y Mina (normal/dolor solo
si pierde corazón de verdad/celebra, vuelve a normal sola);
`button-stone.wav` a volumen 0.55 en botones de menú; reseteo único
al abrir y nodo 1 desbloqueado/brillando; intro 0.7.2 intacta con
TOCA PARA EMPEZAR / TAP TO START en losa de 300 pt.

Assets nuevos instalados con `tools/add_assets_080.py` (xcassets +
AssetsBase64 + assets-b64, decode SHA verificado, 124 assets en
total): marcos x5, Caona x3, check-verde/caos/vacío, panel-piedra
y boton-piedra/-activo. Panel y botones van reescalados para el
9-slice de SpriteKit (esquinas fijas en puntos): panel 662x1040 a
2x = 331x520 pt, centerRect (0,12/0,07/0,76/0,86); botones 780x156
a 3x = 260x52 pt, centerRect (0,17/0,24/0,66/0,52). Ancho útil del
panel 248 pt (el marco tallado come ~40 pt por lado). Botones de
menos de 118 pt usan losa dibujada (los rombos laterales no caben).
En gravedad lateral el panel contenido va derecho del aparato (el
panel vertical girado no cabe sin botones de ~29 pt); el HUD de
combate sí va lateral. `check-dorado` y `check-violeta` quedan en
el bundle sin uso.

Maquetas (no capturas) con `tools/preview_080.py`:
`preview-080-{menu,ajustes,mapa,combate,splash,idioma}.png` más
lámina `-gravedades` de cada una. El mapa usa progreso ilustrativo
para enseñar checks/marcos. Auditoría nueva
`tools/auditoria_080.py`: 55/55. Re-corridas todas: test_080 68/68,
test_logic 426/426, orientacion 30/30, giro 9/9, desbloqueo 55/55,
test_072 41/41, auditoria_070 86/86.

## Pendiente

Compilación real y smoke test en CI/simulador/iPhone (sin toolchain
iOS en esta máquina). No se subió nada a GitHub; push/CI/IPA lo hace
otro agente.

Nota de subida (build 12): `check-vacio` nuevo es más pequeño que el
viejo y en `assets-b64/` quedaba un `chunk-002` obsoleto en el repo
(el push por snapshot no borra); se re-troceó localmente en 3 chunks
para sobrescribirlo. Si se regenera con `make_assets_b64.py` vuelve a
2 chunks: no subir esa regeneración sin borrar el chunk sobrante.
