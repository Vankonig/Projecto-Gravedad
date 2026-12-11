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
// manda es el reloj. Modelo en tools/balance_040.py: tablero de verdad,
// jugador imperfecto, 80 partidas por celda — jugador medio 57.6 s el
// juey, 85.6 la guabá, 115.2 el culebrón, contra objetivos de ~60/90/120.
// El bot ve todos los swaps antes de «no verlos», así que es un suelo
// optimista, no una promesa: el playtest de William manda.
//
// LA HISTORIA, LO MÍNIMO Y SIN APRESURAR (regla de William): el corazón de
// cuarzo de la isla se partió y los fragmentos tienen a los animales
// poseídos. No se mata a nadie: ganar un nivel es LIBERAR al animal y
// recoger su fragmento. Sin protagonista con nombre todavía.
//
// COLORES (los mismos 5 tipos del tablero, por color Y forma):
//   0 hematita roja    -> 7 de daño por gema
//   1 crisocola azul   -> 3 de daño + 4 de escudo
//   2 serpentinita verde -> 3 de daño + 3 de cura
//   3 guanín dorado    -> 5 de daño QUE ATRAVIESA el cristal + carga
//   4 amatista violeta -> 4 de daño + carga del multiplicador

// MARK: - Balance (TODOS los números de combate viven aquí)

enum CombatBalance {
    static let playerMaxHP = 100
    static let shieldMax = 40

    /// Daño base por gema cobrada, por tipo 0...4, sea de match, barrida
    /// por el rayo o explotada por el corazón de 5+. Match de 3 quieto:
    /// roja 21, azul 9, verde 9, guanín 15, amatista 12.
    static let damagePerGem = [7, 3, 3, 5, 4]
    static let shieldPerBlueGem = 4       // 3 azules = 12 de escudo
    static let healPerGreenGem = 3        // 3 verdes = 9 de vida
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

    /// Corazón automático: 6 cargas de guanín (dos matches dorados, o uno
    /// con cadena/barrido) y se dispara solo al cerrar la cascada. En la
    /// 0.3.0 costaba 9 y esperaba un botón; en el modelo, a 9 el juey se
    /// acababa sin verlo casi nunca (0.2 por partida) y a 6 sale ~0.7 en
    /// el juey y ~2 en el culebrón. Atraviesa el cristal, rompe todas las
    /// rocas y suelta todas las raíces (la limpieza la hace la escena).
    static let heartCost = 6
    static let heartDamage = 38

    /// Amatista: 3 cargas = x1.5, 6 = x2, 9 = x2.5, y ahí el tope. Un
    /// match violeta ya da el primer paso, así que se ve en pantalla desde
    /// el principio; guardar tres matches es la jugada grande. Se gastan
    /// solo las cargas del umbral alcanzado (con 7, x2 y te queda 1) y
    /// solo si el Golpe cobra algo.
    static let gravityChargeMax = 9
    static let gravityMultiplierSteps: [(charge: Int, tenths: Int)] =
        [(9, 25), (6, 20), (3, 15)]

    /// Era 6. Con líneas ~25% más rápidas, 6 convertía el ritmo en
    /// castigo; a 3 el modelo dejaba ganar al juey dormido el 7.5% de las
    /// veces por daño pasivo de las líneas. 4 es el punto.
    static let expelledDamage = 4
    /// Gracia de línea tras girar, una por ciclo. 0.5.0: 3.0 s en Normal
    /// (las líneas ya van a 5.5/5.0/4.5 s; 3.5 era más de media línea
    /// gratis) y 2.5 s en Hard (`hardLineGraceSeconds`).
    static let lineGraceSeconds = 3.0
    static let hardLineGraceSeconds = 2.5
    /// 0.5.0, GIRO FLUIDO: la transición visual del giro dura 0.42 s
    /// (0.35–0.5 s) con easing; la LÓGICA no cambia y el tablero se
    /// asienta determinista al final (`snapGemsToLogic`). El sensor
    /// suavizado vive en `GameScene.pollSensor` (histéresis + deadzone
    /// + confirmación); aquí solo el tiempo, para que Swift y su espejo
    /// lo lean del mismo sitio.
    static let turnTransitionSeconds = 0.42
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
    /// 0.5.0: la Mina también aprieta — 7.0 s al salir (era 8.0), suelo
    /// 3.0 s (era 3.5), mismo -1 s por minuto. El récord guardado no se
    /// toca, pero una partida nueva tiene más gemas pronto: la
    /// comparabilidad exacta del récord viejo, como en la 0.4.0, no es
    /// del todo la misma.
    static let lineStartSeconds = 7.0
    static let lineFloorSeconds = 3.0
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

enum Difficulty: Equatable { case normal, hard }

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
    let difficulty: Difficulty
    let graceSeconds: Double   // gracia de línea tras girar, en esta dificultad
    /// 0.5.0, MENOS TEXTO: se acabaron los párrafos por criatura. Cada
    /// nivel abre con UNA línea de misterio; el truco se descubre
    /// jugando y la pista de 5 s sigue. `tutorial` se conserva con esa
    /// sola línea para no romper la intro.
    let tutorial: [String]
    var mysteryLine: String { tutorial.first ?? "" }
    let freedLine: String      // al liberarlo: una línea, sin novela

    static let all: [LevelSpec] = [
        LevelSpec(
            number: 1,
            place: "La Vereda Mojada",
            enemy: "Juey Enredado",
            enemyImage: "enemy1",
            backgroundImage: "bg_n1",
            enemyHP: 200,
            attackInterval: 12.0,
            attackDamage: 8,
            rocksPerAttack: 2,
            rootsPerAttack: 0,
            lineInterval: 5.5,
            bossTurnInterval: 0,
            bossShield: false,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo brilla bajo el agua."],
            freedLine: "El juey se sacude el cristal y se va de lado, libre."
        ),
        LevelSpec(
            number: 2,
            place: "Las Raíces de la Ceiba",
            enemy: "Guabá de las Raíces",
            enemyImage: "enemy2",
            backgroundImage: "bg_n2",
            enemyHP: 325,
            attackInterval: 11.0,
            attackDamage: 10,
            rocksPerAttack: 0,
            rootsPerAttack: 4,
            lineInterval: 5.0,
            bossTurnInterval: 0,
            bossShield: false,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Las raíces se mueven solas."],
            freedLine: "La guabá se pierde entre las raíces de la ceiba, libre."
        ),
        LevelSpec(
            number: 3,
            place: "La Boca de la Cueva",
            enemy: "El Culebrón",
            enemyImage: "enemy3",
            backgroundImage: "bg_n3",
            enemyHP: 480,
            attackInterval: 11.0,
            attackDamage: 12,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 4.5,
            bossTurnInterval: 20.0,
            bossShield: true,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo respira dentro de la cueva."],
            freedLine: "El culebrón suelta el fragmento y duerme en la cueva, libre."
        ),
    ]

    static func spec(_ number: Int) -> LevelSpec? {
        all.first { $0.number == number }
    }

    /// HARD (0.5.0): mismo nivel, mismo fragmento — la historia no se
    /// duplica — pero HP más alto, líneas 1 s más rápidas que su Normal,
    /// ataques más frecuentes y fuertes, más rocas/raíces, virajes del
    /// culebrón cada 15 s en vez de 20, y gracia tras giro de 2.5 s.
    /// Se desbloquea SOLO al completar ese nivel en Normal.
    static func hardSpec(_ number: Int) -> LevelSpec? {
        guard let base = spec(number) else { return nil }
        return LevelSpec(
            number: base.number, place: base.place, enemy: base.enemy,
            enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
            enemyHP: [1: 500, 2: 800, 3: 1100][number] ?? base.enemyHP,
            attackInterval: base.attackInterval - 1.5,
            attackDamage: base.attackDamage + 2,
            rocksPerAttack: base.rocksPerAttack + 1,
            rootsPerAttack: base.rootsPerAttack + 2,
            lineInterval: base.lineInterval - 1.0,
            bossTurnInterval: base.bossTurnInterval > 0 ? 15.0 : 0,
            bossShield: base.bossShield,
            difficulty: .hard,
            graceSeconds: CombatBalance.hardLineGraceSeconds,
            tutorial: base.tutorial, freedLine: base.freedLine)
    }

    /// Tiempo objetivo para las estrellas, por nivel y dificultad.
    static func starTargetSeconds(level: Int, hard: Bool) -> Double {
        hard ? [1: 120.0, 2: 150.0, 3: 180.0][level] ?? 150.0
             : [1: 60.0, 2: 90.0, 3: 120.0][level] ?? 90.0
    }
}

/// ESTRELLAS (0.5.0): 1–3 por nivel Y dificultad, según vida restante y
/// tiempo. 3 = saliste con ≥70 de vida y dentro del objetivo ×1.15;
/// 2 = ≥40 de vida y dentro del objetivo ×1.6; 1 = lo liberaste.
/// Se guardan por separado (`borikenEstrellas`, clave "nivel-dificultad").
func starsFor(playerHP: Int, seconds: Double, level: Int, hard: Bool) -> Int {
    let target = LevelSpec.starTargetSeconds(level: level, hard: hard)
    if playerHP >= 70 && seconds <= target * 1.15 { return 3 }
    if playerHP >= 40 && seconds <= target * 1.6 { return 2 }
    return 1
}

/// DESAFÍO DIARIO (0.5.0): sin servidor, rotación por fecha. El nivel
/// rota con el día del año y la regla con el día del mes: líneas
/// rapidísimas (intervalo ×0.65), Golpes de Gravedad ×2, o ataques con
/// 1.5× de intervalo (respiro). Mismo fragmento si es tu primera vez en
/// ese nivel; si ya lo liberaste, solo estrellas diarias aparte.
struct DailyChallenge: Equatable {
    enum Rule: Equatable { case rapidLines, doubleGravity, slowAttacks }
    let level: Int
    let rule: Rule
    var ruleText: String {
        switch rule {
        case .rapidLines: return "Líneas rapidísimas hoy"
        case .doubleGravity: return "Golpes de Gravedad ×2 hoy"
        case .slowAttacks: return "El animal ataca más despacio hoy"
        }
    }
    static func forDate(dayOfYear: Int, dayOfMonth: Int) -> DailyChallenge {
        let level = ((dayOfYear - 1) % 3) + 1
        let rule: Rule = dayOfMonth % 3 == 0 ? .rapidLines
            : dayOfMonth % 3 == 1 ? .doubleGravity : .slowAttacks
        return DailyChallenge(level: level, rule: rule)
    }
    func modifiedSpec() -> LevelSpec? {
        guard var base = LevelSpec.spec(level) else { return nil }
        switch rule {
        case .rapidLines:
            base = LevelSpec(number: base.number, place: base.place, enemy: base.enemy,
                enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
                enemyHP: base.enemyHP, attackInterval: base.attackInterval,
                attackDamage: base.attackDamage, rocksPerAttack: base.rocksPerAttack,
                rootsPerAttack: base.rootsPerAttack, lineInterval: base.lineInterval * 0.65,
                bossTurnInterval: base.bossTurnInterval, bossShield: base.bossShield,
                difficulty: .normal, graceSeconds: base.graceSeconds,
                tutorial: base.tutorial, freedLine: base.freedLine)
        case .slowAttacks:
            base = LevelSpec(number: base.number, place: base.place, enemy: base.enemy,
                enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
                enemyHP: base.enemyHP, attackInterval: base.attackInterval * 1.5,
                attackDamage: base.attackDamage, rocksPerAttack: base.rocksPerAttack,
                rootsPerAttack: base.rootsPerAttack, lineInterval: base.lineInterval,
                bossTurnInterval: base.bossTurnInterval, bossShield: base.bossShield,
                difficulty: .normal, graceSeconds: base.graceSeconds,
                tutorial: base.tutorial, freedLine: base.freedLine)
        case .doubleGravity:
            break   // el ×2 lo aplica la escena al Golpe (ver GameSceneCombat)
        }
        return base
    }
}

// MARK: - Efectos de un escalón de match

/// Un proyectil que la escena puede animar sin adivinar: un paquete por
/// color cobrado y uno por clase de especial. `gemType` es `nil` en los
/// golpes planos. `raw` es antes del cristal.
struct DamagePacket: Equatable {
    enum Source: Equatable { case gems, laneClear, heartBlast }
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
    var shield = 0
    var heal = 0
    var heartCharge = 0
    var gravityCharge = 0
    var gems = 0

    var rawDamage: Int { packets.reduce(0) { $0 + $1.raw } }

    /// `clearedTypes`: el tipo de CADA gema cobrada del escalón —match,
    /// barridas por el rayo y explotadas, sin repetir; eso ya lo garantiza
    /// `MatchStep`—. Sin gemas no hay efectos ni golpes planos: un especial
    /// sin match no existe.
    static func compute(clearedTypes: [Int], laneClears: Int, heartBlasts: Int,
                        chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10) -> MatchEffects {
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
            fx.packets.append(DamagePacket(gemType: t, kind: kind, source: .gems,
                                           raw: scaled(counts[t] * perGem)))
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
        fx.shield = counts[1] * CombatBalance.shieldPerBlueGem * k
        fx.heal = counts[2] * CombatBalance.healPerGreenGem * k
        fx.heartCharge = counts[3] * CombatBalance.chargePerGem * k
        fx.gravityCharge = counts[4] * CombatBalance.chargePerGem * k
        return fx
    }

    /// El camino normal de la escena: el escalón de papel, tal cual.
    static func compute(step: MatchStep, chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10) -> MatchEffects {
        compute(clearedTypes: step.cleared.map { $0.gem.type },
                laneClears: step.laneClears, heartBlasts: step.heartBlasts,
                chain: chain, gravityHit: gravityHit,
                gravityMultiplierTenths: gravityMultiplierTenths)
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
    var shieldGained = 0
    var healed = 0
    var heartChargeGained = 0
    var gravityChargeGained = 0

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

struct CombatState {
    var playerHP = CombatBalance.playerMaxHP
    var shield = 0
    var enemyHP: Int
    let enemyMaxHP: Int
    let bossShield: Bool
    /// SIN tope a propósito: el excedente de una cadena dorada enorme no
    /// se pierde, dispara el Corazón siguiente si da.
    var heartCharge = 0
    /// Tope 9 (x2.5): la amatista de más no se banca.
    var gravityCharge = 0

    init(spec: LevelSpec) {
        enemyHP = spec.enemyHP
        enemyMaxHP = spec.enemyHP
        bossShield = spec.bossShield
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

    @discardableResult
    mutating func apply(_ fx: MatchEffects) -> AppliedEffects {
        var done = AppliedEffects()
        for packet in fx.packets {
            done.damage.append(AppliedDamage(
                packet: packet,
                afterCrystal: damageTaken(packet.raw, kind: packet.kind,
                                          bossShield: bossShield),
                dealt: hurtEnemy(packet.raw, kind: packet.kind)))
        }

        let shieldBefore = shield
        shield = min(CombatBalance.shieldMax, shield + max(0, fx.shield))
        done.shieldGained = shield - shieldBefore

        let hpBefore = playerHP
        playerHP = min(CombatBalance.playerMaxHP, playerHP + max(0, fx.heal))
        done.healed = playerHP - hpBefore

        let heartBefore = heartCharge
        heartCharge += max(0, fx.heartCharge)
        done.heartChargeGained = heartCharge - heartBefore

        let gravityBefore = gravityCharge
        gravityCharge = min(CombatBalance.gravityChargeMax,
                            gravityCharge + max(0, fx.gravityCharge))
        done.gravityChargeGained = gravityCharge - gravityBefore
        return done
    }

    /// Daño al fragmento que posee al animal. Devuelve lo que entró tras
    /// el cristal, sin pasarse de la vida que quedaba.
    @discardableResult
    mutating func hurtEnemy(_ raw: Int, kind: DamageKind) -> Int {
        let dealt = min(max(0, enemyHP), damageTaken(raw, kind: kind, bossShield: bossShield))
        enemyHP -= dealt
        return dealt
    }

    /// Daño al jugador: el escudo absorbe primero, siempre. Devuelve
    /// (absorbido por el escudo, vida perdida) para contarlo en pantalla.
    @discardableResult
    mutating func hurtPlayer(_ amount: Int) -> (absorbed: Int, hpLost: Int) {
        let total = max(0, amount)
        let absorbed = min(shield, total)
        shield -= absorbed
        let hpLost = min(playerHP, total - absorbed)
        playerHP -= hpLost
        return (absorbed, hpLost)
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
    /// Termina siempre, sin tope artificial: cada disparo gasta 6 cargas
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

// MARK: - Progreso (3 niveles, desbloqueo secuencial; 0.5.0: Hard,
// estrellas y diario aparte; las claves viejas NO cambian)

struct GameProgress: Equatable {
    static let levelCount = 3
    var liberated: Set<Int> = []
    /// Hard completado por nivel (clave nueva `borikenHardLiberados`).
    var hardLiberated: Set<Int> = []
    /// Estrellas por "nivel-dificultad" ("1-normal"..."3-hard"), 1...3.
    /// Clave nueva `borikenEstrellas`; el mejor resultado manda.
    var stars: [String: Int] = [:]
    /// Días (yyyy-MM-dd) con el desafío diario completado.
    var dailyDone: Set<String> = []

    init(liberated: Set<Int> = [], hardLiberated: Set<Int> = [],
         stars: [String: Int] = [:], dailyDone: Set<String> = []) {
        // Solo niveles que existen: un UserDefaults viejo o tocado a mano
        // no puede desbloquear un nivel 7 que no hay.
        self.liberated = liberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.hardLiberated = hardLiberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.stars = stars.filter { $0.value >= 1 && $0.value <= 3 }
        self.dailyDone = dailyDone
    }

    static func starKey(level: Int, hard: Bool) -> String {
        "\(level)-\(hard ? "hard" : "normal")"
    }
    func starsFor(level: Int, hard: Bool) -> Int {
        stars[GameProgress.starKey(level: level, hard: hard)] ?? 0
    }
    mutating func recordStars(level: Int, hard: Bool, stars newStars: Int) {
        let key = GameProgress.starKey(level: level, hard: hard)
        stars[key] = max(stars[key] ?? 0, min(3, max(1, newStars)))
    }
    /// Hard se desbloquea SOLO al completar ESE nivel en Normal.
    func canPlayHard(_ level: Int) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount else { return false }
        return liberated.contains(level)
    }
    func isHardLiberated(_ level: Int) -> Bool { hardLiberated.contains(level) }
    @discardableResult
    mutating func liberateHard(_ level: Int) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount,
              !hardLiberated.contains(level) else { return false }
        hardLiberated.insert(level)
        return true
    }
    /// Bestiario: se llena DESPUÉS de liberar al animal (nombre, truco,
    /// fragmento). Sin texto largo: la entrada existe si está liberado.
    func bestiaryUnlocked(_ level: Int) -> Bool { liberated.contains(level) }

    /// El 1 siempre; cada uno abre el siguiente. Los liberados se rejuegan.
    func canPlay(_ level: Int) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount else { return false }
        return level == 1 || liberated.contains(level - 1)
    }

    func isLiberated(_ level: Int) -> Bool { liberated.contains(level) }

    var allLiberated: Bool { liberated.count >= GameProgress.levelCount }

    /// Devuelve true si este fragmento era nuevo.
    @discardableResult
    mutating func liberate(_ level: Int) -> Bool {
        guard level >= 1, level <= GameProgress.levelCount,
              !liberated.contains(level) else { return false }
        liberated.insert(level)
        return true
    }
}
