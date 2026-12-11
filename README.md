# Borikén: El Corazón Roto — beta 0.6.0 (build 8)

Vankonig Studios. Match-3 original donde **virar el teléfono cambia la
gravedad del tablero**. El corazón de cuarzo de la isla se partió y los
fragmentos tienen a los animales poseídos: no se mata a nadie, se
**liberan**. Esta beta son 5 niveles de combate con loop de Aventura de 55
nodos (50 sombras + 5 jefes) y Bestiario — la historia
no se apresura, no hay protagonista con nombre todavía — más el prototipo
entero conservado como **Mina Libre**. Todo el arte, los sonidos y el
código son nuestros.

## Qué cambió en la 0.6.0

- **Ritmo.** Líneas de combate 5.5/5.0/4.5 → **4.5/4.0/3.5/3.5/3.5 s**
  (lateral ×1.5), Hard 3.5/3.0/2.5/3.0/2.5 s; la Mina sale a **6.0 s**
  (suelo 3.0). Modelo en `tools/balance_060.py` (80 partidas por celda):
  el medio gana el juey en ~35 s (63/80), la guabá en ~42 s (43/80), el
  culebrón en ~43 s (43/80), el múcaro en ~40 s (38/80) y el sapo en
  ~36 s (38/80); el bueno gana 76/72/71/71/74 de 80. Si en la mano se
  siente castigo, la primera perilla es el HP enemigo, nunca la línea.
- **10 corazones.** La vida de 100 pasa a **10 corazones rojos**:
  expulsada = 1 corazón, ataque telegrafiado = 1 corazón (también en
  Hard; Hard ataca más seguido, no más fuerte). Al ganar se restauran
  los 10. **La verde ya no cura**: da escudo (1 por cada 3 verdes) + un
  poco de carga de Corazón, con **tope de 5 escudos** (HUD escudo n/5).
- **Gema cemí.** Piedra de tres puntas, máx 1 en tablero y 1–2 por
  pelea: match con ella = **40 de daño perforante** (pasa escudo y
  cristal), rompe rocas y suelta raíces en su lane, +2 cargas de
  Corazón. Si no se rompe, se va con la siguiente línea.
- **2 jefes nuevos.** **Múcaro** (4º, "El Árbol Hueco"): cada 25 s
  apaga la luz 4 s (tablero tenue, jugable). **Sapo Concho** (5º, "La
  Charca Escondida"): cada 20 s embarra 3 gemas de lodo (no
  intercambiables hasta match adyacente o cambio de gravedad). HP
  Normal 200/270/340/330/260, Hard 500/420/520/400/350.
- **Loop Aventura de 55 nodos.** 10 sombras → jefe, 5 veces. Sombras
  del Quebrantador sin truco, HP 60/80/100 por tramo (Hard ×2); en
  Normal a veces en parejas, en Hard hasta en tríos (HP repartido, mismo
  temporizador). Desbloqueo secuencial, estrellas y Hard por nodo.
  Contador "Sombras liberadas: X/50" en el mapa.
- **Desafío Diario = spawn aleatorio** con regla rara por fecha (líneas
  ×0.65 / Golpes ×2 / ataques ×1.5).
- **Bestiario de 5.** Al liberar cada jefe: dos imágenes por animal
  (corrupta siempre, sana con candado hasta liberarlo), una línea de
  info real sobre el animal (verificada) y una pista de misterio que
  insinúa al siguiente sin nombrarlo.
- **Menú de verdad.** Menú principal, mapa, pausa, Ajustes, Bestiario,
  victoria y derrota con el mismo lenguaje visual (piedra tallada +
  oro, una sola familia de fuente, botones grandes). Ajustes incluye una
  sección Desarrollador que se desbloquea con un código de 4 dígitos y
  permite borrar todo el progreso y empezar de cero (doble
  confirmación). Detalle en `NOTAS-0.6.0.md` y
  `tools/INTEGRACION-060.md`.

Repo: `Vankonig/Projecto-Gravedad` (privado; el proyecto y el bundle
`com.vankonig.proyectogravedad` conservan el nombre del prototipo para no
borrar la app instalada). Swift + SpriteKit + CoreMotion, iPhone, iOS 16+,
nombre visible **Borikén**. IPA sin firmar por GitHub Actions.

El prototipo 0.1.0 lo jugó William: "me parece una locura, me encanta". La
mecánica no se tocó en su esencia: tablero 6x8 fijo al aparato, CoreMotion
en 4 direcciones (funciona con el bloqueo de rotación), swaps solo
perpendiculares que se quedan aunque no hagan match, cadenas, líneas con
gracia tras girar, botones ↺ ↻ como offset manual y HUD que se
reorienta.

## Qué cambió en la 0.5.0

Nombres elegidos por William: la heroína es **CAONA** (taíno documentado:
oro, la del corazón de guanín), el coquí **KUKÚ** y el villano
**EL QUEBRANTADOR**. Progreso, récord de la Mina y claves viejas intactos
(`borikenLiberados` no se toca; lo nuevo vive en `borikenHardLiberados`,
`borikenEstrellas` y `borikenDaily`).

- **Ritmo.** Líneas de combate 7.5/7.0/6.5 → **5.5/5.0/4.5 s** (lateral
  ×1.5), gracia tras girar 3.5 → **3.0 s**; la Mina también aprieta
  (7.0 s al salir, suelo 3.0). Modelo en `tools/balance_050.py` (60
  partidas por celda): el medio gana el juey en ~50 s, la guabá en ~70 y
  el culebrón en ~90; el lento pierde la guabá y el culebrón dos de cada
  tres veces, sobre todo por expulsadas — si en la mano se siente castigo,
  la primera perilla es la línea, no el HP.
- **Giro fluido, misma lógica.** Transición ~0.42 s con easing: HUD que se
  desliza y gira, panel que respira, sensor con confirmación más larga
  (0.10/0.16 s) y deadzone anti-temblor. El tablero se asienta
  determinista al final y los giros a mitad de cascada siguen encolados.
  Prueba en `tools/test_giro_050.py` (9 casos).
- **Menos texto.** Cada nivel abre con UNA línea de misterio ("Algo brilla
  bajo el agua" / "Las raíces se mueven solas" / "Algo respira dentro de
  la cueva"). El truco se descubre jugando; la pista de 5 s sigue.
- **Hard por nivel.** Se desbloquea SOLO al completar ese nivel en Normal
  (candado visible + "Completa el Normal"). HP 500/800/1100, líneas
  4.5/4.0/3.5 s, ataques +2 cada 1.5 s menos, más rocas/raíces, viraje del
  culebrón cada 15 s, gracia 2.5 s. Mismo fragmento, sin duplicar historia.
  Visual violeta (`hard-marco`/`hard-cristal`) + sello HARD. El modelo da
  al bueno 91/121/134 s: por debajo del objetivo 120/150/180, pero subir
  más el HP dejaría al medio por debajo del 30% en Hard 2 y 3 — la perilla
  queda anotada en `NOTAS-0.5.0.md` para el playtest.
- **Estrellas, fragmentos y diario.** 1–3 estrellas por nivel Y dificultad
  (vida restante + tiempo), guardadas y visibles en el mapa. Al liberar,
  el fragmento vuela y el corazón del mapa/título se va cosiendo (fila de
  3 fragmentos). Desafío diario simple por fecha (nivel rota 1-2-3; regla:
  líneas rapidísimas, Golpes ×2 o ataques más lentos), sin servidor; si el
  nivel del día está bloqueado, no se juega.
- **Kukú guía silencioso.** En título, mapa y menú; en pelea salta a la
  gema de la pista (sin texto). Tutorial sin palabras.
- **Splash, intro y menú.** Vuelve el splash de Vankonig Studios (~2 s,
  toque para saltar; `Arranque.splashVankonigActivo = true`): logo en oro,
  Kukú dice «co-quí» dos veces, un fragmento cae y se parte. Intro con
  `intro-0.5.png`, PRESS START latiendo → menú: Aventura (mapa Normal/Hard
  + estrellas), Modo Libre (solo la Mina Libre de siempre), Desafío Diario,
  Bestiario y Ajustes (sonido, vibración, sensibilidad, borrar progreso
  con confirmación). Retrato de Caona en la tarjeta del jugador; El
  Quebrantador como sombra en intro/mapa y una línea corta de amenaza en
  las victorias. Bestiario con los 3 medallones, que se llena DESPUÉS de
  liberar a cada animal.
- **Sin Modo Caos** (decisión de William): no existe en el juego, ni como
  botón ni como texto. La Aventura sigue con swaps solo perpendiculares.
- **Sin música nueva** (recorte honesto): ambiente de siempre; la música
  por zona no salió digna sin composiciones nuevas y no se puso sonido
  barato. El retrato de Caona no cabe dentro de la tarjeta de combate sin
  recortar barras: vive en menú, intro y victoria, no en el HUD de pelea.

## Qué cambió en la 0.4.0

William jugó la 0.3.0 en su iPhone y fue claro: el tablero era muy
pequeño, las barras de ataque y de vida se salían de su espacio y se veían
fuera de lugar, el daño era muy lento porque solo pegaba la roja, y no
quiere presionar botones para pegar ni para multiplicar. Esta versión es
esa frase entera, sin niveles nuevos ni historia nueva. Progreso, récord
de la Mina y el splash dormido, intactos.

- **El tablero manda.** La celda de combate pasa de **47.7 a 59.0 pt** en
  390x844 (tablero 286x381 → **354x472**, panel 382x500; la Mina de 50.3 a
  los mismos 59.0). En 375x667, 45.2 → 51.9; en 430x932, 50.0 → 65.7. El
  límite con números: con 6 columnas y el marco de piedra de 14 pt del
  arte nuevo, una celda de 61 pide un panel de 394 pt y **no cabe en 390**;
  60 lo deja a 1 pt del borde físico; 59 deja 4 pt por lado y franjas de
  172 pt en el eje largo. Llegar a 61 pedía recortar el marco a 8 pt y
  perder medallones y filete por 2 pt de celda. Las cuentas y la
  comprobación de las 4 gravedades en ocho tamaños viven en
  `tools/layout_040.py`, que además alimenta las maquetas
  (`preview-040-vertical.png`, `preview-040-lateral.png`) para que no
  puedan enseñar otro layout.
- **HUD en dos tarjetas, y ninguna barra se puede salir.** Piedra oscura y
  oro, la familia del panel. Cada tarjeta se mide desde el hueco seguro que
  queda de verdad entre el inset y el panel en esa gravedad — la Dynamic
  Island se muda de franja al virar y la tarjeta apretada cambia con ella —
  y todo lo de dentro se coloca con las cuentas de esa tarjeta. Cada barra
  es la misma píldora (`HUDPill`): fracción acotada a 0...1 **y** máscara
  redondeada de `SKCropNode`, así que relleno, fantasma de daño, escudo y
  brillo no pueden salir del marco ni dejar esquinas cuadradas. El ataque ya
  no es una barra: es un **anillo alrededor del medallón** que se llena,
  pulsa en los últimos 2.5 s y lleva la cuenta atrás en una pastilla. El
  Corazón son seis cuentas de guanín que se encienden y el multiplicador un
  ×1.5/×2/×2.5 encendido sobre su barra de tres tramos; la próxima línea
  vive dentro de la tarjeta del animal. ↺ ↻ conservan 42 pt dentro de tu
  tarjeta, sin robar tablero. Lo que se perdió, claro: el retrato baja de
  158 a ~83 pt en vertical, porque esos puntos ahora son tablero.
- **Todo pega solo, y se ve.** Cada match manda luz de su color desde las
  gemas hasta el cristal (~0.25 s en curva), con impacto, sacudida y número
  por color; la azul y la verde mandan además la suya a tu tarjeta y el
  guanín y la amatista a sus indicadores. La lógica cobra el escalón entero
  en papel antes de animarlo y el HUD pinta unos números "vistos" que bajan
  **cuando cada luz impacta**, igualados a la lógica al cerrar el escalón:
  la única diferencia posible es la luz que estás viendo viajar, y la pila
  no cae con daño en el aire, así que giro a mitad de vuelo, pausa, victoria
  y derrota no pueden pillar un proyectil a mitad de camino (el giro se
  encola, la pausa solo abre sin animación y el fin se mira al cerrar).
- **Formas reales y automáticos.** Cuatro en línea o un cruce T/L sueltan un
  **rayo** que limpia la lane entera en dirección de la gravedad (+12);
  cinco o más, un **corazón** que explota el 3x3 (+36). El **Corazón** de
  guanín se dispara solo a las 6 cargas al cerrar la cascada — 38 que
  atraviesan el cristal, rocas fuera, raíces sueltas, en serie si la carga
  da para dos — y la amatista carga el **multiplicador** (3/6/9 cargas =
  ×1.5/×2/×2.5) que se aplica solo al próximo Golpe de Gravedad que cobre;
  girar en vacío nunca lo gasta, y el culebrón te lo puede disparar con su
  viraje. Sin botones de poder: ya no existen.
- **El cristal se raja.** Grietas acumulativas a ≤75/50/25% del fragmento en
  los tres animales, fragmentos violetas al cruzar cada etapa, el brillo
  poseído bajando y la explosión grande al liberar. Contra el culebrón, el
  escudo de cristal destella cuando se come la mitad de un golpe normal: la
  regla se aprende mirando.
- **Pista a los 5 s sin mover** (las líneas van a 6.5-7.5 s: una pista a los
  6 llegaría con la línea cayendo). Una gema que sí cobra respira con anillo
  dorado y un punto marca el destino; la lógica prueba los swaps legales de
  verdad y prefiere el que suelta un especial, una vez por quietud. Si no
  hay swap, la pista honesta es virar el teléfono.
- **Ritmo.** Líneas de combate 7.5/7.0/6.5 s (eran 10/9.5/9; x1.5 de lado),
  expulsada de 6 a 4 de daño, gracia tras girar de 4 a 3.5 s, y la Mina un
  pelo más viva (8.0 s de arranque, aprieta 1 s por minuto, suelo 3.5). Los
  HP suben a 200/325/480 porque ahora pega todo el tablero; el modelo de
  `tools/balance_040.py` da al jugador medio ~58/86/115 s, con la
  advertencia de siempre de que el bot ve todos los swaps y es un suelo
  optimista. Icono nuevo (el coquí aguantando el corazón partido, el mismo
  corazón del juego) y panel redibujado a 1164x1524 para el tablero grande;
  las gemas no se tocaron, rinden a celda de 61.

## Qué cambió en la 0.3.0 (historia)

William jugó la 0.2.0 y pidió tres cosas: gráficos más fluidos, que las
gemas cambiaran de dirección al voltear el celular, y quitar el splash por
el momento. Balance, reglas, niveles, alcance y guardado **intactos**:
progreso y récord sobreviven. El arte (misma piedra tallada, un poco más
moderna, mismos nombres de asset) va por su lado.

- **Sin splash:** abre directo al título. El splash de Vankonig Studios
  sigue entero y dormido en `showSplash()`; **el interruptor es
  `Arranque.splashVankonigActivo` al principio de
  `GameSceneMenus.swift`** — `true` y vuelve, con su toque para saltarlo.
- **Las gemas se reorientan (el arreglo estrella).** «Si caen pero no
  cambian de dirección en base a la dirección del celular»: la caída era
  correcta, el sprite no. Ahora cada gema, roca y raíz aterriza derecha
  según la gravedad **efectiva** (sensor, ↺ ↻ y viraje del culebrón por
  igual; durante los 6 s del jefe el mundo está virado a propósito, gemas
  incluidas, y vuelve solo), con el **mismo ángulo del HUD**
  (`uprightAngle == hudAngle`, un solo sistema). SpriteKit es y-up y
  `zRotation` positivo es antihorario; el arriba local del arte (+y: la
  punta de la gota, el vértice del triángulo) rotado θ queda en
  (-sin θ, cos θ):

  | Gravedad (aparato) | zRotation | Arriba local → | Base → |
  |---|---|---|---|
  | abajo (0,-1) | 0° | (0, 1) | (0,-1) |
  | derecha (1,0) | +90° | (-1, 0) | (1, 0) |
  | arriba (0,1) | +180° | (0,-1) | (0, 1) |
  | izquierda (-1,0) | -90° | (1, 0) | (-1, 0) |

  En los 4 casos la punta apunta contra la caída y la base hacia el suelo.
  La reorientación es animada: ruedan sobre sí mismas mientras viajan
  (camino corto, overshoot de ~4%), las que no cambian de celda ruedan en
  su sitio (0.32 s el cuarto de vuelta, 0.44 el medio), las nuevas nacen
  derechas. Sin contenedor extra: SpriteKit compone posición · rotación ·
  escala, así que la escala del sprite ya es local y el squash va a lo
  largo de la gravedad en las 4 direcciones (nota completa en
  `syncGemNodes`). `tools/test_orientacion.py` lee los ángulos y los
  vectores **del propio Swift** y verifica tabla, squash, las 16
  transiciones y los tiempos: 30 casos.
- **Fluidez con criterio, y más rápido que la 0.2.0, no más lento.**
  Caídas con aceleración real (posición = t²) y duración según la raíz de
  la distancia (cascada de 1 celda ~0.17 s de viaje, 3 celdas ~0.24, giro
  de 6 ~0.44, tope 0.52), stagger por lane y profundidad con tope de
  ~0.06 s (antes hasta 0.11 al azar), estirón en el aire, aplastado de
  0.055 s y rebote corto. Una cascada típica bloquea el input 0.39-0.45 s
  contra 0.52-0.60 de la 0.2.0 (medido en la prueba de orientación); los
  relojes siguen corriendo solo con el tablero quieto. Swaps con arco
  (la que agarraste pasa por encima), ilegal con empujón y temblor,
  selección con anillo dorado que respira. Matches con destello y
  fragmentos de su color (pool con tope de 110), cadenas que escalan
  texto y brillo, Golpe de Gravedad con flash del suelo, sacudida y
  háptico. El animal respira, el aviso pulsa acelerando, los golpes lo
  echan para atrás; barras de vida con fantasma de daño y cargas
  animadas; retrato algo más grande en su misma tarjeta (vertical hasta
  158 pt, lateral hasta 168, sin tapar tablero ni isla). Transiciones de
  0.18 s, botones que se hunden bajo el dedo, cucubanos en título y mapa,
  piedra oscura + filo de oro en botones y paneles, Georgia-Bold (de iOS)
  para los títulos y sombra de verdad en el texto.
- **El mapa baja, como su arte.** El `bg_map` nuevo va catarata y jagüey
  arriba, la ceiba al centro y la cueva abajo, así que los nodos se
  voltearon con él: juey arriba sobre la vereda que baja del jagüey,
  guabá a la derecha del tronco con las raíces a la vista, culebrón a la
  izquierda de la boca con la cueva encendida al lado (centros a
  205/408/642 pt desde arriba en 390x844, con topes para iPhones cortos;
  detalle en `showMap()`). Como el mapa ahora es de día, el velo subió de
  0.26 a 0.38 y los puntos de la vereda llevan halo oscuro, para que el
  oro se lea. El fondo de combate sigue clavado al aparato en las 4
  gravedades (aspect-fill centrado, nunca se rota ni deja bordes): lo que
  vira es el mundo — tablero, gemas y HUD —, no la isla.
- **Rendimiento:** `preferredFramesPerSecond` = el máximo de la pantalla
  (120 en ProMotion, 60 si no; sin cap tonto), texturas cacheadas una vez,
  pool de chispas con tope, cero nodos por frame, las etiquetas de reloj
  solo se reescriben si el texto cambió, los `.wav` se leen del disco una
  vez y los generadores hápticos se reusan. Toda animación acaba en un
  estado determinista: `snapGemsToLogic()` clava cada pieza a su celda,
  ángulo, escala y alfa al cerrar cada sincronización, los giros a mitad
  de cascada se siguen encolando y se aplican con el tablero quieto, y la
  pausa solo abre sin animación en curso.

## Cómo se juega el combate

Desliza gemas de lado a lado y vira el teléfono para que todo caiga hacia
otro borde. **Todo match pega solo**; cada color pega a su manera:

| Gema | Por gema cobrada | Match de 3 |
|---|---|---|
| Hematita roja (hexágono) | 7 de daño | 21 |
| Crisocola azul (gota) | 3 de daño + 4 de escudo (tope 40) | 9 + 12 de escudo |
| Serpentinita verde (cuadrado) | 3 de daño + 3 de cura | 9 + 9 de vida |
| Guanín dorado (triángulo) | 5 de daño que atraviesa el cristal + 1 carga del Corazón | 15 + 3 cargas |
| Amatista violeta (rombo) | 4 de daño + 1 carga del multiplicador | 12 + 3 cargas |

- **La forma manda.** Cuatro en línea o un cruce T/L: **rayo** que cobra la
  lane entera en dirección de la gravedad y pega +12 planos además de las
  gemas. Cinco o más: **corazón** que explota el 3x3 y pega +36. Las gemas
  barridas o explotadas cobran lo suyo (daño, escudo, cura y cargas) una
  sola vez, y el rayo y el corazón rompen también las rocas que tocan. El
  viejo bonus de "la extra vale doble" ya no existe. Solo en combate: la
  Mina conserva sus reglas.
- **Cadenas:** el escalón x2 vale doble entero, el x3 triple — daño, golpes
  planos, escudo, cura y cargas.
- **GOLPE DE GRAVEDAD:** los matches de la cascada *inmediata* tras un
  cambio de gravedad — sensor, botones ↺ ↻, el viraje forzado del culebrón
  y la vuelta de la gravedad a su sitio — pegan **+4 por cada gema cobrada,
  del color que sea**, y todo el daño del escalón cuenta como daño de
  gravedad. Tres rojas quietas = 21; las mismas tres virando = 33.
- **Dos automáticos, cero botones.** El **Corazón** (6 cargas de guanín, sin
  tope: el excedente no se pierde) se dispara solo con el tablero ya
  asentado: 38 que atraviesan el cristal, rompe todas las rocas y suelta
  todas las raíces, y si su limpieza recarga otro, sale otro. El
  **multiplicador de amatista** (3 cargas ×1.5, 6 ×2, 9 ×2.5) se aplica
  solo al próximo Golpe de Gravedad que cobre algo, se gastan solo las
  cargas del umbral y girar en vacío lo devuelve entero. La amatista que
  caiga durante el Golpe carga el siguiente.
- **Vida 100.** El escudo absorbe primero, siempre. Una gema expulsada por
  desborde hace **4 de daño**; una roca expulsada, nada. El ataque se ve
  venir en el anillo del medallón, con cuenta atrás y 2.5 s de pulso. Los
  relojes solo corren con el tablero quieto. Si la cascada que te deja a
  cero también libera al animal, lo liberaste: la victoria manda, y los
  Corazones se resuelven enteros antes de mirar el fin.

## Los 3 niveles

1. **La Vereda Mojada — Juey Enredado.** Fragmento **200**, ataca cada 12 s
   por 8 y tira **2 rocas** (tope 6 en tablero), líneas cada **7.5 s**. La
   roca **cae con la gravedad y la empuja la línea**, como una gema pesada:
   virar recoloca el problema en vez de dejarlo clavado. No se intercambia
   ni hace match; se rompe con un match pegado (ortogonal), con un rayo o un
   corazón que la toque, o con el Corazón automático.
2. **Las Raíces de la Ceiba — Guabá de las Raíces.** Fragmento **325**, ataca
   cada 11 s por 10 y enreda **4 gemas en raíces** (tope 8, siempre quedan
   al menos 8 libres: el tablero no se puede morir), líneas cada **7.0 s**.
   La enredada no se mueve con el dedo pero cae con sus raíces y sí se cobra
   en un match, un rayo o una explosión. **Cambiar la gravedad suelta todas
   las raíces** — el nivel te enseña a virar.
3. **La Boca de la Cueva — El Culebrón.** Fragmento **480**, ataca cada 11 s
   por 12, líneas cada **6.5 s**, y dos trucos. **Escudo de cristal:** el
   daño normal entra al 50% (hacia arriba, mínimo 1: reducido, nunca cero,
   y se ve el destello violeta comérselo), el guanín y los corazones enteros
   y el Golpe de Gravedad al 150%. El mismo match de 3 rojas: 11 quieto, 50
   virando, 75 virando con el ×1.5 de amatista. **Viraje forzado:** cada 20 s,
   con 3 s de aviso en su tarjeta ("se enrosca…", sin tapar el tablero), suma
   un cuarto de vuelta a la gravedad (alterna ↻ y ↺) y a los 6 s lo suelta
   solo; mientras tanto no ataca además, y el anillo se pone violeta con la
   cuenta de la vuelta. Las dos cascadas son Golpes de Gravedad, multiplicador
   incluido: el culebrón se puede pegar a sí mismo con tu propio ×2.

Líneas: x1.5 de intervalo con gravedad lateral (la profundidad baja de 8 a
6), gracia de 3.5 s tras girar una vez por ciclo, 4 líneas de arranque sin
matches hechos. En combate no hay botón +LÍNEA ni botones de poder: el ritmo
lo manda el nivel y tus manos son el dedo y el giro. Progreso secuencial en
UserDefaults (`borikenLiberados`), los liberados se rejuegan, derrota con
reintento inmediato sin pasar por la intro.

De dónde salen los HP: `tools/balance_040.py`, tablero de verdad con una
mano imperfecta, 80 partidas por celda. Jugador medio 57.6/85.6/115.2 s y
80/80 en los tres; el lento pierde la guabá y el culebrón un tercio de las
veces, sobre todo por expulsadas con las líneas rápidas — si en la mano se
siente castigo, la primera perilla es la línea (7.0/6.5 → 7.5/7.0), no el
HP. Y el 5+ es raro de verdad en el modelo (0.01-0.09 por partida; el rayo,
1-2): una persona que acomoda la pila verá más, pero si William no los ve,
el arreglo es de frecuencia, no de daño.

## Mina Libre

El prototipo tal cual, con el tablero grande y un pelo más de ritmo: 10
corazones, una gema expulsada cuesta uno, cadena x2+ devuelve uno, +LÍNEA da
+75, líneas desde 8.0 s apretando 1 s por minuto hasta 3.5, récord guardado.
Sin rayos ni corazones de forma, para no moverle el feel más de lo que ya lo
mueve el ritmo; la pista de los 5 s sí vive aquí también. Ojo honesto: el
récord no se toca, pero una partida nueva tiene ~10% más de gemas en los
primeros dos minutos. Las decisiones del prototipo (tablero fijo al aparato,
sensor con umbral + histéresis + confirmación, botones como offset, desborde
por corazones y no muerte instantánea, 5 gemas por color Y forma) están
comentadas en `GameScene.swift` y `BoardLogic.swift`.

## El layout en las 4 gravedades

El problema central, ahora con el tablero primero. En coordenadas del
jugador hay dos mundos (390x844, celda 59.0, tablero 354x472, panel 382x500):

- **Vertical:** franjas de 172 pt arriba/abajo y 4 a los lados. Tarjeta del
  animal arriba (374x103 con la isla en su franja, 374x108 sin ella) y la
  tuya abajo (374x104 / 374x103). Nada más en pantalla que tablero y dos
  tarjetas.
- **Lateral:** pantalla 844x390, 172 pt a **cada lado** y 4 arriba/abajo. Las
  tarjetas se ponen de pie, 340 de alto; la del lado de la Dynamic Island
  sale de 103 pt de ancho y la otra de 128, con el interior apilado de
  verdad (nombre en dos líneas, etapa del cristal en texto, chips en
  columna), no el vertical estirado.

En un iPhone corto (375x667, celda 51.9) se reservan 112 pt de franja por
extremo: tarjetas de 331x97 en vertical y 97x340 de lado. En 430x932 (celda
65.7), 414x108 y 120-145 de lado. Los insets seguros se traducen a
coordenadas del jugador en cada gravedad y cada tarjeta nace del hueco entre
su inset y el panel, así que nada se mete bajo la isla y nada tapa el tablero
por construcción; `tools/layout_040.py` lo comprueba en ocho tamaños y las
cuatro gravedades, y las maquetas salen de esas mismas cuentas. El tacto: la
celda más pequeña de todas (51.9 en el SE) sigue por encima de los 44 pt de
dedo, y ↺ ↻ y pausa conservan 42. Compromiso honesto: el retrato es más
pequeño que en la 0.3.0 y en lateral la tarjeta de la isla es estrecha; a
cambio el tablero es el juego.

Pausa congela todo (líneas, ataques, viraje, sensor), solo abre sin animación
en curso y cabe de lado. Al volver, el tablero se queda exacto y el sensor se
re-sincroniza por debajo — salvo que pidieras "Centrar sensor", que sí se
aplica. Salir al mapa resetea offsets (también el del jefe), relojes y pista:
no hay temporizadores sueltos en todo el juego, todo vive en `update()`.

## Código y pruebas

- `BoardLogic.swift` + `CombatLogic.swift`: lógica pura sin SpriteKit
  (formas reales y especiales en papel, paquetes de daño por color, Corazón y
  multiplicador automáticos, cristal por etapas, pista, números y progreso).
  `GameScene.swift` es el núcleo (giro, sensor, cascadas de la Mina, tacto),
  `GameSceneCombat.swift` las tarjetas y los relojes, `GameSceneHUD.swift`
  las piezas del HUD (tarjeta, píldora recortada, chips), `GameSceneEffects.swift`
  la luz que pega y `GameSceneMenus.swift` las pantallas. El contrato de
  integración de la 0.4.0 está en `tools/INTEGRACION-040.md` y el arte en
  `tools/ARTE-040.md`.
- Espejos en Python y **209 casos** con `python3 tools/test_logic.py`, **30 de
  orientación y tiempos** con `python3 tools/test_orientacion.py` (lee los
  ángulos del Swift, no una copia), el balance en `tools/balance_040.py` y el
  layout en `tools/layout_040.py`. En la máquina de desarrollo no hay Swift;
  si cambia una regla, cambian el Swift y su espejo.
- Rendimiento: 120/60 según la pantalla, texturas cacheadas, pools con tope
  para chispas (110), luz en vuelo (40) y fragmentos (30) — si una cadena pide
  más luz de la que cabe, el golpe llega igual y solo se ven menos luces —,
  cero nodos por frame (el anillo de ataque redibuja su path solo cuando la
  fracción se movió, la pista se calcula una vez por quietud, las etiquetas de
  reloj solo se reescriben si el texto cambió) y toda animación acaba en un
  estado determinista.
- Arte y sonidos por contrato de nombres (`gem0-4`, `heart`, `rock`, `roots`,
  `enemy1-3`, `cracks1-3`, `shard1-2`, `bg_title`, `bg_map`, `bg_n1-3`,
  `background`, `panel`, `spark`; efectos `.wav` + `ambience.wav` opcional). El
  código sobrevive si falta un asset: color plano en su sitio, silencio si no
  hay ambiente, nunca crash ni X roja.

## Qué probar en el iPhone (en este orden, 0.4.0)

1. **El tablero y las tarjetas, en las 4 gravedades.** ¿El tablero se siente
   el juego por fin? ¿Ninguna barra se sale de su píldora, ni llena, ni con el
   fantasma de daño, ni con el escudo a tope? ¿Nada bajo la isla de lado ni
   boca abajo, y el dedo llega cómodo a las gemas del borde y a ↺ ↻?
2. **Todo pega solo.** Match de cada color: ¿la luz sale de las gemas, llega
   al cristal y la barra baja cuando impacta, con su número? Azul y verde a tu
   tarjeta, guanín y amatista a sus indicadores. ¿Se lee sin que el juego se
   sienta lento? (Un escalón espera ~0.34 s a que impacte la luz, contra 0.20
   de antes: es el precio de verlo, y si pesa, se acorta el vuelo.)
3. **Formas y automáticos.** Cuatro en línea y una T/L (rayo en la lane, en
   dirección de la gravedad), un 5 si sale, dos matches dorados seguidos (el
   Corazón solo, sin tocar nada) y una amatista antes de virar (×1.5 encendido
   y el Golpe diciéndolo). Gira en vacío con el multiplicador listo: no se
   puede gastar.
4. **El cristal y el anillo.** ¿Se ven las grietas a 75/50/25% y los fragmentos
   al cruzar? ¿El anillo de ataque se lee de reojo y pulsa al final? Contra el
   culebrón: el destello violeta cuando el cristal se come un golpe normal, su
   viraje con tu multiplicador cargado y la vuelta.
5. **Ritmo y balance, lo que solo tu mano sabe.** Líneas 7.5/7.0/6.5: ¿ritmo o
   castigo? ¿Cuánto dura cada pelea de verdad? ¿Ves rayos? ¿El Corazón sale lo
   bastante? La pista a los 5 s: ¿ayuda o molesta?
6. **Lo de siempre:** progreso y récord intactos, sin splash, pausa de lado,
   giro a mitad de cascada y de luz en vuelo, salir al mapa a mitad, reintento,
   Mina Libre grande y con su ritmo nuevo, y el icono en la pantalla de inicio.

## Límites conocidos

- **El 5+ es raro** (ver los niveles): nadie debe prometer un corazón de forma
  por pelea. Si no se ven, el arreglo es de frecuencia — por ejemplo que el
  cruce 4+3 sea corazón — antes de tocar daños.
- **No compilado localmente:** no hay toolchain de Swift en la máquina de
  desarrollo. La lógica está probada por los espejos (209 + 30) y el Swift
  revisado a mano (tipos, opcionales, APIs iOS 16, sin force unwraps), pero la
  primera compilación de verdad es la de GitHub Actions; si falla,
  `ci-output/error-log.txt` trae el log. Sitios marcados: la tupla comparada
  con `>` en `findHint`, la clausura `root` mutando `parent` en
  `findMatchStep`, el tipo anidado `DamagePacket.Source` y los componentes
  nuevos del HUD (`SKCropNode`, arcos del anillo).
- **El balance es de bot, no de mano:** tiempos y HP salen de simulación con
  visión parcial pero enumeración completa de swaps. El playtest de William
  manda.
- El retrato del animal se trata como medallón de combate (cuadrado con su
  marco), no como sprite transparente sobre el fondo, y en la 0.4.0 es más
  pequeño a propósito.
- Sin música (efectos + ambiente opcional), sin iPad, sin online, sin más
  historia que la que cabe en una línea por nivel.
- **Formato de assets que el workflow remoto realmente lee:
  `assets-b64/<nombre>/chunk-000` con SOLO la ruta destino, y
  `chunk-001`, `chunk-002`... con el base64 en trozos** (orden de
  `sorted()`). `AssetsBase64/*.b64` (primera línea = ruta destino) queda
  como fuente; `python3 tools/make_assets_b64.py` regenera `assets-b64/`
  desde ahí. Si cambias arte o sonidos, corre después `make_assets_b64.py`
  o el build saldrá con los viejos. **En la 0.4.0 hay que correrlo antes de
  subir** (icono, panel, `cracks1-3` y `shard1-2` nuevos).
- **En la 0.5.0 ya se corrió**: 12 assets nuevos (`intro-0.5`, `caona-retrato`,
  `kuku`, `kuku-salta`, `quebrantador-sombra`, `splash-vankonig`,
  `fragmento-corazon`, `hard-marco`, `hard-cristal`, `bestiario-juey/guaba/culebron`)
  en `AssetsBase64/` + `assets-b64/` (68 assets en total), con sus
  `.imageset/Contents.json` creados. El decode se verificó localmente
  (PNG íntegros, dimensiones correctas).

## Build

`workflow-build-ipa.yml.txt` es la copia exacta e inerte del workflow que
vive en el repo (la GitHub App no puede escribir en `.github/workflows/`;
manda el remoto, ver formato de assets arriba). El workflow decodifica
`assets-b64/`, genera el proyecto con XcodeGen — las fuentes son la carpeta
`ProyectoGravedad` entera, así que los archivos nuevos entran solos —,
compila sin firmar y deja en `ci-output/` el estado, el IPA en trozos
base64 o el log de error.
