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

// MARK: - Balance (TODOS los números de combate viven aquí)

enum CombatBalance {
    /// 0.6.0: Caona tiene 10 CORAZONES ROJOS, no 100 de vida. El nombre
    /// `playerMaxHP` se queda para no romper la escena: ahora vale
    /// corazones. Expulsada = 1 corazón, ataque telegrafiado = 1 corazón
    /// (también en Hard: el jefe ataca más seguido, no más fuerte).
    static let playerMaxHP = 10
    /// 0.6.0 (William): MÁXIMO 5 ESCUDOS acumulados. Cada escudo absorbe
    /// 1 golpe (1 corazón) y el escudo absorbe primero, siempre. La
    /// escena lo enseña como contador "🛡 n/5" (ver INTEGRACION-060.md).
    static let shieldMax = 5

    /// Daño base por gema cobrada, por tipo 0...4, sea de match, barrida
    /// por el rayo o explotada por el corazón de 5+. Match de 3 quieto:
    /// roja 21, azul 9, verde 9, guanín 15, amatista 12.
    static let damagePerGem = [7, 3, 3, 5, 4]
    /// 0.6.0: 1 escudo por cada 3 gemas VERDES cobradas en el escalón
    /// (la cadena multiplica antes de dividir: 3 verdes en cadena x2 =
    /// 2 escudos). 1 o 2 verdes sueltas no dan escudo: el escudo es
    /// premio del match verde, no de cada gema.
    static let greenGemsPerShield = 3
    /// 0.6.0: la verde también da "un poco" de carga de Corazón: 1 carga
    /// por cada 3 verdes (misma cuenta que el escudo).
    static let greenGemsPerHeartCharge = 3
    /// 0.6.0, CEMÍ: 40 de daño perforante por cemí cobrada (William la
    /// bajó de 60: era demasiado). No se multiplica por cadena ni por el
    /// multiplicador de amatista: es un golpe fijo de 40 que atraviesa.
    static let cemiDamage = 40
    /// 0.6.0, CEMÍ: +2 cargas de Corazón por cemí cobrada.
    static let cemiHeartCharge = 2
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

    /// 0.6.0: 1 CORAZÓN por gema expulsada (antes 4 de 100 de vida).
    /// Una roca expulsada sigue sin costar nada.
    static let expelledDamage = 1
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
    /// 0.6.0: la Mina aprieta un poco más — 6.0 s al salir (era 7.0),
    /// suelo 3.0 s (era 3.5), mismo -1 s por minuto. El récord guardado
    /// no se toca, pero una partida nueva tiene más gemas pronto: la
    /// comparabilidad exacta del récord viejo, como en la 0.4.0 y la
    /// 0.5.0, no es del todo la misma.
    static let lineStartSeconds = 6.0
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
            attackDamage: 1,
            rocksPerAttack: 2,
            rootsPerAttack: 0,
            lineInterval: 4.5,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .none,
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
            enemyHP: 270,
            attackInterval: 11.0,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 4,
            lineInterval: 4.0,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .none,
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
            enemyHP: 340,
            attackInterval: 11.0,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.5,
            bossTurnInterval: 20.0,
            bossShield: true,
            trick: .none,
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo respira dentro de la cueva."],
            freedLine: "El culebrón suelta el fragmento y duerme en la cueva, libre."
        ),
        LevelSpec(
            number: 4,
            place: "El Árbol Hueco",
            enemy: "Múcaro",
            enemyImage: "enemy4",
            backgroundImage: "bg_n4",
            enemyHP: 330,
            attackInterval: 10.0,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.5,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .darkness(interval: 25.0, duration: 4.0),
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo parpadea en la oscuridad."],
            freedLine: "El múcaro abre los ojos, libre, y la noche se aclara."
        ),
        LevelSpec(
            number: 5,
            place: "La Charca Escondida",
            enemy: "Sapo Concho",
            enemyImage: "enemy5",
            backgroundImage: "bg_n5",
            enemyHP: 260,
            attackInterval: 10.0,
            attackDamage: 1,
            rocksPerAttack: 0,
            rootsPerAttack: 0,
            lineInterval: 3.5,
            bossTurnInterval: 0,
            bossShield: false,
            trick: .mud(interval: 20.0, count: 3),
            difficulty: .normal,
            graceSeconds: CombatBalance.lineGraceSeconds,
            tutorial: ["Algo se mueve bajo el lodo."],
            freedLine: "El sapo concho se hunde en la charca, libre, sin dejar rastro."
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
    /// 0.6.0: Hard de los 5 jefes. El ataque sigue siendo 1 corazón
    /// (Hard ataca MÁS SEGUIDO, no más fuerte); las líneas bajan 1 s en
    /// los tres primeros, 0.5 s en el Múcaro (3.5 -> 3.0) y 1 s en el
    /// Sapo (3.5 -> 2.5); el truco también es más seguido (oscuridad
    /// cada 18 s en vez de 25, lodo cada 14 s en vez de 20).
    static func hardSpec(_ number: Int) -> LevelSpec? {
        guard let base = spec(number) else { return nil }
        let hardTrick: BossTrick
        switch base.trick {
        case .darkness(_, let d): hardTrick = .darkness(interval: 18.0, duration: d)
        case .mud(_, let c): hardTrick = .mud(interval: 14.0, count: c)
        case .none: hardTrick = .none
        }
        let hardLine: Double
        switch number {
        case 4: hardLine = 3.0
        case 5: hardLine = 2.5
        default: hardLine = base.lineInterval - 1.0
        }
        return LevelSpec(
            number: base.number, place: base.place, enemy: base.enemy,
            enemyImage: base.enemyImage, backgroundImage: base.backgroundImage,
            enemyHP: [1: 500, 2: 420, 3: 520, 4: 400, 5: 350][number] ?? base.enemyHP,
            attackInterval: base.attackInterval - 1.5,
            attackDamage: 1,
            rocksPerAttack: base.rocksPerAttack + 1,
            rootsPerAttack: base.rootsPerAttack + 2,
            lineInterval: hardLine,
            bossTurnInterval: base.bossTurnInterval > 0 ? 15.0 : 0,
            bossShield: base.bossShield,
            trick: hardTrick,
            difficulty: .hard,
            graceSeconds: CombatBalance.hardLineGraceSeconds,
            tutorial: base.tutorial, freedLine: base.freedLine)
    }

    /// Tiempo objetivo para las estrellas, por nivel y dificultad.
    static func starTargetSeconds(level: Int, hard: Bool) -> Double {
        hard ? [1: 120.0, 2: 150.0, 3: 180.0, 4: 210.0, 5: 240.0][level] ?? 150.0
             : [1: 60.0, 2: 90.0, 3: 120.0, 4: 150.0, 5: 180.0][level] ?? 90.0
    }
}

/// ESTRELLAS (0.5.0): 1–3 por nivel Y dificultad, según vida restante y
/// tiempo. 3 = saliste con ≥70 de vida y dentro del objetivo ×1.15;
/// 2 = ≥40 de vida y dentro del objetivo ×1.6; 1 = lo liberaste.
/// Se guardan por separado (`borikenEstrellas`, clave "nivel-dificultad").
/// 0.6.0: estrellas en CORAZONES (playerHP ahora es 0...10): 3 con
/// 7+ corazones y dentro del objetivo x1.15; 2 con 4+ y dentro de x1.6.
func starsFor(playerHP: Int, seconds: Double, level: Int, hard: Bool) -> Int {
    let target = LevelSpec.starTargetSeconds(level: level, hard: hard)
    if playerHP >= 7 && seconds <= target * 1.15 { return 3 }
    if playerHP >= 4 && seconds <= target * 1.6 { return 2 }
    return 1
}

/// DESAFÍO DIARIO (0.5.0): sin servidor, rotación por fecha. El nivel
/// rota con el día del año y la regla con el día del mes: líneas
/// rapidísimas (intervalo ×0.65), Golpes de Gravedad ×2, o ataques con
/// 1.5× de intervalo (respiro). Mismo fragmento si es tu primera vez en
/// ese nivel; si ya lo liberaste, solo estrellas diarias aparte.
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
    var ruleText: String {
        switch rule {
        case .rapidLines: return "Líneas rapidísimas hoy"
        case .doubleGravity: return "Golpes de Gravedad ×2 hoy"
        case .slowAttacks: return "La sombra ataca más despacio hoy"
        }
    }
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
                hard: fight.hard, groupSize: fight.groupSize,
                hpPerShadow: fight.hpPerShadow,
                lineInterval: fight.lineInterval * 0.65,
                attackInterval: fight.attackInterval, attackDamage: fight.attackDamage)
        case .slowAttacks:
            fight = ShadowFight(node: fight.node, segment: fight.segment,
                hard: fight.hard, groupSize: fight.groupSize,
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
    static let nodeCount = 55
    static let bossNodes = [11, 22, 33, 44, 55]
    static var spawnNodes: [Int] {
        (1...nodeCount).filter { !bossNodes.contains($0) }
    }
    static func isBossNode(_ node: Int) -> Bool { bossNodes.contains(node) }
    static func kind(_ node: Int) -> String { isBossNode(node) ? "boss" : "spawn" }
    /// Tramo 0...4: a qué jefe precede este nodo.
    static func segment(_ node: Int) -> Int {
        max(0, min(4, (node - 1) / 11))
    }
    /// Jefe de este nodo (si es jefe) o del tramo (si es spawn): 1...5.
    static func bossLevel(forNode node: Int) -> Int { segment(node) + 1 }
    static func bossNode(forLevel level: Int) -> Int? {
        guard level >= 1, level <= 5 else { return nil }
        return level * 11
    }
}

/// Una pelea contra Sombras del Quebrantador (negras/violetas, sin truco).
/// HP Normal por tramo: 60/80/100/100/100 (el tope es 100: los tramos 4 y
/// 5 aprietan por la LÍNEA, no por más vida); Hard x2. La línea baja de
/// 4.5 s a 3.5 s por tramo; en Hard, 0.5 s menos. Pelea pensada para
/// 30-45 s (ver tools/balance_060.py).
struct ShadowFight: Equatable {
    let node: Int
    let segment: Int
    let hard: Bool
    let groupSize: Int          // 1 solo, 2 en pareja, 3 en trío (Hard)
    let hpPerShadow: [Int]      // HP repartido, suma = HP total
    let lineInterval: Double
    let attackInterval: Double
    let attackDamage: Int       // 1 corazón, como todos los ataques 0.6.0

    var totalHP: Int { hpPerShadow.reduce(0, +) }

    static let hpBySegment = [60, 80, 100, 100, 100]
    static let lineBySegment = [4.5, 4.25, 4.0, 3.75, 3.5]

    /// Reparte el HP total entre las sombras, lo más parejo posible: el
    /// resto va a la primera (100 en 3 = 34/33/33).
    static func splitHP(total: Int, count: Int) -> [Int] {
        guard count > 0 else { return [] }
        let base = total / count
        let rest = total % count
        return (0..<count).map { $0 < rest ? base + 1 : base }
    }

    /// Tamaño del grupo según el azar de la escena (`roll` 0...1):
    /// Normal: pareja (2) el 35% de las veces, nunca trío. Hard: trío (3)
    /// el 30%, pareja el 35%, solo el resto. Si un trío se vuelve
    /// imposible, la perilla es el HP por sombra, NO la línea.
    static func groupSizeFor(node: Int, hard: Bool, roll: Double) -> Int {
        guard (1...AdventureLoop.nodeCount).contains(node) else { return 1 }
        if hard {
            return roll < 0.30 ? 3 : roll < 0.65 ? 2 : 1
        }
        return roll < 0.35 ? 2 : 1
    }

    static func forNode(_ node: Int, hard: Bool, groupSize: Int) -> ShadowFight {
        let seg = AdventureLoop.segment(node)
        let total = hpBySegment[seg] * (hard ? 2 : 1)
        let size = max(1, min(hard ? 3 : 2, groupSize))
        let line = lineBySegment[seg] - (hard ? 0.5 : 0)
        return ShadowFight(node: node, segment: seg, hard: hard,
            groupSize: size, hpPerShadow: splitHP(total: total, count: size),
            lineInterval: line,
            attackInterval: hard ? 10.5 : 12.0, attackDamage: 1)
    }

    /// Como `LevelSpec` para la escena (número 100+nodo).
    func asLevelSpec() -> LevelSpec {
        LevelSpec(
            number: 100 + node, place: "Aventura",
            enemy: groupSize > 1 ? "Sombras del Quebrantador" : "Sombra del Quebrantador",
            enemyImage: "quebrantador-sombra",
            backgroundImage: "bg_map",
            enemyHP: totalHP,
            attackInterval: attackInterval, attackDamage: attackDamage,
            rocksPerAttack: 0, rootsPerAttack: 0,
            lineInterval: lineInterval,
            bossTurnInterval: 0, bossShield: false,
            trick: .none,
            difficulty: hard ? .hard : .normal,
            graceSeconds: hard ? CombatBalance.hardLineGraceSeconds : CombatBalance.lineGraceSeconds,
            tutorial: ["Sombras en la oscuridad."],
            freedLine: groupSize > 1
                ? "Las sombras se deshacen en luz, libres."
                : "La sombra se deshace en luz, libre.")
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
    /// `cemiCount`: cemís cobradas en este escalón (0 o 1). Su daño es
    /// fijo (40 perforante, sin cadena ni multiplicador) y da +2 cargas.
    static func compute(clearedTypes: [Int], laneClears: Int, heartBlasts: Int,
                        chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10,
                        cemiCount: Int = 0) -> MatchEffects {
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
        if cemiCount > 0 {
            // 0.6.0, CEMÍ: 40 perforante fijo por cemí (atraviesa el
            // cristal; en Golpe de Gravedad sigue siendo perforante, no
            // se convierte en daño de gravedad ni se multiplica).
            fx.packets.append(DamagePacket(
                gemType: Board.cemiType, kind: .piercing, source: .gems,
                raw: cemiCount * CombatBalance.cemiDamage))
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
        fx.shield = (counts[2] * k) / CombatBalance.greenGemsPerShield
        fx.heal = 0
        fx.heartCharge = counts[3] * CombatBalance.chargePerGem * k
            + (counts[2] * k) / CombatBalance.greenGemsPerHeartCharge
            + cemiCount * CombatBalance.cemiHeartCharge
        fx.gravityCharge = counts[4] * CombatBalance.chargePerGem * k
        return fx
    }

    /// El camino normal de la escena: el escalón de papel, tal cual.
    static func compute(step: MatchStep, chain: Int, gravityHit: Bool,
                        gravityMultiplierTenths: Int = 10) -> MatchEffects {
        compute(clearedTypes: step.cleared.map { $0.gem.type },
                laneClears: step.laneClears, heartBlasts: step.heartBlasts,
                chain: chain, gravityHit: gravityHit,
                gravityMultiplierTenths: gravityMultiplierTenths,
                cemiCount: step.cemiCleared)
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

/// 0.6.0, SOMBRAS EN GRUPO: el HP total va repartido entre las sombras.
/// El daño pega a la primera sombra viva; el exceso de UN paquete no se
/// derrama a la siguiente (cada paquete se cobra contra una sola sombra,
/// como cada paquete se cobraba contra una sola barra). Cuando una sombra
/// cae, el daño siguiente va a la siguiente. `total` es lo que la escena
/// enseña como barra del grupo.
struct ShadowGroup: Equatable {
    var hp: [Int]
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
    var shield = 0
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

    init(spec: LevelSpec) {
        enemyHP = spec.enemyHP
        enemyMaxHP = spec.enemyHP
        bossShield = spec.bossShield
        shadowGroup = nil
    }

    /// Pelea de sombras: el HP enemigo es el total del grupo.
    init(shadow: ShadowFight) {
        enemyHP = shadow.totalHP
        enemyMaxHP = shadow.totalHP
        bossShield = false
        shadowGroup = ShadowGroup(hp: shadow.hpPerShadow)
    }

    /// 0.6.0: al GANAR un nivel se restauran los 10 corazones (la
    /// escena crea un `CombatState` nuevo por pelea, así que ya empieza
    /// en 10; esto existe para el camino que reusa el estado y para que
    /// la regla tenga un sitio con nombre en la lógica).
    mutating func restoreFullHearts() {
        playerHP = CombatBalance.playerMaxHP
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
    /// 0.6.0: ahora hay 5 jefes (Juey, Guabá, Culebrón, Múcaro, Sapo).
    static let levelCount = 5
    static let nodeCount = AdventureLoop.nodeCount
    /// Jefes liberados 1...5 (clave vieja `borikenLiberados`, intacta).
    var liberated: Set<Int> = []
    /// Hard completado por jefe (clave vieja `borikenHardLiberados`).
    var hardLiberated: Set<Int> = []
    /// Estrellas por "nivel-dificultad" ("1-normal"..."5-hard") Y por
    /// nodo ("n12-normal"...), 1...3. Clave `borikenEstrellas`; el mejor
    /// resultado manda. Las claves de nodo llevan la "n" para no chocar
    /// con las de jefe (el nodo 1 es un spawn, el jefe 1 es el Juey).
    var stars: [String: Int] = [:]
    /// Días (yyyy-MM-dd) con el desafío diario completado.
    var dailyDone: Set<String> = []
    /// 0.6.0, claves NUEVAS: nodos liberados en Normal (`borikenNodos`)
    /// y en Hard (`borikenNodosHard`), 1...55.
    var nodesLiberated: Set<Int> = []
    var nodesHardLiberated: Set<Int> = []
    /// 0.6.0, clave NUEVA `borikenSombras`: sombras individuales
    /// liberadas, 0...50 (una pareja suma 2, un trío suma 3).
    var shadowsLiberated: Int = 0

    init(liberated: Set<Int> = [], hardLiberated: Set<Int> = [],
         stars: [String: Int] = [:], dailyDone: Set<String> = [],
         nodesLiberated: Set<Int> = [], nodesHardLiberated: Set<Int> = [],
         shadowsLiberated: Int = 0) {
        // Solo niveles/nodos que existen: un UserDefaults viejo o tocado
        // a mano no puede desbloquear un nivel 7 ni un nodo 99.
        self.liberated = liberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.hardLiberated = hardLiberated.filter { $0 >= 1 && $0 <= GameProgress.levelCount }
        self.stars = stars.filter { $0.value >= 1 && $0.value <= 3 }
        self.dailyDone = dailyDone
        self.nodesLiberated = nodesLiberated.filter { $0 >= 1 && $0 <= GameProgress.nodeCount }
        self.nodesHardLiberated = nodesHardLiberated.filter { $0 >= 1 && $0 <= GameProgress.nodeCount }
        self.shadowsLiberated = max(0, min(50, shadowsLiberated))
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
    /// Hard se desbloquea SOLO al completar ESE jefe en Normal.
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
        guard bestiaryUnlocked(level), let spec = LevelSpec.spec(level) else { return nil }
        let imgs = BestiaryEntry.images(for: level)
        return BestiaryEntry(level: level, name: spec.enemy,
            trickLine: BestiaryEntry.trickLine(for: level),
            fragmentLine: "Fragmento \(level) de 5",
            nextHint: BestiaryEntry.nextHint(after: level),
            corruptImage: imgs.corrupt, healthyImage: imgs.healthy,
            infoLine: BestiaryEntry.infoLine(for: level))
    }

    /// El jefe 1 siempre; cada uno abre el siguiente. Los liberados se
    /// rejuegan. (Camino directo por jefe; el mapa usa `canPlayNode`.)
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

    // MARK: - Nodos 0.6.0

    /// El nodo 1 siempre; cada nodo abre el siguiente. Los liberados se
    /// rejuegan, en Normal y en Hard por separado.
    func canPlayNode(_ node: Int) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount else { return false }
        return node == 1 || nodesLiberated.contains(node - 1)
    }
    func isNodeLiberated(_ node: Int) -> Bool { nodesLiberated.contains(node) }
    /// Hard por nodo: SOLO si ese nodo ya se completó en Normal.
    func canPlayHardNode(_ node: Int) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount else { return false }
        return nodesLiberated.contains(node)
    }
    func isNodeHardLiberated(_ node: Int) -> Bool { nodesHardLiberated.contains(node) }
    /// Libera un nodo; si es nodo jefe, libera también al jefe (fragmento
    /// + Bestiario) en el camino viejo, para que nada de la 0.5.0 se quede
    /// a medias. Devuelve true si el nodo era nuevo.
    @discardableResult
    mutating func liberateNode(_ node: Int) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount,
              !nodesLiberated.contains(node) else { return false }
        nodesLiberated.insert(node)
        if AdventureLoop.isBossNode(node) {
            liberated.insert(AdventureLoop.bossLevel(forNode: node))
        }
        return true
    }
    @discardableResult
    mutating func liberateHardNode(_ node: Int) -> Bool {
        guard node >= 1, node <= GameProgress.nodeCount,
              !nodesHardLiberated.contains(node) else { return false }
        nodesHardLiberated.insert(node)
        if AdventureLoop.isBossNode(node) {
            hardLiberated.insert(AdventureLoop.bossLevel(forNode: node))
        }
        return true
    }
    static func nodeStarKey(node: Int, hard: Bool) -> String {
        "n\(node)-\(hard ? "hard" : "normal")"
    }
    func nodeStarsFor(_ node: Int, hard: Bool) -> Int {
        stars[GameProgress.nodeStarKey(node: node, hard: hard)] ?? 0
    }
    mutating func recordNodeStars(node: Int, hard: Bool, stars newStars: Int) {
        let key = GameProgress.nodeStarKey(node: node, hard: hard)
        stars[key] = max(stars[key] ?? 0, min(3, max(1, newStars)))
    }
    /// Suma sombras individuales liberadas (pareja = 2, trío = 3), con
    /// tope 50. Devuelve el total nuevo.
    @discardableResult
    mutating func addShadowsLiberated(_ count: Int) -> Int {
        shadowsLiberated = max(0, min(50, shadowsLiberated + max(0, count)))
        return shadowsLiberated
    }
    /// Contador del mapa: "Sombras liberadas: X/50".
    var shadowsFreedText: String { "Sombras liberadas: \(shadowsLiberated)/50" }
    var allNodesLiberated: Bool { nodesLiberated.count >= GameProgress.nodeCount }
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
        case 2: return ("bestiario-guaba", "guaba-sana")
        case 3: return ("bestiario-culebron", "culebron-sano")
        case 4: return ("bestiario-mucaro", "mucaro-sano")
        default: return ("bestiario-sapo", "sapo-sano")
        }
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
    static let stars = "borikenEstrellas"
    static let daily = "borikenDaily"
    static let nodes = "borikenNodos"
    static let nodesHard = "borikenNodosHard"
    static let shadows = "borikenSombras"
    static let minaRecord = "record"
    static let minaRecordChain = "recordCadena"
    static let sound = "sonido"
    static let haptics = "vibracion"
    static let sensitivity = "sensibilidadAlta"
    static let developerUnlocked = "borikenDevUnlocked"

    /// Borrado NORMAL (Ajustes, el de siempre): progreso de Aventura,
    /// Hard, estrellas, diario y nodos/sombras. El récord de la Mina SE
    /// QUEDA (decisión 0.5.0, intacta) y los ajustes también.
    static let normalWipeKeys = [liberated, hardLiberated, stars, daily,
                                 nodes, nodesHard, shadows]
    /// Borrado de DESARROLLADOR: TODO, incluido el récord de la Mina y
    /// los ajustes, y el propio desbloqueo de desarrollador (empezar de
    /// cero es de cero: al volver al intro, la sección Desarrollador
    /// vuelve a estar bloqueada).
    static let allKeys = [liberated, hardLiberated, stars, daily,
                          nodes, nodesHard, shadows,
                          minaRecord, minaRecordChain,
                          sound, haptics, sensitivity, developerUnlocked]
}

// MARK: - Desarrollador (0.6.0, Ajustes)

/// Opción Desarrollador en Ajustes. Se desbloquea tecleando el código en
/// Ajustes (la escena recoge los dígitos que se teclean y llama a
/// `enterDigit`; aquí no hay UI, solo la regla). El código NO aparece en
/// ningún texto visible del juego ni en el README: solo existe en este
/// archivo, su espejo y sus pruebas. Al desbloquear, la escena guarda
/// `borikenDevUnlocked = true` y muestra la sección; al borrar todo, esa
/// clave también se borra y vuelve a bloquearse.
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

/// Borrado total de desarrollador: confirmación DOBLE con este texto
/// exacto (la escena lo enseña dos veces: primero arma, luego confirma)
/// y al confirmar borra `GameKeys.allKeys` y vuelve al intro.
enum DeveloperWipe {
    static let confirmationText =
        "¿Seguro? Se borra todo: niveles, estrellas, fragmentos, Bestiario y récord de Mina Libre"
    static let keysToDelete = GameKeys.allKeys
}
