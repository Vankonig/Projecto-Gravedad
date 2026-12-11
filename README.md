# Borikén: El Corazón Roto — beta 0.3.0 (build 4)

Vankonig Studios. Match-3 original donde **virar el teléfono cambia la
gravedad del tablero**. El corazón de cuarzo de la isla se partió y los
fragmentos tienen a los animales poseídos: no se mata a nadie, se
**liberan**. Esta beta son 3 niveles de combate y nada más — la historia
no se apresura, no hay protagonista con nombre todavía — más el prototipo
entero conservado como **Mina Libre**. Todo el arte, los sonidos y el
código son nuestros.

Repo: `Vankonig/Projecto-Gravedad` (privado; el proyecto y el bundle
`com.vankonig.proyectogravedad` conservan el nombre del prototipo para no
borrar la app instalada). Swift + SpriteKit + CoreMotion, iPhone, iOS 16+,
nombre visible **Borikén**. IPA sin firmar por GitHub Actions.

El prototipo 0.1.0 lo jugó William: "me parece una locura, me encanta". La
mecánica no se tocó en su esencia: tablero 6x8 fijo al aparato, CoreMotion
en 4 direcciones (funciona con el bloqueo de rotación), swaps solo
perpendiculares que se quedan aunque no hagan match, cadenas, líneas con
gracia de 4 s tras girar, botones ↺ ↻ como offset manual y HUD que se
reorienta.

## Qué cambió en la 0.3.0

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
otro borde. Cada color hace una cosa:

| Gema | Efecto por gema | Match de 3 |
|---|---|---|
| Hematita roja (hexágono) | 6 de daño | 18 |
| Crisocola azul (gota) | 4 de escudo (tope 40) | 12 |
| Serpentinita verde (cuadrado) | 3 de cura | 9 |
| Guanín dorado (triángulo) | 1 carga del Corazón (cuesta 9) | 3 |
| Amatista violeta (rombo) | 1 carga de Gravedad (cuesta 8) | 3 |

- **Cadenas:** el escalón x2 vale doble entero, el x3 triple — daño,
  escudo, cura y cargas.
- **4 o más del mismo color** en un escalón: cada gema extra vale **doble**
  (4 rojas = 30, 5 = 42). No hay gema especial de 4+ en esta beta; ver
  límites.
- **GOLPE DE GRAVEDAD:** los matches de la cascada *inmediata* tras un
  cambio de gravedad — sensor, botones ↺ ↻, el viraje forzado del culebrón
  y la vuelta de la gravedad a su sitio — pegan **+4 por cada gema cobrada,
  del color que sea**, y todo el daño del escalón cuenta como daño de
  gravedad. No cuentan los matches de un swap (aunque las gemas caigan
  después), ni los que trae una línea, ni los que deje un poder. Tres rojas
  quietas = 18; las mismas tres virando = 30. Tiene texto, sonido y
  vibración propios.
- **Dos poderes, dos botones.** **Corazón** (doradas, 9): 42 de daño que
  atraviesa el cristal del jefe, rompe todas las rocas y suelta todas las
  raíces. **Gravedad Cargada** (violetas, 8): +10 de escudo ya y el próximo
  Golpe de Gravedad que cobre algo pega **doble** (girar sin cobrar no la
  gasta).
- **Vida 100.** El escudo absorbe primero, siempre. Una gema expulsada por
  desborde hace **6 de daño**; una roca expulsada, nada. El ataque enemigo
  se ve venir: barra de reloj, cuenta atrás y 2.5 s de aviso con el retrato
  pulsando. Los relojes solo corren con el tablero quieto, así una cadena
  larga nunca te castiga dos veces. Si la cascada que te deja a cero también
  libera al animal, lo liberaste: la victoria manda.

## Los 3 niveles

1. **La Vereda Mojada — Juey Enredado.** Fragmento 150, ataca cada 12 s
   por 8 y tira **2 rocas** (tope 6 en tablero), líneas cada 10 s. La roca
   **cae con la gravedad y la empuja la línea**, como una gema pesada: virar
   recoloca el problema en vez de dejarlo clavado, y settle/líneas/desborde
   siguen con una sola regla por lane. No se intercambia ni hace match; se
   rompe con un match pegado (ortogonal) o con el Corazón.
2. **Las Raíces de la Ceiba — Guabá de las Raíces.** Fragmento 200, ataca
   cada 11 s por 10 y enreda **4 gemas en raíces** (tope 8, siempre quedan
   al menos 8 libres: el tablero no se puede morir), líneas cada 9.5 s. La
   enredada no se mueve con el dedo pero cae con sus raíces y sí se cobra en
   un match. **Cambiar la gravedad suelta todas las raíces** — el nivel te
   enseña a virar.
3. **La Boca de la Cueva — El Culebrón.** Fragmento 280, ataca cada 11 s
   por 12, líneas cada 9 s, y dos trucos. **Escudo de cristal:** el daño
   normal entra al 40% (hacia arriba, mínimo 1: reducido, nunca cero), el
   Golpe de Gravedad pega **doble** y el Corazón atraviesa entero. El mismo
   match de 3 rojas: 8 quieto, 60 virando. **Viraje forzado:** cada 20 s,
   con 3 s de aviso ("se enrosca…"), suma un cuarto de vuelta a la gravedad
   (alterna ↻ y ↺) y a los 6 s lo suelta solo; mientras tanto no ataca
   además. Gravedad = física + manual + jefe, con el offset del jefe
   separado y temporal a propósito: si se quedara, el HUD nunca volvería a
   leerse derecho por mucho que viraras el teléfono. Puedes jugar de lado
   unos segundos, contrarrestarlo con ↺ ↻ o esperar la vuelta — y las dos
   cascadas son Golpes de Gravedad, así que el culebrón se puede pegar a sí
   mismo.

Líneas: x1.5 de intervalo con gravedad lateral (la profundidad baja de 8 a
6), gracia de 4 s tras girar una vez por ciclo, 4 líneas de arranque sin
matches hechos. En combate no hay botón +LÍNEA: el ritmo lo manda el nivel
y los botones son los poderes. Progreso secuencial en UserDefaults
(`borikenLiberados`), los liberados se rejuegan, derrota con reintento
inmediato sin pasar por la intro.

De dónde salen los HP: simulación sobre los espejos de `tools/` con un bot
que ve todos los swaps y giros posibles. Con 110/150/220 ganaba en 60-85 s
casi sin perder vida; 150/200/280 le da ~1.5-2 min óptimos, que virando un
teléfono de verdad es una pelea de 2-3 min. William es el playtester: todos
los números viven en `CombatBalance` y `LevelSpec` (CombatLogic.swift).

## Mina Libre

El prototipo tal cual: 10 corazones, una gema expulsada cuesta uno, cadena
x2+ devuelve uno, +LÍNEA da +75, el ritmo aprieta con los niveles, récord
guardado. Las decisiones de diseño del prototipo (tablero fijo al aparato,
sensor con umbral + histéresis + confirmación, botones como offset,
desborde por corazones y no muerte instantánea, 5 gemas por color Y forma)
están comentadas en `GameScene.swift` y `BoardLogic.swift`.

## El layout en las 4 gravedades

El problema central. En coordenadas del jugador hay dos mundos (iPhone de
390x844, celda de combate 47.7 pt, tablero 286x381, panel 314x409):

- **Vertical:** pantalla 390x844, franjas de 217 pt arriba/abajo y 38 a los
  lados. Animal arriba (retrato a la izquierda, vida, reloj de ataque y
  avisos a la derecha), tú abajo: vida y escudo pegados al tablero y una
  sola fila de manos ↺ · Corazón · Gravedad · ↻, pausa en la esquina.
- **Lateral:** pantalla 844x390, 217 pt a **cada lado** y 38 arriba/abajo.
  El HUD se muda: animal a la izquierda del jugador, vida, poderes apilados
  y botones a la derecha. La barra de la próxima línea es lo único que vive
  en la franja corta, pegada al tablero.

En un iPhone corto (375x667, celda 45.2, panel 299x389) las franjas largas
son de 139 pt: tarjeta y retrato se encogen con la franja, los botones
conservan tamaño de dedo (poderes 88x82, giro Ø42). Los insets seguros se
traducen a coordenadas del jugador en cada gravedad, porque la Dynamic
Island está clavada al aparato igual que el tablero: cuando cae en una
franja, la tarjeta se estrecha en vez de meterse debajo. Compromiso: la
celda de combate es ~3 pt menor que la de la Mina (47.7 contra 50.3) y el
retrato lateral puede ser más pequeño según el lado. Nada tapa el tablero
en ninguna gravedad.

Pausa congela todo (líneas, ataques, viraje, sensor) y cabe de lado. Al
volver, el tablero se queda exacto y el sensor se re-sincroniza por debajo
— salvo que pidieras "Centrar sensor", que sí se aplica. Salir al mapa
resetea offsets (también el del jefe) y relojes: no hay temporizadores
sueltos en todo el juego, todo vive en `update()`.

## Código y pruebas

- `BoardLogic.swift` + `CombatLogic.swift`: lógica pura sin SpriteKit
  (tablero con rocas/raíces; números, efectos, cristal, progreso).
  `GameScene.swift` es el núcleo (giro, sensor, cascadas, tacto),
  `GameSceneCombat.swift` el combate y su HUD, `GameSceneMenus.swift` las
  pantallas.
- Espejos en Python (`tools/board_logic_mirror.py`,
  `tools/combat_logic_mirror.py`) y **171 casos ejecutables** con
  `python3 tools/test_logic.py` (108 del prototipo + 63 de la beta: rocas
  en 4 gravedades, raíces y sus topes, colores, 4+, cadenas, Golpe de
  Gravedad, cristal, poderes, desbloqueo), más **30 de orientación y
  tiempos** con `python3 tools/test_orientacion.py` (0.3.0; lee los
  ángulos del Swift, no una copia). En la máquina de desarrollo no
  hay Swift; si cambia una regla, cambian el Swift y su espejo.
- Arte y sonidos por contrato de nombres (`gem0-4`, `heart`, `rock`,
  `roots`, `enemy1-3`, `bg_title`, `bg_map`, `bg_n1-3`, `background`,
  `panel`, `spark`; efectos `.wav` + `ambience.wav` opcional). El código
  sobrevive si falta un asset: color plano en su sitio, silencio si no hay
  ambiente, nunca crash ni X roja.

## Qué probar en el iPhone (en este orden, 0.3.0)

1. **Arranque:** ¿abre directo al título, sin splash? ¿Tu progreso y tu
   récord de la Mina siguen ahí?
2. **Las gemas derechas, en las 4:** vira despacio a cada lado y también
   boca abajo. ¿La punta de la gota azul apunta siempre en contra de la
   caída y la base del triángulo dorado queda hacia el suelo, igual que
   se lee el HUD? ¿Ruedan mientras caen, y las que no se mueven de celda
   ruedan en su sitio? Prueba también ↺ ↻ sin virar el teléfono, y el
   viraje del culebrón (6 s virado a propósito y vuelta sola).
3. **Giro a mitad de cascada:** vira justo cuando estén cayendo o
   explotando, varias veces seguidas y en sentidos contrarios. Nada debe
   quedar a mitad de rotación, duplicado, estirado ni fuera de su celda.
4. **Fluidez y ritmo:** ¿las caídas se sienten con peso pero el juego no
   se siente más lento? Swap con arco, swap ilegal (contra la gravedad,
   roca, raíces), gema agarrada que respira, cadena x2/x3, Golpe de
   Gravedad con su flash. ¿Algún tirón en cascadas grandes?
5. **El animal:** ¿respira, se ve venir el ataque, el golpe lo echa para
   atrás y la barra enseña el daño en claro un instante? ¿El retrato más
   grande tapa algo de lado o se mete bajo la isla?
6. Lo de siempre: pausa de lado, salir al mapa a mitad, reintento, Mina
   Libre intacta, y si el balance de la 0.2.0 te sigue pareciendo justo
   (no se tocó ni un número).

## Límites conocidos

- **Sin gema especial de 4+** (recorte deliberado): una pieza nueva con su
  arte, su swap y su explosión arriesgaba la beta entera. En su sitio, el
  bonus de gema extra doble, dicho en la intro de cada nivel.
- **No compilado localmente:** no hay toolchain de Swift en la máquina de
  desarrollo. La lógica está probada por los espejos y el Swift revisado a
  mano (tipos, opcionales, APIs iOS 16, sin force unwraps), pero la primera
  compilación de verdad es la de GitHub Actions; si falla,
  `ci-output/error-log.txt` trae el log.
- **El balance es de bot, no de mano:** tiempos y HP salen de simulación
  con visión perfecta. El playtest de William manda.
- El retrato del animal se trata como medallón de combate (cuadrado con su
  marco), no como sprite transparente sobre el fondo.
- Sin música (efectos + ambiente opcional), sin iPad, sin online, sin más
  historia que la que cabe en una línea por nivel.
- **Formato de assets que el workflow remoto realmente lee:
  `assets-b64/<nombre>/chunk-000` con SOLO la ruta destino, y
  `chunk-001`, `chunk-002`... con el base64 en trozos** (orden de
  `sorted()`). `AssetsBase64/*.b64` (primera línea = ruta destino) queda
  como fuente; `python3 tools/make_assets_b64.py` regenera `assets-b64/`
  desde ahí. Si cambias arte o sonidos, corre después `make_assets_b64.py`
  o el build saldrá con los viejos.

## Build

`workflow-build-ipa.yml.txt` es la copia exacta e inerte del workflow que
vive en el repo (la GitHub App no puede escribir en `.github/workflows/`;
manda el remoto, ver formato de assets arriba). El workflow decodifica
`assets-b64/`, genera el proyecto con XcodeGen — las fuentes son la carpeta
`ProyectoGravedad` entera, así que los archivos nuevos entran solos —,
compila sin firmar y deja en `ci-output/` el estado, el IPA en trozos
base64 o el log de error.
