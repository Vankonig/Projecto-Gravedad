# Borikén 0.9.6 build 27 (local, sin IPA ni push)

Base 0.9.5 build 26. Alcance cerrado por William el 2026-12-13.

## Portraits de Sombras por dificultad (arte aprobado)

- Normal: sombra negra sola (`sombra-negra`).
- Hard: dúo negra+violeta en UN solo portrait con marco
  negro/violeta (`sombra-duo-hard`), no dos círculos solapados.
- Caos: fusión negra/violeta en UN solo portrait, opción 1
  (`sombra-fusion-caos`), sin círculos solapados.
- HUD, previa, dificultad (negra sola), victoria, derrota y
  Diario usan el portrait según dificultad, centrado. En el
  Diario, la página Sombras enseña las tres formas en fila
  centrada como grupo con rótulo Normal/Hard/Caos ES/EN.
- Fuentes en `concepts/0.9.6/`; `tools/add_assets_096.py`
  genera PNG 512x512 con alfa fuera del círculo (sin esquinas
  cuadradas) e instala xcassets + AssetsBase64 + assets-b64.
  Pipeline auditado: chunk-000 lleva SOLO la ruta destino y el
  base64 va en chunk-001... (142 assets, verificado como CI).
- Barras Hard Negra/Violeta apiladas y centradas en su columna
  (vertical x=colX, lateral x=enemyX), sin tapar portrait,
  nombre, estado ni línea. Caos conserva su barra de fusión.
- Relojes dúo/fusión: dos semicírculos del mismo anillo
  (arriba Negra naranja, abajo Violeta crema), sin segundo
  círculo. El portrait dúo no se atenúa al caer la negra.

## Sin bordes/halos violetas en portraits enemigos

- Fuera marco Hard cuadrado, cristal, marca Caos, glow poseído
  y brillo telegrafiado violeta en HUD/previa/Diario; fuera el
  resplandor violeta del medallón del mapa y el destello de
  escudo violeta (ahora dorado). El aviso de ataque es temblor
  + texto; el anillo de ataque se queda como reloj (naranja;
  viraje del jefe en dorado claro).
- Las Sombras ya no usan marco elemental ni tinte: su marco va
  pintado en el arte aprobado. Jefes conservan marco elemental.

## Frames Ceiba de Caona y Kukú

- Arte aprobado con ambos frames: izquierdo con coquí = Kukú,
  derecho con heliconia = Caona (`marco-ceiba-kuku`,
  `marco-ceiba-caona`), recortados con centro y exterior
  transparentes.
- Caona majestuosa dentro de su frame en HUD y Diario; Kukú
  dentro del suyo. Sustituyen la tableta dibujada.
- Anillos redondos de progreso visibles FUERA del frame,
  separados y centrados en su hueco (vertical Caona r≈27 en
  x0+28, Kukú r≈22 en x0+78; lateral en cada mitad), sin tapar
  corazones, pausa ni chips. Mina también usa el frame.

## Diario sin portraits cubriendo nombres

- Todas las páginas: portrait/arte con fondo por encima del
  nombre y techo bajo las pestañas; nombre visible y centrado
  en x=0 dentro del recuadro. Héroes D=64 en y=78
  (antes D=84 tapaba el nombre), Animales D=58, Gemas 88,
  Sombras 68 con rótulo, Caona/Kukú con frame Ceiba 85.
  Nombre en y=14; fragmento/info reespaciados sin solapes.

## Amuletos: solo 1 por pelea

- Selección única en la previa: escoger otro sustituye al
  anterior; tocar el escogido lo quita (ninguno vale).
- Título centrado ES/EN claro: «Amuleto: solo 1 por pelea» /
  «Amulet: only 1 per fight» (sin amuleto también lo dice).
- Al empezar la pelea el amuleto queda sellado
  (`fightAmulet`) y manda toda la pelea (corazón, anillo y
  líneas lentas); no se puede cambiar a mitad de pelea
  (los botones solo responden en la previa).

## Sugerencias 1, 2, 3 y 5 (4 pendiente, NO implementada)

- 1: frames de animales según poder (Juey rocas, Guabá raíces,
  Culebrón cristal, Múcaro oscuridad, Sapo lodo) con emblema
  circular del poder como cresta centrada sobre el frame en HUD
  de jefe, previa y Diario Animales, sin tapar
  portrait, nombre ni cuenta atrás. Sin assets nuevos: iconos
  existentes rock/roots/shard1, luna dibujada para el múcaro y
  roca teñida de marrón para el lodo.
- 3: números de daño centrados sin cortarse: inicio y subida
  de todo texto flotante se acotan al rectángulo visible
  contando el tamaño real de la etiqueta, en las 4 gravedades.
- 2: «Barras llenas: ON/OFF» / «Full bars: ON/OFF» en el menú
  Desarrollador. Cada pelea empieza con Caona a 90 (mantener =
  Cuatro Cielos) y Kukú a 32 (vuela solo al cerrar la primera
  cascada). Al gastar Cuatro Cielos la barra queda a 45 (toque =
  El Tiempo Quieto) y al gastar Tiempo Quieto vuelve a 90:
  alterna para probar los dos supers en la misma pelea. Kukú no
  se rellena tras volar (el bucle de automáticos no para).
- 5: auditoría de portraits HUD/previa/Diario (y dificultad,
  victoria, derrota y mapa): geometría verificada en
  `tools/test_096.py`, nada tapa nombre, barras, corazones,
  pausa, sello, botones ni pestañas.

## Desarrollador se bloquea al volver al menú principal

- El desbloqueo es de sesión: `showMenu()` llama
  `relockDeveloper()` (candado + buffer + keypad cerrado) y en
  Ajustes se pide el código otra vez. Al arrancar también nace
  bloqueado; `borikenDevUnlocked` ya no se lee ni se escribe.
- Los interruptores guardados (Desbloquear todo, Barras llenas)
  siguen mandando con la sección cerrada: si se apagaran al
  pasar por el menú principal, salir de Ajustes a jugar los
  anularía y no servirían para probar. Ajustes con dev abierto:
  9 botones 248x36 paso 42 (140 a -196), centrados.

## Giro del teléfono/gravedad: rendimiento medible en código

Sin cambiar lógica ni tiempos de animación del tablero:

- Sensor 30 -> 60 Hz: muestra nueva cada 16,7 ms en vez de
  33,3 ms (confirmación 0,11/0,07 e histéresis intactas).
- Fuera la espera de 0,02 s antes de mover las gemas al girar:
  se mueven en el mismo frame y el input se libera 20 ms antes
  en cada giro (el stagger por lane ya da el «se despegan»).
- Reloj de línea: de redibujar cada frame (~120/s) a solo si
  se movió 0,002 de fracción (~60/s, 0,4 pt en una píldora de
  200). Semicírculos dúo/fusión: de 2 paths nuevos por frame
  (240/s) a la misma guarda de 0,002/radio/vivas.
- Barras sin cambio de fracción: cero `customAction` nuevas
  (antes 1 por barra y giro, 0,22 s cada una). Arcos de Caona
  y Kukú solo si cambió carga o radio (antes path nuevo en
  cada `updateCombatHUD`, incluido cada giro).
- Recolocar HUD a la misma medida no reconstruye: paths de
  tarjetas/píldoras (2-3 por pieza), máscara de Kukú, paths de
  anillos Ceiba, emblema de poder del jefe (nodos nuevos) ni
  texturas de corazones si la vida no cambió. Chips de Corazón
  y multiplicador: layout/carga sin cambio = sin trabajo.
- `syncGemNodes` ya no busca el anillo de selección por nombre
  en las 48 gemas: solo en la gema que lo lleva (`anilloGemID`).
- Ya estaba: 120 fps en ProMotion, pool de chispas/orbes,
  texturas cacheadas. No se tocó `ignoresSiblingOrder` (orden
  de dibujo) ni la cola de giros en cascada (`pendingGravity`).

## Sol y Cemí sin brillo

- Fuera el halo pulsante tras Sol/Cemí y fuera de su destello
  de aterrizaje (`glow` los salta por nombre de nodo). Se leen
  por su arte. Diario y tutorial ya no dicen que brillan.

## Corazones centrados, espacio fijo para 6

- `HeartsRowLayout096`: el paso se calcula siempre para 6
  huecos (5 + amuleto) y cada fila se centra en su zona:
  vertical 5 o 6 centrados; lateral 3+2 o 3+3 con la segunda
  fila centrada (antes pegada a la izquierda).

## Nombre enemigo HUD en dúo/fusión

- Hard dice «Dúo de Sombras» / «Shadow Duo» y Caos «Fusión de
  Sombras» / «Shadow Fusion», centrado sobre su columna de
  barras (vertical x=colX, lateral x=enemyX, alineación
  centrada). Normal conserva «Sombras» (×N si quedan varias).

## Diario actualizado ES/EN + Historia vacía

- Caona: frame Ceiba con heliconia, anillo fuera, toque a
  mitad / mantener lleno, solo 1 amuleto sellado. Kukú: frame
  Ceiba con coquí, anillo fuera, 8 verdes/azules y vuelo solo
  por la fila más llena. Quebrantador y Sombras: formas por
  dificultad, dúo con barra y semicírculo por sombra, fusión
  con dos ataques, sin bordes ni halos violetas. Animales:
  emblema del poder en el marco y vida Hard ×2 / Caos ×3.
  Gemas Sol/Cemí: sin brillo añadido, persisten y coexisten.
- Historia: UNA sola área vacía preparada (losa centrada,
  «Historia» / «Story» + «Esta área espera la historia de
  William.» / «This space is waiting for William's story.»).
  Fuera las entradas Historia 1-5: sin páginas numeradas, sin
  retrato y sin desbloquear por animales. Diario: 17 páginas
  (Héroes 4 / Animales 5 / Gemas 7 / Historia 1).

## Pruebas

- `tools/test_096.py` OK; `tools/auditoria_096.py` OK
  (228 claves ES/EN, 142 assets auditados chunk-000).
- Suite relevante de giro: `test_giro_050.py` y
  `test_orientacion.py` (ver resultado al entregar);
  `test_088.py` actualizado solo en la espera de giro que la
  0.9.6 retira (sus fallos de versión histórica ya existían).
- Sin compilador Swift/Xcode local: no se compiló ni se probó
  en iPhone/simulador. Sin IPA ni push. Assets no tocados.
