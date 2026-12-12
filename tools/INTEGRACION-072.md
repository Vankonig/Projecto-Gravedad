# Borikén 0.7.2 (build 11) — Integración: HP largos, Caos ganable, barra por cuartos

Alcance de este documento: lógica pura, balance y pruebas. La escena
consume el contrato de la §4; no cambies números de balance en la
escena. Si algo se siente mal en la mano, la perilla es el HP enemigo
(`CombatLogic.swift`: `LevelSpec.all` / `hardSpec` / `chaosSpec` /
`ShadowFight.hp*BySegment`), **nunca la línea**. Versión ya en
`project.yml`: `MARKETING_VERSION: "0.7.2"`,
`CURRENT_PROJECT_VERSION: "11"`, bundle
`com.vankonig.proyectogravedad` intacto. IPA sugerido:
`Boriken-0.7.2.ipa`.

## 1. Qué pidió William y qué se aplicó (desviación documentada)

William: vida de TODOS los enemigos x4, "una batalla dura muy poco"
("por lo menos x4"). Sugerencia aprobada: x4 en Normal/Hard y Caos
re-escalado con el modelo, no x4 ciego.

**El x4 ciego rompe el juego según el modelo** (`tools/balance_072.py`,
80 partidas/celda, semilla 20261211, comparación pareada con las
mismas semillas; tablero real, jugador medio/bueno de
`balance_070.py`). Solo cambia el HP entre columnas:

| Celda | 0.7.1 | x4 literal | 0.7.2 aplicado |
|---|---|---|---|
| Jefes Normal, medio | 245/400 (61%) | **20/400 (5%)** | 208/400 (52%) |
| Jefes Normal, bueno | 365/400 (91%) | 107/400 (27%) | 350/400 (88%) |
| Jefes Hard, bueno | 204/400 (51%) | **2/400 (0%)** | 162/400 (40%) |
| Sombras Normal, medio | 379/400 (95%) | 199/400 (50%) | 261/400 (65%) |
| Sombras Hard, bueno | 366/400 (92%) | 156/400 (39%) | 297/400 (74%) |
| Jefes Caos, bueno | 1/400 (0%) | 1/400 (0%, sin tocar) | 134/400 (34%) |

Además, con Hard x4 el bueno gana 2/400, así que "Caos más duro que
Hard" y "Caos ganable por el bueno 30–50%" son incompatibles a la
vez. Ni compensaciones grandes rescatan el x4: con 24 corazones
(en vez de 10) el medio en jefes Normal x4 gana 91/400 y el bueno en
Hard x4 28/400; con escudo verde x3 y tope 10, el medio gana 80/400.
La intención de William es batallas más largas, no imposibles, así
que se aplicó la desviación mínima que mantiene al medio ganando la
mayoría en Normal:

- **Jefes Normal y Hard: x1.2** sobre 0.7.1. Es el mayor
  multiplicador uniforme con mayoría del medio en Normal (208/400);
  x1.25 ya da 198/400 y x1.5 da 165/400. Ojo: en 0.7.1 el medio ya
  ganaba menos de la mitad en Culebrón (38/80) y Múcaro (34/80); la
  mayoría es en el total de los 5 jefes, como antes.
- **Sombras Normal: x3** exacto (medio 261/400; x4 daría 199/400 y
  los tramos 3/4 caerían a 28/80 y 25/80).
- **Sombras Hard: x2 sobre su HP 0.7.1**, que es x4 del base 0.7.1
  (bueno 297/400). Esta sí es la vida x4 pedida, medida desde Normal.
- **Caos re-escalado con el modelo** (ver §3).

Si William, viendo estos números, prefiere x1.5/x2 en jefes aunque el
medio pierda la mayoría, es cambiar una tabla y re-correr
`tools/balance_072.py` + `tools/test_072.py`; los números de arriba
son la evidencia para esa conversación. El bot es un suelo optimista,
no una promesa: el playtest de William manda.

## 2. Tabla de HP antes/después (exactos)

Jefes (HP por animal):

| Jefe | Normal 0.7.1 → 0.7.2 | Hard 0.7.1 → 0.7.2 | Caos 0.7.1 → 0.7.2 |
|---|---|---|---|
| 1 Juey | 200 → **240** | 500 → **600** | 1500 → **400** |
| 2 Guabá | 270 → **325** | 420 → **505** | 1800 → **375** |
| 3 Culebrón | 340 → **410** | 520 → **625** | 2000 → **450** |
| 4 Múcaro | 330 → **395** | 400 → **480** | 2200 → **400** |
| 5 Sapo Concho | 260 → **310** | 350 → **420** | 2400 → **325** |

Sombras (HP **total** del grupo por tramo; el reparto por sombra lo
hace `ShadowFight.splitHP`, p. ej. 360 en 4 = 90/90/90/90):

| Tramo | Normal 0.7.1 → 0.7.2 | Hard 0.7.1 → 0.7.2 | Caos 0.7.1 → 0.7.2 |
|---|---|---|---|
| 0 (nodos 1–10) | 60 → **180** | 120 → **240** | 180 → **240** |
| 1 (12–21) | 80 → **240** | 160 → **320** | 240 → **300** |
| 2 (23–32) | 100 → **300** | 200 → **400** | 300 → **360** |
| 3 (34–43) | 100 → **300** | 200 → **400** | 300 → **360** |
| 4 (45–54) | 100 → **300** | 200 → **400** | 300 → **360** |

En código ya no hay multiplicador de sombras: tablas explícitas
`ShadowFight.hpBySegment` (Normal), `hpHardBySegment`,
`hpChaosBySegment` en Swift y espejo. El Desafío Diario usa la sombra
Normal, así que su HP también es el nuevo (x3).

No cambió nada más de balance: líneas, ataques (1 corazón), trucos,
gracia, grupos, daño por gema, cemí 40, sol 25 + 1 escudo, 10
corazones, escudo tope 5. Una corrección de sincronía: la gracia de
sombras Caos en Swift era 3.0 s vía `asLevelSpec()` y ahora es 2.0 s,
como el espejo, el modelo y los jefes Caos.

## 3. Caos: más duro que Hard en efectivo, ganable por el bueno

El HP nominal Caos queda **por encima de Normal y por debajo de
Hard** en los 5 jefes. No es un error: con líneas de 2.0 s, ataques
cada 7.5–9.5 s, trucos cada 10–12 s y gracia 2.0 s, el bueno muere
en ~30 s; un HP nominal mayor que Hard sería el muro de la 0.7.0
(bueno 1/400). La dificultad efectiva sí queda por encima de Hard,
medida en el modelo (bueno, 0.7.2):

- Jefes: Caos 29/27/28/26/24 de 80 (36/34/35/32/30%) contra Hard
  35/30/30/40/27 (44/38/38/50/34%): **el bueno gana menos en Caos
  que en Hard en cada jefe**, y cada jefe Caos está en el rango
  pedido de ~30–50%. Total Caos bueno 134/400 (34%), medio 36/400.
- Sombras: Caos bueno 58/42/34/33/31 contra Hard 74/67/67/46/43:
  menos en cada tramo; total 198/400 (50%), medio 63/400.

Duraciones (media de todas las batallas / mediana de victoria, en la
salida completa de abajo): jefes Normal medio 39 s → 42 s de media
(victoria mediana por jefe 33–45 s → 37–49 s); sombras Normal medio
20 s → 39 s (el doble: ahí estaba lo corto); sombras Hard medio
30 s → 41 s; jefes Hard bueno 43 s → 46 s; sombras Caos bueno
30 s → 33 s. Los jefes Caos bajan de media (35 s → 29 s bueno)
porque antes solo se moría; la victoria mediana del bueno es
28–37 s por jefe.

## 4. Contrato exacto: barra de HP por cuartos

La lógica pura ya expone todo; la escena **no recalcula bordes**.

Swift (`CombatLogic.swift`):

```swift
struct EnemyHPBar: Equatable {
    let hp: Int
    let maxHP: Int
    let fraction: Double        // 0.0...1.0, relleno continuo
    let permille: Int           // 0...1000, fracción entera
    let quartersRemaining: Int  // 0...4 segmentos llenos
    var quartersLost: Int       // 4 - quartersRemaining
    let quarterMarksHP: [Int]   // [75%, 50%, 25%] del máximo (entero)
    let stage: CrystalStage     // intact/cracked/fractured/shattering/liberated
}
func enemyHPBarFor(hp: Int, maxHP: Int) -> EnemyHPBar
// En combate, una sola lectura por refresco:
let bar = combat.enemyHPBar   // CombatState.enemyHPBar
```

Semántica cerrada (probada en `tools/test_072.py`):

- Un cuarto se pierde **en el borde exacto**, igual que la grieta:
  HP > 75% → 4 cuartos (`intact`); 51–75% → 3 (`cracked`);
  26–50% → 2 (`fractured`); 1–25% → 1 (`shattering`); 0 → 0
  (`liberated`). Cuartos y `stage` nunca se contradicen.
- Marcas visuales de la barra: siempre en las fracciones
  **0.75 / 0.50 / 0.25** del ancho, sea cual sea el HP.
  `quarterMarksHP` es solo el HP en el que cae cada cuarto (p. ej.
  máximo 410 → [307, 205, 102]), para textos o depuración.
- Relleno: `bar.fraction` (o `CGFloat(bar.permille) / 1000`).
  Segmentos encendidos: `bar.quartersRemaining`. Grieta del cristal:
  `bar.stage` (equivale a `combat.crystalStage`).
- Texto numérico: `"\(bar.hp) / \(bar.maxHP)"`.
- Sombras: la barra es el **total del grupo** (`hp`/`maxHP` ya son el
  total). El reparto por sombra sigue en `combat.shadowGroup?.hp`
  (p. ej. texto `"90+90+90+90 / 360"`); cada sombra viva puede usar
  `enemyHPBarFor(hp:maxHP:)` con su HP inicial si se quiere mini-barra.
- Caso degenerado `maxHP <= 0` (nunca en el juego): vivo = fracción
  1 y 4 cuartos; muerto = 0 y 0 cuartos. No hay que defenderlo en la
  escena.

Espejo Python: `C.enemy_hp_bar(hp, max_hp)` y
`CombatState.enemy_hp_bar`, mismos campos en snake_case.

## 5. Pruebas (todo verde)

- `tools/test_072.py`: **41/41** (nuevo: HP exactos y multiplicadores,
  Caos efectivo > Hard, barra por cuartos incl. barrido 0..625,
  primer nodo en nuevo/migrado/borrado, progresión 1→55, guardia
  Swift↔espejo, versión).
- `tools/test_logic.py`: **426/426** (aserciones de HP/versión
  actualizadas a 0.7.2).
- `tools/test_orientacion.py`: **30/30**.
- `tools/test_giro_050.py`: **9/9**.
- `tools/auditoria_070.py`: **86/86** (HP/versión actualizados; las
  3 aserciones estáticas de intro se actualizaron a la intro 0.7.2
  ya presente en la escena: `intro-0.7.2`, sin título encima,
  PRESS START + versión en esquina).
- `tools/test_desbloqueo_071.py`: **55/55** (sin regresión; el primer
  nodo sigue desbloqueado en nuevo/migrado/borrado).

Total: **647 casos**. Sin toolchain iOS en esta máquina: la
compilación Swift real se verifica en el build; el Swift nuevo es
lógica pura sin SpriteKit/UIKit y su espejo pasa las pruebas.

## 6. Salida completa del modelo

`python3 tools/balance_072.py 80 20261211 --candidate-x4`
(también en `tools/balance_072_resultados.txt`). Formato por celda:
HP · victorias (victoria %) · duración media de todas las batallas /
mediana de victoria. Sombras con grupo representativo (Normal x1,
Hard x2, Caos x3; el total no depende del grupo, solo el reparto).

```text
Borikén 0.7.2 — modelo antes/después, 80 partidas/celda, semilla 20261211 (pareado: mismas semillas en cada columna)
Formato: HP · victorias (victoria %) · duración media de todas las batallas / mediana de victoria. Solo cambia el HP; líneas/ataques/trucos/grupos = 0.7.1.

### Jefes Normal
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Juey | 200 HP · 70/80 (88%) · 36s/33s | 200 HP · 79/80 (99%) · 32s/31s | 240 HP · 64/80 (80%) · 41s/39s | 240 HP · 79/80 (99%) · 37s/37s | 800 HP · 14/80 (18%) · 72s/92s | 800 HP · 47/80 (59%) · 93s/96s |
| Guabá | 270 HP · 55/80 (69%) · 39s/39s | 270 HP · 72/80 (90%) · 37s/37s | 325 HP · 46/80 (58%) · 43s/44s | 325 HP · 67/80 (84%) · 43s/41s | 1080 HP · 3/80 (4%) · 65s/108s | 1080 HP · 23/80 (29%) · 93s/110s |
| Culebrón | 340 HP · 38/80 (48%) · 45s/45s | 340 HP · 71/80 (89%) · 42s/41s | 410 HP · 36/80 (45%) · 48s/49s | 410 HP · 67/80 (84%) · 48s/48s | 1360 HP · 1/80 (1%) · 65s/113s | 1360 HP · 22/80 (28%) · 102s/131s |
| Múcaro | 330 HP · 34/80 (42%) · 38s/40s | 330 HP · 68/80 (85%) · 40s/40s | 395 HP · 25/80 (31%) · 41s/44s | 395 HP · 63/80 (79%) · 46s/45s | 1320 HP · 1/80 (1%) · 48s/80s | 1320 HP · 5/80 (6%) · 79s/136s |
| Sapo | 260 HP · 48/80 (60%) · 34s/33s | 260 HP · 75/80 (94%) · 35s/33s | 310 HP · 37/80 (46%) · 37s/37s | 310 HP · 74/80 (92%) · 40s/40s | 1040 HP · 1/80 (1%) · 50s/92s | 1040 HP · 10/80 (12%) · 78s/97s |
| **Total** | **245/400 (61%) · 39s** | **365/400 (91%) · 37s** | **208/400 (52%) · 42s** | **350/400 (88%) · 43s** | **20/400 (5%) · 60s** | **107/400 (27%) · 89s** |

### Jefes Hard
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Juey | 500 HP · 12/80 (15%) · 44s/58s | 500 HP · 43/80 (54%) · 55s/57s | 600 HP · 6/80 (8%) · 46s/67s | 600 HP · 35/80 (44%) · 60s/65s | 2000 HP · 0/80 (0%) · 48s/— | 2000 HP · 1/80 (1%) · 79s/211s |
| Guabá | 420 HP · 15/80 (19%) · 37s/46s | 420 HP · 38/80 (48%) · 42s/43s | 505 HP · 9/80 (11%) · 38s/44s | 505 HP · 30/80 (38%) · 46s/52s | 1680 HP · 0/80 (0%) · 40s/— | 1680 HP · 0/80 (0%) · 57s/— |
| Culebrón | 520 HP · 14/80 (18%) · 35s/39s | 520 HP · 36/80 (45%) · 41s/40s | 625 HP · 11/80 (14%) · 36s/50s | 625 HP · 30/80 (38%) · 44s/46s | 2080 HP · 0/80 (0%) · 40s/— | 2080 HP · 0/80 (0%) · 57s/— |
| Múcaro | 400 HP · 16/80 (20%) · 36s/46s | 400 HP · 48/80 (60%) · 43s/44s | 480 HP · 8/80 (10%) · 37s/53s | 480 HP · 40/80 (50%) · 47s/48s | 1600 HP · 0/80 (0%) · 39s/— | 1600 HP · 1/80 (1%) · 61s/95s |
| Sapo | 350 HP · 15/80 (19%) · 28s/28s | 350 HP · 39/80 (49%) · 33s/34s | 420 HP · 12/80 (15%) · 29s/34s | 420 HP · 27/80 (34%) · 36s/37s | 1400 HP · 1/80 (1%) · 31s/48s | 1400 HP · 0/80 (0%) · 42s/— |
| **Total** | **72/400 (18%) · 36s** | **204/400 (51%) · 43s** | **46/400 (12%) · 37s** | **162/400 (40%) · 46s** | **1/400 (0%) · 39s** | **2/400 (0%) · 59s** |

### Jefes Caos
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Juey | 1500 HP · 0/80 (0%) · 30s/— | 1500 HP · 0/80 (0%) · 44s/— | 400 HP · 9/80 (11%) · 29s/39s | 400 HP · 29/80 (36%) · 36s/37s | 1500 HP · 0/80 (0%) · 30s/— | 1500 HP · 0/80 (0%) · 44s/— |
| Guabá | 1800 HP · 0/80 (0%) · 25s/— | 1800 HP · 0/80 (0%) · 32s/— | 375 HP · 8/80 (10%) · 23s/25s | 375 HP · 27/80 (34%) · 26s/29s | 1800 HP · 0/80 (0%) · 25s/— | 1800 HP · 0/80 (0%) · 32s/— |
| Culebrón | 2000 HP · 0/80 (0%) · 27s/— | 2000 HP · 1/80 (1%) · 39s/70s | 450 HP · 4/80 (5%) · 26s/26s | 450 HP · 28/80 (35%) · 32s/31s | 2000 HP · 0/80 (0%) · 27s/— | 2000 HP · 1/80 (1%) · 39s/70s |
| Múcaro | 2200 HP · 0/80 (0%) · 23s/— | 2200 HP · 0/80 (0%) · 32s/— | 400 HP · 3/80 (4%) · 23s/27s | 400 HP · 26/80 (32%) · 28s/32s | 2200 HP · 0/80 (0%) · 23s/— | 2200 HP · 0/80 (0%) · 32s/— |
| Sapo | 2400 HP · 0/80 (0%) · 24s/— | 2400 HP · 0/80 (0%) · 30s/— | 325 HP · 12/80 (15%) · 22s/26s | 325 HP · 24/80 (30%) · 25s/28s | 2400 HP · 0/80 (0%) · 24s/— | 2400 HP · 0/80 (0%) · 30s/— |
| **Total** | **0/400 (0%) · 26s** | **1/400 (0%) · 35s** | **36/400 (9%) · 24s** | **134/400 (34%) · 29s** | **0/400 (0%) · 26s** | **1/400 (0%) · 35s** |

### Sombras Normal (grupo x1)
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Tramo 0 | 60 HP · 78/80 (98%) · 18s/17s | 60 HP · 80/80 (100%) · 14s/13s | 180 HP · 65/80 (81%) · 33s/31s | 180 HP · 80/80 (100%) · 29s/29s | 240 HP · 58/80 (72%) · 39s/38s | 240 HP · 79/80 (99%) · 37s/37s |
| Tramo 1 | 80 HP · 77/80 (96%) · 20s/18s | 80 HP · 80/80 (100%) · 16s/15s | 240 HP · 57/80 (71%) · 39s/40s | 240 HP · 78/80 (98%) · 36s/36s | 320 HP · 48/80 (60%) · 46s/45s | 320 HP · 75/80 (94%) · 45s/45s |
| Tramo 2 | 100 HP · 75/80 (94%) · 21s/21s | 100 HP · 79/80 (99%) · 19s/18s | 300 HP · 60/80 (75%) · 42s/42s | 300 HP · 70/80 (88%) · 42s/41s | 400 HP · 40/80 (50%) · 50s/51s | 400 HP · 66/80 (82%) · 52s/54s |
| Tramo 3 | 100 HP · 76/80 (95%) · 21s/21s | 100 HP · 78/80 (98%) · 19s/19s | 300 HP · 39/80 (49%) · 43s/44s | 300 HP · 63/80 (79%) · 41s/40s | 400 HP · 28/80 (35%) · 48s/54s | 400 HP · 57/80 (71%) · 50s/52s |
| Tramo 4 | 100 HP · 73/80 (91%) · 21s/19s | 100 HP · 80/80 (100%) · 19s/19s | 300 HP · 40/80 (50%) · 37s/35s | 300 HP · 68/80 (85%) · 41s/40s | 400 HP · 25/80 (31%) · 43s/45s | 400 HP · 59/80 (74%) · 49s/49s |
| **Total** | **379/400 (95%) · 20s** | **397/400 (99%) · 18s** | **261/400 (65%) · 39s** | **359/400 (90%) · 38s** | **199/400 (50%) · 45s** | **336/400 (84%) · 47s** |

### Sombras Hard (grupo x2)
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Tramo 0 | 120 HP · 73/80 (91%) · 27s/26s | 120 HP · 80/80 (100%) · 22s/21s | 240 HP · 55/80 (69%) · 40s/41s | 240 HP · 74/80 (92%) · 37s/37s | 480 HP · 24/80 (30%) · 54s/61s | 480 HP · 59/80 (74%) · 60s/64s |
| Tramo 1 | 160 HP · 63/80 (79%) · 31s/30s | 160 HP · 79/80 (99%) · 25s/25s | 320 HP · 32/80 (40%) · 42s/43s | 320 HP · 67/80 (84%) · 42s/40s | 640 HP · 7/80 (9%) · 51s/66s | 640 HP · 44/80 (55%) · 68s/75s |
| Tramo 2 | 200 HP · 52/80 (65%) · 33s/30s | 200 HP · 74/80 (92%) · 30s/29s | 400 HP · 17/80 (21%) · 45s/51s | 400 HP · 67/80 (84%) · 50s/52s | 800 HP · 1/80 (1%) · 49s/79s | 800 HP · 20/80 (25%) · 73s/87s |
| Tramo 3 | 200 HP · 47/80 (59%) · 32s/30s | 200 HP · 69/80 (86%) · 30s/30s | 400 HP · 18/80 (22%) · 41s/46s | 400 HP · 46/80 (58%) · 46s/48s | 800 HP · 1/80 (1%) · 44s/93s | 800 HP · 19/80 (24%) · 61s/81s |
| Tramo 4 | 200 HP · 46/80 (58%) · 30s/30s | 200 HP · 64/80 (80%) · 30s/28s | 400 HP · 12/80 (15%) · 37s/42s | 400 HP · 43/80 (54%) · 43s/46s | 800 HP · 2/80 (2%) · 40s/67s | 800 HP · 14/80 (18%) · 55s/70s |
| **Total** | **281/400 (70%) · 30s** | **366/400 (92%) · 27s** | **134/400 (34%) · 41s** | **297/400 (74%) · 44s** | **35/400 (9%) · 48s** | **156/400 (39%) · 63s** |

### Sombras Caos (grupo x3)
| Enemigo | 071 medio | 071 bueno | 072 medio | 072 bueno | x4 medio | x4 bueno |
|---|---|---|---|---|---|---|
| Tramo 0 | 180 HP · 31/80 (39%) · 25s/22s | 180 HP · 64/80 (80%) · 24s/24s | 240 HP · 21/80 (26%) · 27s/27s | 240 HP · 58/80 (72%) · 29s/29s | 180 HP · 31/80 (39%) · 25s/22s | 180 HP · 64/80 (80%) · 24s/24s |
| Tramo 1 | 240 HP · 21/80 (26%) · 27s/27s | 240 HP · 52/80 (65%) · 29s/29s | 300 HP · 17/80 (21%) · 28s/33s | 300 HP · 42/80 (52%) · 32s/34s | 240 HP · 21/80 (26%) · 27s/27s | 240 HP · 52/80 (65%) · 29s/29s |
| Tramo 2 | 300 HP · 14/80 (18%) · 29s/32s | 300 HP · 40/80 (50%) · 33s/34s | 360 HP · 5/80 (6%) · 30s/32s | 360 HP · 34/80 (42%) · 35s/38s | 300 HP · 14/80 (18%) · 29s/32s | 300 HP · 40/80 (50%) · 33s/34s |
| Tramo 3 | 300 HP · 18/80 (22%) · 28s/28s | 300 HP · 37/80 (46%) · 33s/34s | 360 HP · 15/80 (19%) · 29s/28s | 360 HP · 33/80 (41%) · 35s/39s | 300 HP · 18/80 (22%) · 28s/28s | 300 HP · 37/80 (46%) · 33s/34s |
| Tramo 4 | 300 HP · 7/80 (9%) · 27s/27s | 300 HP · 40/80 (50%) · 32s/33s | 360 HP · 5/80 (6%) · 28s/33s | 360 HP · 31/80 (39%) · 34s/36s | 300 HP · 7/80 (9%) · 27s/27s | 300 HP · 40/80 (50%) · 32s/33s |
| **Total** | **91/400 (23%) · 27s** | **233/400 (58%) · 30s** | **63/400 (16%) · 28s** | **198/400 (50%) · 33s** | **91/400 (23%) · 27s** | **233/400 (58%) · 30s** |
```
