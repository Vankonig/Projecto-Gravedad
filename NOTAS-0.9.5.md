# Borikén 0.9.5 build 26 (local, sin IPA ni push)

Base 0.9.4 build 25. Alcance cerrado por William el 2026-12-13;
la sugerencia 5 quedó pendiente y NO se implementó.

## Previa y centrado
- Sello HARD/CAOS bajado de y=20 a y=4, centrado x=0, libre bajo
  la imagen y el marco Hard (borde inferior y=23) en Sombras y
  los 5 animales. Misterio a y=-26. Nombre de previa a y=186.
- Títulos de panel contenido 510 activos al mismo nivel y=186 y
  centrados: Diario, Ajustes (196→186), Mapa, Pausa, Victoria,
  Derrota y nombre de previa. Excepciones: Dificultad (panel 500,
  retrato sobre el título), GameOver (panel 340), keypad dev
  (subpanel propio), menú principal (sin título textual), intro
  (título pintado en el arte).
- Sin etiquetas alineadas a izquierda/derecha en la escena.

## Kukú vuela solo
- Carga más fácil: antes 30 a 3/gema = 10 gemas verdes/azules;
  ahora 32 a 4/gema = **8 gemas** (-20%).
- Automático al llenarse el anillo, sin apretar; tocarlo no hace
  nada. Vuela recto por la mejor fila horizontal cantando
  «co-quí» (nunca croa): valor gema=2, Sol/Cemí=+3 extra, roca
  rota=1 (una fila de 5 con Sol gana a una de 6 sin especial).
- La fila rompe como match: daño por color, cargas de Corazón,
  multiplicador, anillo de Caona y del propio Kukú; Sol/Cemí de
  la fila hacen sus efectos y las rocas se rompen.
- Portrait de Kukú separado a la derecha de Caona. Barras de
  Caona y Kukú redondas: anillo alrededor de cada portrait, sin
  tapar corazones ni pausa en las 4 gravedades. Hit de Caona
  para supers intacto.
- Caona brilla azul suave con Tiempo Quieto listo (mitad) y
  violeta suave con Cuatro Cielos listo (lleno); sin borde
  dorado permanente.
- Efectos majestuosos: Tiempo Quieto azul hielo con anillo de
  luz detenida y 24 motas suspendidas en el filo del panel;
  Cuatro Cielos violeta con remolino de 16 ráfagas tangenciales
  (viento en 4 direcciones). Solo el filo: no tapan el tablero,
  nodos con tope y limpieza al acabar. Sonidos existentes en
  capas (special/shield/rotate).

## Sol y Cemí
- Persisten hasta cobrarlos o salir expulsados; la línea nueva
  ya no los retira. Pueden coexistir.
- Tiradas independientes: 18% Cemí y 18% Sol desde la 2ª línea,
  máximo 1 de cada una. Se conserva el tope por pelea anterior
  (1 en Sombras, 2 en jefe).
- Brillo suave pulsante tras cada una (dorado Sol, violeta Cemí).

## Expulsadas
- **1 corazón por gema expulsada** en combate (Sol/Cemí
  incluidas); rocas expulsadas 0. Sugerencia 1: **tope de 2
  corazones por línea** que entra. Vida normal 5 (6 con amuleto
  de corazón). Sin compensación en HP ni ataques por esto.

## Ataques enemigos más rápidos (-0,5 s, sin compensar)
- Jefes Normal: 9/8/8/7/7 → **8,5/7,5/7,5/6,5/6,5 s**
- Jefes Hard: 7,5/6,5/6,5/5,5/5,5 → **7/6/6/5/5 s**
- Jefes Caos: 6,5/5,5/5,5/4,5/4,5 → **6/5/5/4/4 s**
- Sombras Normal/Hard/Caos (base): 9/7,5/6 → **8,5/7/5,5 s**
  (en dúo/fusión mandan los intervalos propios de abajo).

## Animales: Hard x2, Caos x3 (respecto a Normal actual)
| Animal | Normal | Hard antes→ahora | Caos antes→ahora |
|---|---|---|---|
| Juey | 225 | 660→**450** | 510→**675** |
| Guabá | 300 | 555→**600** | 480→**900** |
| Culebrón | 390 | 690→**780** | 570→**1170** |
| Múcaro | 375 | 525→**750** | 510→**1125** |
| Sapo | 300 | 480→**600** | 435→**900** |

Auditoría de progresión: en cada animal, Normal < Hard < Caos en
HP (x1/x2/x3), intervalo de ataque (-1,5/-2,5 s), línea (más
rápida) y trucos (más seguidos, más rocas/raíces). Entre tramos,
ataques y líneas se aceleran o igualan y las habilidades escalan
(rocas→raíces→viraje+escudo→oscuridad→lodo); el HP tiene pico en
el Culebrón (390) y baja en Múcaro/Sapo (375/300) como en la
base actual, compensado en diseño por ataques más rápidos y
trucos. No se tocó el HP Normal.

## Sombras Hard: dúo negra + violeta
- Todos los niveles Hard: exactamente 2, una negra y una
  violeta, centradas sin taparse, cada una con su barra de vida
  compacta apilada (nombre + HP) y su ataque propio.
- HP total Hard intacto, mitad y mitad: 330=165+165,
  435=218+217, 540=270+270 (tramos 3-5).
- Ataques: negra cada 9 s, violeta cada 11 s desfasada 4,5 s;
  1 corazón cada una. El daño entra primero a la negra; al
  caer, su barra va a 0, se atenúa y deja de atacar.
- La violeta prepara el truco de nodos pares. Aviso pulsante de
  la que viene + texto ES/EN; explicación en la previa y Diario.

## Sombras Caos: fusión negra+violeta
- Una sola entidad fundida (mitad negra, mitad violeta, costura
  al centro), una barra de fusión, HP total Caos intacto
  (360/465/555/555/555), dos ataques distintos por tramo:
  negra cada 5,5 s (1 corazón + efecto), violeta cada 8,5 s
  desfasada 4,25 s (efecto sin corazón). Sin compensar.

| Tramo | Negra | Violeta |
|---|---|---|
| 1 Vereda | rocas x2 | roba carga |
| 2 Raíces | raíces x4 | oscuridad |
| 3 Cueva | rocas x2 | vira la gravedad |
| 4 Árbol | oscuridad | roba carga |
| 5 Charca | lodo | raíces x4 |

- Anillo de ataque por mitad (naranja/violeta), fila de estado
  centrada ES/EN con los dos ataques del tramo y aviso de quién
  viene; previa y Diario lo explican. El truco genérico de
  nodos pares no se suma en Caos (el ataque violeta es el truco).

## Ajustes y desarrollador
- Título bajado a y=186 y centrado. Fuera el candado visual de
  Desarrollador; el código sigue existiendo y nunca se muestra.
- Toggle «Desbloquear todo: ON/OFF» (solo con dev abierto), no
  destructivo: enseña todo el contenido desbloqueado y al
  apagarlo vuelve el progreso real guardado. Ganar una pelea
  con el toggle encendido sí suma esa victoria real.
- Keypad dev estático: teclear solo repinta los puntos, sin
  recrear la pantalla ni parpadeo; solo al acertar se cambia
  de pantalla. Con dev abierto hay 8 botones centrados.

## Sin página de liberación con cemí
- Eliminada por completo (pantalla, estado, textos ES/EN y
  asset): al liberar un animal el flujo va directo a victoria
  y de ahí al Diario, sin intermedia.

## Journal/tutorial ES/EN
Actualizados Kukú, anillos/brillos de Caona, Sol/Cemí, daño por
expulsada con tope, dúo Hard y fusión Caos. 224 claves ES/EN.

## Pruebas y modelo
- `tools/test_095.py` OK; `tools/auditoria_095.py` OK.
- `tools/test_logic.py`: 396 pasan, 26 fallan, todos por
  expectativas de versiones anteriores (HP/ataques/grupos/
  coexistencia Sol-Cemí/versión/carga de Kukú ya cambiados).
- `tools/test_094.py` y `auditoria_094.py` fallan solo en lo
  que 0.9.5 cambió a propósito (versión, ataques, claves).
- Modelo `tools/balance_090.py` actualizado (vuelo Kukú,
  tiradas independientes, tope expulsadas) y corrido sin
  compensar: 12 partidas/celda, semilla 20261213, resultados en
  `tools/balance_095_resultados.txt`. Es duro: el perfil medio
  gana 3-5/12 en jefes Normal y 0/12 en Hard/Caos; el bueno
  3-9/12 en Normal y casi nada en Hard. Limitación del modelo:
  los relojes propios del dúo/fusión se aproximan con el
  intervalo base de la pelea.
- Sin compilador Swift/Xcode local: no se compiló ni se probó
  en iPhone/simulador. Sin IPA ni push.
