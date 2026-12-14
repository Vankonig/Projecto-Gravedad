import Foundation

// Borikén: El Corazón Roto — lógica pura de combate (0.5.0).
// Sin SpriteKit ni UIKit: números, efectos y progreso, probables fuera del
// juego. Espejo en Python: tools/combat_logic_mirror.py (si cambias un
// número aquí, cámbialo también allí y corre tools/test_logic.py).
//
// QUÉ CAMBIÓ Y POR QUÉ. William jugó la 0.3.0: el daño era muy lento
// —solo las rojas pegaban—, no quiere presionar botones para pegar ni
// para multiplicar, y quiere líneas nuevas más rápidas. La 0.4.0 es esa
// frase hecha reglas:
//
//   1. TODO match pega solo. La roja duro, el guanín atraviesa el
//      cristal, y azul/verde/amatista pegan menor además de lo suyo.
//   2. El Corazón se dispara SOLO al llenarse la carga de guanín.
//   3. La amatista carga un multiplicador visible (x1.5/x2/x2.5) que se
//      aplica solo al próximo Golpe de Gravedad que cobre.
//   4. La forma real manda (BoardLogic.findMatchStep): línea de 4 o
//      cruce T/L = rayo que limpia una lane; línea de 5+ = corazón que
//      explota solo. Sin gemas guardadas ni botones.
//   5. Líneas 7.5/7.0/6.5 s en vez de 10/9.5/9, y la expulsada baja de
//      6 a 4: ritmo, no castigo.
//
// Los HP suben (200/325/480) porque ahora pega todo el tablero; lo que
// manda es el reloj. Modelo en tools/balance_040.py.
// 0.6.0: los HP BAJARON en dos rondas (Normal 200/270/340/380/300, Hard
// 500/420/520/400/350) porque con 10 corazones la expulsada mata mucho
// Ronda 3 (solo jefes 4-5 Normal, 380->330 y 300->260): el medio seguía
// en 34/80 y 30/80; el bueno ya estaba en 61/80 y 71/80, así que el
// recorte es pequeño y solo toca la puerta del medio, no la del bueno.
// antes (10 expulsadas = caída, antes 25) y el modelo dejaba al medio en
// 7/80 en Múcaro y 1/80 en Sapo. La perilla fue el HP, NUNCA la línea
// (regla de William). Ver tools/balance_060.py y NOTAS-0.6.0.md. tablero de verdad,
// jugador imperfecto, 80 partidas por celda — jugador medio 57.6 s el
// juey, 85.6 la guabá, 115.2 el culebrón, contra objetivos de ~60/90/120.
// El bot ve todos los swaps antes de «no verlos», así que es un suelo
// optimista, no una promesa: el playtest de William manda.
//
// 0.7.0: UN SOLO CAMINO (el bug de los spawns). En la 0.6.0 había DOS
// progresiones paralelas que nunca se sincronizaron: jefes 1...5 por
// `liberated` y nodos 1...55 por `nodesLiberated`. La escena mandaba los
// nodos 1...5 por el camino viejo de jefe, y la victoria de jefe nunca
// escribía `nodesLiberated`: el nodo 2 no se abría jamás y solo se podía
// luchar con los 5 animales. En la 0.7.0 los nodos 1...55 SON la
// progresión (jefes = nodos 11/22/33/44/55); `canPlay(level)` y
// `liberate(level)` delegan al nodo jefe. Ver DESBLOQUEO-070.md.
// 0.7.0: dificultad CAOS por nodo (tras su Hard); CHECKS por dificultad
// en vez de estrellas (las estrellas se acabaron: ni en lógica ni en
// textos visibles); Piedra del Sol (tipo 6, 25 perforante, limpia lodo
// y oscuridad, +1 escudo); liberación automática al Bestiario.
// Números de ataque verificados en código (NO los 20/15 s que se
// citaron en la tarea: Juey ataca cada 12.0 s Normal / 10.5 s Hard,
// Guabá 11.0/9.5, sombras 12.0/10.5; todos Hard < Normal, ver
// NOTAS-0.7.0.md). El sol es 25 perforante (William lo bajó de 45:
// su valor es la limpieza, no el daño).
//
// 0.7.2, BATALLAS MÁS LARGAS (William: "una batalla dura muy poco",
// pidió vida x4 "por lo menos"). El modelo (tools/balance_072.py, 80
// partidas/celda, pareado) dice que x4 ciego rompe el juego: jefes
// Normal el medio pasa de 245/400 a 20/400 y Hard el bueno de 204/400
// a 2/400; ni 24 corazones ni escudo verde x3 lo rescatan. Desviación
// mínima documentada en tools/INTEGRACION-072.md: jefes Normal/Hard
// x1.2 (el mayor multiplicador uniforme con el medio ganando la
// mayoría en Normal: 208/400; x1.25 ya da 198/400), sombras Normal x3
// (medio 261/400), sombras Hard x2 sobre su HP 0.7.1 (= x4 del base
// 0.7.1; bueno 297/400) y Caos re-escalado con el modelo a HP que el
// bueno gana ~1 de cada 3 (los 1500-2400 de la 0.7.1 eran 1/400).
// Caos queda por encima de Hard en dificultad EFECTIVA (líneas,
// ataques, trucos y gracia más rápidos; el bueno gana menos en Caos
// que en Hard en cada jefe), aunque su HP nominal es menor que el de
// Hard: con líneas de 2.0 s, un HP nominal mayor que Hard sería el
// muro de la 0.7.0 otra vez. La perilla sigue siendo el HP, nunca la
// línea. Barra por cuartos: `EnemyHPBar` / `CombatState.enemyHPBar`.
//
// LA HISTORIA, LO MÍNIMO Y SIN APRESURAR (regla de William): el corazón de
// cuarzo de la isla se partió y los fragmentos tienen a los animales
// poseídos. No se mata a nadie: ganar un nivel es LIBERAR al animal y
// recoger su fragmento. Sin protagonista con nombre todavía.
//
// COLORES (los mismos 5 tipos del tablero, por color Y forma):
//   0 hematita roja    -> 7 de daño por gema
//   1 crisocola azul   -> 3 de daño (0.6.0: ya no da escudo; el escudo
//                          es solo verde, con tope de 5)
//   2 serpentinita verde -> 3 de daño + escudo (1 por cada 3 verdes) +
//                          un poco de carga de Corazón (1 por cada 3).
//                          0.6.0: YA NO CURA en combate.
//   3 guanín dorado    -> 5 de daño QUE ATRAVIESA el cristal + carga
//   4 amatista violeta -> 4 de daño + carga del multiplicador
//   5 cemí (0.6.0)     -> 40 de daño PERFORANTE por cemí cobrada +
//                          2 cargas de Corazón; rompe rocas y suelta
//                          raíces/lodo en su lane. Comodín: adopta el
//                          tipo de la racha que toca (ver BoardLogic).
//   6 sol (0.7.0)      -> 25 de daño PERFORANTE (William lo bajó de
//                          45: su valor es la limpieza, no el daño) +
//                          limpia TODO el lodo y TODA la oscuridad +
//                          1 escudo (tope 5). Comodín igual que la cemí.
//                          Máx 1 en tablero, 1 por pelea en spawns y 2
//                          en bosses, nunca con la cemí a la vez.

// MARK: - Balance (TODOS los números de combate viven aquí)

enum CombatBalance {
    /// 0.6.0: Caona tiene 10 CORAZONES ROJOS, no 100 de vida. El nombre
    /// `playerMaxHP` se queda para no romper la escena: ahora vale
    /// corazones. Expulsada = 1 corazón, ataque telegrafiado = 1 corazón
    /// (también en Hard: el jefe ataca más seguido, no más fuerte).
    static let playerMaxHP = 5
    // 0.9.3: SIN sistema de escudos del jugador (fuera contador,
    // Sol/amuleto/truco). El cristal del culebrón (`bossShield`) es
    // otra mecánica y se queda.

    /// Daño base por gema cobrada, por tipo 0...4, sea de match, barrida
    /// por el rayo o explotada por el corazón de 5+. Match de 3 quieto:
    /// roja 21, azul 9, verde 9, guanín 15, amatista 12.
    static let damagePerGem = [5, 3, 3, 3, 3]
    /// 0.6.0, CEMÍ: 40 de daño perforante por cemí cobrada (William la
    /// bajó de 60: era demasiado). No se multiplica por cadena ni por el
    /// multiplicador de amatista: es un golpe fijo de 40 que atraviesa.
    static let cemiDamage = 40
    /// 0.6.0, CEMÍ: +2 cargas de Corazón por cemí cobrada.
    static let cemiHeartCharge = 2
    /// 0.7.0, SOL (Piedra del Sol taíno): 25 de daño perforante por sol
    /// cobrado (William lo bajó de 45: su valor es la limpieza, no el
    /// daño). Fijo, sin cadena ni multiplicador, como la cemí. +1
    /// limpieza total de lodo y oscuridad. 0.9.3: da 1 corazón; con
    /// la vida llena, carga la barra de supers (`sunAbilityWhenFull`).
    static let sunDamage = 25
    static let sunHeal = 1
    static let sunAbilityWhenFull = 15
    static let chargePerGem = 1           // guanín y amatista, 1 por gema

    /// GOLPE DE GRAVEDAD: daño extra por CADA gema cobrada en la cascada
    /// inmediata tras un cambio de gravedad. Definición precisa en
    /// `MatchEffects`. Tres rojas quietas 21; virando, 33.
    static let gravityHitPerGem = 4

    /// Golpes planos de los especiales, ADEMÁS de las gemas que cobran:
    /// el rayo de una lane casi vacía y el corazón de un 3x3 flojo tienen
    /// que sentirse igual de grandes. La cadena los multiplica también.
    static let laneClearDamage = 12
    static let heartBlastDamage = 36

    /// Corazón automático: 10 cargas de guanín (0.9.4, antes 6;
    /// con cadena/barrido) y se dispara solo al cerrar la cascada. En la
    /// 0.3.0 costaba 9 y esperaba un botón; en el modelo, a 9 el juey se
    /// acababa sin verlo casi nunca (0.2 por partida) y a 6 sale ~0.7 en
    /// el juey y ~2 en el culebrón. Atraviesa el cristal, rompe todas las
    /// rocas y suelta todas las raíces (la limpieza la hace la escena).
    static let heartCost = 10  // 0.9.4: de 6 a 10 (William)
    static let heartDamage = 38

    /// Amatista: 3 cargas = x1.5, 6 = x2, 9 = x2.5, y ahí el tope. Un
    /// match violeta ya da el primer paso, así que se ve en pantalla desde
    /// el principio; guardar tres matches es la jugada grande. Se gastan
    /// solo las cargas del umbral alcanzado (con 7, x2 y te queda 1) y
    /// solo si el Golpe cobra algo.
    static let gravityChargeMax = 9
    static let gravityMultiplierSteps: [(charge: Int, tenths: Int)] =
        [(9, 25), (6, 20), (3, 15)]

    /// 0.6.0: 1 CORAZÓN por gema expulsada (antes 4 de 100 de vida).
    /// Una roca expulsada sigue sin costar nada.
    static let expelledDamage = 1
    /// 0.9.5 sugerencia 1: tope de 2 corazones por línea que
    /// entra, salgan las gemas que salgan (1 por gema hasta 2).
    static let expelledDamageCapPerLine = 2
    static func expelledHearts(gemsOut: Int) -> Int {
        min(expelledDamageCapPerLine, max(0, gemsOut) * expelledDamage)
    }
    /// Gracia de línea tras girar, una por ciclo. 0.5.0: 3.0 s en Normal
    /// (las líneas ya van a 5.5/5.0/4.5 s; 3.5 era más de media línea
    /// gratis) y 2.5 s en Hard (`hardLineGraceSeconds`).
    static let lineGraceSeconds = 3.0
    static let hardLineGraceSeconds = 2.5
    /// 0.7.0, CAOS: gracia tras giro de 2.0 s (más corta que Hard 2.5).
    static let chaosLineGraceSeconds = 2.0
    /// 0.5.0, GIRO FLUIDO: la transición visual del giro dura
    /// 0.30 s desde la 0.8.8 (antes 0.42; William: giro más
    /// rápido y fluido) con easing; la LÓGICA no cambia y el tablero se
    /// asienta determinista al final (`snapGemsToLogic`). El sensor
    /// suavizado vive en `GameScene.pollSensor` (histéresis + deadzone
    /// + confirmación); aquí solo el tiempo, para que Swift y su espejo
    /// lo lean del mismo sitio.
    static let turnTransitionSeconds = 0.30
    /// De lado la profundidad baja de 8 a 6 y la línea trae 8 gemas: el
    /// intervalo se estira, como siempre.
    static let lateralLineFactor = 1.5

    static func lineInterval(base: Double, vertical: Bool) -> Double {
        vertical ? base : base * lateralLineFactor
    }

    static let maxRocks = 6
    static let maxRooted = 8
    static let minFreeGems = 8            // la guabá nunca deja el tablero muerto

    /// Escudo de cristal del culebrón. En la 0.3.0 era 40% / x2 y solo
    /// pegaba la roja: quieto no pasaba nada. Ahora el daño normal entra
    /// al 50% (hacia arriba, mínimo 1: nunca cero), el guanín y el
    /// Corazón enteros, y el Golpe de Gravedad al 150%. El mismo match de
    /// 3 rojas: 11 quieto, 50 virando, 75 virando con x1.5 de amatista.
    /// Girar es LA forma, pero el jefe no es esponja ni papel: sin girar
    /// se le baja la barra, solo que las líneas y los ataques llegan
    /// antes que tú.
    static let bossNormalPercent = 50
    static let bossGravityPercent = 150

    /// Aviso antes de cada ataque enemigo (el retrato pulsa, suena y la
    /// barra se pone roja) y antes del viraje forzado del culebrón.
    static let telegraphSeconds = 2.5
    static let bossTurnWarningSeconds = 3.0
    /// Cuánto dura el viraje del culebrón antes de que la gravedad vuelva
    /// sola a la de verdad (ver la nota de diseño en GameSceneCombat).
    static let bossTurnWindowSeconds = 6.0
}

/// Mina Libre, un pelo más viva y con la misma forma: empieza en 8.0 s
/// (era 9.0), aprieta 1 s por minuto (era cada 50 s) y el suelo sigue en
/// 3.5 s, al que llega a los 270 s en vez de a los 275. Ojo honesto: el
/// récord guardado no se toca, pero una partida nueva tiene ~10% más de
/// gemas en los primeros dos minutos — más puntos posibles y más
/// expulsiones posibles. El feel es el mismo; la comparabilidad exacta
/// del récord viejo, no del todo.
enum MinaBalance {
    /// 0.6.0: la Mina aprieta un poco más — 6.0 s al salir (era 7.0),
    /// suelo 3.0 s (era 3.5), mismo -1 s por minuto. El récord guardado
    /// no se toca, pero una partida nueva tiene más gemas pronto: la
    /// comparabilidad exacta del récord viejo, como en la 0.4.0 y la
    /// 0.5.0, no es del todo la misma.
    static let lineStartSeconds = 5.5
    static let lineFloorSeconds = 2.8
    static let lineTightenSeconds = 60.0

    static func lineInterval(elapsed: Double, vertical: Bool) -> Double {
        let base = max(lineFloorSeconds,
                       lineStartSeconds - max(0, elapsed) / lineTightenSeconds)
        return CombatBalance.lineInterval(base: base, vertical: vertical)
    }
}

enum DamageKind: Equatable {
    case normal     // swap, línea, rayo plano: el cristal lo parte a la mitad
    case piercing   // guanín: atraviesa el cristal entero
    case gravity    // todo el daño de un Golpe de Gravedad
    case heart      // el Corazón automático y el corazón de un 5+
}

/// Cuánto daño entra de verdad según de dónde viene y si hay cristal.
/// Redondeo hacia arriba siempre: reducido, nunca cero.
func damageTaken(_ raw: Int, kind: DamageKind, bossShield: Bool) -> Int {
    guard raw > 0 else { return 0 }
    guard bossShield else { return raw }
    switch kind {
    case .normal:
        return max(1, (raw * CombatBalance.bossNormalPercent + 99) / 100)
    case .gravity:
        return (raw * CombatBalance.bossGravityPercent + 99) / 100
    case .piercing, .heart:
        return raw
    }
}

/// Multiplicador de amatista en décimas (10 = x1, 15, 20, 25): entero a
/// propósito, para que el Swift y su espejo no discutan por un flotante.
func gravityMultiplierTenths(charge: Int) -> Int {
    for step in CombatBalance.gravityMultiplierSteps where charge >= step.charge {
        return step.tenths
    }
    return 10
}

/// Cargas que gasta el multiplicador actual (0 si aún no hay paso: las
/// cargas parciales no se pierden por girar).
func gravityMultiplierCost(charge: Int) -> Int {
    for step in CombatBalance.gravityMultiplierSteps where charge >= step.charge {
        return step.charge
    }
    return 0
}

/// Etapas del cristal para el arte y el sonido: intacto por encima del
/// 75%, rajado al 75%, partido al 50%, a punto de soltarse al 25%.
/// Comparación entera, así el borde exacto no depende de flotantes.
enum CrystalStage: Equatable {
    case intact, cracked, fractured, shattering, liberated
}

func crystalStageFor(enemyHP: Int, maxHP: Int) -> CrystalStage {
    if enemyHP <= 0 { return .liberated }
    if maxHP <= 0 || enemyHP * 100 > maxHP * 75 { return .intact }
    if enemyHP * 100 > maxHP * 50 { return .cracked }
    if enemyHP * 100 > maxHP * 25 { return .fractured }
    return .shattering
}

/// 0.7.2, BARRA DE HP POR CUARTOS (contrato para la escena; ver
/// tools/INTEGRACION-072.md). Con los HP largos de la 0.7.2 la barra
/// necesita decir en qué cuarto va la pelea sin que la escena recalcule
/// bordes: la lógica entrega fracción, cuartos y etapa ya cerrados.
/// Todo entero salvo `fraction` (solo para dibujar el relleno):
///   - `fraction`: 0.0...1.0, HP/maxHP recortado (relleno continuo).
///   - `permille`: la misma fracción en milésimas enteras (0...1000),
///     para pruebas y textos sin flotantes.
///   - `quartersRemaining`: segmentos llenos 0...4. Un cuarto se pierde
///     EN el borde exacto, igual que la grieta: >75% = 4, 51-75% = 3,
///     26-50% = 2, 1-25% = 1, 0 = 0. Así cuartos y `stage` nunca se
///     contradicen (4=intact, 3=cracked, 2=fractured, 1=shattering,
///     0=liberated).
///   - `quartersLost`: 4 - quartersRemaining (cuántas grietas van).
///   - `quarterMarksHP`: HP en el que cae cada cuarto, [75%, 50%, 25%]
///     del máximo con división entera (el mayor HP que ya está en el
///     cuarto siguiente). Las marcas visuales van siempre en las
///     fracciones 0.75/0.50/0.25 de la barra, no en estos HP.
/// Caso degenerado (maxHP <= 0, nunca en el juego: todo HP es > 0):
/// fracción 0 y 0 cuartos si hp <= 0; si hp > 0, etapa intacta como en
/// `crystalStageFor` y 4 cuartos.
struct EnemyHPBar: Equatable {
    let hp: Int
    let maxHP: Int
    let fraction: Double
    let permille: Int
    let quartersRemaining: Int
    var quartersLost: Int { 4 - quartersRemaining }
    let quarterMarksHP: [Int]
    let stage: CrystalStage
}

func enemyHPBarFor(hp: Int, maxHP: Int) -> EnemyHPBar {
    let stage = crystalStageFor(enemyHP: hp, maxHP: maxHP)
    guard maxHP > 0 else {
        let alive = hp > 0
        return EnemyHPBar(hp: hp, maxHP: maxHP, fraction: alive ? 1 : 0,
                          permille: alive ? 1000 : 0,
                          quartersRemaining: alive ? 4 : 0,
                          quarterMarksHP: [0, 0, 0], stage: stage)
    }
    let clamped = max(0, min(maxHP, hp))
    // Cuartos con la misma comparación entera que la grieta.
    let quarters: Int
    if clamped <= 0 { quarters = 0 }
    else if clamped * 100 > maxHP * 75 { quarters = 4 }
    else if clamped * 100 > maxHP * 50 { quarters = 3 }
    else if clamped * 100 > maxHP * 25 { quarters = 2 }
    else { quarters = 1 }
    return EnemyHPBar(
        hp: hp, maxHP: maxHP,
        fraction: Double(clamped) / Double(maxHP),
        permille: clamped * 1000 / maxHP,
        quartersRemaining: quarters,
        quarterMarksHP: [maxHP * 75 / 100, maxHP * 50 / 100, maxHP * 25 / 100],
        stage: stage)
}

// MARK: - Niveles
//
// De dónde salen los HP: tools/balance_040.py, que juega el tablero de
// verdad con una mano imperfecta (el jugador medio piensa 4.6 s por
// acción, ve el match el 88% de las veces, elige el mejor de 4 candidatos
// y se le ocurre girar el 65%). Mediana de 80 partidas por celda:
//
//     nivel          lento            medio           bueno       dormido
//     juey    200    80.6 s (74/80)   57.6 s (80/80)  49.3 s      cae 65 s
//     guabá   325   105.3 s (53/80)   85.6 s (80/80)  76.1 s      cae 60 s
//     culebrón 480  123.4 s (43/80)  115.2 s (80/80)  98.6 s      cae 59 s
//
// Objetivos ~60/90/120 para el medio: el modelo queda un pelo por debajo
// a propósito, porque el bot enumera todos los swaps y una mano de verdad
// virando un teléfono es más lenta. El lento pierde la guabá y el
// culebrón un tercio de las veces —sobre todo por expulsadas, no por
// ataques— y dormido se cae en ~1 min en los tres, con una victoria
// pasiva rara en el juey (4/80) cuando las líneas encadenan solas: es el
// precio de que todo pegue y las líneas vengan rápido, y bajarlo más
// pedía castigar la expulsada, que es justo lo contrario de lo pedido.
// Los ataques no se tocaron (8/10/12): la presión nueva es el ritmo.

/// 0.7.0: TRES dificultades por nodo. Caos es solo una dificultad
/// más dura, mismas reglas de gravedad (NO es el "Modo Caos" libre de
/// mover gemas en cualquier dirección, rechazado en la 0.5.0: ese modo
/// no existe). En textos visibles solo "Caos", nunca "Modo Caos".
enum Difficulty: Equatable { case normal, hard, chaos }

/// 0.6.0, TRUCOS DE JEFE (solo Múcaro y Sapo Concho; los tres primeros
/// siguen con rocas/raíces/viraje/cristal). La oscuridad NO cambia la
/// lógica: el tablero sigue jugable y el HUD/la pausa siguen visibles;
/// la escena solo atenúa la luz 4 s. El lodo SÍ cambia la lógica: vive
/// en `Board.muddyIDs` (ver BoardLogic).
enum BossTrick: Equatable {
    case none
    /// Múcaro: cada `interval` s apaga la luz `duration` s.
    case darkness(interval: Double, duration: Double)
    /// Sapo Concho: cada `interval` s embarra `count` gemas al azar.
    case mud(interval: Double, count: Int)

    var interval: Double {
        switch self {
        case .none: return 0
        case .darkness(let i, _): return i
        case .mud(let i, _): return i
        }
    }
}

struct LevelSpec {
    let number: Int
    let place: String          // el sitio, en el mapa
    let enemy: String          // el animal poseído
    let enemyImage: String
    let backgroundImage: String
    let enemyHP: Int
    let attackInterval: Double // segundos activos entre ataques
    let attackDamage: Int
    let rocksPerAttack: Int
    let rootsPerAttack: Int
    let lineInterval: Double   // línea nueva, gravedad vertical (x1.5 de lado)
    let bossTurnInterval: Double  // 0 = este animal no vira la gravedad
    let bossShield: Bool
    /// 0.6.0: truco del jefe (`.none` en Juey, Guabá y Culebrón).
    /// SIN valor por defecto: el init por miembros de Swift no admite
    /// pasar `trick:` si la propiedad tiene default (el build #11 falló
    /// con "extra argument 'trick' in call" en los 3 sitios que lo
    /// pasan). Cada literal pone su `trick:` explícito.
    let trick: BossTrick
    let difficulty: Difficulty
    let graceSeconds: Double   // gracia de línea tras girar, en esta dificultad
    /// 0.5.0, MENOS TEXTO: se acabaron los párrafos por criatura. Cada
    /// nivel abre con UNA línea de misterio; el truco se descubre
    /// jugando y la pista de 5 s sigue. `tutorial` se conserva con esa
    /// sola línea para no romper la intro.
    let tutorial: [String]
    var mysteryLine: String { tutorial.first ?? "" }
    // 0.8.7: sin línea de liberación (victoria limpia de William);
    // el dato del animal vive en el Bestiario, no en la victoria.

    static let all: [LevelSpec] = [
        LevelSpec(
            number: 1,
            place: "La Vereda Mojada",
            enemy: "Juey Enredado",
            enemyImage: "enemy1",
            backgroundImage: "bg_n1",
            enemyHP: 225,
            attackInterval: 8.5,
            attackDamage: 1,
            rocksPerAttack: 2,
            rootsPerAttack: 0,
            lineInterval: 4.0,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .none,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo brilla bajo el agua."]
        ),
        LevelSpec(
            number: 2,
            place: "La Boca de la Cueva",
            enemy: "El Culebrón",
            enemyImage: "enemy3",
            backgroundImage: "bg_n3",
            enemyHP: 390,
            attackInterval: 7.5,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.2,
            bossTurnInterval: 16.0,
            bossShield: true,
            trick: .none,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Las raíces se mueven solas."]
        ),
        LevelSpec(
            number: 3,
            place: "El Árbol Hueco",
            enemy: "Múcaro",
            enemyImage: "enemy4",
            backgroundImage: "bg_n4",
            enemyHP: 375,
            attackInterval: 7.5,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.2,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .darkness(interval: 20.0, duration: 4.0),
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo parpadea en la oscuridad."]
        ),
        LevelSpec(
            number: 4,
            place: "La Charca Escondida",
            enemy: "Sapo Concho",
            enemyImage: "enemy5",
            backgroundImage: "bg_n5",
            enemyHP: 300,
            attackInterval: 6.5,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.2,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .mud(interval: 16.0, count: 3),
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo se mueve bajo el lodo."]
        ),
        LevelSpec(
            number: 5,
            place: "El Dosel del Yunque",
            enemy: "Cotorra del Yunque",
            enemyImage: "liberado-cotorra",
            backgroundImage: "bg_n1",
            enemyHP: 360,
            attackInterval: 6.5,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.2,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .darkness(interval: 18.0, duration: 3.0),
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Un canto se oye entre las hojas."]
        ),
        LevelSpec(number: 6, place: "La Cueva Alta", enemy: "Murciélago", enemyImage: "liberado-murcielago", backgroundImage: "bg_n3", enemyHP: 390, attackInterval: 6.0, attackDamage: 1, rocksPerAttack: 0, rootsPerAttack: 0, lineInterval: 3.0, bossTurnInterval: 0, bossShield: false, trick: .darkness(interval: 16.0, duration: 4.0), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["Alas en la oscuridad."]),
        LevelSpec(number: 7, place: "El Río Tranquilo", enemy: "Manatí", enemyImage: "liberado-manati", backgroundImage: "bg_n5", enemyHP: 480, attackInterval: 6.5, attackDamage: 1, rocksPerAttack: 0, rootsPerAttack: 2, lineInterval: 3.0, bossTurnInterval: 0, bossShield: false, trick: .mud(interval: 18.0, count: 2), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["El agua se mueve despacio."]),
        LevelSpec(number: 8, place: "El Arrecife", enemy: "Carey", enemyImage: "liberado-carey", backgroundImage: "bg_n1", enemyHP: 450, attackInterval: 6.0, attackDamage: 1, rocksPerAttack: 2, rootsPerAttack: 0, lineInterval: 2.9, bossTurnInterval: 0, bossShield: true, trick: .none, difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["Algo nada bajo la superficie."]),
        LevelSpec(number: 9, place: "La Isla de Mona", enemy: "Iguana de Mona", enemyImage: "liberado-iguana", backgroundImage: "bg_n2", enemyHP: 510, attackInterval: 5.5, attackDamage: 1, rocksPerAttack: 3, rootsPerAttack: 0, lineInterval: 2.8, bossTurnInterval: 0, bossShield: false, trick: .none, difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["Piedras calientes al sol."]),
        LevelSpec(number: 10, place: "El Pico Alto", enemy: "Guaraguao", enemyImage: "liberado-guaraguao", backgroundImage: "bg_n4", enemyHP: 540, attackInterval: 5.5, attackDamage: 1, rocksPerAttack: 0, rootsPerAttack: 0, lineInterval: 2.7, bossTurnInterval: 14.0, bossShield: false, trick: .darkness(interval: 18.0, duration: 3.0), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["Una sombra cruza el cielo."]),
        LevelSpec(number: 11, place: "El Corazón Roto", enemy: "El Quebrantador", enemyImage: "diario-quebrantador", backgroundImage: "bg_map", enemyHP: 750, attackInterval: 5.5, attackDamage: 1, rocksPerAttack: 3, rootsPerAttack: 2, lineInterval: 2.6, bossTurnInterval: 14.0, bossShield: true, trick: .darkness(interval: 16.0, duration: 4.0), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["La oscuridad respira."]),
        LevelSpec(number: 12, place: "El Corazón Roto", enemy: "El Quebrantador", enemyImage: "diario-quebrantador", backgroundImage: "bg_map", enemyHP: 900, attackInterval: 5.0, attackDamage: 1, rocksPerAttack: 3, rootsPerAttack: 4, lineInterval: 2.5, bossTurnInterval: 12.0, bossShield: true, trick: .mud(interval: 12.0, count: 4), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["La oscuridad se hunde."]),
        LevelSpec(number: 13, place: "El Corazón Roto", enemy: "El Quebrantador", enemyImage: "diario-quebrantador", backgroundImage: "bg_map", enemyHP: 1050, attackInterval: 4.5, attackDamage: 1, rocksPerAttack: 4, rootsPerAttack: 4, lineInterval: 2.4, bossTurnInterval: 10.0, bossShield: true, trick: .darkness(interval: 12.0, duration: 5.0), difficulty: .normal, graceSeconds: CombatBalance.lineGraceSeconds, tutorial: ["La última sombra."]),
    ]

    static func spec(_ number: Int) -> LevelSpec? {
        all.first { $0.number == number }
    }

    /// HARD (0.5.0): mismo nivel, mismo fragmento — la historia no se
    /// duplica — pero HP más alto, líneas 1 s más rápidas que su Normal,
    /// ataques más frecuentes y fuertes, más rocas/raíces, virajes del
    /// culebrón cada 15 s en vez de 20, y gracia tras giro de 2.5 s.
    /// Se desbloquea SOLO al completar ese nivel en Normal.
    /// 0.7.2: HP Hard x1.2 sobre la 0.7.1 (600/505/625/480/420).
    /// 0.8.8: ataques 1.5 s más seguido en todo (William) y HP
    /// Normal de bosses -5% (228/309/390/375/294) según el
    /// modelo pareado 80/celda: medio bosses Normal 50.8%,
    /// Caos sigue más duro que Hard y ganable por el bueno.
    /// 0.6.0: Hard de los 5 jefes. El ataque sigue siendo 1 corazón
    /// (Hard ataca MÁS SEGUIDO, no más fuerte); las líneas bajan 1 s en
    /// los tres primeros, 0.5 s en el Múcaro (3.5 -> 3.0) y 1 s en el
    /// Sapo (3.5 -> 2.5); el truco también es más seguido (oscuridad
    /// cada 18 s en vez de 25, lodo cada 14 s en vez de 20).
    static func hardSpec(_ number: Int) -> LevelSpec? {
        guard let base = spec(number) else { return nil }
        let hardTrick: BossTrick
        switch base.trick {
        case .darkness(_, let d): hardTrick = .darkness(interval: 15.0, duration: d)
        case .mud(_, let c): hardTrick = .mud(interval: 11.0, count: c)
        case .none: hardTrick = .none
        }
        let hardLine: Double
        switch number {
        case 4: hardLine = 2.7
        case 5: hardLine = 2.4
        default: hardLine = base.lineInterval - 0.8
        }
        return LevelSpec(
            number: base.number, place: base.place, enemy: base.enemy,
            enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
            // 0.9.5: Hard = Normal x2 exacto (450/600/780/750/600;
            // antes 660/555/690/525/480).
            enemyHP: base.enemyHP * 2,
            attackInterval: base.attackInterval - 1.5,
            attackDamage: 1,
            rocksPerAttack: base.rocksPerAttack + 1,
            rootsPerAttack: base.rootsPerAttack + 2,
            lineInterval: hardLine,
            bossTurnInterval: base.bossTurnInterval > 0 ? 12.0 : 0,
            bossShield: base.bossShield,
            trick: hardTrick,
            difficulty: .hard,
            graceSeconds: CombatBalance.hardLineGraceSeconds,
            tutorial: base.tutorial)
    }

    /// CAOS (0.7.0): tercera dificultad por jefe, por encima de Hard.
    /// Se desbloquea SOLO al completar ESE jefe en Hard. Mismo fragmento,
    /// misma línea de misterio, mismas reglas de gravedad. Números:
    /// líneas 2.5/2.0/2.0/2.0/2.0 s; ataques 2.5 s antes que en Normal
    /// (9.5/8.5/8.5/7.5/7.5 s, todos más rápidos que su Hard); trucos
    /// cada 10-12 s (oscuridad 10 s, lodo 10 s, viraje del culebrón
    /// 12 s); gracia tras giro 2.0 s. Rocas/raíces por ataque = los de
    /// Hard (la presión es la velocidad, no más rocas).
    /// 0.7.2, HP CAOS RE-ESCALADO CON EL MODELO: 400/375/450/400/325.
    /// Los 1500/1800/2000/2200/2400 de la 0.7.1 eran un muro (bueno
    /// 1/400, ver NOTAS-0.7.0.md); con líneas de 2.0 s el bueno muere
    /// en ~30 s y no hay daño que mate 1500+ HP en ese tiempo. El HP
    /// nominal Caos queda por debajo del de Hard pero por encima del
    /// de Normal, y la dificultad EFECTIVA queda por encima de Hard:
    /// en tools/balance_072.py el bueno gana menos en Caos que en
    /// Hard en los 5 jefes (~32% contra ~41% en total). No subir el HP
    /// Caos sin correr el modelo: la perilla es el HP, nunca la línea.
    static func chaosSpec(_ number: Int) -> LevelSpec? {
        guard let base = spec(number) else { return nil }
        let chaosTrick: BossTrick
        switch base.trick {
        case .darkness(_, let d): chaosTrick = .darkness(interval: 8.0, duration: d)
        case .mud(_, let c): chaosTrick = .mud(interval: 8.0, count: c)
        case .none: chaosTrick = .none
        }
        let hard = hardSpec(number)
        return LevelSpec(
            number: base.number, place: base.place, enemy: base.enemy,
            enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
            // 0.9.5: Caos = Normal x3 exacto (675/900/1170/1125/900;
            // antes 510/480/570/510/435, por debajo de Hard).
            enemyHP: base.enemyHP * 3,
            attackInterval: base.attackInterval - 2.5,
            attackDamage: 1,
            rocksPerAttack: hard?.rocksPerAttack ?? base.rocksPerAttack,
            rootsPerAttack: hard?.rootsPerAttack ?? base.rootsPerAttack,
            lineInterval: [1: 2.3, 2: 1.9, 3: 1.9, 4: 1.9, 5: 1.9][number] ?? base.lineInterval,
            bossTurnInterval: base.bossTurnInterval > 0 ? 10.0 : 0,
            bossShield: base.bossShield,
            trick: chaosTrick,
            difficulty: .chaos,
            graceSeconds: CombatBalance.chaosLineGraceSeconds,
            tutorial: base.tutorial)
    }
}

/// Victoria (0.7.0): sin estrellas. El título es siempre este, con un
/// check grande (la escena dibuja el check; el color lo da
/// `GameProgress.checkMark(node:difficulty:)` — verde en Normal/Hard (0.8.0),
/// violeta en Caos).
enum VictoryText {
    static let title = "¡Completado!"
    /// 0.8.0: el mismo título en el idioma elegido.
    static func title(in language: GameLanguage) -> String {
        L10n.t(.victoryTitle, language)
    }
}

/// DESAFÍO DIARIO (0.5.0): sin servidor, rotación por fecha. El nivel
/// rota con el día del año y la regla con el día del mes: líneas
/// rapidísimas (intervalo ×0.65), Golpes de Gravedad ×2, o ataques con
/// 1.5× de intervalo (respiro). Mismo fragmento si es tu primera vez en
/// ese nivel; si ya lo liberaste, el diario solo marca el día.
/// DESAFÍO DIARIO (0.6.0): ya no es un jefe 1-3, es un SPAWN aleatorio
/// del loop de 55 nodos, con una regla rara por fecha. El nodo rota con
/// el día del año entre los 50 spawns; la regla, con el día del mes:
/// líneas rapidísimas (intervalo x0.65), Golpes de Gravedad x2, o ataques
/// con 1.5x de intervalo (respiro). Si el nodo del día está bloqueado, no
/// se juega (se dice, no se salta la progresión). Completado del día en
/// `borikenDaily` ("yyyy-MM-dd"), como siempre.
struct DailyChallenge: Equatable {
    enum Rule: Equatable { case rapidLines, doubleGravity, slowAttacks }
    let node: Int
    let rule: Rule
    /// Nivel jefe del tramo de este nodo (para textos viejos): 1...5.
    var level: Int { AdventureLoop.bossLevel(forNode: node) }
    // 0.8.1: sin `ruleText`: el Desafío Diario es un botón normal
    // sin descripción en el menú; la regla sigue mandando en la pelea.
    static func forDate(dayOfYear: Int, dayOfMonth: Int) -> DailyChallenge {
        let spawns = AdventureLoop.spawnNodes
        let node = spawns[(max(1, dayOfYear) - 1) % spawns.count]
        let rule: Rule = dayOfMonth % 3 == 0 ? .rapidLines
            : dayOfMonth % 3 == 1 ? .doubleGravity : .slowAttacks
        return DailyChallenge(node: node, rule: rule)
    }
    /// La pelea del día, como `ShadowFight` (la lógica la usa así).
    func spawnFight() -> ShadowFight {
        var fight = ShadowFight.forNode(node, hard: false, groupSize: 1)
        switch rule {
        case .rapidLines:
            fight = ShadowFight(node: fight.node, segment: fight.segment,
                hard: fight.hard, chaos: fight.chaos, groupSize: fight.groupSize,
                hpPerShadow: fight.hpPerShadow,
                lineInterval: fight.lineInterval * 0.65,
                attackInterval: fight.attackInterval, attackDamage: fight.attackDamage)
        case .slowAttacks:
            fight = ShadowFight(node: fight.node, segment: fight.segment,
                hard: fight.hard, chaos: fight.chaos, groupSize: fight.groupSize,
                hpPerShadow: fight.hpPerShadow,
                lineInterval: fight.lineInterval,
                attackInterval: fight.attackInterval * 1.5, attackDamage: fight.attackDamage)
        case .doubleGravity:
            break   // el x2 lo aplica la escena al Golpe (ver GameSceneCombat)
        }
        return fight
    }
    /// La misma pelea como `LevelSpec` sintetizado, para que la escena
    /// reuse su camino de combate sin duplicarlo (número 100+nodo: nunca
    /// choca con un jefe 1...5; `checkCombatEnd` lo reconoce y registra
    /// nodo/sombras en vez de fragmento).
    func modifiedSpec() -> LevelSpec? {
        spawnFight().asLevelSpec()
    }
}

// MARK: - Loop Aventura de 55 nodos (0.6.0)

/// 10 spawns -> jefe -> 10 -> jefe...: 5 tramos de 11 nodos. Los nodos
/// jefe son 11, 22, 33, 44 y 55; el resto son spawns (Sombras del
/// Quebrantador). Desbloqueo secuencial: el nodo n se abre al liberar
/// el n-1 (el 1 siempre).
enum AdventureLoop {
    static let nodeCount = 133
    static let bossNodes = [11,22,33,44,55,66,77,88,99,110,131,132,133]
    static let segmentCount = 12
    static var spawnNodes: [Int] {
        (1...nodeCount).filter { !bossNodes.contains($0) }
    }
    static func isBossNode(_ node: Int) -> Bool { bossNodes.contains(node) }
    static func kind(_ node: Int) -> String { isBossNode(node) ? "boss" : "spawn" }
    /// Tramo 0...4: a qué jefe precede este nodo.
    static func segment(_ node: Int) -> Int {
        if node >= 131 { return 11 }
        if node >= 111 { return 10 }
        return max(0, min(9, (node - 1) / 11))
    }
    /// Jefe de este nodo (si es jefe) o del tramo (si es spawn): 1...5.
    static func bossLevel(forNode node: Int) -> Int { node >= 131 ? node - 120 : segment(node) + 1 }
    static func bossNode(forLevel level: Int) -> Int? {
        if level >= 11 && level <= 13 { return 120 + level }
        guard level >= 1, level <= 10 else { return nil }
        return level * 11
    }

    // MARK: - Mapa agrupado 0.7.0 (5 nodos grandes, no 55 sueltos)
    //
    // El mapa ya NO es una lista larga de 55 nodos sueltos: son 5 NODOS
    // GRANDES, uno por animal boss. Tocar un nodo grande una vez REVELA
    // sus 10 sombras dentro de ese tramo (la escena expande el tramo);
    // revelar NO es desbloquear: dentro del tramo los spawns siguen en
    // orden secuencial (cada uno abre el siguiente) y el boss sigue
    // bloqueado hasta completar los 10. Cada tramo se desbloquea en
    // orden: el tramo del siguiente animal se abre al liberar al animal
    // anterior. El contador "Sombras liberadas: X/10" vive dentro de
    // cada tramo (X = nodos de spawn completados en Normal, 0...10) y el
    // nodo grande muestra su check cuando el boss está completado.
    /// Tramo 0...4 de un nodo 1...55.
    static func segmentOf(node: Int) -> Int { segment(node) }
    /// Primer nodo de un tramo (su spawn nº 1): 1/12/23/34/45.
    /// 0.7.1, HOTFIX DEL BLOQUEO TOTAL: el clamp es a 0, NO a 1. Con
    /// `max(1, ...)` el tramo 0 empezaba en el nodo 12: el mapa del
    /// Juey enseñaba las sombras 12...21 (todas con candado sin el nodo
    /// 11) y el nodo 1, el único abierto, no aparecía en ningún tramo.
    /// El espejo Python siempre tuvo `max(0, ...)`; por eso las pruebas
    /// pasaban y el iPhone no. Ver tools/DESBLOQUEO-071.md.
    static func firstNode(inSegment segment: Int) -> Int {
        if segment >= 11 { return 131 }
        if segment == 10 { return 111 }
        return max(0, min(9, segment)) * 11 + 1
    }
    /// Los 10 spawns de un tramo, en orden (sin el boss).
    static func spawnNodes(inSegment segment: Int) -> [Int] {
        if segment == 10 { return Array(111...130) }
        if segment >= 11 { return [131, 132] }
        let first = firstNode(inSegment: segment)
        return Array(first...(first + 9))
    }
    /// El nodo boss de un tramo (11/22/33/44/55).
    static func bossNode(inSegment segment: Int) -> Int? {
        if segment == 10 { return nil }
        if segment >= 11 { return 133 }
        return bossNode(forLevel: segment + 1)
    }
}

/// Una pelea contra Sombras del Quebrantador (negras/violetas, sin truco).
/// 0.7.2, HP TOTAL por tramo y dificultad (tablas explícitas, ya no un
/// multiplicador sobre el base): Normal 180/240/300/300/300 (x3 sobre
/// la 0.7.1), Hard 240/320/400/400/400 (x2 sobre el Hard 0.7.1, = x4
/// del base 0.7.1), Caos 240/300/360/360/360. Caos aprieta por línea
/// (2.5 s), ataque (9.0 s) y grupo (3-4), no por HP nominal: en el
/// modelo el bueno gana menos en Caos que en Hard en cada tramo
/// (tools/balance_072.py). La línea Normal baja de 4.5 s a 3.5 s por
/// tramo; en Hard, 0.5 s menos.
/// Ataques de la fusión Caos (0.9.5), todos trucos existentes.
enum ChaosFusionAttack: Equatable {
    case rocks, roots, darkness, mud, turnGravity, stealCharge
}

struct ShadowFight: Equatable {
    let node: Int
    let segment: Int
    let hard: Bool
    /// 0.7.0, CAOS: pelea en Caos (tercera dificultad). `hard` se queda
    /// para no romper la escena 0.6.0: en Caos, `hard` es false y manda
    /// `chaos`. `difficulty` es la fuente única para la escena nueva.
    let chaos: Bool
    var difficulty: Difficulty { chaos ? .chaos : hard ? .hard : .normal }
    let groupSize: Int          // Hard 0.9.5: siempre 2 (negra+violeta)
    let hpPerShadow: [Int]      // HP repartido, suma = HP total
    let lineInterval: Double
    let attackInterval: Double
    let attackDamage: Int       // 1 corazón, como todos los ataques 0.6.0

    /// 0.9.5, DÚO HARD: en Hard SIEMPRE una sombra negra y una
    /// violeta, cada una con su barra y su ataque propio. El HP
    /// TOTAL no cambia (misma tabla Hard); se reparte mitad y
    /// mitad: 330=165+165, 435=218+217, 540=270+270 (tramos
    /// 3-5). La negra ataca cada 9 s; la violeta cada 11 s y
    /// arranca desfasada 4,5 s, y es la violeta la que prepara
    /// el truco de nodos pares. El daño entra primero a la
    /// negra y, al caer, a la violeta.
    var isHardDuo: Bool { hard && groupSize == 2 }
    static let hardBlackAttackInterval = 9.0
    static let hardVioletAttackInterval = 11.0
    static let hardVioletAttackOffset = 4.5
    /// Intervalo de ataque de cada sombra del dúo (índice 0
    /// negra, 1 violeta); fuera del dúo, el del grupo.
    func attackInterval(shadowIndex: Int) -> Double {
        if isHardDuo {
            return shadowIndex == 1 ? ShadowFight.hardVioletAttackInterval
                                    : ShadowFight.hardBlackAttackInterval
        }
        if isChaosFusion {
            return shadowIndex == 1 ? ShadowFight.chaosVioletAttackInterval
                                    : ShadowFight.chaosBlackAttackInterval
        }
        return attackInterval
    }

    /// 0.9.5, FUSIÓN CAOS: en Caos las Sombras son UNA fusión
    /// negra+violeta (un solo HP, la tabla Caos intacta:
    /// 360/465/555/555/555) con DOS ataques distintos por tramo,
    /// usando trucos que ya existen. La negra pega 1 corazón
    /// cada 5,5 s con su efecto; la violeta, cada 8,5 s
    /// desfasada 4,25 s, hace su efecto sin corazón. Tabla:
    ///  1 Vereda:  negra rocas x2      · violeta roba carga
    ///  2 Raíces:  negra raíces x4     · violeta oscuridad
    ///  3 Cueva:   negra rocas x2      · violeta vira gravedad
    ///  4 Árbol:   negra oscuridad     · violeta roba carga
    ///  5 Charca:  negra lodo          · violeta raíces x4
    /// Sin compensar: ni HP ni daño bajan por tener dos ataques.
    var isChaosFusion: Bool { chaos }
    static let chaosBlackAttackInterval = 5.5
    static let chaosVioletAttackInterval = 8.5
    static let chaosVioletAttackOffset = 4.25
    var chaosAttacks: (black: ChaosFusionAttack, violet: ChaosFusionAttack) {
        ShadowFight.chaosAttacks(segment: segment)
    }
    static func chaosAttacks(segment: Int)
        -> (black: ChaosFusionAttack, violet: ChaosFusionAttack) {
        switch max(0, min(11, segment)) % 5 {
        case 0: return (.rocks, .stealCharge)
        case 1: return (.roots, .darkness)
        case 2: return (.rocks, .turnGravity)
        case 3: return (.darkness, .stealCharge)
        default: return (.mud, .roots)
        }
    }

    var totalHP: Int { hpPerShadow.reduce(0, +) }

    /// HP total Normal por tramo (0.7.2). `hpBySegment` se queda como
    /// nombre del Normal para no romper lectores viejos.
    static let hpBySegment = [195,255,315,315,315,345,375,405,435,465,495,525]
    static let hpHardBySegment = [330,435,540,540,540,570,600,630,660,690,720,750]
    static let hpChaosBySegment = [360,465,555,555,555,585,615,645,675,705,735,765]
    static let lineBySegment = [4.0,3.8,3.6,3.4,3.2,3.1,3.0,2.9,2.8,2.7,2.6,2.5]

    /// Reparte el HP total entre las sombras, lo más parejo posible: el
    /// resto va a la primera (100 en 3 = 34/33/33).
    static func splitHP(total: Int, count: Int) -> [Int] {
        guard count > 0 else { return [] }
        let base = total / count
        let rest = total % count
        return (0..<count).map { $0 < rest ? base + 1 : base }
    }

    /// Tamaño del grupo según el azar de la escena (`roll` 0...1):
    /// Normal: pareja (2) el 35% de las veces, nunca trío. Hard
    /// (0.9.5): SIEMPRE 2, una negra y una violeta. Caos: SIEMPRE
    /// 3 o 4 sombras (4 el 35% de las veces).
    static func groupSizeFor(node: Int, hard: Bool, roll: Double) -> Int {
        groupSizeFor(node: node, difficulty: hard ? .hard : .normal, roll: roll)
    }

    static func groupSizeFor(node: Int, difficulty: Difficulty, roll: Double) -> Int {
        guard (1...AdventureLoop.nodeCount).contains(node) else { return 1 }
        switch difficulty {
        case .chaos:
            return 1   // 0.9.5: una fusión negra+violeta
        case .hard:
            return 2   // 0.9.5: dúo negra+violeta, sin azar
        case .normal:
            return roll < 0.35 ? 2 : 1
        }
    }

    static func forNode(_ node: Int, hard: Bool, groupSize: Int) -> ShadowFight {
        forNode(node, difficulty: hard ? .hard : .normal, groupSize: groupSize)
    }

    /// HP total de las tablas por dificultad (0.7.2, ver arriba).
    /// Caos: línea 2.5 s en todos los tramos, ataque 1 corazón cada
    /// 9.0 s, grupos de 3-4 sombras. Hard: línea −0.5 s, ataque 10.5 s.
    static func forNode(_ node: Int, difficulty: Difficulty, groupSize: Int) -> ShadowFight {
        let seg = AdventureLoop.segment(node)
        let hard = difficulty == .hard
        let chaos = difficulty == .chaos
        let total = (chaos ? hpChaosBySegment : hard ? hpHardBySegment : hpBySegment)[seg]
        let size = hard ? 2 : chaos ? 1 : max(1, min(2, groupSize))
        let line = chaos ? 2.3 : lineBySegment[seg] - (hard ? 0.5 : 0)
        return ShadowFight(node: node, segment: seg, hard: hard, chaos: chaos,
            groupSize: size, hpPerShadow: splitHP(total: total, count: size),
            lineInterval: line,
            attackInterval: chaos ? 5.5 : hard ? 7.0 : 8.5, attackDamage: 1)
    }

    /// Como `LevelSpec` para la escena (número 100+nodo).
    func asLevelSpec() -> LevelSpec {
        LevelSpec(
            number: 100 + node, place: "Aventura",
            enemy: "Sombras",
            enemyImage: "quebrantador-sombra",
            backgroundImage: "bg_map",
            enemyHP: totalHP,
            attackInterval: attackInterval, attackDamage: attackDamage,
            rocksPerAttack: 0, rootsPerAttack: 0,
            lineInterval: lineInterval,
            bossTurnInterval: 0, bossShield: false,
            trick: .none,
            difficulty: difficulty,
            graceSeconds: chaos ? CombatBalance.chaosLineGraceSeconds : hard ? CombatBalance.hardLineGraceSeconds : CombatBalance.lineGraceSeconds,
            tutorial: ["Sombras en la oscuridad."])
    }
}

// MARK: - Efectos de un escalón de match

/// Un proyectil que la escena puede animar sin adivinar: un paquete por
/// color cobrado y uno por clase de especial. `gemType` es `nil` en los
/// golpes planos. `raw` es antes del cristal.
struct DamagePacket: Equatable {
    enum Source: Equatable { case gems, laneClear, heartBlast, greenHeal }
    let gemType: Int?
    let kind: DamageKind
    let source: Source
    let raw: Int
}

/// Lo que produce UN escalón de la cascada, antes de topes y cristal.
///
/// GOLPE DE GRAVEDAD, definición precisa y única (igual que la 0.3.0):
/// cuentan los matches de la cascada INMEDIATA tras un cambio de gravedad
/// efectivo — el giro del sensor, los botones ↺ ↻, el viraje forzado del
/// culebrón Y la vuelta de la gravedad a su sitio cuando su viraje se
/// acaba —, todos los escalones de esa cascada hasta que el tablero se
/// asienta. No cuentan los matches de un swap (aunque las gemas caigan
/// después), ni los que trae una línea nueva, ni los que deje un Corazón
/// automático. La escena pasa `gravityHit: true` solo en esa cascada.
///
/// En un Golpe TODO el daño del escalón es de gravedad —colores, rayo y
/// corazón de 5+— y el multiplicador de amatista se aplica al daño, no a
/// escudo, cura ni cargas. Fuera del Golpe, el guanín atraviesa el
/// cristal, el rayo plano es daño normal y el corazón de 5+ atraviesa
/// como el Corazón. La CADENA multiplica el escalón entero: el x2 vale
/// doble, el x3 triple, golpes planos y cargas incluidos.
///
/// El viejo bonus «4+ del mismo color, la extra doble» ya no existe: la
/// forma real lo sustituye (ver `Board.findMatchStep`).
struct MatchEffects: Equatable {
    var packets: [DamagePacket] = []
    var heal = 0
    var sunHeal = 0
    var kukuCharge = 0
    var heartCharge = 0
    var gravityCharge = 0
    /// Parte 2 (0.9.1): carga de la barra de habilidades de Caona;
    /// la azul llena extra (ver SuperBalance).
    var abilityCharge = 0
    var gems = 0
    /// 0.7.0, SOL: soles cobrados en este escalón (0 o 1). Si es > 0 la
    /// escena limpia TODA la oscuridad (resetea el truco del Múcaro) y
    /// el tablero ya soltó TODO el lodo en `applyMatchStep`.
    var sunCleared = 0
    var clearsDarkness: Bool { sunCleared > 0 }

    var rawDamage: Int { packets.reduce(0) { $0 + $1.raw } }

    /// `clearedTypes`: el tipo de CADA gema cobrada del escalón —match,
    /// barridas por el rayo y explotadas, sin repetir; eso ya lo garantiza
    /// `MatchStep`—. Sin gemas no hay efectos ni golpes planos: un especial
    /// sin match no existe.
    /// `cemiCount`: cemís cobradas en este escalón (0 o 1). Su daño es
    /// fijo (40 perforante, sin cadena ni multiplicador) y da +2 cargas.
    /// `sunCount`: soles cobrados (0 o 1). Su daño es fijo (25 perforante,
    /// William lo bajó de 45) y da +1 escudo (tope 5, lo aplica `apply`
    /// con el resto del escudo del escalón). No da cargas de Corazón:
    /// su valor es la limpieza, no el daño.
    static func compute(clearedTypes: [Int], laneClears: Int, heartBlasts: Int,
                        chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10,
                        cemiCount: Int = 0, sunCount: Int = 0,
                        greenHealRuns: Int = 0,
                        abilityGainPercent: Int = 100) -> MatchEffects {
        guard !clearedTypes.isEmpty else { return MatchEffects() }
        let k = max(1, chain)
        var counts = [Int](repeating: 0, count: 5)
        for t in clearedTypes where t >= 0 && t < 5 { counts[t] += 1 }
        let tenths = gravityHit ? gravityMultiplierTenths : 10
        // Cadena y multiplicador, hacia arriba por paquete: x1.5 de 33
        // son 50, no 49. El jugador redondea a su favor, siempre.
        func scaled(_ raw: Int) -> Int {
            raw > 0 ? (raw * k * tenths + 9) / 10 : 0
        }

        var fx = MatchEffects()
        fx.gems = clearedTypes.count
        for t in 0..<5 where counts[t] > 0 {
            let perGem = CombatBalance.damagePerGem[t]
                + (gravityHit ? CombatBalance.gravityHitPerGem : 0)
            let kind: DamageKind = gravityHit ? .gravity
                : (t == 3 ? .piercing : .normal)
            // 0.9.0: verde en match 4+ cura 1 corazón por racha (si la
            // vida está llena, ese paquete pega 3/gema como siempre;
            // lo decide CombatState.apply, que conoce la vida).
            let source: DamagePacket.Source =
                (t == 2 && greenHealRuns > 0) ? .greenHeal : .gems
            fx.packets.append(DamagePacket(gemType: t, kind: kind, source: source,
                                           raw: scaled(counts[t] * perGem)))
        }
        if cemiCount > 0 {
            // 0.6.0, CEMÍ: 40 perforante fijo por cemí (atraviesa el
            // cristal; en Golpe de Gravedad sigue siendo perforante, no
            // se convierte en daño de gravedad ni se multiplica).
            fx.packets.append(DamagePacket(
                gemType: Board.cemiType, kind: .piercing, source: .gems,
                raw: cemiCount * CombatBalance.cemiDamage))
        }
        if sunCount > 0 {
            // 0.7.0, SOL: 25 perforante fijo por sol (William lo bajó de
            // 45), sin cadena ni multiplicador. La limpieza de lodo y
            // oscuridad no es un paquete: es `sunCleared` (el tablero
            // soltó el lodo en `applyMatchStep`; la escena quita la
            // oscuridad al ver `clearsDarkness`).
            fx.packets.append(DamagePacket(
                gemType: Board.sunType, kind: .piercing, source: .gems,
                raw: sunCount * CombatBalance.sunDamage))
            fx.sunCleared = sunCount
        }
        if laneClears > 0 {
            fx.packets.append(DamagePacket(
                gemType: nil, kind: gravityHit ? .gravity : .normal,
                source: .laneClear,
                raw: scaled(laneClears * CombatBalance.laneClearDamage)))
        }
        if heartBlasts > 0 {
            fx.packets.append(DamagePacket(
                gemType: nil, kind: gravityHit ? .gravity : .heart,
                source: .heartBlast,
                raw: scaled(heartBlasts * CombatBalance.heartBlastDamage)))
        }
        // 0.6.0: el AZUL ya no da escudo. La VERDE da escudo (1 por cada
        // 3 verdes, cadena incluida) y un poco de carga de Corazón (1 por
        // cada 3 verdes). La verde YA NO CURA: `heal` queda siempre a 0
        // (el campo se conserva para no romper la escena, que lo lee).
        // 0.7.0: el SOL da +1 escudo por sol cobrado (tope 5 en `apply`).
        // 0.9.0: escudo SOLO Piedra del Sol (máx 5); verde ya no da
        // escudo ni carga de Corazón. Parte 2: azul pega 3 y llena
        // la barra de habilidades (extra sobre la carga de todo match).
        fx.sunHeal = sunCount * CombatBalance.sunHeal
        fx.heal = greenHealRuns
        // 0.9.3 Kukú: verdes y azules cobradas llenan su barrita
        // (cadena incluida); nada por tiempo.
        fx.kukuCharge = (counts[1] + counts[2])
            * KukuBalance.chargePerGem * k
        fx.heartCharge = counts[3] * CombatBalance.chargePerGem * k
            + cemiCount * CombatBalance.cemiHeartCharge
        fx.gravityCharge = counts[4] * CombatBalance.chargePerGem * k
        let abilityBase = clearedTypes.count * SuperBalance.chargePerGem
            + counts[1] * SuperBalance.blueExtraPerGem
            + laneClears * SuperBalance.laneClearCharge
            + heartBlasts * SuperBalance.heartBlastCharge
            + (k - 1) * SuperBalance.chainBonus
            + (gravityHit ? SuperBalance.gravityHitBonus : 0)
        fx.abilityCharge = Parte090.supersEnabled
            ? abilityBase * max(0, abilityGainPercent) / 100 : 0
        return fx
    }

    /// El camino normal de la escena: el escalón de papel, tal cual.
    static func compute(step: MatchStep, chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10,
                        abilityGainPercent: Int = 100) -> MatchEffects {
        compute(clearedTypes: step.cleared.map { $0.gem.type },
                laneClears: step.laneClears, heartBlasts: step.heartBlasts,
                chain: chain, gravityHit: gravityHit,
                gravityMultiplierTenths: gravityMultiplierTenths,
                cemiCount: step.cemiCleared, sunCount: step.sunCleared,
                greenHealRuns: step.runs.filter {
                    $0.type == 2 && $0.cells.count >= 4 }.count,
                abilityGainPercent: abilityGainPercent)
    }
}

// MARK: - Estado de un combate

/// Un paquete ya cobrado: lo que el cristal dejó pasar y lo que de verdad
/// bajó la barra (difieren solo en el golpe que libera). La escena anima
/// el proyectil con `dealt`; `afterCrystal` es para enseñar el cristal
/// comiéndose la mitad sin mentir con la barra.
struct AppliedDamage: Equatable {
    let packet: DamagePacket
    let afterCrystal: Int
    let dealt: Int
}

/// Lo que de verdad entró tras topes y cristal, para los números
/// flotantes: nunca se anuncia una cura que el tope se comió.
struct AppliedEffects: Equatable {
    var damage: [AppliedDamage] = []   // colores 0...4 y luego planos
    var healed = 0
    var sunHealed = 0
    var sunAbilityGained = 0
    var kukuChargeGained = 0
    var heartChargeGained = 0
    var gravityChargeGained = 0
    var abilityChargeGained = 0

    var damageDealt: Int { damage.reduce(0) { $0 + $1.dealt } }
}

/// El multiplicador apartado al empezar un giro. Se devuelve a
/// `endGravityCascade` con si la cascada cobró algo.
struct GravityCascade: Equatable {
    let multiplierTenths: Int
    let reservedCharge: Int
}

/// Un Corazón automático ya disparado. La escena anima el golpe, rompe
/// rocas, suelta raíces, asienta y resuelve lo que quede.
struct AutoHeartEvent: Equatable {
    let rawDamage: Int
    let damageDealt: Int
    let chargeRemaining: Int
}

/// 0.6.0, SOMBRAS EN GRUPO: el HP total va repartido entre las sombras.
/// El daño pega a la primera sombra viva; el exceso de UN paquete no se
/// derrama a la siguiente (cada paquete se cobra contra una sola sombra,
/// como cada paquete se cobraba contra una sola barra). Cuando una sombra
/// cae, el daño siguiente va a la siguiente. `total` es lo que la escena
/// enseña como barra del grupo.
struct ShadowGroup: Equatable {
    var hp: [Int]
    /// HP máximo de cada sombra (para su barra propia, 0.9.5).
    var maxHP: [Int] = []
    var total: Int { hp.reduce(0, +) }
    var liberated: Bool { total <= 0 }
    var aliveCount: Int { hp.filter { $0 > 0 }.count }

    mutating func hurt(_ raw: Int, kind: DamageKind, bossShield: Bool) -> Int {
        guard let i = hp.firstIndex(where: { $0 > 0 }) else { return 0 }
        let dealt = min(max(0, hp[i]), damageTaken(raw, kind: kind, bossShield: bossShield))
        hp[i] -= dealt
        return dealt
    }
}

struct CombatState {
    var playerHP = CombatBalance.playerMaxHP
    /// Máximo de esta pelea: 5, o 6 con el amuleto de corazón.
    var playerMaxHP = CombatBalance.playerMaxHP
    /// 0.9.3: carga de Kukú (0...KukuBalance.maxCharge).
    var kukuCharge = 0
    var enemyHP: Int
    let enemyMaxHP: Int
    let bossShield: Bool
    /// 0.6.0: solo en peleas de sombras (nil en jefes y Mina).
    var shadowGroup: ShadowGroup?
    /// SIN tope a propósito: el excedente de una cadena dorada enorme no
    /// se pierde, dispara el Corazón siguiente si da.
    var heartCharge = 0
    /// Tope 9 (x2.5): la amatista de más no se banca.
    var gravityCharge = 0
    /// 0.9.1 Parte 2: barra de habilidades de Caona (supers vivos);
    /// abilityGainPercent lo pone el amuleto de barra (+25%).
    var abilityCharge = 0
    var abilityGainPercent = 100
    var weakGem = -1
    var usedFreeze = false
    var usedFourSkies = false

    init(spec: LevelSpec) {
        weakGem = spec.number > 100 ? (AdventureLoop.segment(spec.number - 100) % 5) : V100.weakGem(level: spec.number)
        enemyHP = spec.enemyHP
        enemyMaxHP = spec.enemyHP
        bossShield = spec.bossShield
        shadowGroup = nil
    }

    /// Pelea de sombras: el HP enemigo es el total del grupo.
    init(shadow: ShadowFight) {
        weakGem = shadow.segment % 5
        enemyHP = shadow.totalHP
        enemyMaxHP = shadow.totalHP
        bossShield = false
        shadowGroup = ShadowGroup(hp: shadow.hpPerShadow,
                                  maxHP: shadow.hpPerShadow)
    }

    /// 0.6.0: al GANAR un nivel se restauran los 10 corazones (la
    /// escena crea un `CombatState` nuevo por pelea, así que ya empieza
    /// en 10; esto existe para el camino que reusa el estado y para que
    /// la regla tenga un sitio con nombre en la lógica).
    mutating func restoreFullHearts() {
        playerHP = playerMaxHP
    }

    var enemyLiberated: Bool { enemyHP <= 0 }
    var playerDown: Bool { playerHP <= 0 }
    var heartReady: Bool {
        heartCharge >= CombatBalance.heartCost && !enemyLiberated
    }
    /// Lo que la HUD enseña junto a la barra violeta: 10, 15, 20 o 25.
    var pendingMultiplierTenths: Int {
        gravityMultiplierTenths(charge: gravityCharge)
    }
    var crystalStage: CrystalStage {
        crystalStageFor(enemyHP: enemyHP, maxHP: enemyMaxHP)
    }
    /// 0.7.2: barra por cuartos lista para dibujar (fracción, cuartos
    /// 0...4 y etapa de grieta en un solo valor; ver `EnemyHPBar` y
    /// tools/INTEGRACION-072.md). En sombras es el total del grupo;
    /// el reparto por sombra sigue en `shadowGroup.hp`.
    var enemyHPBar: EnemyHPBar {
        enemyHPBarFor(hp: enemyHP, maxHP: enemyMaxHP)
    }

    @discardableResult
    mutating func apply(_ fx: MatchEffects) -> AppliedEffects {
        var done = AppliedEffects()
        for packet in fx.packets {
            if packet.source == .greenHeal && playerHP < playerMaxHP {
                // Verde 4+: cura en vez de pegar (máx 5 vidas).
                let cura = min(fx.heal, playerMaxHP - playerHP)
                playerHP += cura
                done.healed += cura
                done.damage.append(AppliedDamage(packet: packet,
                                                 afterCrystal: 0, dealt: 0))
                continue
            }
            var rawV = packet.raw
            if let gt = packet.gemType, weakGem >= 0 {
                if gt == weakGem { rawV *= 2; v100WeakHit = true }
                else if gt == (weakGem + 2) % 5 { rawV = max(1, rawV / 2) }
            }
            done.damage.append(AppliedDamage(
                packet: packet,
                afterCrystal: damageTaken(rawV, kind: packet.kind,
                                          bossShield: bossShield),
                dealt: hurtEnemy(rawV, kind: packet.kind)))
        }

        // 0.9.3 Sol: 1 corazón; con la vida llena, carga supers.
        for _ in 0..<max(0, fx.sunHeal) {
            if playerHP < playerMaxHP {
                playerHP += 1
                done.sunHealed += 1
                done.healed += 1
            } else {
                let antes = abilityCharge
                abilityCharge = min(SuperBalance.maxCharge,
                    abilityCharge + CombatBalance.sunAbilityWhenFull)
                done.sunAbilityGained += abilityCharge - antes
            }
        }
        let kukuBefore = kukuCharge
        kukuCharge = min(KukuBalance.maxCharge,
                         kukuCharge + max(0, fx.kukuCharge))
        done.kukuChargeGained = kukuCharge - kukuBefore

        // La cura verde ya entró arriba (o pegó si la vida estaba llena).

        let heartBefore = heartCharge
        heartCharge += max(0, fx.heartCharge)
        done.heartChargeGained = heartCharge - heartBefore

        let gravityBefore = gravityCharge
        gravityCharge = min(CombatBalance.gravityChargeMax,
                            gravityCharge + max(0, fx.gravityCharge))
        done.gravityChargeGained = gravityCharge - gravityBefore

        let abilityBefore = abilityCharge
        abilityCharge = min(SuperBalance.maxCharge,
                            abilityCharge + max(0, fx.abilityCharge))
        done.abilityChargeGained = abilityCharge - abilityBefore
        return done
    }

    /// Daño al fragmento que posee al animal. Devuelve lo que entró tras
    /// el cristal, sin pasarse de la vida que quedaba.
    @discardableResult
    mutating func hurtEnemy(_ raw: Int, kind: DamageKind) -> Int {
        if var group = shadowGroup {
            let dealt = group.hurt(raw, kind: kind, bossShield: bossShield)
            shadowGroup = group
            enemyHP = group.total
            return dealt
        }
        let dealt = min(max(0, enemyHP), damageTaken(raw, kind: kind, bossShield: bossShield))
        enemyHP -= dealt
        return dealt
    }

    /// Daño al jugador (0.9.3, sin escudos): devuelve la vida perdida.
    @discardableResult
    mutating func hurtPlayer(_ amount: Int) -> Int {
        let hpLost = min(playerHP, max(0, amount))
        playerHP -= hpLost
        return hpLost
    }

    // MARK: Corazón automático

    /// Dispara UN Corazón si la carga da y el animal sigue poseído.
    ///
    /// CUÁNDO lo llama la escena, el contrato entero: solo con el tablero
    /// ya asentado y sin matches —al cerrar una cascada entera, nunca
    /// entre escalones, para que el golpe se lea como premio y no parta
    /// una cadena por la mitad—, y en bucle:
    ///
    ///     while let event = combat.takeAutoHeart() {
    ///         animar(event); romper rocas; soltar raíces; settle
    ///         resolver la cascada que deje (causa .power, cadena desde 1)
    ///     }
    ///
    /// Termina siempre, sin tope artificial: cada disparo gasta 10 cargas
    /// y, con los relojes parados durante la animación, las cargas nuevas
    /// solo pueden salir de las gemas finitas que quedan en el tablero.
    /// El excedente se queda (14 cargas = dos Corazones y 2 de sobra) y
    /// si un golpe libera al animal no se dispara otro encima. La
    /// limpieza de rocas y raíces es de la escena; aquí se cobra y se pega.
    mutating func takeAutoHeart() -> AutoHeartEvent? {
        guard heartReady else { return nil }
        heartCharge -= CombatBalance.heartCost
        return AutoHeartEvent(
            rawDamage: CombatBalance.heartDamage,
            damageDealt: hurtEnemy(CombatBalance.heartDamage, kind: .heart),
            chargeRemaining: heartCharge)
    }

    // MARK: Multiplicador de gravedad automático

    /// Al girar, ANTES de resolver la cascada: aparta las cargas del
    /// umbral alcanzado y devuelve el multiplicador que lleva esa cascada
    /// entera, escalón a escalón. Con menos de 3 no hay paso y no se
    /// aparta nada. La amatista que caiga DURANTE la cascada carga el
    /// multiplicador siguiente, no este, y por eso se aparta en vez de
    /// restarse al final: nada de lo ganado a mitad se pierde ni se
    /// aplica dos veces.
    mutating func beginGravityCascade() -> GravityCascade {
        let reserved = gravityMultiplierCost(charge: gravityCharge)
        gravityCharge -= reserved
        return GravityCascade(
            multiplierTenths: gravityMultiplierTenths(charge: reserved),
            reservedCharge: reserved)
    }

    /// Cobró algo = gastado, una sola vez por cascada. Giró en vacío = se
    /// devuelve entero: girar sin cobrar nunca gasta el multiplicador.
    mutating func endGravityCascade(_ cascade: GravityCascade, matched: Bool) {
        if !matched {
            gravityCharge = min(CombatBalance.gravityChargeMax,
                                gravityCharge + cascade.reservedCharge)
        }
    }
}

// MARK: - Progreso (0.7.0: UN SOLO CAMINO, checks, Caos)
//
// EL BUG DE LA 0.6.0 Y SU ARREGLO (ver DESBLOQUEO-070.md): había DOS
// progresiones paralelas — jefes 1...5 por `liberated` y nodos 1...55
// por `nodesLiberated` — que nunca se sincronizaron. La escena mandaba
// los nodos 1...5 por el camino viejo de jefe y la victoria de jefe
// nunca escribía `nodesLiberated`: el nodo 2 no se abría jamás y solo
// se podía luchar con los 5 animales. En la 0.7.0 los nodos 1...55 SON
// la progresión: los jefes SON los nodos 11/22/33/44/55, y `canPlay`,
// `liberate`, `canPlayHard` y `liberateHard` delegan al nodo jefe.
// `canPlayNode` es la única puerta de entrada al mapa (la escena ya no
// pregunta por jefe, pregunta por nodo + dificultad).
//
// CHECKS, NO ESTRELLAS (0.7.0): cada nodo tiene un check por dificultad
// completada (Normal/Hard/Caos). No hay 1-3 por tiempo ni por corazones:
// completar el nodo = check. La victoria enseña "¡Completado!" con un
// check grande (`VictoryText.title`). En el mapa, 3 checks pequeños por
// nodo (uno por dificultad); el check de Caos es VIOLETA, los de
// Normal/Hard son DORADOS (`checkMark(node:difficulty:)`).
//
// MIGRACIÓN 0.6.0 -> 0.7.0 (en `init`, automática e idempotente): un
// jefe liberado en la 0.6.0 sin sus 10 spawns liberados es el bug, no
// el jugador: se le conceden los 10 spawns de su tramo + el nodo jefe
// en esa dificultad (Normal y/o Hard). Fragmentos, checks y récord
// sobreviven; nada se pierde y nada se regala que el jugador no hubiera
// ganado jugando. Las claves viejas de estrellas (`borikenEstrellas`)
// NO se leen: se ignoran y se borran con el borrado (ver `GameKeys`).

/// Destino tras una victoria, para que la escena no improvise.
/// La liberación es AUTOMÁTICA (0.7.0): al derrotar a un boss no hay
/// pantalla de selección de a quién liberar — el cristal violeta se
/// rompe, aparece la versión sana, el fragmento se cose en el corazón
/// del mapa y de ahí se va DIRECTO a su entrada del Bestiario.
/// No existe ningún estado de "seleccionar animal a liberar".
enum VictoryDestination: Equatable {
    /// Jefe liberado: directo a su entrada del Bestiario (nivel 1...5).
    case journalAnimal(level: Int)
    /// Spawn liberado y queda siguiente jugable: al siguiente nodo.
    case nextNode(node: Int)
    /// Último nodo (55) o sin siguiente: al mapa.
    case map
}

/// Reintento rápido (0.7.0): lo que la escena guarda al empezar CADA
/// pelea para que "Reintentar" en derrota (y "Reiniciar" en pausa)
/// vuelva a la MISMA pelea sin pasar por el mapa. No hay selección:
/// mismo nodo, misma dificultad, mismo reto diario si lo había.
struct RetryContext: Equatable {
    let node: Int            // nodo 1...55 (jefe = 11/22/33/44/55)
    let difficulty: Difficulty
    let isDaily: Bool        // true: es el Desafío Diario de hoy
}

/// Estado de un TRAMO para su nodo grande del mapa (0.7.0, mapa
/// agrupado): candado, contador X/10, si el boss ya se puede retar,
/// si ya está completado (el nodo grande muestra su check) y qué nodo
/// brilla y pulsa dentro del tramo (`availableNode`, nil si completo).
struct SegmentState: Equatable {
    let segment: Int         // tramo 0...4 (animal 1...5)
    let locked: Bool         // tramo cerrado: nodo grande con candado
    let shadowsDone: Int     // 0...10 (contador "Sombras liberadas: X/10")
    let bossReady: Bool      // 10/10: el boss ya se puede retar
    let bossDone: Bool       // boss completado: check en el nodo grande
    let availableNode: Int?  // nodo que brilla y pulsa (nil si completo)
}

struct GameProgress: Equatable {
    /// 0.6.0: ahora hay 5 jefes (Juey, Guabá, Culebrón, Múcaro, Sapo).
    static let levelCount = 13
    static let nodeCount = AdventureLoop.nodeCount
    /// Jefes liberados 1...5 (clave vieja `borikenLiberados`, intacta).
    /// En la 0.7.0 es un ESPEJO del nodo jefe liberado en Normal
    /// (`liberateNode` lo sincroniza); la fuente es `nodesLiberated`.
    var liberated: Set<Int> = []
    /// Hard completado por jefe (clave vieja `borikenHardLiberados`).
    /// Espejo de `nodesHardLiberated` en el nodo jefe.
    var hardLiberated: Set<Int> = []
    /// 0.7.0, CAOS completado por jefe. Espejo de `nodesChaosLiberated`
    /// en el nodo jefe (clave NUEVA `borikenCaosLiberados`).
    var chaosLiberated: Set<Int> = []
    /// Días (yyyy-MM-dd) con el desafío diario completado.
    var dailyDone: Set<String> = []
    /// Nodos liberados en Normal (`borikenNodos`), 1...55. LA fuente.
    var nodesLiberated: Set<Int> = []
    /// Nodos liberados en Hard (`borikenNodosHard`), 1...55.
    var nodesHardLiberated: Set<Int> = []
    /// 0.7.0, nodos liberados en Caos (clave NUEVA `borikenNodosCaos`).
    var nodesChaosLiberated: Set<Int> = []
    /// 0.6.0, clave `borikenSombras`: sombras individuales liberadas,
    /// 0...50 (una pareja suma 2, un trío suma 3, un grupo de 4 suma 4).
    var shadowsLiberated: Int = 0

    init(liberated: Set<Int> = [], hardLiberated: Set<Int> = [],
         chaosLiberated: Set<Int> = [], dailyDone: Set<String> = [],
         nodesLiberated: Set<Int> = [], nodesHardLiberated: Set<Int> = [],
         nodesChaosLiberated: Set<Int> = [],
         shadowsLiberated: Int = 0) {
        // Solo niveles/nodos que existen: un UserDefaults viejo o tocado
        // a mano no puede desbloquear un nivel 7 ni un nodo 99.
        self.liberated = liberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.hardLiberated = hardLiberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.chaosLiberated = chaosLiberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.dailyDone = dailyDone
        self.nodesLiberated = nodesLiberated.filter { $0 >= 1 && $0 <= GameProgress.nodeCount }
        self.nodesHardLiberated = nodesHardLiberated.filter { $0 >= 1 && $0 <= GameProgress.nodeCount }
        self.nodesChaosLiberated = nodesChaosLiberated.filter { $0 >= 1 && $0 <= GameProgress.nodeCount }
        self.shadowsLiberated = max(0, min(50, shadowsLiberated))
        // 0.7.1, REPARACIÓN EN AMBOS SENTIDOS (idempotente, no borra
        // nada): si el NODO jefe consta liberado pero su espejo de jefe
        // no (guardado parcial, o una victoria que solo escribió nodos),
        // el espejo se rellena ANTES de conceder tramos. Sin esto, el
        // contador "Fragmentos X de 5" (que lee `liberated.count`)
        // podía decir 0 con el jefe ya liberado en nodos, y el tramo
        // quedaba sin sus spawns concedidos.
        for level in 1...GameProgress.levelCount {
            guard let boss = AdventureLoop.bossNode(forLevel: level) else { continue }
            if self.nodesLiberated.contains(boss) { self.liberated.insert(level) }
            if self.nodesHardLiberated.contains(boss) { self.hardLiberated.insert(level) }
            if self.nodesChaosLiberated.contains(boss) { self.chaosLiberated.insert(level) }
        }
        // MIGRACIÓN 0.6.0: un jefe liberado sin sus spawns es el bug.
        // Se conceden los 10 spawns de su tramo + el nodo jefe, en esa
        // dificultad. Idempotente: si los nodos ya estaban, no cambia nada.
        // Corre en CADA arranque (la escena construye `GameProgress` al
        // cargar), así que un estado bloqueado guardado por la 0.7.0 se
        // repara solo al abrir la 0.7.1, sin tocar fragmentos, checks
        // ni récord: solo se AÑADE lo ya ganado.
        for level in self.liberated {
            if let boss = AdventureLoop.bossNode(forLevel: level) {
                for n in ((level - 1) * 11 + 1)...boss { self.nodesLiberated.insert(n) }
            }
        }
        for level in self.hardLiberated {
            if let boss = AdventureLoop.bossNode(forLevel: level) {
                for n in ((level - 1) * 11 + 1)...boss { self.nodesHardLiberated.insert(n) }
            }
        }
        for level in self.chaosLiberated {
            if let boss = AdventureLoop.bossNode(forLevel: level) {
                for n in ((level - 1) * 11 + 1)...boss { self.nodesChaosLiberated.insert(n) }
            }
        }
    }

    // MARK: - Checks (0.7.0, en vez de estrellas)

    /// Checks de un nodo: (Normal, Hard, Caos). Un check = ese nodo
    /// completado en esa dificultad. Sin tiempos ni corazones: completar
    /// es el check.
    func checksFor(_ node: Int) -> (normal: Bool, hard: Bool, chaos: Bool) {
        (nodesLiberated.contains(node), nodesHardLiberated.contains(node),
         nodesChaosLiberated.contains(node))
    }

    /// Color del check de una dificultad: VERDE en Normal/Hard (0.8.0,
    /// antes dorado), VIOLETA en Caos. La escena dibuja el check con
    /// `CheckStyle` (asset + tinte exactos), no a ojo.
    static func checkColorName(difficulty: Difficulty) -> String {
        "verde"
    }

    /// Check de un nodo en una dificultad: hecho o no, y de qué color.
    func checkMark(node: Int, difficulty: Difficulty) -> (done: Bool, color: String) {
        let done: Bool
        switch difficulty {
        case .normal: done = nodesLiberated.contains(node)
        case .hard: done = nodesHardLiberated.contains(node)
        case .chaos: done = nodesChaosLiberated.contains(node)
        }
        return (done, GameProgress.checkColorName(difficulty: difficulty))
    }

    // MARK: - Desbloqueo por jefe (delega al nodo jefe, 0.7.0)

    /// El jefe 1...5 SOLO se juega como su nodo jefe (11/22/33/44/55),
    /// que a su vez exige sus 10 spawns en Normal. No hay camino directo
    /// por jefe: el mapa pregunta por nodo, y esto existe para que el
    /// código viejo que preguntaba por jefe siga respondiendo bien.
    func canPlay(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return canPlayNode(node, difficulty: .normal)
    }

    /// 0.7.0: el jefe está liberado si está en `liberated` O si su nodo
    /// jefe está en `nodesLiberated`: las dos fuentes dicen lo mismo y
    /// ninguna puede dejar al jefe "a medias" (la escena carga ambas
    /// claves y `liberateNode` escribe ambas).
    func isLiberated(_ level: Int) -> Bool {
        liberated.contains(level)
            || (AdventureLoop.bossNode(forLevel: level)).map { nodesLiberated.contains($0) } ?? false
    }

    var allLiberated: Bool { liberated.count >= GameProgress.levelCount }

    /// Libera al jefe liberando su NODO JEFE en Normal (sincroniza
    /// `liberated`, fragmento y Bestiario). Devuelve true si era nuevo.
    @discardableResult
    mutating func liberate(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return liberateNode(node, difficulty: .normal)
    }

    /// Hard por jefe: SOLO si ese jefe ya se completó en Normal
    /// (su nodo jefe en Normal). Delega al nodo.
    func canPlayHard(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return canPlayNode(node, difficulty: .hard)
    }
    func isHardLiberated(_ level: Int) -> Bool {
        hardLiberated.contains(level)
            || (AdventureLoop.bossNode(forLevel: level)).map { nodesHardLiberated.contains($0) } ?? false
    }
    @discardableResult
    mutating func liberateHard(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return liberateNode(node, difficulty: .hard)
    }

    /// Caos por jefe: SOLO si ese jefe ya se completó en Hard.
    func canPlayChaos(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return canPlayNode(node, difficulty: .chaos)
    }
    func isChaosLiberated(_ level: Int) -> Bool {
        chaosLiberated.contains(level)
            || (AdventureLoop.bossNode(forLevel: level)).map { nodesChaosLiberated.contains($0) } ?? false
    }
    @discardableResult
    mutating func liberateChaos(_ level: Int) -> Bool {
        guard let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return liberateNode(node, difficulty: .chaos)
    }

    /// Bestiario (0.6.0, 5 entradas): se llena DESPUÉS de liberar al
    /// animal, es decir, al liberar su NODO JEFE (11/22/33/44/55).
    func bestiaryUnlocked(_ level: Int) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount,
              let node = AdventureLoop.bossNode(forLevel: level) else { return false }
        return nodesLiberated.contains(node)
    }
    /// Una entrada del Bestiario: nombre, truco en una línea y fragmento.
    /// `nil` si el animal sigue poseído ("???" en la escena).
    func bestiaryEntry(_ level: Int) -> BestiaryEntry? {
        bestiaryEntry(level, in: .es)
    }
    /// 0.8.0: la entrada del Bestiario en el idioma elegido (nombre,
    /// truco, fragmento, pista y dato del animal incluidos).
    func bestiaryEntry(_ level: Int, in language: GameLanguage) -> BestiaryEntry? {
        guard bestiaryUnlocked(level), let spec = LevelSpec.spec(level) else { return nil }
        let imgs = BestiaryEntry.images(for: level)
        return BestiaryEntry(level: level, name: spec.enemyName(in: language),
            trickLine: BestiaryEntry.trickLine(for: level, in: language),
            fragmentLine: L10n.t(.fragmentOf, language, ["\(level)"]),
            nextHint: BestiaryEntry.nextHint(after: level, in: language),
            corruptImage: imgs.corrupt, healthyImage: imgs.healthy,
            infoLine: BestiaryEntry.infoLine(for: level, in: language))
    }

    /// Arte del nodo grande de un animal en el mapa (0.7.0, el boss te
    /// mira): corrupto en sombra con ojos violetas antes de liberarlo,
    /// sano después. La escena lo pregunta por nivel; no hay texto extra.
    func bigNodeArt(level: Int) -> (image: String, treatment: String) {
        BestiaryEntry.bigNodeArt(level: level, liberated: isLiberated(level))
    }

    /// Liberación AUTOMÁTICA (0.7.0): tras derrotar a un boss, la
    /// escena NO pregunta a quién liberar: llama a esto y va directo
    /// a la entrada del Bestiario que devuelve (o `nil` si el nivel no
    /// es un jefe liberado). El cristal violeta se rompe, aparece la
    /// versión sana y el fragmento se cose en el corazón del mapa: todo
    /// eso es animación de la escena; aquí solo está el destino.
    func autoLiberation(level: Int) -> BestiaryEntry? {
        guard isLiberated(level) else { return nil }
        return bestiaryEntry(level)
    }

    // MARK: - Nodos 0.7.0 (LA progresión)

    /// UN SOLO CONTRATO (ver DESBLOQUEO-070.md). Normal: el nodo 1
    /// siempre; cada nodo abre el siguiente en ESA dificultad. Hard:
    /// SOLO si ese nodo ya se completó en Normal. Caos: SOLO si ese
    /// nodo ya se completó en Hard. El boss de cada tramo (11/22/33/
    /// 44/55) solo se abre al completar sus 10 spawns en esa dificultad,
    /// porque el nodo anterior al boss es su spawn nº 10. Los liberados
    /// se rejuegan en cualquier dificultad desbloqueada.
    func canPlayNode(_ node: Int, difficulty: Difficulty) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount else { return false }
        // Rejuego: lo liberado en ESA dificultad se rejuega siempre,
        // aunque el predecesor no conste (p. ej. `liberate(nivel)` o un
        // guardado migrado). El desbloqueo nuevo sigue siendo secuencial.
        switch difficulty {
        case .normal:
            return node == 1 || nodesLiberated.contains(node - 1)
                || nodesLiberated.contains(node)
        case .hard:
            return nodesLiberated.contains(node)
                || nodesHardLiberated.contains(node)
        case .chaos:
            return nodesHardLiberated.contains(node)
                || nodesChaosLiberated.contains(node)
        }
    }
    /// Atajo Normal (el que usaba el mapa 0.6.0).
    func canPlayNode(_ node: Int) -> Bool { canPlayNode(node, difficulty: .normal) }
    func isNodeLiberated(_ node: Int) -> Bool { nodesLiberated.contains(node) }
    /// Hard por nodo: SOLO si ese nodo ya se completó en Normal.
    func canPlayHardNode(_ node: Int) -> Bool { canPlayNode(node, difficulty: .hard) }
    func isNodeHardLiberated(_ node: Int) -> Bool { nodesHardLiberated.contains(node) }
    /// Caos por nodo: SOLO si ese nodo ya se completó en Hard.
    func canPlayChaosNode(_ node: Int) -> Bool { canPlayNode(node, difficulty: .chaos) }
    func isNodeChaosLiberated(_ node: Int) -> Bool { nodesChaosLiberated.contains(node) }

    /// Dificultades jugables de un nodo, en orden (para el selector de
    /// dificultad del mapa: Normal siempre que esté abierto; Hard y Caos
    /// solo si están desbloqueadas; las bloqueadas se enseñan con candado).
    func playableDifficulties(node: Int) -> [Difficulty] {
        [.normal, .hard, .chaos].filter { canPlayNode(node, difficulty: $0) }
    }

    /// Primer nodo sin liberar en Normal (para el botón AVENTURA: el
    /// mapa abre en su tramo). 55 si todo está liberado.
    func firstIncompleteNode() -> Int {
        (1...GameProgress.nodeCount).first { !nodesLiberated.contains($0) }
            ?? GameProgress.nodeCount
    }

    /// 0.7.1: todos los nodos jugables en una dificultad (desbloqueados
    /// o rejuego). En Normal NUNCA es vacío: el nodo 1 siempre está.
    func playableNodes(difficulty: Difficulty = .normal) -> [Int] {
        (1...GameProgress.nodeCount).filter { canPlayNode($0, difficulty: difficulty) }
    }

    /// 0.7.1, LA GARANTÍA ANTI-BLOQUEO: siempre hay un siguiente nodo
    /// jugable en Normal. Es el primer incompleto: si es el 1, está
    /// abierto por regla; si es n > 1, el n-1 consta liberado (si no,
    /// el primer incompleto sería anterior) y la cadena lo abre; si
    /// todo está liberado, el 55 se rejuega. Ningún estado guardado,
    /// migrado o borrado puede dejar cero nodos disponibles.
    func nextPlayableNode() -> Int {
        firstIncompleteNode()
    }

    // MARK: - Tramos agrupados 0.7.0 (5 nodos grandes)

    /// ¿Está abierto este tramo (0...4) en esta dificultad? El tramo 0
    /// siempre. Cada tramo siguiente se abre al liberar al animal
    /// anterior (su nodo boss) EN ESA DIFICULTAD. El mapa usa Normal
    /// para el candado del nodo grande; Hard/Caos se miran por nodo.
    func isSegmentOpen(_ segment: Int, difficulty: Difficulty) -> Bool {
        guard segment >= 0, segment <= 11 else { return false }
        if segment == 0 { return true }
        let prevBoss = segment == 10 ? 110 : segment == 11 ? 130 : segment * 11   // nodo boss del tramo anterior
        switch difficulty {
        case .normal: return nodesLiberated.contains(prevBoss)
        case .hard: return nodesHardLiberated.contains(prevBoss)
        case .chaos: return nodesChaosLiberated.contains(prevBoss)
        }
    }

    /// Sombras (nodos de spawn) completadas en un tramo y dificultad,
    /// 0...10 (X = nodos, no sombras individuales: 10 enemigos = 10
    /// nodos). 0.8.3: el conteo por tramo sigue en la lógica (manda
    /// en `canChallengeBoss` y `segmentState`), pero ya NO se pinta:
    /// William pidió fuera los contadores del mapa y, en la
    /// 0.8.7, también el contador de la victoria limpia.
    func segmentSpawnCount(_ segment: Int, difficulty: Difficulty) -> Int {
        guard segment >= 0, segment <= 11 else { return 0 }
        let set: Set<Int>
        switch difficulty {
        case .normal: set = nodesLiberated
        case .hard: set = nodesHardLiberated
        case .chaos: set = nodesChaosLiberated
        }
        return AdventureLoop.spawnNodes(inSegment: segment).filter { set.contains($0) }.count
    }

    /// ¿Se puede retar al boss de este tramo en esta dificultad? SOLO
    /// cuando sus 10 sombras están completadas en ESA dificultad (el
    /// boss sigue bloqueado hasta completar sus 10). Equivale a
    /// `canPlayNode(nodoBoss)` por la cadena secuencial, pero explícito
    /// para que la escena no tenga que deducirlo.
    func canChallengeBoss(level: Int, difficulty: Difficulty) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount,
              let boss = AdventureLoop.bossNode(forLevel: level) else { return false }
        return (level > 10 || segmentSpawnCount(level - 1, difficulty: difficulty) == 10)
            && canPlayNode(boss, difficulty: difficulty)
    }

    /// El nodo que BRILLA Y PULSA dentro de un tramo y dificultad: el
    /// primer nodo jugable aún sin completar (spawn en orden, o el boss
    /// si sus 10 sombras ya están). `nil` si el tramo está completo en
    /// esa dificultad (entonces el nodo grande muestra su check).
    func availableNode(inSegment segment: Int, difficulty: Difficulty) -> Int? {
        guard segment >= 0, segment <= 11,
              isSegmentOpen(segment, difficulty: difficulty) else { return nil }
        let nodes = AdventureLoop.spawnNodes(inSegment: segment)
            + [AdventureLoop.bossNode(inSegment: segment)].compactMap { $0 }
        return nodes.first { canPlayNode($0, difficulty: difficulty)
            && !checkMark(node: $0, difficulty: difficulty).done }
    }

    /// Estado completo de un tramo para el nodo grande del mapa
    /// (dificultad Normal, la del candado principal).
    func segmentState(_ segment: Int) -> SegmentState {
        SegmentState(segment: segment,
                     locked: !isSegmentOpen(segment, difficulty: .normal),
                     shadowsDone: segmentSpawnCount(segment, difficulty: .normal),
                     bossReady: canChallengeBoss(level: segment + 1, difficulty: .normal),
                     bossDone: isLiberated(segment + 1),
                     availableNode: availableNode(inSegment: segment, difficulty: .normal))
    }

    /// Libera un nodo en una dificultad; si es nodo jefe, libera también
    /// al jefe (fragmento + Bestiario) en el espejo de esa dificultad.
    /// Devuelve true si el nodo era nuevo EN ESA DIFICULTAD.
    @discardableResult
    mutating func liberateNode(_ node: Int, difficulty: Difficulty) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount else { return false }
        switch difficulty {
        case .normal:
            guard !nodesLiberated.contains(node) else { return false }
            nodesLiberated.insert(node)
            if AdventureLoop.isBossNode(node) {
                liberated.insert(AdventureLoop.bossLevel(forNode: node))
            }
        case .hard:
            guard !nodesHardLiberated.contains(node) else { return false }
            nodesHardLiberated.insert(node)
            if AdventureLoop.isBossNode(node) {
                hardLiberated.insert(AdventureLoop.bossLevel(forNode: node))
            }
        case .chaos:
            guard !nodesChaosLiberated.contains(node) else { return false }
            nodesChaosLiberated.insert(node)
            if AdventureLoop.isBossNode(node) {
                chaosLiberated.insert(AdventureLoop.bossLevel(forNode: node))
            }
        }
        return true
    }
    /// Atajos por dificultad (los que usaba la escena 0.6.0).
    @discardableResult
    mutating func liberateNode(_ node: Int) -> Bool {
        liberateNode(node, difficulty: .normal)
    }
    @discardableResult
    mutating func liberateHardNode(_ node: Int) -> Bool {
        liberateNode(node, difficulty: .hard)
    }
    @discardableResult
    mutating func liberateChaosNode(_ node: Int) -> Bool {
        liberateNode(node, difficulty: .chaos)
    }

    /// Destino tras ganar un nodo (la escena lo pregunta al mostrar la
    /// victoria): jefe -> Bestiario directo (liberación automática);
    /// spawn con siguiente jugable -> siguiente nodo; último nodo -> mapa.
    func victoryDestination(node: Int) -> VictoryDestination {
        guard node >= 1, node <= GameProgress.nodeCount else { return .map }
        if AdventureLoop.isBossNode(node) {
            return .journalAnimal(level: AdventureLoop.bossLevel(forNode: node))
        }
        if node < GameProgress.nodeCount && canPlayNode(node + 1) {
            return .nextNode(node: node + 1)
        }
        return .map
    }

    /// Contexto de reintento para la pelea que empieza (la escena lo
    /// guarda en `startCombat` y lo reusa en "Reintentar"/"Reiniciar"
    /// sin pasar por el mapa).
    static func retryContext(node: Int, difficulty: Difficulty, isDaily: Bool) -> RetryContext {
        RetryContext(node: node, difficulty: difficulty, isDaily: isDaily)
    }

    /// Suma sombras individuales liberadas (pareja = 2, trío = 3,
    /// grupo de 4 en Caos = 4), con tope 50. Devuelve el total nuevo.
    @discardableResult
    mutating func addShadowsLiberated(_ count: Int) -> Int {
        shadowsLiberated = max(0, min(50, shadowsLiberated + max(0, count)))
        return shadowsLiberated
    }
    // 0.8.7: sin texto contador X/50 (victoria limpia); el
    // conteo `shadowsLiberated` se sigue guardando como siempre.
    var allNodesLiberated: Bool { nodesLiberated.count >= GameProgress.nodeCount }

    /// 0.9.5, DESBLOQUEAR TODO (dev): copia-overlay con todo el
    /// contenido abierto —55 nodos en Normal/Hard/Caos, 5
    /// animales/fragmentos, Diario e Historia, amuletos y
    /// Desafío Diario— SIN tocar el progreso real guardado.
    /// Apagar el interruptor vuelve a enseñar este progreso tal
    /// cual; ganar una pelea con el overlay encendido sí suma
    /// esa victoria real, como cualquier victoria.
    func withDevUnlockAll(_ on: Bool) -> GameProgress {
        guard on else { return self }
        var p = self
        let nodos = Set(1...GameProgress.nodeCount)
        let jefes = Set(1...GameProgress.levelCount)
        p.nodesLiberated = nodos
        p.nodesHardLiberated = nodos
        p.nodesChaosLiberated = nodos
        p.liberated = jefes
        p.hardLiberated = jefes
        p.chaosLiberated = jefes
        p.shadowsLiberated = 50
        return p
    }
}

// MARK: - Bestiario 0.6.0 (5 entradas)

/// Una entrada del Bestiario, ya desbloqueada. `nextHint` es la línea de
/// misterio que insinúa al SIGUIENTE animal sin spoilearlo: nunca dice su
/// nombre ni su truco, solo una imagen (raíces, cueva, ojos en la noche,
/// lodo). Al liberar al 5º no hay siguiente: el corazón late entero.
struct BestiaryEntry: Equatable {
    let level: Int
    let name: String
    let trickLine: String
    let fragmentLine: String
    let nextHint: String
    /// 0.6.0, BESTIARIO DOBLE (lo dibuja el agente de escenas): cada
    /// animal tiene DOS imágenes. `corruptImage` es la poseída (la que
    /// ya existe, con cristales violetas) y se enseña SIEMPRE; la sana
    /// (`healthyImage`) solo se desbloquea AL LIBERARLO: antes, candado
    /// / sombra, nunca antes. Al tocar, se cambia de una a otra.
    let corruptImage: String
    let healthyImage: String
    /// 0.6.0, LÍNEA DE INFO: un dato REAL y sencillo por animal
    /// (verificado en la web 2026-12-11; fuentes en NOTAS-0.6.0.md).
    /// Solo vive en la entrada, y la entrada solo existe tras liberar
    /// (`bestiaryEntry` devuelve `nil` antes), así que la escena NO la
    /// enseña antes de liberar al animal: antes, solo nombre + corrupta.
    let infoLine: String

    /// 0.8.0: el dato del animal en el idioma elegido.
    static func infoLine(for level: Int, in language: GameLanguage) -> String {
        let keys: [L10nKey] = [.animalInfo1, .animalInfo2, .animalInfo3,
                               .animalInfo4, .animalInfo5]
        return L10n.t(keys[max(0, min(4, level - 1))], language)
    }

    static func infoLine(for level: Int) -> String {
        switch level {
        case 1: return "Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer."
        case 2: return "Araña látigo inofensiva, sin veneno, que vive en cuevas y palpa la oscuridad con sus patas largas."
        case 3: return "Boa endémica de Puerto Rico que crece hasta casi 2 metros y caza por constricción, sin veneno."
        case 4: return "El único búho endémico de Puerto Rico; caza de noche y su nombre significa «pies desnudos»."
        default: return "El único sapo nativo de Puerto Rico, en peligro de extinción, con crestas marcadas sobre los ojos."
        }
    }

    static func images(for level: Int) -> (corrupt: String, healthy: String) {
        switch level {
        case 1: return ("bestiario-juey", "juey-sano")
        case 2: return ("bestiario-culebron", "culebron-sano")
        case 3: return ("bestiario-mucaro", "mucaro-sano")
        case 4: return ("bestiario-sapo", "sapo-sano")
        case 5: return ("liberado-cotorra", "liberado-cotorra")
        case 6: return ("liberado-murcielago", "liberado-murcielago")
        case 7: return ("liberado-manati", "liberado-manati")
        case 8: return ("liberado-carey", "liberado-carey")
        case 9: return ("liberado-iguana", "liberado-iguana")
        default: return ("liberado-guaraguao", "liberado-guaraguao")
        }
    }

    /// 0.7.0, PIEDRA DEL SOL: una sola línea para el tutorial y el
    /// Bestiario: "El sol viejo de la isla limpia la oscuridad."
    /// (Sin cara, sin historia larga: el sol limpia, punto.)
    static let sunLine = "El sol viejo de la isla limpia la oscuridad."
    /// 0.8.0: la línea del sol en el idioma elegido.
    static func sunLine(in language: GameLanguage) -> String {
        L10n.t(.sunLine, language)
    }

    /// 0.7.0, EL BOSS TE MIRA (sugerencia 3, la ÚNICA elegida por
    /// William; la 1 y la 2 NO van): en cada nodo grande del mapa el
    /// animal corrupto se ve EN SOMBRA con sus ojos violetas brillando
    /// antes de liberarlo; al liberarlo, ese mismo nodo cambia a su
    /// versión sana. Sin texto extra: solo la imagen cuenta la historia.
    /// Aplica a los 5 animales. La pelea final contra El Quebrantador
    /// y el resumen de la isla NO van en este build.
    /// `treatment` es lo que la escena aplica sobre `image`: antes de
    /// liberar, la imagen corrupta oscurecida (sombra) con brillo
    /// violeta en los ojos; después, la imagen sana tal cual.
    static func bigNodeArt(level: Int, liberated: Bool) -> (image: String, treatment: String) {
        let imgs = images(for: level)
        return liberated
            ? (imgs.healthy, "sano")
            : (imgs.corrupt, "sombra-ojos-violetas")
    }

    /// 0.8.0: el truco en el idioma elegido.
    static func trickLine(for level: Int, in language: GameLanguage) -> String {
        let keys: [L10nKey] = [.animalTrick1, .animalTrick2, .animalTrick3,
                               .animalTrick4, .animalTrick5]
        return L10n.t(keys[max(0, min(4, level - 1))], language)
    }

    static func trickLine(for level: Int) -> String {
        switch level {
        case 1: return "Tira rocas."
        case 2: return "Enreda gemas en raíces."
        case 3: return "Vira la gravedad y se esconde tras un cristal."
        case 4: return "Apaga la luz."
        case 5: return "Embarra gemas de lodo."
        default: return ""
        }
    }
    /// 0.8.0: la pista del siguiente en el idioma elegido.
    static func nextHint(after level: Int, in language: GameLanguage) -> String {
        let keys: [L10nKey] = [.animalHint1, .animalHint2, .animalHint3,
                               .animalHint4, .animalHint5]
        return L10n.t(keys[max(0, min(4, level - 1))], language)
    }

    static func nextHint(after level: Int) -> String {
        switch level {
        case 1: return "Algo se enreda entre las raíces, esperando."
        case 2: return "Algo respira hondo dentro de la cueva."
        case 3: return "De noche, unos ojos se abren en el árbol hueco."
        case 4: return "Bajo el lodo, algo espera con la boca llena de barro."
        default: return "El corazón late entero. Borikén respira."
        }
    }
}

// MARK: - Claves de UserDefaults y borrado (0.6.0)

/// TODAS las claves que el juego guarda en UserDefaults. Un solo sitio:
/// la escena las lee/escribe con estos nombres y el borrado de
/// desarrollador las borra con esta misma lista, así que una clave nueva
/// que no entre aquí NO se borra del todo (ese es el bug que esta lista
/// existe para evitar).
enum GameKeys {
    static let liberated = "borikenLiberados"
    static let hardLiberated = "borikenHardLiberados"
    static let daily = "borikenDaily"
    static let nodes = "borikenNodos"
    static let nodesHard = "borikenNodosHard"
    /// 0.7.0, NUEVA: nodos liberados en Caos.
    static let nodesChaos = "borikenNodosCaos"
    /// 0.7.0, NUEVA: jefes liberados en Caos (espejo del nodo jefe).
    static let chaosLiberated = "borikenCaosLiberados"
    /// LEGADO 0.7.0: la clave vieja de estrellas. YA NO SE LEE NI SE
    /// ESCRIBE en ningún sitio (los checks viven en los conjuntos de
    /// nodos); se conserva SOLO para borrarla en el borrado total y
    /// normal, y así no dejar datos viejos en UserDefaults. Si existe,
    /// se ignora: no borra progreso.
    static let legacyStars = "borikenEstrellas"
    static let shadows = "borikenSombras"
    static let minaRecord = "record"
    static let minaRecordChain = "recordCadena"
    static let sound = "sonido"
    static let haptics = "vibracion"
    static let sensitivity = "sensibilidadAlta"
    static let developerUnlocked = "borikenDevUnlocked"
    /// 0.9.5: interruptor dev «desbloquear todo» (overlay no
    /// destructivo; el progreso real no se escribe).
    static let developerUnlockAll = "borikenDevUnlockAll"
    /// 0.9.6 sugerencia 2: interruptor dev «barras llenas» para
    /// probar supers y Kukú (ver `DeveloperFullBars096`).
    static let developerFullBars = "borikenDevFullBars"
    /// 0.9.7: historia vista al entrar a Adventure la 1ª vez.
    static let storySeen = "borikenHistoriaVista"
    /// 0.8.0, NUEVA: idioma elegido («es»/«en»). Ausente = primera
    /// apertura: se enseña el selector. Ver `LanguageStore`.
    static let language = "borikenIdioma"
    /// 0.8.0, NUEVA: marca del reseteo único. `true` = ya se hizo y
    /// no se repite jamás (ver `Reset080`).
    static let reset080 = "borikenReseteo080"
    static let amulet = "borikenAmuleto090"
    static let tutorialSeen = "borikenTutorial090"
    static let tutorialReplay = "borikenTutorialRepetir090"

    /// Claves de progreso de Aventura/Hard/Caos/diario/nodos/sombras
    /// (incluida la legada de estrellas, para limpiarla). 0.8.2: ya
    /// NO hay borrado normal en Ajustes (un solo borrado, el de
    /// Desarrollador); la lista se conserva porque `Reset080` la usa
    /// como base de su reseteo único. No borrarla ni renombrarla sin
    /// tocar `Reset080.progressKeys`.
    static let normalWipeKeys = [liberated, hardLiberated, chaosLiberated,
                                 legacyStars, daily,
                                 nodes, nodesHard, nodesChaos, shadows]
    /// Borrado de DESARROLLADOR: TODO (todas las claves), incluido el récord
    /// de la Mina, los ajustes, el idioma, la marca del reseteo 0.8.0
    /// y el propio desbloqueo de desarrollador (empezar de cero es de
    /// cero: al volver al intro se pide idioma otra vez y la sección
    /// Desarrollador vuelve a estar bloqueada). Es el ÚNICO borrado
    /// del juego desde la 0.8.2.
    static let allKeys = [liberated, hardLiberated, chaosLiberated,
                          legacyStars, daily,
                          nodes, nodesHard, nodesChaos, shadows,
                          minaRecord, minaRecordChain,
                          sound, haptics, sensitivity, developerUnlocked, developerUnlockAll,
                          developerFullBars,
                          language, reset080, amulet, tutorialSeen, tutorialReplay]
}

// MARK: - Desarrollador (0.6.0, Ajustes)

/// Opción Desarrollador en Ajustes. Se desbloquea tecleando el código en
/// Ajustes (la escena recoge los dígitos que se teclean y llama a
/// `enterDigit`; aquí no hay UI, solo la regla). El código NO aparece en
/// ningún texto visible del juego ni en el README: solo existe en este
/// archivo, su espejo y sus pruebas. 0.9.6: el desbloqueo es de SESIÓN:
/// al volver al menú principal la sección se cierra y se pide el código
/// otra vez (`lock()` desde `showMenu`); la clave vieja
/// `borikenDevUnlocked` ya no se lee ni se escribe, solo se borra en el
/// borrado total. Los interruptores ya escogidos (desbloquear todo,
/// barras llenas) quedan guardados y siguen mandando con la sección
/// cerrada: si no, salir de Ajustes a jugar los apagaría y no servirían
/// para probar nada.
struct DeveloperLock: Equatable {
    static let codeLength = 4
    /// El código, en un solo sitio. (No copiarlo a textos ni al README.)
    static let code = "2860"

    var unlocked = false
    /// Dígitos tecleados hasta ahora (0...4). Un dígito que no es número
    /// se ignora; al completar 4, se comprueba y el buffer se vacía.
    private(set) var buffer = ""

    /// Teclea un dígito. Devuelve true SOLO en el momento exacto en que
    /// el código se completa bien (la escena muestra entonces la
    /// sección). Con 4 dígitos malos, el buffer se vacía y se sigue
    /// bloqueado: no hay pistas de cuántos iban bien.
    mutating func enterDigit(_ digit: Character) -> Bool {
        guard !unlocked, digit.isNumber else { return unlocked }
        buffer.append(digit)
        guard buffer.count >= DeveloperLock.codeLength else { return false }
        let ok = buffer == DeveloperLock.code
        buffer = ""
        if ok { unlocked = true }
        return ok
    }
    /// Teclea varios dígitos seguidos (la escena pasa lo que se tecleó).
    mutating func enterDigits(_ digits: String) -> Bool {
        var ok = false
        for d in digits { ok = enterDigit(d) || ok }
        return ok
    }
    mutating func lock() { unlocked = false; buffer = "" }
}

/// 0.9.6 sugerencia 2, BARRAS LLENAS de desarrollador: con el
/// interruptor encendido en la sección Desarrollador, cada pelea
/// empieza con el anillo de Caona lleno (90: Cuatro Cielos listo
/// manteniendo el retrato) y el de Kukú lleno (32: vuela solo al
/// cerrar la primera cascada, como siempre al llenarse). Para
/// poder probar TAMBIÉN El Tiempo Quieto en la misma pelea (con la
/// barra llena el toque corto no gasta, a propósito), al gastar
/// Cuatro Cielos la barra queda a mitad (45, toque = Tiempo
/// Quieto) y al gastar Tiempo Quieto vuelve a llena: alterna
/// entre los dos supers. Kukú NO se rellena tras volar: si se
/// rellenara, el bucle de automáticos lo haría volar sin parar.
/// Apagado (lo normal) no toca ninguna carga.
enum DeveloperFullBars096 {
    static func applyAtFightStart(to combat: inout CombatState,
                                  enabled: Bool) {
        guard enabled else { return }
        combat.abilityCharge = SuperBalance.maxCharge
        combat.kukuCharge = KukuBalance.maxCharge
    }
    /// Carga que deja el gasto de un super con el interruptor
    /// encendido, o `nil` si apagado (manda el gasto normal).
    static func chargeAfterSpend(spent: String,
                                 enabled: Bool) -> Int? {
        guard enabled else { return nil }
        switch spent {
        case "fourSkies": return SuperBalance.halfCharge
        case "freeze": return SuperBalance.maxCharge
        default: return nil
        }
    }
}

/// Borrado total de desarrollador: el ÚNICO borrado del juego
/// (0.8.2, feedback de William: había dos opciones de borrar y
/// letras de abajo en Ajustes). Confirmación DOBLE dentro del
/// propio botón, sin nota inferior: primer toque arma y el botón
/// dice el texto corto de confirmación («¿Seguro? Toca otra vez» /
/// «Sure? Tap again», a 16 pt cabe en la losa de 248 sin salirse;
/// ver `MenuTextWidth082`), segundo toque borra
/// `GameKeys.allKeys` y vuelve al intro. El botón sin armar dice
/// «Borrar todo»/«Delete everything» (`.developerWipe`): ya estás
/// dentro de la sección Desarrollador desbloqueada.
enum DeveloperWipe {
    /// Texto de confirmación armada en español (el de siempre para
    /// pruebas; en pantalla manda `confirmationText(in:)`).
    static let confirmationText = "¿Seguro? Toca otra vez"
    /// Confirmación armada en el idioma elegido, corta y dentro
    /// del botón: ya no hay nota larga debajo de Ajustes.
    static func confirmationText(in language: GameLanguage) -> String {
        L10n.t(.developerWipeConfirm, language)
    }
    static let keysToDelete = GameKeys.allKeys
}

// MARK: - Textos de nivel localizados (0.8.0)
//
// Los campos `place`/`enemy`/`tutorial` de `LevelSpec`
// quedan como el español de siempre (la escena vieja sigue
// compilando); estos accesores dan el mismo texto en el idioma
// elegido. Los spawns (número 100+nodo) no tienen lugar ni animal
// propios: su nombre es «Sombras» / «Shadows» en los dos
// idiomas vía `.shadowsTitle` (0.8.8, William).
extension LevelSpec {
    private func levelKey(_ keys: [L10nKey]) -> L10nKey? {
        guard number >= 1, number <= 5 else { return nil }
        return keys[number - 1]
    }
    /// El sitio, en el idioma elegido (spawn: vacío, como antes).
    func placeName(in language: GameLanguage) -> String {
        guard let k = levelKey([.place1, .place2, .place3, .place4, .place5])
        else { return place }
        return L10n.t(k, language)
    }
    /// El animal poseído, en el idioma elegido (spawn: las sombras).
    func enemyName(in language: GameLanguage) -> String {
        if number > 100 { return L10n.t(.shadowsTitle, language) }
        guard let k = levelKey([.enemy1, .enemy2, .enemy3, .enemy4, .enemy5])
        else { return enemy }
        return L10n.t(k, language)
    }
    /// La línea de misterio de la intro, en el idioma elegido.
    func mysteryLine(in language: GameLanguage) -> String {
        guard let k = levelKey([.mystery1, .mystery2, .mystery3, .mystery4, .mystery5])
        else { return L10n.t(.shadowsMystery, language) }
        return L10n.t(k, language)
    }
    /// Nombre del animal de un tramo (mapa), en el idioma elegido.
    static func bossName(level: Int, in language: GameLanguage) -> String {
        if level == 11 { return language == .es ? "Sombras finales" : "Final Shadows" }
        if level >= 12 { return "El Quebrantador" }
        let keys: [L10nKey] = [.enemy1, .enemy2, .enemy3, .enemy4, .enemy5]
        if level >= 1 && level <= 5 { return L10n.t(keys[level - 1], language) }
        return spec(level)?.enemy ?? "El Quebrantador"
    }
    /// Nombre de una dificultad en el idioma elegido. Solo «Caos» /
    /// «Chaos», nunca «Modo Caos» ni «Chaos Mode».
    static func difficultyName(_ difficulty: Difficulty,
                               in language: GameLanguage) -> String {
        switch difficulty {
        case .normal: return L10n.t(.difficultyNormal, language)
        case .hard: return L10n.t(.difficultyHard, language)
        case .chaos: return L10n.t(.difficultyChaos, language)
        }
    }
}

// MARK: - Reseteo único 0.8.0 (build 12)
//
// Al abrir la 0.8.0 por primera vez se borra el progreso anterior
// UNA sola vez: nodos y checks (Normal/Hard/Caos), fragmentos y
// Bestiario (viven en `liberated`/`nodesLiberated`), sombras,
// Desafío Diario y récord de Mina Libre (con su cadena). Se
// conservan los ajustes que no son progreso: sonido, vibración,
// sensibilidad del giro y el desbloqueo de Desarrollador. El idioma
// se pide de nuevo (su clave se borra). La marca `borikenReseteo080`
// hace que la segunda apertura no toque el progreso nuevo.
//
// La escena lo llama UNA vez al arrancar, ANTES de cargar
// `GameProgress` y antes de preguntar el idioma:
// `Reset080.applyIfNeeded()` y luego `LanguageStore.needsChoice`.
// Tras el reseteo el progreso es `GameProgress()` vacío: el nodo 1
// está desbloqueado y es el que brilla (`availableNode` del tramo 0
// = 1). Instalación nueva: el reseteo corre igual (no hay nada que
// borrar), pone la marca y se pide idioma. Borrado de desarrollador:
// borra también la marca y el idioma, así que la siguiente apertura
// se comporta como primera de la 0.8.0 (reseteo sobre vacío +
// selector de idioma).
enum Reset080 {
    /// Claves de progreso que el reseteo borra (11): las 9 del
    /// borrado normal + récord de Mina Libre y su cadena.
    static let progressKeys = GameKeys.normalWipeKeys
        + [GameKeys.minaRecord, GameKeys.minaRecordChain]
    /// Ajustes no-progreso que el reseteo conserva (4).
    static let preservedKeys = [GameKeys.sound, GameKeys.haptics,
                                GameKeys.sensitivity,
                                GameKeys.developerUnlocked]

    /// ¿Toca resetear? Solo si la marca no consta como hecha.
    static func shouldReset(defaults: UserDefaults = .standard) -> Bool {
        !defaults.bool(forKey: GameKeys.reset080)
    }

    /// Aplica el reseteo si toca. Devuelve true SOLO la vez que
    /// borra; las aperturas siguientes devuelven false sin tocar
    /// nada (ni progreso nuevo ni idioma elegido).
    @discardableResult
    static func applyIfNeeded(defaults: UserDefaults = .standard) -> Bool {
        guard shouldReset(defaults: defaults) else { return false }
        for key in progressKeys { defaults.removeObject(forKey: key) }
        defaults.removeObject(forKey: GameKeys.language)
        defaults.set(true, forKey: GameKeys.reset080)
        return true
    }
}

// MARK: - Checks verdes (0.8.0)
//
// Completado = check VERDE en Normal y Hard; Caos se distingue con
// check VERDE CON FILO VIOLETA (arte `check-caos`, decisión del arte
// 0.8.0: a 16 pt un check todo violeta se leía «no completado»; el
// filo violeta es el del cristal de El Quebrantador). Sin estrellas
// en ningún texto visible, en ningún idioma.
//
// La escena dibuja con esto, no a ojo: `assetName` es la imagen a
// enseñar (check-verde/check-caos/check-vacio, instalados en la
// 0.8.0) y `tintRGB` es el color exacto 0...1 para respaldo.
enum CheckStyle {
    /// Verde de completado (Normal/Hard): RGB 0.22 / 0.78 / 0.38.
    static let greenRGB: (r: Double, g: Double, b: Double) = (0.22, 0.78, 0.38)
    /// Violeta de Caos: RGB 0.62 / 0.35 / 0.95.
    static let violetRGB: (r: Double, g: Double, b: Double) = (0.62, 0.35, 0.95)
    static let goldRGB: (r: Double, g: Double, b: Double) = (1.0, 0.82, 0.35)
    /// Gris del check vacío: RGB 0.45 / 0.45 / 0.50.
    static let emptyRGB: (r: Double, g: Double, b: Double) = (0.45, 0.45, 0.50)

    /// Imagen del check según estado y dificultad.
    static func assetName(done: Bool, difficulty: Difficulty) -> String {
        if !done { return "check-vacio" }
        return "check-verde"
    }
    /// Tinte exacto del check según estado y dificultad.
    static func tintRGB(done: Bool, difficulty: Difficulty)
        -> (r: Double, g: Double, b: Double) {
        if !done { return emptyRGB }
        return greenRGB
    }
    /// Nombre de color («verde»/«violeta»/«vacio»), para pruebas.
    static func colorName(done: Bool, difficulty: Difficulty) -> String {
        if !done { return "vacio" }
        return GameProgress.checkColorName(difficulty: difficulty)
    }
}

// MARK: - Splash sol dorado (0.8.2; 0.8.3 brillo solo sobre el sol)
//
// William escogió el splash del sol dorado (guardado en la 0.8.1
// como segundo favorito) con un brillo que cruza el sol de un lado
// a otro. Fuera Kukú DEL SPLASH (Kukú sigue en el juego: título,
// combate y su «co-quí» audible donde ya sonaba); en el splash no
// hay co-quí ni texto escrito. Línea de tiempo, saltable tocando
// en cualquier momento (selector de idioma o título, como antes):
//   0,00-0,25  el sol aparece (fade in)
//   0,45-1,55  UNA pasada de brillo cruza el sol de izquierda a
//              derecha (banda diagonal inclinada, pico de alfa
//              0,55 a mitad de pasada)
//   1,55-2,35  el sol quieto, brillando
//   2,35-2,70  fade out y entra el selector/título
// Total 2,70 s. La escena consume estas constantes tal cual: la
// banda entra por `shineFromXFraction` del ancho del jugador y
// sale por `shineToXFraction` (fuera de pantalla por los dos
// lados, así cruza el sol entero esté donde esté en el arte), con
// ancho `shineWidthFraction` del ancho e inclinación
// `shineAngleDegrees`. Arte instalado: `splash-sol` (1170x2532,
// concepts/0.8.2/README-0.8.2.md): disco del sol centrado en
// (0,503, 0,430 desde arriba) con radio 0,178 del ancho; con
// rayos, radio 0,336. La escena enmascara la banda a ese círculo:
// el brillo vive SOLO sobre el disco. 0.8.3 (añadido de William):
// fuera la banda de brillo sobre el texto VANKONIG STUDIOS de
// abajo; el nombre queda quieto (`shineOnName = false`) y la
// escena ya no crea ni la banda ni la elipse del nombre. Todo lo
// demás igual: fondo `splash-sol`, silencio, 2,70 s, saltable
// tocando.
enum SplashSol {
    /// Fondo del splash (asset instalado por el agente de arte).
    static let backgroundAsset = "splash-sol"
    /// Centro y radios del sol en el arte, fracciones del ancho
    /// (Y desde arriba, como mide el README de arte).
    static let sunCenterXFraction = 0.503
    static let sunCenterYFromTopFraction = 0.430
    static let sunDiscRadiusFractionOfWidth = 0.178
    static let sunFullRadiusFractionOfWidth = 0.336
    /// Duración total sin saltar, en segundos.
    static let totalSeconds = 2.70
    /// Toque en cualquier momento salta al selector/título.
    static let skippableByTap = true
    /// Aparición del sol y salida al final.
    static let fadeInSeconds = 0.25
    static let fadeOutStartSeconds = 2.35
    static let fadeOutSeconds = 0.35
    /// La pasada de brillo: empieza, dura y termina (una sola).
    static let shineStartSeconds = 0.45
    static let shineDurationSeconds = 1.10
    static var shineEndSeconds: Double {
        shineStartSeconds + shineDurationSeconds
    }
    /// Recorrido horizontal de la banda, en fracciones del ancho
    /// del jugador (0 = borde izquierdo, 1 = derecho): entra fuera
    /// de pantalla y sale fuera, cruzando el sol entero.
    static let shineFromXFraction = -0.15
    static let shineToXFraction = 1.15
    /// Ancho de la banda como fracción del ancho del jugador e
    /// inclinación diagonal (grados, banda inclinada como luz que
    /// barre). Pico de alfa a mitad de pasada.
    static let shineWidthFraction = 0.22
    static let shineAngleDegrees = -18.0
    static let shinePeakAlpha = 0.55
    /// 0.8.3 (añadido de William): SIN brillo sobre el texto
    /// VANKONIG STUDIOS; la única banda es la que cruza el disco
    /// del sol y el nombre queda quieto.
    static let shineOnName = false

    /// Medidas concretas para un tamaño de jugador dado (origen en
    /// el centro, como el resto de menús): centros X de entrada y
    /// salida de la banda y su ancho, en puntos.
    struct Layout: Equatable {
        let shineFromX: Double
        let shineToX: Double
        let shineWidth: Double
        let sunCenterX: Double
        let sunCenterY: Double
        let sunDiscRadius: Double
        let sunFullRadius: Double
    }
    static func layout(playerW: Double, playerH: Double) -> Layout {
        Layout(shineFromX: (shineFromXFraction - 0.5) * playerW,
               shineToX: (shineToXFraction - 0.5) * playerW,
               shineWidth: shineWidthFraction * playerW,
               sunCenterX: (sunCenterXFraction - 0.5) * playerW,
               sunCenterY: (0.5 - sunCenterYFromTopFraction) * playerH,
               sunDiscRadius: sunDiscRadiusFractionOfWidth * playerW,
               sunFullRadius: sunFullRadiusFractionOfWidth * playerW)
    }

    /// Progreso de la pasada en un instante dado: 0 antes de
    /// empezar, 1 al terminar, lineal entre medias. La escena lo
    /// usa para colocar la banda y modular su alfa
    /// (pico en 0,5: alfa = peak * sin(pi * progreso)).
    static func shineProgress(atSeconds t: Double) -> Double {
        if t <= shineStartSeconds { return 0 }
        if t >= shineEndSeconds { return 1 }
        return (t - shineStartSeconds) / shineDurationSeconds
    }
}

// MARK: - Sonido de botón de piedra (0.8.0)
//
// `button-stone.wav` ya está en el proyecto (ProyectoGravedad/Sounds,
// generado proceduralmente: golpe corto de piedra, 0.14 s, 44100 Hz,
// mono 16-bit, pico 0.50; ver tools/test_080.py y el generador en
// tools/make_button_stone.py). La escena lo toca en los botones de
// menú en vez de «click», a este volumen discreto; «denied» y
// «warning» se quedan como están.
enum ButtonStoneSound {
    /// Nombre del recurso (sin extensión), para SoundEngine.play.
    static let resourceName = "button-stone"
    /// Volumen sugerido: discreto, debajo de los efectos de combate.
    static let volume = 0.55
}

// MARK: - Sonido de nodo bloqueado (0.8.3)
//
// Sugerencia aprobada por William: golpe sordo de piedra nuevo,
// `locked-stone.wav` (procedural, ~0,28 s, grave y apagado,
// distinto del sonidito de botón y del «denied»), al tocar nodo
// de sombra bloqueado, boss bloqueado o tramo bloqueado en el
// mapa. El nodo disponible suena normal (piedra de botón).
// Respeta sonido apagado (`SoundEngine.enabled`, como todo: el
// `play` ya guarda `enabled`, la escena no necesita otro chequeo).
enum LockedStoneSound {
    /// Nombre del recurso (sin extensión), para SoundEngine.play.
    static let resourceName = "locked-stone"
    /// Volumen discreto: se oye sordo, sin tapar el resto.
    static let volume = 0.6
}

// MARK: - 0.9.0 «Caona despierta»

/// 0.9.0 dividida en 3 updates (decisión de William tras el CI):
/// Parte 1 = balance/gemas/líneas/HP/icono/Caos dorado (0.9.0 b21).
/// Parte 2 = supers + amuletos (0.9.1 b22). Parte 3 = Diario,
/// tutorial, música por tramo, sombras con truco y pantalla del
/// cemí (0.9.2 b23): las tres partes ENCENDIDAS abajo, con su
/// cableado vivo. `var` calculado: sin avisos de inalcanzable.
enum Parte090 {
    static var supersEnabled: Bool { true }         // Parte 2 (0.9.1)
    static var amuletsEnabled: Bool { true }        // Parte 2 (0.9.1)
    static var journalEnabled: Bool { true }        // Parte 3 (0.9.2)
    static var tutorialEnabled: Bool { true }       // Parte 3 (0.9.2)
    static var musicEnabled: Bool { true }          // Parte 3 (0.9.2)
    static var shadowTricksEnabled: Bool { true }   // Parte 3 (0.9.2)
}

// Supers desde el portrait de Caona: UNA barra, dos gastos. Se llena
// haciendo matches; cadenas, match 4/5 (rayo/explosión) y Golpes de
// Gravedad llenan más, y la gema azul llena extra. A mitad, tocar el
// portrait = El Tiempo Quieto; llena, mantener = Cuatro Cielos.
// Balance: barra 90, un match típico da 6-9 (azul 12), así que el
// gasto grande llega tras ~11-14 matches: ~1 por pelea larga.
enum SuperBalance {
    static let maxCharge = 90
    static let halfCharge = 45
    static let chargePerGem = 2
    static let blueExtraPerGem = 2
    static let laneClearCharge = 6
    static let heartBlastCharge = 12
    static let chainBonus = 6
    static let gravityHitBonus = 8
    static let holdSeconds = 0.35
    static let fourSkiesTurns = 4
    static let fourSkiesIntervalSeconds = 0.95
    static func freezeSeconds(difficulty: Difficulty) -> Double {
        difficulty == .normal ? 7.0 : 5.0
    }
    /// Qué gasto toca según carga y gesto: "freeze", "fourSkies" o nil.
    /// Toque = Tiempo Quieto y gasta SOLO la primera mitad (45),
    /// también con la barra llena (queda la otra mitad). Mantener
    /// con barra llena = Cuatro Cielos y gasta la barra completa.
    static func spendKind(charge: Int, held: Bool) -> String? {
        if held { return charge >= maxCharge ? "fourSkies" : nil }
        if charge >= halfCharge { return "freeze" }
        return nil
    }
}

extension CombatState {
    var canFreeze: Bool {
        Parte090.supersEnabled
            && abilityCharge >= SuperBalance.halfCharge
            && !enemyLiberated && !usedFreeze
    }
    var canFourSkies: Bool {
        Parte090.supersEnabled
            && abilityCharge >= SuperBalance.maxCharge && !enemyLiberated && !usedFourSkies
    }
    var superReady: Bool { canFreeze || canFourSkies }
    @discardableResult
    mutating func spendFreeze() -> Bool {
        guard canFreeze else { return false }
        abilityCharge -= SuperBalance.halfCharge
        usedFreeze = true
        return true
    }
    @discardableResult
    mutating func spendFourSkies() -> Bool {
        guard canFourSkies else { return false }
        abilityCharge -= SuperBalance.maxCharge
        usedFourSkies = true
        return true
    }
}

/// Amuletos sencillos, SOLO 1 por pelea (0.9.6), desbloqueados
/// liberando animales (1/2/3). Selección única en la previa:
/// escoger otro sustituye al anterior y al empezar la pelea
/// queda sellado, sin cambiar a mitad de pelea.
enum Amulet: String, CaseIterable, Equatable {
    static let maxPerFight = 1
    case heart, ability, slowLines, kuku, corazon
    var animalsNeeded: Int {
        switch self {
        case .heart: return 1
        case .ability: return 2
        case .slowLines: return 3
        case .kuku: return 5
        case .corazon: return 8
        }
    }
    func unlocked(animalsFreed: Int) -> Bool {
        animalsFreed >= animalsNeeded
    }
    static let startHeart = 1
    static let abilityGainPercent = 125
    static let lineIntervalFactor = 1.12
}

/// Cemí y Piedra del Sol (0.9.5): 18% CADA UNA con tiradas
/// INDEPENDIENTES, máx 1 de cada una en tablero y PUEDEN
/// COEXISTIR. Persisten entre líneas nuevas hasta que un
/// match/vuelo las cobra o salen expulsadas. Nunca en la
/// primera línea y con el tope por pelea de siempre (1 en
/// Sombras, 2 en jefe), que no se tocó.
enum SpecialGem090 {
    static let chanceEach = 0.18
    /// Tiradas independientes: pueden salir las dos a la vez.
    static func rolls(cemiRoll: Double, sunRoll: Double)
        -> (cemi: Bool, sun: Bool) {
        (cemiRoll < chanceEach, sunRoll < chanceEach)
    }
}

/// Líneas más rápidas + anti-vacío + aviso dorado ~1 s antes.
/// Sin vista de la próxima línea.
enum LinePacing090 {
    static let antiVoidThreshold = 15
    static let warningSeconds = 1.0
    static func isWarning(remaining: Double) -> Bool {
        remaining <= warningSeconds && remaining > 0
    }
    /// Si quedan muy pocas gemas jugables, la línea entra antes:
    /// el reloj se adelanta para que falte como mucho el aviso (1 s).
    static func adjustedTimer(timer: Double, interval: Double,
                              playableGems: Int) -> Double {
        guard playableGems <= antiVoidThreshold else { return timer }
        return max(timer, interval - warningSeconds)
    }
}

/// Sombras con truco pequeño y legible (no son bosses): robar 1
/// escudo si la pelea se alarga, oscurecer una fila un rato o dejar
/// una roca. Aviso visual 2.5 s antes. Solo algunas sombras.
enum ShadowTrick090: String, Equatable {
    case stealAbility, darkenRow, dropRock
    /// Carga de supers que roba el truco (0.9.3, antes escudo).
    static let stealAbilityAmount = 15
    static let warningSeconds = 2.5
    static let darkenSeconds = 4.0
    static func interval(difficulty: Difficulty) -> Double {
        switch difficulty {
        case .normal: return 15.0
        case .hard: return 12.0
        case .chaos: return 10.0
        }
    }
    static func forNode(_ node: Int) -> ShadowTrick090? {
        guard node >= 1, node <= 55, !AdventureLoop.isBossNode(node),
              node % 2 == 0 else { return nil }
        return [.stealAbility, .darkenRow, .dropRock][node % 3]
    }
}

/// Música original por tramo (sintetizada en el proyecto, sin
/// copyright). Aprieta cuando al boss le queda menos de 1/4 de vida.
enum Music090 {
    static let tracks = ["musica-vereda","musica-cueva","musica-mucaro","musica-sapo","musica-cotorra","musica-murcielago","musica-manati","musica-carey","musica-iguana","musica-vereda","musica-quebrantador","musica-quebrantador"]
    static func track(segment: Int) -> String {
        tracks[max(0, min(11, segment))]
    }
    static let intensityThreshold = 0.25
    static func isIntense(enemyHP: Int, maxHP: Int, isBoss: Bool) -> Bool {
        isBoss && maxHP > 0
            && Double(enemyHP) / Double(maxHP) < intensityThreshold
            && enemyHP > 0
    }
}

/// Tutorial dentro de los primeros 3 nodos de Normal (jugador nuevo):
/// paso a paso, sin tapar el juego, cada ayudita desaparece al hacer
/// la acción y se persiste por paso. Con progreso no molesta;
/// repetible desde Ajustes.
enum Tutorial090 {
    static let nodes = [1, 2, 3]
    static func steps(node: Int) -> [String] {
        switch node {
        case 1: return ["swap", "rotate", "matchDamage", "lineWarning", "pause"]
        case 2: return ["gemRed", "gemBlue", "gemGreen", "gemGold",
                        "gemViolet", "heartAuto", "multiplier", "cemiSun"]
        case 3: return ["amulet", "lives", "superHalf", "superFull", "kuku"]
        default: return []
        }
    }
    static var allSteps: [String] { nodes.flatMap { steps(node: $0) } }
    static func eligible(node: Int, difficulty: Difficulty, isDaily: Bool,
                         animalsFreed: Int, nodesLiberated: Set<Int>,
                         replay: Bool) -> Bool {
        guard nodes.contains(node), difficulty == .normal, !isDaily
        else { return false }
        if replay { return true }
        return animalsFreed == 0 && nodesLiberated.isSubset(of: [1, 2])
    }
}

/// Diario (Journal): héroes y villanos con arte existente e info solo
/// establecida. 0.9.6: Historia es UNA sola área vacía preparada para
/// la historia futura de William: fuera las entradas Historia 1-5,
/// sin páginas numeradas y sin desbloquear nada por animales.
enum Journal090 {
    /// Secciones: Héroes (4) / Animales (5) / Gemas (7) /
    /// Historia (4 fotos, solo título, sin capítulos) = 20.
    static let characterPages = ["caona", "kuku", "quebrantador", "sombras"]
    static let animalPages = 10
    static let gemPages = ["red", "blue", "green", "gold", "violet",
                           "cemi", "sun"]
    static let storyPages = 0   // 1.0.0: Historia fuera del Diario
    static let sectionStarts = [0, 4, 14]
    static var pageCount: Int {
        characterPages.count + animalPages + gemPages.count + storyPages
    }
    static func section(ofPage page: Int) -> Int {
        var s = 0
        for (i, start) in sectionStarts.enumerated() where page >= start {
            s = i
        }
        return s
    }
    /// Página del animal 1...5 dentro de Animales (victoria -> aquí).
    static func animalPage(level: Int) -> Int {
        sectionStarts[1] + max(0, min(9, level - 1))
    }
}

/// 0.9.5, KUKÚ VUELA SOLO: portrait separado a la derecha de
/// Caona, con anillo redondo de carga. Se llena SOLO con gemas
/// verdes y azules cobradas (4 por gema, cadena incluida;
/// 32 = 8 gemas. Antes 0.9.4: 30 a 3 por gema = 10 gemas).
/// Al llenarse vuela AUTOMÁTICO en línea recta por la fila
/// completa más llena cantando «co-quí»: las gemas de la fila
/// rompen como match (daño por color y cargas). Nada por
/// tiempo y nada que tocar.
enum KukuBalance {
    static let maxCharge = 32
    static let chargePerGem = 4
    /// Gemas verdes/azules para llenar (antes 10, ahora 8).
    static var gemsNeeded: Int { maxCharge / chargePerGem }
    static let flightSeconds = 0.55
}

extension CombatState {
    var kukuReady: Bool {
        kukuCharge >= KukuBalance.maxCharge && !enemyLiberated
    }
    @discardableResult
    mutating func spendKuku() -> Bool {
        guard kukuReady else { return false }
        kukuCharge = 0
        return true
    }
}
