# Borikén: El Corazón Roto — 0.8.1 (build 13), feedback de William

Alcance: escenas + lógica pura de menús + arte splash. Sin push:
push/CI/IPA lo hace otro agente. Bundle
`com.vankonig.proyectogravedad`; **progreso e idioma de la 0.8.0
se conservan, sin reseteo nuevo**. HP/balance 0.7.2 e icono
intactos. Contrato: `tools/INTEGRACION-081.md`; arte:
`concepts/0.8.1/README-0.8.1.md`.

## Qué cambió

1. **Hit box completo** — causa raíz: `buttonHit` dependía de
   `nodes(at:)`, que acierta contra lo dibujado (alfa de la losa
   9-slice con rombos transparentes, esquinas redondas, etiqueta
   encogida, sombra desplazada) y el contenedor no tenía
   geometría: centro sí, derecha/esquinas no. Arreglo en el
   componente común: cada botón registra su rectángulo entero
   (`registerHit`, mínimo 44) y `buttonHit` convierte el punto a
   coordenadas locales (4 gravedades solas), gana el de menor
   área. Cubre menús, intro TOCA PARA EMPEZAR, flechas, HUD,
   nodos sombra y filas del mapa. Lo visual vive en `btnInner`.
2. **Menú principal limpio** — título BORIKÉN 34 y 5 botones
   normales centrados (Aventura/Mo­do Libre/Bestiario/Desafío
   Diario/Ajustes, Diario antes de Ajustes) sin descripción, sin
   «Turn the phone: gravity obeys», sin fragmentos/piedritas ni
   «Fragments 0 of 5». Candado piedra+oro si el reto está
   bloqueado; récord de Mina discreto solo si existe.
3. **Pausa legible** — re-maquetada dentro del panel contenido
   (480+80=560): primarios 248x52 a 19 pt, secundarios
   Giro/Sonido/Vibración/Sensor (Turn/Sound/Vibration/Sensor)
   248x44 a 17 pt a ancho completo, sin fragmentos. La causa de
   lo ilegible: parejas de 118 pt con textura dejaban 26 pt
   útiles y el auto-ajuste encogía a ~5 pt reales. Ahora la
   textura va solo desde 150 pt y el auto-ajuste tiene suelo de
   15 pt efectivos; mínimos de botón 16 / nota 13,5 en todos los
   menús (`MenuTextMinimum`).
4. **Detalles del menú viejo fuera** — flechas del Bestiario =
   medallones `flecha-piedra-*` 56 pt dibujados / 64 de dedo;
   emoji 🔒 → candado piedra+oro dibujado (`makeLockIcon`) en
   Bestiario, mapa, dificultad, Diario y Desarrollador; Caona
   fuera de la pantalla de victoria (celebra en el HUD de
   combate); fragmentos quedan como texto en el Bestiario.
5. **Splash Kukú** — fuera el corazón cayendo. Fondo selva
   nocturna `splash-fondo` (JPG 88 al integrar, 587.601 B),
   Kukú brinca en arco desde la izquierda, cae en la piedra
   (ancla x=0,500 y=0,639), se sienta mirando a la cámara y
   dice «co-quí» dos veces audible (`coqui.wav` a 0,85 y 1,80),
   sin texto escrito. Total 2,85 s, saltable tocando.
   `splash-sol-guardado.webp` guardado, no usado.
6. **Botones se hunden** — `btnInner` baja 2 pt y encoge a 0,94
   con rebote, losa encendida en oro y sonidito `button-stone`
   a 0,55 en menús, intro y HUD (giro/+LÍNEA/pausa incluidos);
   bloqueado suena `denied`. El hit box no se mueve.

Assets nuevos instalados con `tools/add_assets_081.py` (xcassets
+ AssetsBase64 + assets-b64, decode SHA verificado):
`splash-fondo.jpg` (7 chunks), `kuku-splash-brinca.png` (6),
`kuku-splash-aterriza.png` (8), `flecha-piedra-izquierda.png`
(2), `flecha-piedra-derecha.png` (2).

## Pruebas (todo verde)

- `tools/test_081.py`: **46/46**. `tools/auditoria_081.py`:
  **44/44**.
- Re-corridas: test_logic 426/426, orientacion 30/30, giro 9/9,
  desbloqueo 55/55, test_072 41/41, test_080 67/67,
  auditoria_070 86/86, auditoria_080 55/55.
  auditoria_060 sigue 42/56 histórica, sin tocar.

Maquetas (no capturas) con `tools/preview_081.py`:
`preview-081-{menu,bestiario,pausa,splash}.png` más lámina
`-gravedades` de cada una, revisadas a ojo. La pausa va en
English (los textos que William vio ilegibles); su lámina es
[abajo, arriba girada, laterales derechas del aparato] como en
el juego.

## Pendiente

Compilación real, smoke test en simulador (arranque, splash
salta tocando, primer combate desbloqueado con instalación
nueva y con progreso migrado 0.8.0) e IPA: CI/otro agente.
Sin probar en iPhone. Recortes: el fondo del splash lleva
extensión espejada oscurecida arriba/abajo (costura tenue,
ver README de arte); la celebración de Caona ya no sale en la
pantalla de victoria, solo en combate.
