# Borikén: El Corazón Roto — Notas de la 0.7.0 (build 9)

**Versión 0.7.0 (build 9).** William subió la versión: esto era mucho
para una 0.6.1. `project.yml`: `MARKETING_VERSION "0.7.0"` /
`CURRENT_PROJECT_VERSION "9"`. IPA: `Boriken-0.7.0.ipa`.

**Alcance de este trabajo:** solo lógica pura, balance y pruebas.
No se tocó `GameScene*.swift` ni el arte ni los menús (otro agente
integra escenas después, con `tools/INTEGRACION-070.md`). No se subió
nada a GitHub y no hay IPA: no hay toolchain Swift en la máquina; la
CI es el compilador.

## Qué cambió, en una frase por punto

1. **Bug P1 arreglado: los 50 spawns ya son jugables.** En la 0.6.0
   William solo podía luchar con los 5 animales: los nodos 2...55
   estaban bloqueados para siempre (diagnóstico completo abajo).
2. **Mapa agrupado:** ya no hay 55 nodos sueltos: son **5 nodos grandes,
   uno por animal**. Tocar uno revela sus 10 sombras; el boss se reta
   solo al completar las 10; cada tramo se abre en orden.
3. **Dificultad Caos** (tercera, por encima de Hard, por nodo): HP
   1500/1800/2000/2200/2400, líneas 2.5/2.0/2.0/2.0/2.0 s, trucos
   10–12 s, grupos de 3–4 sombras. **Balance honesto: los jefes Caos
   son prácticamente imposibles incluso para el bueno (1/400 en el
   modelo); los spawns Caos sí son ganables (bueno 46–80%).** La perilla
   es el HP (ver "Balance final"); no se tocó sin que William lo diga.
4. **Estrellas fuera, checks dentro:** cada nodo tiene un check por
   dificultad (Normal/Hard/Caos); la victoria es "¡Completado!" con
   check grande. La clave vieja `borikenEstrellas` no se lee ni se
   escribe: solo se borra.
5. **Piedra del Sol (tipo 6):** disco con rayos triangulares, dorado/
   naranja, SIN cara. "Luz del Sol": limpia TODO el lodo y TODA la
   oscuridad, **25 de daño perforante** (William lo bajó de 45: su valor
   es la limpieza, no el daño) y +1 escudo (tope 5). Máx 1 en tablero,
   1 por pelea en spawns / 2 en bosses, nunca en la primera línea, se
   va con la siguiente línea si no se rompe. **Nunca coincide con la
   cemí.** "El sol viejo de la isla limpia la oscuridad."
6. **Liberación automática:** al derrotar a un boss no hay pantalla de
   selección: cristal roto, versión sana, fragmento cosido y directo a
   su entrada del Bestiario.
7. **Reintento rápido:** derrota y pausa reintentan la misma pelea
   (mismo nodo, misma dificultad) sin pasar por el mapa.
8. **El boss te mira** (solo la sugerencia 3 de William): en cada nodo
   grande, el animal corrupto se ve en sombra con sus ojos violetas
   brillando antes de liberarlo; al liberarlo, ese mismo nodo cambia a
   su versión sana. Sin texto extra.
9. **Menús (prioridad de William):** el rediseño completo a pantalla
   completa lo hace el agente de escenas, con puerta de calidad
   bloqueante: si algún menú sigue viéndose como el viejo, no se sube.
   Detalle en `tools/INTEGRACION-070.md`, §0.

## El bug P1 — diagnóstico (causa raíz)

En la 0.6.0 había **DOS progresiones paralelas nunca sincronizadas**:
jefes 1...5 por `liberated` y nodos 1...55 por `nodesLiberated`.

- `showDifficulty(level:)` trataba `level <= 5` como **jefe**
  (`LevelSpec.spec`): los nodos 1...5 del mapa abrían la pelea del
  boss, no una sombra.
- `startCombat(level <= 5)` construía pelea de **jefe**, nunca un
  `ShadowFight`.
- La victoria de jefe (`checkCombatEnd`, `spec.number <= 5`) llamaba
  `liberate(spec.number)` + `recordStars`: **nunca escribía
  `nodesLiberated`**.
- Por tanto `canPlayNode(2)` (exige el 1 en `nodesLiberated`) era
  falso **para siempre**. Solo el nodo 1 abría (y jugaba la pelea
  equivocada). `btnNext` tras un boss saltaba al siguiente jefe
  (`min(5, number + 1)`), saltándose los 10 spawns. El Desafío Diario
  también quedaba bloqueado salvo el día del nodo 1.

**El arreglo (lógica 0.7.0):** UN SOLO CAMINO. Los nodos 1...55 SON
la progresión; los jefes SON los nodos 11/22/33/44/55. `canPlay`,
`liberate`, `canPlayHard`, `liberateHard` delegan al nodo jefe. La
victoria de nodo escribe `nodesLiberated` (+ espejo del jefe).
**Migración automática** (`GameProgress.init`, idempotente): un jefe
liberado en la 0.6.0 sin sus 10 spawns es el bug, no el jugador: se le
conceden los 10 spawns de su tramo + el nodo jefe, en esa dificultad
(Normal y/o Hard). Fragmentos, checks y récord sobreviven.

Lo que falta es el lado escena: quitar el atajo viejo de jefe en
`showDifficulty`, `startCombat`, `checkCombatEnd` y `btnNext` (sitios
exactos en `tools/INTEGRACION-070.md`, §7).

## Desbloqueo (contrato exacto: `tools/DESBLOQUEO-070.md`)

- **Nodo 1 jugable desde cero.** Cada nodo abre el siguiente en la
  misma dificultad. Rejuego libre de cualquier nodo ya liberado en esa
  dificultad (cláusula de rejuego en `canPlayNode`).
- **Hard** de un nodo: solo tras completarlo en Normal.
  **Caos** de un nodo: solo tras completarlo en Hard.
- **Boss del tramo:** solo al completar sus 10 sombras en esa
  dificultad (`canChallengeBoss` = 10/10 + nodo jugable).
- **Tramos en orden:** el tramo siguiente se abre al liberar al animal
  anterior (su nodo boss), en esa dificultad.
- **Contador por tramo:** `"Sombras liberadas: X/10"` (spawns en
  Normal). Contador global: `"Sombras liberadas: X/50"` (sombras
  individuales: pareja = 2, trío = 3, grupo de 4 = 4).
- **Destino tras ganar** (`victoryDestination`): jefe → su entrada del
  Bestiario; spawn con siguiente → nodo siguiente; nodo 55 → Bestiario
  del Sapo (es jefe).

## Balance final (modelo `tools/balance_070.py`, 80 partidas/celda, semilla 20261211)

Salida completa: `tools/balance_070_resultados.txt` (300 líneas).
Líneas Normal 4.5/4.0/3.5/3.5/3.5 s, Hard 3.5/3.0/2.5/3.0/2.5 s,
Caos 2.5/2.0/2.0/2.0/2.0 s; gracia 3.0/2.5/2.0 s; 10 corazones; escudo
tope 5; cemí 40; sol 25 + 1 escudo. El sol aparece 0.03–0.5 veces por
pelea (raro, como se diseñó: ~1 de cada 6 líneas a partir de la 2ª).

### Jefes Normal — victorias del medio (objetivo) y del bueno

| Jefe | HP | Medio | Bueno | Victoria mediana (bueno) |
|---|---|---|---|---|
| 1 Juey | 200 | 70/80 (87.5%) | 79/80 | 31.4 s |
| 2 Guabá | 270 | 55/80 (68.8%) | 72/80 | 36.5 s |
| 3 Culebrón | 340 | 38/80 (47.5%) | 71/80 | 41.2 s |
| 4 Múcaro | 330 | 34/80 (42.5%) | 68/80 | 40.1 s |
| 5 Sapo | 260 | 48/80 (60.0%) | 75/80 | 33.1 s |

Sin regresión frente a la 0.6.0 con el sol (25) en el modelo: el medio
gana el Juey casi siempre y el Múcaro menos de la mitad, como antes.
El dormido gana 0–4/80.

### Jefes Hard — victorias del bueno (objetivo)

| Jefe | HP | Medio | Bueno | Victoria mediana (bueno) |
|---|---|---|---|---|
| 1 Juey | 500 | 12/80 (15%) | 43/80 (53.8%) | 56.8 s |
| 2 Guabá | 420 | 15/80 (18.8%) | 38/80 (47.5%) | 42.7 s |
| 3 Culebrón | 520 | 14/80 (17.5%) | 36/80 (45.0%) | 39.8 s |
| 4 Múcaro | 400 | 16/80 (20%) | 48/80 (60.0%) | 44.2 s |
| 5 Sapo | 350 | 15/80 (18.8%) | 39/80 (48.8%) | 34.4 s |

Hard es duro de verdad para el medio (~15–20%) y un reto justo para el
bueno (~45–60%). Como se diseñó.

### Jefes Caos — honesto: prácticamente imposibles (1/400 del bueno)

| Jefe | HP | Medio | Bueno | Derrota mediana (bueno) |
|---|---|---|---|---|
| 1 Juey | 1500 | 0/80 | **0/80** | 42 s |
| 2 Guabá | 1800 | 0/80 | **0/80** | 28 s |
| 3 Culebrón | 2000 | 0/80 | **1/80** (70.2 s, vida 4) | 36 s |
| 4 Múcaro | 2200 | 0/80 | **0/80** | 30 s |
| 5 Sapo | 2400 | 0/80 | **0/80** | 27 s |

**Total Caos jefes: bueno 1/400 (0.25%), medio 0/400.** La única
victoria (Culebrón) fue una partida perfecta anómala: 6.8 giros/min,
8.6 Golpes/min, 5 rayos, 3 Corazones, 1 sol. El modelo "bueno" hace
~13 matches/min; con 10 corazones y ataques cada 7.5–9.5 s, el tiempo
para matar 1500–2400 HP no alcanza: el daño por match no suma.
**Caos jefes, con estos HP, no son un reto: son un muro.** La perilla
es el HP: bajarlo a ~600/750/850/950/1000 (a ojo, sin correr de nuevo)
dejaría al bueno en un 30–50% estimado. **No se cambió nada sin que
William lo decida.** Ojo: el modelo es un bot, no un humano experto;
un humano que encadene Golpes ×1.5+ y use bien cemí/sol puede hacerlo
algo mejor, pero 1/400 dice que el margen es casi cero.

### Spawns Caos — sí son ganables (el reto que sí funciona)

| Tramo | HP | Medio x3 / x4 | Bueno x3 / x4 |
|---|---|---|---|
| 0 (nodo 1) | 180 | 31/80, 32/80 (~40%) | 64/80, 64/80 (**80%**) |
| 1 (nodo 12) | 240 | 21/80, 21/80 (26%) | 52/80, 48/80 (60–65%) |
| 2 (nodo 23) | 300 | 14/80, 11/80 (~15%) | 40/80, 39/80 (~50%) |
| 3 (nodo 34) | 300 | 18/80, 16/80 (~21%) | 37/80, 36/80 (~46%) |
| 4 (nodo 45) | 300 | 7/80, 6/80 (~8%) | 40/80, 36/80 (~46%) |

Los spawns Caos son un modo duro de verdad: el bueno gana la mitad o
más, el medio casi nunca en los tramos finales. Grupos de 4 no cambian
mucho la tasa (el HP se reparte: 75 por sombra en tramo 4).

### Spawns Normal/Hard — el loop se sostiene

Normal: medio 69–78/80, bueno 78–80/80 (victoria mediana 13–22 s).
Hard: medio 42–73/80, bueno 61–80/80 (victoria mediana 20–33 s).
El tramo 4 Hard es el más duro para el medio (42–46/80).

### Por qué el HP es la perilla (y nunca la línea)

Como en la 0.6.0: la línea es el ritmo del juego; tocarla cambia cómo
se siente todo. El HP solo cambia cuánto dura la pelea. En Caos el
problema es HP, no velocidad: la línea 2.0 s ya es el límite jugable
y la gracia 2.0 s ya es corta.

## Temporizadores Hard vs Normal (auditoría)

Invariante garantizado en código y auditado en `test_logic.py` §21:
**Hard < Normal en TODOS los temporizadores, para cada enemigo.**

| Enemigo | Línea N / H / Caos (s) | Ataque N / H / Caos (s) | Truco N / H / Caos |
|---|---|---|---|
| Juey | 4.5 / 3.5 / 2.5 | 12.0 / 10.5 / 9.5 | rocas cada 12.0 / 10.5 / 9.5 |
| Guabá | 4.0 / 3.0 / 2.0 | 11.0 / 9.5 / 8.5 | raíces cada 11.0 / 9.5 / 8.5 |
| Culebrón | 3.5 / 2.5 / 2.0 | 11.0 / 9.5 / 8.5 | viraje cada 20 / 15 / 12 |
| Múcaro | 3.5 / 3.0 / 2.0 | 10.0 / 8.5 / 7.5 | oscuridad 25 / 18 / 10 s (4 s) |
| Sapo | 3.5 / 2.5 / 2.0 | 10.0 / 8.5 / 7.5 | lodo 20 / 14 / 10 s (3 gemas) |
| Sombras | 4.5→3.5 / −0.5 / 2.5 | 12.0 / 10.5 / 9.0 | — |

**Discrepancia documentada (no es un error):** la tarea de la 0.7.0
citó ataques de Juey/Guabá de 20 s Normal / 15 s Hard y de sombras
de 16 s / 12 s. Esos números **no son los del código**: el código
0.6.0 (ya balanceado y aprobado en playtest) tiene Juey 12.0/10.5,
Guabá 11.0/9.5 y sombras 12.0/10.5. Cambiarlos a 20/15 haría los jefes
más fáciles y rompería el balance sin que William lo pidiera, así que
**no se cambiaron**. Lo que manda es el invariante Hard < Normal <
Caos, auditado. Si William quiere 20/15, que lo diga y se rebalancea.

**Gracia tras giro:** Normal 3.0 s, Hard 2.5 s, Caos 2.0 s.
**Spawns Hard:** línea 3.0 s (tramo 0: 4.0 s; tramo 1: 3.75 s; tramo
2: 3.5 s; tramo 3: 3.25 s; tramo 4: 3.0 s) vs Normal 4.5→3.5 s.
**Grupos:** Normal pareja 35%; Hard trío 30% / pareja 35%;
**Caos siempre 3–4** (4 el 35%). HP spawns: Normal 60/80/100/100/100,
Hard ×2, **Caos ×3** (180/240/300/300/300).

## Checks (no estrellas)

- Cada nodo: un check por dificultad. `checksFor(n)` →
  `(normal, hard, chaos)`. Color: **dorado** Normal/Hard,
  **violeta** Caos (`checkMark`).
- En el mapa: **3 checks pequeños por nodo** (uno por dificultad).
- Victoria: título **`"¡Completado!"`** con check grande (dorado o
  violeta si fue en Caos). Cero estrellas en lógica y textos visibles.
- Claves viejas: `borikenEstrellas` **no se lee**. Solo se borra con
  los borrados. Si existe, se ignora: no borra progreso.
- Claves nuevas: `borikenNodosCaos`, `borikenCaosLiberados`
  (cargar/guardar en escena, igual que las de Normal/Hard).

## Piedra del Sol — reglas exactas

- Tipo 6. Disco con rayos triangulares, dorado/naranja, **SIN cara**
  (arte nuevo: asset sugerido `gema-sol`).
- Al romperla en un match: limpia **TODO el lodo y TODA la oscuridad**,
  **25 de daño perforante** (fijo: sin cadena ni multiplicador),
  **+1 escudo** (tope 5). NO rompe rocas ni suelta raíces (eso es la
  cemí). NO da cargas de Corazón.
- Comodín como la cemí (adopta el tipo de la racha).
- Máx 1 en tablero; máx 1 por pelea en spawns, 2 en bosses; nunca en
  la primera línea; se va con la siguiente línea si no se rompe (no
  farmeable). **Nunca coincide con la cemí** (las dos siembras se
  niegan si la otra está presente).
- Rareza: la escena solo lo intenta ~1 de cada 6 líneas (15% por línea
  desde la 2ª). La lógica solo impone los topes.
- Tutorial/Bestiario, una línea: **"El sol viejo de la isla limpia la
  oscuridad."**
- Cemí intacta: 40 perforante, rompe rocas/raíces, +2 Corazón.

## El boss te mira (sugerencia 3, la única elegida)

| Animal | Sin liberar | Liberado |
|---|---|---|
| Juey | `bestiario-juey` + sombra-ojos-violetas | `juey-sano` + sano |
| Guabá | `bestiario-guaba` + sombra-ojos-violetas | `guaba-sana` + sano |
| Culebrón | `bestiario-culebron` + sombra-ojos-violetas | `culebron-sano` + sano |
| Múcaro | `bestiario-mucaro` + sombra-ojos-violetas | `mucaro-sano` + sano |
| Sapo | `bestiario-sapo` + sombra-ojos-violetas | `sapo-sano` + sano |

`sombra-ojos-violetas` = imagen corrupta oscurecida + dos puntos de
luz violeta en los ojos (efecto de escena, no asset nuevo). Sin texto
extra. Las sugerencias 1 y 2 **no van**. La pelea final contra El
Quebrantador y el resumen de la isla **no van** en este build.

## Menús (prioridad de William)

El rediseño completo a pantalla completa lo hace el agente de escenas:
isla oscura, piedra tallada grande + oro, una sola fuente (Avenir
Next), 4 botones grandes (AVENTURA, DESAFÍO DIARIO, MODO LIBRE,
BESTIARIO) + AJUSTES secundario, nada solapado en las 4 gravedades,
maquetas revisadas a ojo antes del push. **Puerta de calidad
bloqueante: si algún menú sigue viéndose como el viejo, no se sube:
se corrige primero.** (`tools/INTEGRACION-070.md`, §0.)

## Desarrollador y borrado — reglas exactas

- Borrado normal (Ajustes): **9 claves** (progreso + legada, sin récord
  de Mina ni ajustes).
- Borrado total (Desarrollador): **15 claves** (`GameKeys.allKeys`).
- Texto de confirmación total (sin "estrellas"): "¿Seguro? Se borra
  todo: niveles, fragmentos, Bestiario y récord de Mina Libre".
- El código de Desarrollador sigue siendo de 4 dígitos y **nunca**
  aparece en textos visibles ni en este documento.

## Archivos cambiados

- `ProyectoGravedad/CombatLogic.swift` — Caos, checks, mapa agrupado,
  migración, liberación automática, reintento, sol (25), cabecera 0.7.0.
- `ProyectoGravedad/BoardLogic.swift` — sol tipo 6 (siembra, comodín,
  limpieza, `sunRemoved`).
- `tools/combat_logic_mirror.py`, `tools/board_logic_mirror.py` —
  espejos actualizados en paralelo.
- `tools/test_logic.py` — §15/§19/§20 reescritas a 0.7.0 + §21 nueva
  (`test_070`).
- `tools/balance_070.py` (+ `tools/balance_070_resultados.txt`) —
  modelo con Caos y sol 25.
- `tools/auditoria_070.py` — 61 casos viejos adaptados + §7 nueva
  (sol, Caos, mapa agrupado, migración).
- `tools/DESBLOQUEO-070.md` — contrato de desbloqueo (nuevo).
- `tools/INTEGRACION-070.md` — mapa de integración + puerta de menús
  (nuevo; sustituye a `INTEGRACION-061.md`, que nunca se escribió con
  ese nombre).
- `project.yml` — `MARKETING_VERSION "0.7.0"` /
  `CURRENT_PROJECT_VERSION "9"`.
- Intactos como históricos: `NOTAS-0.6.0.md`, `auditoria_060.py`,
  `balance_060.py`.

## Pruebas (corridas 2026-12-11, tras el último cambio)

- `python3 tools/test_logic.py` — **todas pasan** (incluida §21
  `test_070`: bug P1, tramos en orden, mapa agrupado, migración,
  Hard<Normal<Caos en líneas/ataques/trucos/gracia, Caos, sol 25,
  liberación automática, reintento, boss-te-mira, versión 0.7.0,
  cero "croa", "Modo Caos" solo negado en comentarios).
- `python3 tools/test_orientacion.py` — **30/30**.
- `python3 tools/test_giro_050.py` — **9/9**.
- `python3 tools/auditoria_070.py` — **86/86** (61 casos de la 0.6.0
  adaptados + 12 añadidos en §1–§6 + 13 nuevos de la §7: sol+cemí,
  tablero lleno, Caos ×5, migración total, arte del nodo grande ×5,
  reintento 55×3, victoria en el 55).

## Decisiones mías donde la tarea callaba (no de William)

- **No cambiar los temporizadores 20/15 y 16/12 citados** (ver
  "Discrepancia documentada"): son distintos de los del código y
  cambiarlos haría los jefes más fáciles.
- **Caos: la presión es velocidad + HP, no más rocas**: rocas/raíces
  por ataque = las de Hard.
- **Checks, no estrellas, sin migración de estrellas**: la clave vieja
  se ignora; los checks viven en los conjuntos de nodos, así que
  migrar estrellas era redundante.
- **Migración generosa**: jefe viejo liberado = tramo completo (los 10
  spawns + boss), porque el jugador no tuvo culpa del bug.
- **Sol: rareza 15% por línea en la escena**, no en la lógica: la
  lógica solo impone los topes.
- **HP Caos sin tocar pese al 1/400**: el balance dice que es un muro,
  pero bajarlo es una decisión de William, no mía.
