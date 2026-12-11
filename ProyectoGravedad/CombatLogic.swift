import Foundation

// Borikén: El Corazón Roto — lógica pura de combate (beta 0.2.0).
// Sin SpriteKit ni UIKit: números, efectos y progreso, probables fuera del
// juego. Espejo en Python: tools/combat_logic_mirror.py (si cambias un
// número aquí, cámbialo también allí y corre tools/test_logic.py).
//
// LA HISTORIA, LO MÍNIMO Y SIN APRESURAR (regla de William): el corazón de
// cuarzo de la isla se partió y los fragmentos tienen a los animales
// poseídos. No se mata a nadie: ganar un nivel es LIBERAR al animal y
// recoger su fragmento. Sin protagonista con nombre en esta beta.
//
// COLORES (los mismos 5 tipos del tablero, por color Y forma):
//   0 hematita roja    -> daño
//   1 crisocola azul   -> escudo
//   2 serpentinita verde -> cura
//   3 guanín dorado    -> carga del Corazón (golpe grande + limpia)
//   4 amatista violeta -> carga de Gravedad (próximo Golpe de Gravedad x2)

// MARK: - Balance (TODOS los números de combate viven aquí)

enum CombatBalance {
    static let playerMaxHP = 100
    static let shieldMax = 40

    static let damagePerRedGem = 6        // match de 3 rojas = 18
    static let shieldPerBlueGem = 4       // 3 azules = 12 de escudo
    static let healPerGreenGem = 3        // 3 verdes = 9 de vida
    static let chargePerGem = 1           // doradas y violetas, 1 por gema

    /// GOLPE DE GRAVEDAD: daño extra por CADA gema cobrada (del color que
    /// sea) en la cascada inmediata tras un cambio de gravedad. Definición
    /// precisa en `MatchEffects` de abajo.
    static let gravityHitPerGem = 4       // 3 gemas cualesquiera = +12

    static let heartCost = 9              // 3 matches dorados, o cadenas
    static let heartDamage = 42           // atraviesa el cristal del jefe
    static let gravityPowerCost = 8
    static let gravityPowerShield = 10    // escudo inmediato al activarla
    static let gravityChargedMultiplier = 2

    static let expelledDamage = 6         // por gema expulsada en combate

    static let maxRocks = 6
    static let maxRooted = 8
    static let minFreeGems = 8            // la guabá nunca deja el tablero muerto

    /// Escudo de cristal del culebrón: el daño normal entra al 40%
    /// (redondeando hacia arriba, mínimo 1: reducido, nunca cero), el
    /// Golpe de Gravedad pega DOBLE y el Corazón lo atraviesa entero.
    /// El nivel 3 pide virar el teléfono, pero se gana sin perfección.
    static let bossNormalPercent = 40
    static let bossGravityMultiplier = 2

    /// Aviso antes de cada ataque enemigo (el retrato pulsa, suena y la
    /// barra se pone roja) y antes del viraje forzado del culebrón.
    static let telegraphSeconds = 2.5
    static let bossTurnWarningSeconds = 3.0
    /// Cuánto dura el viraje del culebrón antes de que la gravedad vuelva
    /// sola a la de verdad (ver la nota de diseño en GameSceneCombat).
    static let bossTurnWindowSeconds = 6.0
}

enum DamageKind: Equatable {
    case normal     // rojas de un swap o una línea
    case gravity    // todo el daño de un Golpe de Gravedad
    case heart      // el poder del Corazón
}

/// Cuánto daño entra de verdad según de dónde viene y si hay cristal.
func damageTaken(_ raw: Int, kind: DamageKind, bossShield: Bool) -> Int {
    guard raw > 0 else { return 0 }
    guard bossShield else { return raw }
    switch kind {
    case .normal:
        // Techo entero de raw * 40 / 100, mínimo 1.
        return max(1, (raw * CombatBalance.bossNormalPercent + 99) / 100)
    case .gravity:
        return raw * CombatBalance.bossGravityMultiplier
    case .heart:
        return raw
    }
}

// MARK: - Niveles
//
// De dónde salen los HP: simulación con un bot que ve TODOS los swaps y
// giros posibles (mejor que cualquier humano) sobre los espejos de tools/.
// Con 110/150/220 ganaba en 60-85 s casi sin perder vida: demasiado corto
// hasta para aprender. 150/200/280 le da ~1.5-2 min óptimos, que en manos
// humanas —virando un teléfono de verdad— es una pelea de 2-3 min, y el
// daño enemigo (8/10/12) muerde si se ignoran azules y verdes sin matar
// por un error. William es el playtester: estos números se mueven aquí.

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
    let tutorial: [String]
    let freedLine: String      // al liberarlo: una línea, sin novela

    static let all: [LevelSpec] = [
        LevelSpec(
            number: 1,
            place: "La Vereda Mojada",
            enemy: "Juey Enredado",
            enemyImage: "enemy1",
            backgroundImage: "bg_n1",
            enemyHP: 150,
            attackInterval: 12.0,
            attackDamage: 8,
            rocksPerAttack: 2,
            rootsPerAttack: 0,
            lineInterval: 10.0,
            bossTurnInterval: 0,
            bossShield: false,
            tutorial: [
                "Rojas pegan · azules protegen · verdes curan.",
                "El juey tira rocas: rómpelas con un match pegado.",
            ],
            freedLine: "El juey se sacude el cristal y se va de lado, libre."
        ),
        LevelSpec(
            number: 2,
            place: "Las Raíces de la Ceiba",
            enemy: "Guabá de las Raíces",
            enemyImage: "enemy2",
            backgroundImage: "bg_n2",
            enemyHP: 200,
            attackInterval: 11.0,
            attackDamage: 10,
            rocksPerAttack: 0,
            rootsPerAttack: 4,
            lineInterval: 9.5,
            bossTurnInterval: 0,
            bossShield: false,
            tutorial: [
                "La guabá enreda gemas en raíces: el dedo no las mueve.",
                "Vira el teléfono y las raíces se sueltan todas.",
            ],
            freedLine: "La guabá se pierde entre las raíces de la ceiba, libre."
        ),
        LevelSpec(
            number: 3,
            place: "La Boca de la Cueva",
            enemy: "El Culebrón",
            enemyImage: "enemy3",
            backgroundImage: "bg_n3",
            enemyHP: 280,
            attackInterval: 11.0,
            attackDamage: 12,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 9.0,
            bossTurnInterval: 20.0,
            bossShield: true,
            tutorial: [
                "El cristal casi no siente los golpes normales.",
                "Vira el teléfono: el Golpe de Gravedad pega doble.",
            ],
            freedLine: "El culebrón suelta el fragmento y duerme en la cueva, libre."
        ),
    ]

    static func spec(_ number: Int) -> LevelSpec? {
        all.first { $0.number == number }
    }
}

// MARK: - Efectos de un escalón de match

/// Lo que produce UN escalón de la cascada (una limpieza), antes de topes.
///
/// GOLPE DE GRAVEDAD, definición precisa y única: cuentan los matches de
/// la cascada INMEDIATA tras un cambio de gravedad efectivo — el giro del
/// sensor, los botones ↺ ↻, el viraje forzado del culebrón Y la vuelta de
/// la gravedad a su sitio cuando su viraje se acaba —, todos los escalones
/// de esa cascada hasta que el tablero se asienta. No cuentan los matches
/// de un swap (aunque las gemas caigan después), ni los que trae una línea
/// nueva, ni los que deje la limpieza de un poder. La escena pasa
/// `gravityHit: true` solo en esa cascada; aquí solo se hace la cuenta.
///
/// En un Golpe de Gravedad TODO el daño del escalón (rojas + el extra por
/// gema de cualquier color) es daño de gravedad: contra el cristal del
/// culebrón pega doble entero, no solo el extra. Simple de leer en
/// pantalla: un número grande, no dos.
///
/// SIN GEMA ESPECIAL DE 4+ EN ESTA BETA (recorte honesto): una pieza nueva
/// con su arte, su swap y su explosión arriesgaba la beta entera. En su
/// sitio, bonus claro y dicho en el tutorial de números: de la cuarta gema
/// del mismo color en un escalón, cada gema extra vale DOBLE (4 rojas =
/// 5 gemas de daño = 30; 5 rojas = 7 = 42). Cadenas: el escalón x2 vale
/// doble entero, el x3 triple — daño, escudo, cura y cargas.
struct MatchEffects: Equatable {
    var damage = 0
    var damageKind: DamageKind = .normal
    var shield = 0
    var heal = 0
    var heartCharge = 0
    var gravityCharge = 0
    var gems = 0

    static func units(_ count: Int) -> Int {
        // 3 -> 3, 4 -> 5, 5 -> 7, 6 -> 9: la extra vale doble.
        count + max(0, count - 3)
    }

    /// `countsByType`: gemas cobradas del escalón por tipo 0...4.
    /// `chain`: 1 el primer escalón, 2 el que provoca la caída, etc.
    /// `gravityCharged`: la Gravedad Cargada (poder violeta) duplica el
    /// DAÑO del Golpe; escudo, cura y cargas se quedan como están.
    static func compute(countsByType: [Int: Int], chain: Int,
                        gravityHit: Bool, gravityCharged: Bool) -> MatchEffects {
        let k = max(1, chain)
        var fx = MatchEffects()
        fx.gems = countsByType.values.reduce(0, +)
        fx.damage = units(countsByType[0] ?? 0) * CombatBalance.damagePerRedGem * k
        fx.shield = units(countsByType[1] ?? 0) * CombatBalance.shieldPerBlueGem * k
        fx.heal = units(countsByType[2] ?? 0) * CombatBalance.healPerGreenGem * k
        fx.heartCharge = units(countsByType[3] ?? 0) * CombatBalance.chargePerGem * k
        fx.gravityCharge = units(countsByType[4] ?? 0) * CombatBalance.chargePerGem * k
        if gravityHit && fx.gems > 0 {
            fx.damage += fx.gems * CombatBalance.gravityHitPerGem * k
            fx.damageKind = .gravity
            if gravityCharged {
                fx.damage *= CombatBalance.gravityChargedMultiplier
            }
        }
        return fx
    }
}

// MARK: - Estado de un combate

/// Lo que de verdad entró tras topes y cristal, para los números flotantes:
/// nunca se anuncia una cura que el tope se comió.
struct AppliedEffects: Equatable {
    var damageDealt = 0
    var damageKind: DamageKind = .normal
    var shieldGained = 0
    var healed = 0
    var heartChargeGained = 0
    var gravityChargeGained = 0
}

struct CombatState {
    var playerHP = CombatBalance.playerMaxHP
    var shield = 0
    var enemyHP: Int
    let enemyMaxHP: Int
    let bossShield: Bool
    var heartCharge = 0
    var gravityCharge = 0
    /// Poder violeta encendido: el próximo Golpe de Gravedad que cobre
    /// algo pega doble y lo consume. Girar sin cobrar no lo gasta.
    var gravityCharged = false

    init(spec: LevelSpec) {
        enemyHP = spec.enemyHP
        enemyMaxHP = spec.enemyHP
        bossShield = spec.bossShield
    }

    var enemyLiberated: Bool { enemyHP <= 0 }
    var playerDown: Bool { playerHP <= 0 }
    var heartReady: Bool { heartCharge >= CombatBalance.heartCost }
    var gravityPowerReady: Bool {
        gravityCharge >= CombatBalance.gravityPowerCost && !gravityCharged
    }

    @discardableResult
    mutating func apply(_ fx: MatchEffects) -> AppliedEffects {
        var done = AppliedEffects()
        done.damageKind = fx.damageKind
        done.damageDealt = hurtEnemy(fx.damage, kind: fx.damageKind)

        let shieldBefore = shield
        shield = min(CombatBalance.shieldMax, shield + max(0, fx.shield))
        done.shieldGained = shield - shieldBefore

        let hpBefore = playerHP
        playerHP = min(CombatBalance.playerMaxHP, playerHP + max(0, fx.heal))
        done.healed = playerHP - hpBefore

        let heartBefore = heartCharge
        heartCharge = min(CombatBalance.heartCost, heartCharge + max(0, fx.heartCharge))
        done.heartChargeGained = heartCharge - heartBefore

        let gravityBefore = gravityCharge
        gravityCharge = min(CombatBalance.gravityPowerCost,
                            gravityCharge + max(0, fx.gravityCharge))
        done.gravityChargeGained = gravityCharge - gravityBefore
        return done
    }

    /// Daño al animal poseído (al fragmento, en la ficción). Devuelve lo
    /// que entró tras el cristal, sin pasarse de la vida que quedaba.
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

    /// Poder dorado, el Corazón: golpe grande que atraviesa el cristal.
    /// La limpieza de rocas y raíces la hace la escena sobre el tablero;
    /// aquí solo se cobra la carga y se pega. `nil` si no estaba listo.
    mutating func useHeart() -> Int? {
        guard heartReady else { return nil }
        heartCharge = 0
        return hurtEnemy(CombatBalance.heartDamage, kind: .heart)
    }

    /// Poder violeta, Gravedad Cargada: escudo ya y el próximo Golpe de
    /// Gravedad que cobre pega doble. No se puede re-encender encima.
    @discardableResult
    mutating func useGravityPower() -> Bool {
        guard gravityPowerReady else { return false }
        gravityCharge = 0
        gravityCharged = true
        shield = min(CombatBalance.shieldMax, shield + CombatBalance.gravityPowerShield)
        return true
    }
}

// MARK: - Progreso (3 niveles, desbloqueo secuencial)

struct GameProgress: Equatable {
    static let levelCount = 3
    var liberated: Set<Int> = []

    init(liberated: Set<Int> = []) {
        // Solo niveles que existen: un UserDefaults viejo o tocado a mano
        // no puede desbloquear un nivel 7 que no hay.
        self.liberated = liberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
    }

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
