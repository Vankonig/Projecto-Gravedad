import Foundation

// Borikén: El Corazón Roto — lógica pura del tablero.
// (Nació como Proyecto Gravedad; la beta 0.2.0 le suma rocas y raíces de
// combate sin tocar la mecánica que William ya probó y le encantó.)
// Sin SpriteKit ni UIKit a propósito: esta es la parte que tiene que ser
// correcta sí o sí, y así se puede probar fuera del juego.
// Espejo de pruebas en Python: tools/board_logic_mirror.py
// (si cambias algo aquí, cámbialo también allí y corre tools/test_logic.py).
//
// Coordenadas DEL APARATO, no del jugador:
//   x: 0...5 de izquierda a derecha del teléfono (portrait)
//   y: 0...7 de abajo a arriba del teléfono
// El tablero está fijo al aparato; lo único que cambia al virar el teléfono
// es la dirección de la gravedad dentro de estas coordenadas.

struct Pos: Hashable, Equatable {
    let x: Int
    let y: Int
}

struct Gem: Equatable {
    let id: Int      // único por pieza, para animar el nodo correcto
    let type: Int    // 0...4 en gemas; 5 = cemí (0.6.0); 6 = sol (0.7.0); -1 en rocas
    var isRock = false
}

/// Por qué un intercambio no se puede, para que la escena dé el feedback
/// correcto (no es lo mismo empujar contra la gravedad que tirar de una
/// gema enredada en raíces).
enum SwapBlock: Equatable {
    case geometry   // eje de la gravedad o fuera del tablero
    case rock       // las rocas no se intercambian
    case roots      // una gema enredada no se mueve con el dedo
    case mud        // 0.6.0 (sapo concho): una gema embarrada no se mueve
}

/// Resultado de meter una línea: las gemas que entraron y las piezas que
/// salieron expulsadas por el borde contrario. En Mina Libre cada gema
/// expulsada cuesta un corazón; en combate hace daño (el escudo absorbe
/// primero). Una ROCA expulsada no cuesta nada en ningún modo.
struct LineResult {
    let newIDs: [Int]
    let expelled: [(pos: Pos, gem: Gem)]
    /// Cemís que se fueron CON esta línea sin romperse (0.6.0: no
    /// farmeable; salir con la línea no cuesta corazón, a diferencia de
    /// una gema expulsada por desborde).
    let cemiRemoved: [Int]
    /// 0.7.0, SOL: igual que la cemí — soles que se fueron con esta
    /// línea sin romperse (no farmeable, no cuesta corazón).
    let sunRemoved: [Int]

    init(newIDs: [Int], expelled: [(pos: Pos, gem: Gem)], cemiRemoved: [Int] = [],
         sunRemoved: [Int] = []) {
        self.newIDs = newIDs
        self.expelled = expelled
        self.cemiRemoved = cemiRemoved
        self.sunRemoved = sunRemoved
    }
}

// MARK: - 0.4.0: formas reales y especiales automáticos
//
// William jugó la 0.3.0 y pidió no presionar botones para pegar. Aquí
// vive la mitad de tablero de esa respuesta: la FORMA del match manda y
// el especial se dispara solo en el mismo escalón, sin gema guardada que
// haya que tocar después. Las reglas exactas están en `findMatchStep`.

/// Racha maximal de 3+ del mismo tipo en un solo eje: una de 5 es UNA
/// racha de 5, nunca un 3+2. `cells` va ordenada a lo largo del eje,
/// desde x/y menor.
struct MatchRun: Equatable {
    let type: Int
    let cells: [Pos]
    let isHorizontal: Bool
}

enum MatchSpecialKind: String, Equatable {
    case laneClear    // rayo: línea de 4 o cruce T/L
    case heartBlast   // corazón: línea de 5+, explota solo
}

/// Un especial ya decidido. `affected` es la lane entera o el 3x3
/// recortado al tablero, haya lo que haya dentro: eso es lo que la
/// escena dibuja (rayo, onda), sin tener que recalcular nada.
struct MatchSpecial: Equatable {
    let kind: MatchSpecialKind
    let type: Int
    let anchor: Pos
    let affected: Set<Pos>
    let longestRun: Int
    let isIntersection: Bool   // T/L/cruz: dos rachas que comparten celda
}

/// Por qué se cobró una gema. Una gema se cobra UNA vez: si dos
/// especiales se solapan, `matched` manda sobre `blasted` y `blasted`
/// sobre `swept`.
enum ClearedSource: Equatable {
    case matched, swept, blasted
}

struct ClearedGem: Equatable {
    let pos: Pos
    let gem: Gem
    let source: ClearedSource
}

/// Un escalón completo resuelto EN PAPEL: `findMatchStep` no toca el
/// tablero. La escena cobra los efectos (CombatLogic), anima `cleared`,
/// `specials` y `rocksBroken`, y solo entonces llama `applyMatchStep`
/// y `settle`. Las gemas barridas o explotadas no disparan formas
/// nuevas en este escalón — cero recursión —; si la caída deja otra
/// forma, es el escalón siguiente de la cadena, como siempre.
struct MatchStep {
    let runs: [MatchRun]
    let matched: Set<Pos>
    let specials: [MatchSpecial]
    let cleared: [ClearedGem]                  // orden (y, x), sin repetidas
    let rocksBroken: [(pos: Pos, gem: Gem)]    // orden (y, x)
    /// 0.6.0, CEMÍ: cuántas cemís se cobraron en este escalón (0 o 1,
    /// nunca más: hay como mucho una en el tablero).
    let cemiCleared: Int
    /// Raíces y lodo que la cemí suelta EN SU LANE (gemas que se quedan,
    /// solo se liberan). Vacío si no se cobró ninguna cemí.
    let cemiLaneRoots: Set<Int>
    let cemiLaneMud: Set<Int>
    /// 0.7.0, SOL: cuántos soles se cobraron en este escalón (0 o 1,
    /// nunca más: hay como mucho uno en el tablero, y nunca con cemí).
    /// El sol limpia TODO el lodo del tablero (ver `applyMatchStep`) y
    /// TODA la oscuridad (la escena resetea el truco al ver `sunCleared`
    /// en el `MatchEffects`); no rompe rocas ni suelta raíces.
    let sunCleared: Int
    /// 1.0.0 b30: relojes de piedra cobrados (solo Contra el
    /// Reloj; cada uno añade tiempo en la escena).
    var clockCleared: Int = 0

    var isEmpty: Bool { matched.isEmpty }
    var clearedPositions: Set<Pos> { Set(cleared.map { $0.pos }) }
    var laneClears: Int { specials.filter { $0.kind == .laneClear }.count }
    var heartBlasts: Int { specials.filter { $0.kind == .heartBlast }.count }
}

/// Un swap legal que produce match (ver `findHint`).
struct SwapHint: Equatable {
    let a: Pos
    let b: Pos
    let matchedCount: Int
    let clearedCount: Int
    let specialCount: Int
}

// Orden en sentido horario EN PANTALLA: un vector que apunta hacia abajo,
// al girar en sentido horario, pasa a apuntar a la izquierda (como la aguja
// de un reloj que va de las 6 a las 9... en realidad de las 6 hacia las 7, 8, 9).
enum Gravity: Int, CaseIterable {
    case down = 0
    case left = 1
    case up = 2
    case right = 3

    var dx: Int {
        switch self {
        case .down, .up: return 0
        case .left: return -1
        case .right: return 1
        }
    }

    var dy: Int {
        switch self {
        case .left, .right: return 0
        case .down: return -1
        case .up: return 1
        }
    }

    var isVertical: Bool { self == .down || self == .up }

    /// Gira la gravedad `turns` cuartos de vuelta en sentido horario en
    /// pantalla (negativo = antihorario). Lo usa el offset manual de los
    /// botones ↺ ↻, que se suma a la orientación física del sensor.
    func rotated(by turns: Int) -> Gravity {
        let n = ((rawValue + turns) % 4 + 4) % 4
        return Gravity(rawValue: n) ?? .down
    }
}

final class Board {
    static let cols = 6
    static let rows = 8
    static let gemTypes = 5
    /// 0.6.0, CEMÍ: tipo 5, piedra de tres puntas. NO sale en las líneas
    /// (randomLineTypes es 0..<5); solo la siembra la escena con
    /// `spawnCemi`, con sus límites por pelea.
    static let cemiType = 5
    static let maxCemiOnBoard = 1
    /// 0.7.0, SOL (Piedra del Sol taíno, tipo 6): disco con rayos
    /// triangulares, dorado/naranja, SIN cara. NO sale en las líneas
    /// (randomLineTypes es 0..<5); solo la siembra la escena con
    /// `spawnSun`, con sus límites por pelea. 0.9.5: puede coexistir
    /// con la Cemí (máx. 1 de cada una) y persiste entre líneas.
    static let sunType = 6
    static let maxSunOnBoard = 1
    /// 1.0.0 b30, RELOJ DE PIEDRA: tipo 7, EXCLUSIVO de Contra
    /// el Reloj. 1.0.3: comodín otra vez — se destruye con
    /// cualquier gema (pareja + reloj) y añade tiempo. Salida x3:
    /// hasta 3 relojes entran en la misma línea (máx. 3 tablero).
    static let clockType = 7
    static let maxClockOnBoard = 3
    static let clockSpawnChance = 0.80
    static let clockBonusSeconds = 15.0  // 1.0.5: +15 s por reloj destruido (William)
    static let maxMuddied = 8
    static let minFreeGemsMud = 8

    private(set) var cells: [Gem?]
    private(set) var nextID = 1
    /// Ids de gemas enredadas en raíces (guabá, nivel 2). Las raíces van
    /// CON la gema si cae o la empuja una línea — no la clavan a la celda,
    /// porque clavar piezas partiría las lanes y la línea nueva dejaría
    /// de tener una regla limpia — pero el dedo no la puede intercambiar.
    /// Se sueltan todas al cambiar la gravedad (ver onGravityChanged).
    private(set) var rootedIDs: Set<Int> = []
    /// 0.6.0 (sapo concho): ids de gemas embarradas de lodo. Como las
    /// raíces, van CON la gema si cae y el dedo no las mueve; se sueltan
    /// con un match adyacente o al cambiar la gravedad.
    private(set) var muddyIDs: Set<Int> = []
    /// 0.6.0, CEMÍ: cuántas cemís se han sembrado en ESTA pelea y si es
    /// pelea de jefe (límite 1 por pelea en spawns, 2 en bosses).
    private(set) var cemiSpawnedThisFight = 0
    private(set) var cemiIsBossFight = false
    /// 0.7.0, SOL: lo mismo para el sol (límite 1 por pelea en spawns,
    /// 2 en bosses). Cemí y sol NUNCA coinciden en el tablero: las dos
    /// siembras se niegan si la otra especial está presente.
    private(set) var sunSpawnedThisFight = 0
    private(set) var sunIsBossFight = false

    init() {
        cells = Array(repeating: nil, count: Board.cols * Board.rows)
    }

    // MARK: - Acceso básico

    func inBounds(_ p: Pos) -> Bool {
        p.x >= 0 && p.x < Board.cols && p.y >= 0 && p.y < Board.rows
    }

    private func index(_ p: Pos) -> Int { p.y * Board.cols + p.x }

    func gem(at p: Pos) -> Gem? {
        guard inBounds(p) else { return nil }
        return cells[index(p)]
    }

    func set(_ gem: Gem?, at p: Pos) {
        guard inBounds(p) else { return }
        cells[index(p)] = gem
    }

    func makeGem(type: Int) -> Gem {
        let g = Gem(id: nextID, type: type)
        nextID += 1
        return g
    }

    var allGems: [(pos: Pos, gem: Gem)] {
        var out: [(Pos, Gem)] = []
        for y in 0..<Board.rows {
            for x in 0..<Board.cols {
                let p = Pos(x: x, y: y)
                if let g = gem(at: p) { out.append((p, g)) }
            }
        }
        return out
    }

    var gemCount: Int { cells.compactMap { $0 }.count }

    var rockCount: Int { cells.compactMap { $0 }.filter { $0.isRock }.count }

    var cemiCount: Int { cells.compactMap { $0 }.filter { $0.type == Board.cemiType }.count }

    /// Cuántos soles hay en el tablero (0 o 1; 0.9.5: con Cemí o sin ella).
    var sunCount: Int { cells.compactMap { $0 }.filter { $0.type == Board.sunType }.count }

    var clockCount: Int { cells.compactMap { $0 }.filter { $0.type == Board.clockType }.count }

    /// Hay alguna especial en el tablero (0.9.5: pueden coexistir).
    var specialOnBoard: Bool { cemiCount > 0 || sunCount > 0 }

    func isMuddy(_ id: Int) -> Bool { muddyIDs.contains(id) }

    /// Empieza una pelea: a cero el contador de cemís Y de soles de la
    /// pelea y el tipo de pelea (manda el límite 1/2). La escena lo llama
    /// en `startCombat`, después de sembrar el tablero.
    func beginFight(isBoss: Bool) {
        cemiSpawnedThisFight = 0
        cemiIsBossFight = isBoss
        sunSpawnedThisFight = 0
        sunIsBossFight = isBoss
    }

    /// Límite de cemís sembradas en esta pelea: 1 en spawns, 2 en bosses.
    var cemiSpawnLimitThisFight: Int { cemiIsBossFight ? 2 : 1 }

    /// 0.7.0, SOL: límite de soles sembrados en esta pelea: 1 en spawns,
    /// 2 en bosses (igual que la cemí; rara y limitada, no farmeable).
    var sunSpawnLimitThisFight: Int { sunIsBossFight ? 2 : 1 }

    /// Siembra UNA cemí en la lane pedida (primera celda libre desde el
    /// borde de la gravedad, como una roca), o `nil` si no se puede:
    /// nunca en la primera línea, nunca si ya hay una en el tablero,
    /// nunca si se acabó el cupo de la pelea, nunca si la lane está llena.
    /// La escena elige la lane al azar; aquí solo mandan los topes.
    func spawnCemi(gravity: Gravity, laneIndex: Int, firstLine: Bool) -> (pos: Pos, gem: Gem)? {
        guard !firstLine,
              cemiCount < Board.maxCemiOnBoard,
              cemiSpawnedThisFight < cemiSpawnLimitThisFight
        else { return nil }  // 0.9.5: puede coexistir con el Sol
        settle(gravity)
        let allLanes = lanes(gravity)
        guard laneIndex >= 0, laneIndex < allLanes.count else { return nil }
        guard let spot = allLanes[laneIndex].first(where: { gem(at: $0) == nil }) else { return nil }
        let cemi = makeGem(type: Board.cemiType)
        set(cemi, at: spot)
        cemiSpawnedThisFight += 1
        return (pos: spot, gem: cemi)
    }

    func makeCemi() -> Gem { makeGem(type: Board.cemiType) }

    /// 0.7.0, SOL: siembra UN sol en la lane pedida (primera celda libre
    /// desde el borde de la gravedad, como una roca), o `nil` si no se
    /// puede: nunca en la primera línea, nunca si ya hay uno en el
    /// tablero, nunca si se acabó el cupo de la pelea, nunca si la
    /// lane está llena (0.9.5: puede coexistir con la Cemí).
    /// La escena elige la lane al azar y, para que el
    /// sol sea raro, solo lo intenta ~1 de cada 6 líneas (ver
    /// INTEGRACION-070.md); aquí solo mandan los topes.
    func spawnSun(gravity: Gravity, laneIndex: Int, firstLine: Bool) -> (pos: Pos, gem: Gem)? {
        guard !firstLine,
              sunCount < Board.maxSunOnBoard,
              sunSpawnedThisFight < sunSpawnLimitThisFight
        else { return nil }
        settle(gravity)
        let allLanes = lanes(gravity)
        guard laneIndex >= 0, laneIndex < allLanes.count else { return nil }
        guard let spot = allLanes[laneIndex].first(where: { gem(at: $0) == nil }) else { return nil }
        let sun = makeGem(type: Board.sunType)
        set(sun, at: spot)
        sunSpawnedThisFight += 1
        return (pos: spot, gem: sun)
    }

    func makeSun() -> Gem { makeGem(type: Board.sunType) }

    /// 1.0.2: la especial entra EN la línea entrante (como una
    /// gema más, empujando); esto solo cobra el cupo de pelea.
    func noteLineSpecial(type: Int) {
        if type == Board.cemiType { cemiSpawnedThisFight += 1 }
        if type == Board.sunType { sunSpawnedThisFight += 1 }
    }

    /// Siembra UN reloj de piedra (solo lo llama la escena en
    /// Contra el Reloj): nunca en la primera línea ni si ya
    /// hay uno; sin cupo por pelea, la mediana aparición la
    /// manda la tirada de la escena.
    func spawnClock(gravity: Gravity, laneIndex: Int, firstLine: Bool) -> (pos: Pos, gem: Gem)? {
        guard !firstLine, clockCount < Board.maxClockOnBoard else { return nil }
        settle(gravity)
        let allLanes = lanes(gravity)
        guard laneIndex >= 0, laneIndex < allLanes.count else { return nil }
        guard let spot = allLanes[laneIndex].first(where: { gem(at: $0) == nil }) else { return nil }
        let clock = makeGem(type: Board.clockType)
        set(clock, at: spot)
        return (pos: spot, gem: clock)
    }

    /// Gemas de verdad (sin rocas): lo que el jugador puede cobrar.
    var playableGemCount: Int { gemCount - rockCount }

    func isRooted(_ id: Int) -> Bool { rootedIDs.contains(id) }

    func makeRock() -> Gem {
        let r = Gem(id: nextID, type: -1, isRock: true)
        nextID += 1
        return r
    }

    // MARK: - Lanes (columnas según la gravedad)

    /// Una lane por columna/fila según la gravedad, con las posiciones
    /// ordenadas desde el borde de la gravedad hacia el borde opuesto.
    /// Todo lo demás (caída, líneas nuevas, desborde) se escribe una sola
    /// vez sobre lanes, y por eso las 4 direcciones se comportan igual.
    func lanes(_ gravity: Gravity) -> [[Pos]] {
        switch gravity {
        case .down:
            return (0..<Board.cols).map { x in (0..<Board.rows).map { Pos(x: x, y: $0) } }
        case .up:
            return (0..<Board.cols).map { x in (0..<Board.rows).reversed().map { Pos(x: x, y: $0) } }
        case .left:
            return (0..<Board.rows).map { y in (0..<Board.cols).map { Pos(x: $0, y: y) } }
        case .right:
            return (0..<Board.rows).map { y in (0..<Board.cols).reversed().map { Pos(x: $0, y: y) } }
        }
    }

    /// Profundidad de la pila: 8 con gravedad vertical, 6 con lateral.
    /// Esa diferencia es real (el tablero es 6x8 fijo al aparato) y el
    /// ritmo de líneas nuevas se ajusta por orientación para compensarla.
    func depth(_ gravity: Gravity) -> Int {
        gravity.isVertical ? Board.rows : Board.cols
    }

    func laneHeights(_ gravity: Gravity) -> [Int] {
        lanes(gravity).map { lane in lane.filter { gem(at: $0) != nil }.count }
    }

    func maxHeight(_ gravity: Gravity) -> Int {
        laneHeights(gravity).max() ?? 0
    }

    // MARK: - Caída

    /// Compacta cada lane hacia el borde de la gravedad preservando el
    /// orden de las gemas. Devuelve los ids que cambiaron de posición
    /// (para brillo, sonido de aterrizaje y hápticos).
    @discardableResult
    func settle(_ gravity: Gravity) -> Set<Int> {
        var before: [Int: Pos] = [:]
        for entry in allGems { before[entry.gem.id] = entry.pos }

        for lane in lanes(gravity) {
            let gems = lane.compactMap { gem(at: $0) }
            for (i, p) in lane.enumerated() {
                set(i < gems.count ? gems[i] : nil, at: p)
            }
        }

        var moved: Set<Int> = []
        for entry in allGems where before[entry.gem.id] != entry.pos {
            moved.insert(entry.gem.id)
        }
        return moved
    }

    // MARK: - Matches

    /// Rachas de 3+ del mismo tipo en línea en ambos ejes. Devuelve la
    /// unión de posiciones: una L o una T cuentan todas sus gemas una vez.
    func findMatches() -> Set<Pos> {
        var matched: Set<Pos> = []
        // 1.0.5 (William): el comodín (cemí/sol/reloj) explota con
        // 2 gemas del mismo color AUNQUE sea el último en moverse y
        // aunque quede entre dos colores: [roja, reloj, azul, azul]
        // es match azul. Antes el comodín se pegaba al color anterior
        // y ese match se perdía. Ahora cada color busca su racha
        // (color o comodín) con 2+ gemas reales del color.
        func scan(_ line: [Pos]) {
            for tipo in 0..<Board.gemTypes {
                var run: [Pos] = []
                var real = 0
                func flush() {
                    if run.count >= 3 && real >= 2 { matched.formUnion(run) }
                    run = []; real = 0
                }
                for p in line {
                    if let g = gem(at: p), !g.isRock,
                       g.type == tipo || g.type == Board.cemiType
                        || g.type == Board.sunType || g.type == Board.clockType {
                        run.append(p)
                        if g.type == tipo { real += 1 }
                    } else { flush() }
                }
                flush()
            }
            // 1.0.8 (William): 3+ relojes hacen match entre ellos
            // (además de 1 reloj + 2 gemas del mismo color arriba).
            var clockRun: [Pos] = []
            func flushClocks() {
                if clockRun.count >= 3 { matched.formUnion(clockRun) }
                clockRun = []
            }
            for p in line {
                if let g = gem(at: p), !g.isRock, g.type == Board.clockType {
                    clockRun.append(p)
                } else { flushClocks() }
            }
            flushClocks()
        }
        for y in 0..<Board.rows { scan((0..<Board.cols).map { Pos(x: $0, y: y) }) }
        for x in 0..<Board.cols { scan((0..<Board.rows).map { Pos(x: x, y: $0) }) }
        return matched
    }

    func clear(_ positions: Set<Pos>) {
        for p in positions {
            if let g = gem(at: p) {
                rootedIDs.remove(g.id)
                muddyIDs.remove(g.id)
            }
            set(nil, at: p)
        }
    }

    /// Copia independiente (celdas, raíces y contador de ids), para
    /// simular jugadas sin tocar el tablero de verdad.
    func copy() -> Board {
        let other = Board()
        other.cells = cells
        other.nextID = nextID
        other.rootedIDs = rootedIDs
        other.muddyIDs = muddyIDs
        other.cemiSpawnedThisFight = cemiSpawnedThisFight
        other.cemiIsBossFight = cemiIsBossFight
        other.sunSpawnedThisFight = sunSpawnedThisFight
        other.sunIsBossFight = sunIsBossFight
        return other
    }

    /// Rachas maximales de 3+ en ambos ejes: la FORMA, no la unión que
    /// devuelve `findMatches` (que se queda para la Mina y la siembra).
    /// Orden fijo: horizontales (y ascendente), luego verticales
    /// (x ascendente). Una roca o un hueco rompen la racha.
    func findRuns() -> [MatchRun] {
        var runs: [MatchRun] = []
        // 1.0.5: mismo arreglo comodín que findMatches — cada color
        // busca su racha (color o comodín) con 2+ reales; el reloj
        // entre dos colores cobra con el par que complete.
        func scan(_ line: [Pos], horizontal: Bool) {
            for tipo in 0..<Board.gemTypes {
                var run: [Pos] = []
                var real = 0
                func flush() {
                    if run.count >= 3, real >= 2 {
                        runs.append(MatchRun(type: tipo, cells: run,
                                             isHorizontal: horizontal))
                    }
                    run = []; real = 0
                }
                for p in line {
                    if let g = gem(at: p), !g.isRock,
                       g.type == tipo || g.type == Board.cemiType
                        || g.type == Board.sunType || g.type == Board.clockType {
                        run.append(p)
                        if g.type == tipo { real += 1 }
                    } else { flush() }
                }
                flush()
            }
            // 1.0.8: racha de 3+ relojes = match propio.
            var clockRun: [Pos] = []
            func flushClocks() {
                if clockRun.count >= 3 {
                    runs.append(MatchRun(type: Board.clockType, cells: clockRun,
                                         isHorizontal: horizontal))
                }
                clockRun = []
            }
            for p in line {
                if let g = gem(at: p), !g.isRock, g.type == Board.clockType {
                    clockRun.append(p)
                } else { flushClocks() }
            }
            flushClocks()
        }
        for y in 0..<Board.rows {
            scan((0..<Board.cols).map { Pos(x: $0, y: y) }, horizontal: true)
        }
        for x in 0..<Board.cols {
            scan((0..<Board.rows).map { Pos(x: x, y: $0) }, horizontal: false)
        }
        return runs
    }

    /// El escalón de combate 0.4.0, con especiales automáticos.
    ///
    /// REGLAS EXACTAS. Sustituyen el viejo «4+ del mismo color en el
    /// escalón, la extra vale doble»: ahora manda la forma real, así que
    /// dos matches de 3 rojas separados son dos matches de 3, sin bonus,
    /// y un 4 de verdad se ve y se siente como un 4.
    ///
    /// - Las rachas que comparten una celda forman UNA figura (T, L, cruz).
    /// - Figura con una racha de 5+ → CORAZÓN: explota solo, 3x3
    ///   alrededor del ancla. Una sola explosión por figura, aunque sea
    ///   una cruz de 5+5.
    /// - Si no, figura con racha de 4 O con cruce (T/L de 3+3) → RAYO:
    ///   limpia la LANE ENTERA del ancla en dirección de la gravedad (la
    ///   columna si la gravedad es vertical, la fila si es lateral; da
    ///   igual que la racha fuera paralela o perpendicular). Un solo rayo
    ///   por figura: un 4+3 en T no dispara dos.
    /// - Racha de 3 sola → match normal.
    /// - ANCLA: la celda del cruce si lo hay (si hubiera varias, la
    ///   primera en orden (y, x)); si no, la celda central de la racha en
    ///   el índice (n-1)/2 de su eje (4 → la 2ª, 5 → la 3ª, 6 → la 3ª,
    ///   contando desde x/y menor).
    /// - Figuras separadas del mismo escalón disparan a la vez, calculado
    ///   todo sobre la foto original: las gemas barridas/explotadas se
    ///   cobran una vez (matched > blasted > swept) y no crean formas
    ///   nuevas en este escalón. Cero recursión y cero doble cobro.
    /// - ROCAS: se rompen las pegadas (ortogonal) a una celda de match,
    ///   las que estén en la lane del rayo y las del 3x3 del corazón. Una
    ///   roca pegada solo a una gema barrida fuera de la lane, no.
    /// - RAÍCES: una gema enredada cobrada, como sea, sale con sus raíces;
    ///   el rayo no suelta raíces de gemas que no cobra.
    ///
    /// No muta el tablero.
    func findMatchStep(gravity: Gravity) -> MatchStep {
        let runs = findRuns()
        let matched = Set(runs.flatMap { $0.cells })

        // Figuras: rachas unidas por celdas compartidas (union-find).
        var parent = Array(0..<runs.count)
        func root(_ i: Int) -> Int {
            var i = i
            while parent[i] != i {
                let grandparent = parent[parent[i]]
                parent[i] = grandparent
                i = grandparent
            }
            return i
        }
        for i in runs.indices {
            for j in (i + 1)..<runs.count
            where !Set(runs[i].cells).isDisjoint(with: runs[j].cells) {
                let ri = root(i)
                let rj = root(j)
                if ri != rj { parent[rj] = ri }
            }
        }
        var figures: [Int: [MatchRun]] = [:]
        for (i, run) in runs.enumerated() {
            figures[root(i), default: []].append(run)
        }

        func byYX(_ a: Pos, _ b: Pos) -> Bool {
            a.y != b.y ? a.y < b.y : a.x < b.x
        }
        let boardLanes = lanes(gravity)
        var specials: [MatchSpecial] = []
        for figure in figures.values {
            let longest = figure.map { $0.cells.count }.max() ?? 0
            let crosses = Set(figure.flatMap { $0.cells })
                .filter { p in figure.filter { $0.cells.contains(p) }.count >= 2 }
                .sorted(by: byYX)
            if longest < 4 && figure.count < 2 { continue }  // match de 3
            let anchor: Pos
            if let cross = crosses.first {
                anchor = cross
            } else {
                // Sin cruce, la figura es una sola racha.
                let run = figure[0]
                anchor = run.cells[(run.cells.count - 1) / 2]
            }
            let kind: MatchSpecialKind
            let affected: Set<Pos>
            if longest >= 5 {
                kind = .heartBlast
                var area: Set<Pos> = []
                for x in (anchor.x - 1)...(anchor.x + 1) {
                    for y in (anchor.y - 1)...(anchor.y + 1) {
                        let p = Pos(x: x, y: y)
                        if inBounds(p) { area.insert(p) }
                    }
                }
                affected = area
            } else {
                kind = .laneClear
                affected = Set(boardLanes.first { $0.contains(anchor) } ?? [anchor])
            }
            specials.append(MatchSpecial(kind: kind, type: figure[0].type,
                                         anchor: anchor, affected: affected,
                                         longestRun: longest,
                                         isIntersection: !crosses.isEmpty))
        }
        specials.sort {
            if $0.anchor != $1.anchor { return byYX($0.anchor, $1.anchor) }
            return $0.kind.rawValue < $1.kind.rawValue
        }

        var source: [Pos: ClearedSource] = [:]
        for p in matched { source[p] = .matched }
        for (kind, label) in [(MatchSpecialKind.heartBlast, ClearedSource.blasted),
                              (.laneClear, .swept)] {
            for special in specials where special.kind == kind {
                for p in special.affected where source[p] == nil {
                    if let g = gem(at: p), !g.isRock { source[p] = label }
                }
            }
        }
        let cleared: [ClearedGem] = source.keys.sorted(by: byYX).compactMap { p in
            guard let g = gem(at: p), let s = source[p] else { return nil }
            return ClearedGem(pos: p, gem: g, source: s)
        }
        var rockPositions = rocksAdjacent(to: matched)
        for special in specials {
            for p in special.affected {
                if let g = gem(at: p), g.isRock { rockPositions.insert(p) }
            }
        }
        let rocks: [(pos: Pos, gem: Gem)] = rockPositions.sorted(by: byYX)
            .compactMap { p in gem(at: p).map { (pos: p, gem: $0) } }
        // 0.7.0, SOL: soles cobrados en este escalón (0 o 1). El sol no
        // rompe rocas ni suelta raíces: su limpieza es TODO el lodo del
        // tablero (ver `applyMatchStep`) y TODA la oscuridad (la escena).
        let sunCleared = cleared.filter { $0.gem.type == Board.sunType }.count
        // 0.6.0, CEMÍ: si se cobró una cemí, rompe las rocas DE SU LANE
        // y suelta las raíces y el lodo DE SU LANE (las gemas se quedan).
        // La lane es la de la gravedad, como el rayo.
        let cemiPositions = cleared.filter { $0.gem.type == Board.cemiType }.map { $0.pos }
        var cemiLaneRoots: Set<Int> = []
        var cemiLaneMud: Set<Int> = []
        if !cemiPositions.isEmpty {
            var cemiRockPositions = rockPositions
            for cemiPos in cemiPositions {
                guard let lane = boardLanes.first(where: { $0.contains(cemiPos) }) else { continue }
                for q in lane {
                    if let g = gem(at: q) {
                        if g.isRock { cemiRockPositions.insert(q) }
                        if rootedIDs.contains(g.id) { cemiLaneRoots.insert(g.id) }
                        if muddyIDs.contains(g.id) { cemiLaneMud.insert(g.id) }
                    }
                }
            }
            let allRocks = cemiRockPositions.sorted(by: byYX)
                .compactMap { q in gem(at: q).map { (pos: q, gem: $0) } }
            return MatchStep(runs: runs, matched: matched, specials: specials,
                             cleared: cleared, rocksBroken: allRocks,
                             cemiCleared: cemiPositions.count,
                             cemiLaneRoots: cemiLaneRoots, cemiLaneMud: cemiLaneMud,
                             sunCleared: sunCleared,
                             clockCleared: cleared.filter { $0.gem.type == Board.clockType }.count)
        }
        return MatchStep(runs: runs, matched: matched, specials: specials,
                         cleared: cleared, rocksBroken: rocks,
                         cemiCleared: 0, cemiLaneRoots: [], cemiLaneMud: [],
                         sunCleared: sunCleared,
                         clockCleared: cleared.filter { $0.gem.type == Board.clockType }.count)
    }

    /// Limpia lo que el escalón ya cobró en papel: gemas (con sus raíces)
    /// y rocas. No asienta: la escena anima la caída con `settle` después.
    func applyMatchStep(_ step: MatchStep) {
        clear(step.clearedPositions)
        breakRocks(at: Set(step.rocksBroken.map { $0.pos }))
        releaseRoots(step.cemiLaneRoots)
        releaseMud(step.cemiLaneMud)
        // 0.7.0, SOL: si se cobró un sol, TODO el lodo del tablero se
        // suelta (las gemas se quedan). La oscuridad la quita la escena
        // al ver `sunCleared` en el `MatchEffects` (resetea el truco).
        if step.sunCleared > 0 { _ = releaseAllMud() }
    }

    /// 0.9.5, VUELO DE KUKÚ: la fila horizontal completa que
    /// Kukú recorre en línea recta cuando su anillo se llena
    /// (automático, sin tocarlo). Escoge la fila con más gemas
    /// (rocas no cuentan para escoger, pero las de la fila se
    /// rompen al pasar); a empate, la que tenga Sol/Cemí, luego
    /// la más cercana al centro y luego la más baja: mismo
    /// tablero, misma fila, siempre. Las gemas de la fila se
    /// cobran COMO UN MATCH (daño por color y cargas los cobra
    /// `MatchEffects` desde este paso; Sol/Cemí en la fila hacen
    /// lo suyo, incluida la lane de la Cemí). `runs` agrupa por
    /// color (3+) solo para la cura verde de 4+ y el tutorial:
    /// no hay rayo ni explosión extra, el vuelo ES el especial.
    /// No muta el tablero: la escena anima y llama
    /// `applyMatchStep`, igual que una cascada.
    func kukuRowStep(gravity: Gravity) -> (row: Int, step: MatchStep) {
        var bestRow = 3
        var bestKey: (Int, Int, Int, Int, Int)? = nil
        for y in 0..<Board.rows {
            var gems = 0, especiales = 0, rocas = 0
            for x in 0..<Board.cols {
                if let g = gem(at: Pos(x: x, y: y)) {
                    if g.isRock {
                        rocas += 1
                    } else {
                        gems += 1
                        if g.type == Board.cemiType
                            || g.type == Board.sunType
                            || g.type == Board.clockType {
                            especiales += 1
                        }
                    }
                }
            }
            // 0.9.5 sugerencia 2: mejor fila por valor, no solo
            // por cuenta: gema=2, Sol/Cemí=+3 extra (vale como
            // gema y media más), roca rota=1. Una fila de 5 con
            // Sol (13) gana a una de 6 sin especial (12).
            let puntos = gems * 2 + especiales * 3 + rocas
            let key = (puntos, especiales, gems,
                       -abs(2 * y - (Board.rows - 1)), -y)
            if bestKey.map({ key > $0 }) ?? true {
                bestKey = key
                bestRow = y
            }
        }
        let fila = (0..<Board.cols).map { Pos(x: $0, y: bestRow) }
        let cleared: [ClearedGem] = fila.compactMap { p in
            guard let g = gem(at: p), !g.isRock else { return nil }
            return ClearedGem(pos: p, gem: g, source: .matched)
        }
        var runs: [MatchRun] = []
        for t in 0..<Board.gemTypes {
            let cells = cleared.filter { $0.gem.type == t }.map { $0.pos }
            if cells.count >= 3 {
                runs.append(MatchRun(type: t, cells: cells, isHorizontal: true))
            }
        }
        var rockPositions = Set(fila.filter { gem(at: $0)?.isRock == true })
        let cemiPositions = cleared.filter { $0.gem.type == Board.cemiType }
            .map { $0.pos }
        var cemiLaneRoots: Set<Int> = []
        var cemiLaneMud: Set<Int> = []
        if !cemiPositions.isEmpty {
            let boardLanes = lanes(gravity)
            for cemiPos in cemiPositions {
                guard let lane = boardLanes.first(where: { $0.contains(cemiPos) })
                else { continue }
                for q in lane {
                    if let g = gem(at: q) {
                        if g.isRock { rockPositions.insert(q) }
                        if rootedIDs.contains(g.id) { cemiLaneRoots.insert(g.id) }
                        if muddyIDs.contains(g.id) { cemiLaneMud.insert(g.id) }
                    }
                }
            }
        }
        let rocks: [(pos: Pos, gem: Gem)] = rockPositions
            .sorted { $0.y != $1.y ? $0.y < $1.y : $0.x < $1.x }
            .compactMap { q in gem(at: q).map { (pos: q, gem: $0) } }
        let step = MatchStep(
            runs: runs, matched: Set(cleared.map { $0.pos }), specials: [],
            cleared: cleared, rocksBroken: rocks,
            cemiCleared: cemiPositions.count,
            cemiLaneRoots: cemiLaneRoots, cemiLaneMud: cemiLaneMud,
            sunCleared: cleared.filter { $0.gem.type == Board.sunType }.count,
            clockCleared: cleared.filter { $0.gem.type == Board.clockType }.count)
        return (row: bestRow, step: step)
    }

    /// Suelta las raíces de estos ids (sin tocar las gemas).
    @discardableResult
    func releaseRoots(_ ids: Set<Int>) -> Set<Int> {
        let had = rootedIDs.intersection(ids)
        rootedIDs.subtract(had)
        return had
    }

    /// Suelta el lodo de estos ids (sin tocar las gemas).
    @discardableResult
    func releaseMud(_ ids: Set<Int>) -> Set<Int> {
        let had = muddyIDs.intersection(ids)
        muddyIDs.subtract(had)
        return had
    }

    /// Un swap legal que produce match, o `nil` si no hay ninguno.
    ///
    /// Prueba cada pareja adyacente en el eje perpendicular (40 como
    /// mucho: barato de sobra para llamarlo al quedar quieto el tablero),
    /// con la legalidad completa (ni rocas ni raíces; el hueco sí vale),
    /// simula swap + settle en una copia —exactamente lo que hará el
    /// dedo, caída incluida— y se queda con el mejor: más especiales,
    /// luego más gemas de match, luego más cobradas, y a empate el
    /// primero en un orden de barrido fijo (determinista: el mismo
    /// tablero da siempre el mismo hint). Si el tablero ya tiene matches
    /// sin resolver devuelve `nil`: eso se resuelve, no se insinúa.
    /// No muta el tablero.
    func findHint(gravity: Gravity) -> SwapHint? {
        guard findMatches().isEmpty else { return nil }
        var pairs: [(Pos, Pos)] = []
        if gravity.isVertical {
            for y in 0..<Board.rows {
                for x in 0..<(Board.cols - 1) {
                    pairs.append((Pos(x: x, y: y), Pos(x: x + 1, y: y)))
                }
            }
        } else {
            for x in 0..<Board.cols {
                for y in 0..<(Board.rows - 1) {
                    pairs.append((Pos(x: x, y: y), Pos(x: x, y: y + 1)))
                }
            }
        }
        var best: SwapHint? = nil
        var bestKey: (Int, Int, Int)? = nil
        for (a, b) in pairs {
            if gem(at: a) == nil && gem(at: b) == nil { continue }
            guard canSwap(a, b, gravity: gravity) else { continue }
            let trial = copy()
            trial.swap(a, b)
            trial.settle(gravity)
            let step = trial.findMatchStep(gravity: gravity)
            if step.isEmpty { continue }
            let key = (step.specials.count, step.matched.count, step.cleared.count)
            if bestKey.map({ key > $0 }) ?? true {
                bestKey = key
                best = SwapHint(a: a, b: b, matchedCount: step.matched.count,
                                clearedCount: step.cleared.count,
                                specialCount: step.specials.count)
            }
        }
        return best
    }

    // MARK: - Rocas (juey, nivel 1) y raíces (guabá, nivel 2)
    //
    // DECISIÓN ROCAS: la roca CAE con la gravedad y la empuja la línea,
    // igual que una gema pesada. Es lo divertido (virar el teléfono
    // recoloca el problema, no lo deja clavado en una esquina muerta) y
    // lo consistente: settle, líneas y desborde siguen teniendo UNA regla
    // por lane, sin casos especiales que puedan corromper el tablero.
    // Lo que no hace: intercambiarse ni hacer match. Se rompe si un match
    // le queda pegado (ortogonal) o con un poder. Si una línea la expulsa,
    // sale del tablero y ya: la escena no cobra daño por una roca.

    /// Deja caer rocas sobre la pila en las lanes pedidas (índices en el
    /// orden de `lanes(gravity)`, sin repetir). Cada roca ocupa la primera
    /// celda libre desde el borde de la gravedad — con el tablero
    /// asentado eso es justo encima de la pila — y se respeta el tope de
    /// rocas en tablero. Lane llena = esa roca no entra. Devuelve las que
    /// entraron, para animarlas cayendo.
    func addRocks(gravity: Gravity, laneIndices: [Int], maxRocks: Int) -> [(pos: Pos, gem: Gem)] {
        settle(gravity)
        let allLanes = lanes(gravity)
        var placed: [(pos: Pos, gem: Gem)] = []
        var used: Set<Int> = []
        for i in laneIndices {
            guard rockCount < maxRocks, i >= 0, i < allLanes.count, !used.contains(i) else { continue }
            used.insert(i)
            guard let spot = allLanes[i].first(where: { gem(at: $0) == nil }) else { continue }
            let rock = makeRock()
            set(rock, at: spot)
            placed.append((pos: spot, gem: rock))
        }
        return placed
    }

    /// Posiciones de rocas pegadas (ortogonal, no diagonal) a alguna de
    /// estas celdas: así se rompen con el match de al lado.
    func rocksAdjacent(to positions: Set<Pos>) -> Set<Pos> {
        var out: Set<Pos> = []
        for p in positions {
            for d in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
                let q = Pos(x: p.x + d.0, y: p.y + d.1)
                if let g = gem(at: q), g.isRock { out.insert(q) }
            }
        }
        return out
    }

    /// Rompe las rocas de esas celdas y devuelve las rotas (para el
    /// efecto). Celdas sin roca se ignoran: nunca se come una gema.
    @discardableResult
    func breakRocks(at positions: Set<Pos>) -> [(pos: Pos, gem: Gem)] {
        var broken: [(pos: Pos, gem: Gem)] = []
        for p in positions {
            if let g = gem(at: p), g.isRock {
                broken.append((pos: p, gem: g))
                set(nil, at: p)
            }
        }
        return broken
    }

    @discardableResult
    func breakAllRocks() -> [(pos: Pos, gem: Gem)] {
        breakRocks(at: Set(allGems.filter { $0.gem.isRock }.map { $0.pos }))
    }

    /// Enreda en raíces las gemas pedidas (la escena elige cuáles al azar;
    /// aquí mandan los topes). Solo gemas de verdad, sin repetir, nunca
    /// más de `maxRooted` en total y SIEMPRE dejando al menos `minFree`
    /// gemas libres: el tablero no se puede quedar injugable ni aunque la
    /// guabá ataque con la pila baja. Devuelve las que se enredaron ahora.
    func rootGems(ids: [Int], maxRooted: Int, minFree: Int) -> [Int] {
        let byID = Dictionary(uniqueKeysWithValues: allGems.map { ($0.gem.id, $0.gem) })
        var added: [Int] = []
        for id in ids {
            guard let g = byID[id], !g.isRock, !rootedIDs.contains(id) else { continue }
            guard rootedIDs.count < maxRooted else { break }
            let free = playableGemCount - rootedIDs.count
            guard free > minFree else { break }
            rootedIDs.insert(id)
            added.append(id)
        }
        return added
    }

    /// Suelta todas las raíces. Devuelve las que había, para el efecto.
    @discardableResult
    func releaseAllRoots() -> Set<Int> {
        let had = rootedIDs
        rootedIDs = []
        return had
    }

    /// Regla del nivel 2, en un solo sitio: cambiar la gravedad —sensor,
    /// botones ↺ ↻ o el viraje forzado del culebrón— suelta las raíces.
    /// La escena lo llama cuando la gravedad cambia DE VERDAD, antes del
    /// settle, así las gemas liberadas caen con todo el mundo.
    @discardableResult
    func onGravityChanged() -> Set<Int> {
        // 0.6.0: el cambio de gravedad suelta raíces (guabá) Y lodo (sapo).
        _ = releaseAllMud()
        return releaseAllRoots()
    }

    /// Suelta todo el lodo. Devuelve lo que había, para el efecto.
    @discardableResult
    func releaseAllMud() -> Set<Int> {
        let had = muddyIDs
        muddyIDs = []
        return had
    }

    /// 0.6.0 (sapo concho): el lodo se suelta con un match ADYACENTE
    /// (ortogonal) a la gema embarrada. La escena lo llama al cerrar cada
    /// escalón con las posiciones cobradas; la gema embarrada que SE
    /// cobra sale con `clear` y no necesita esto.
    @discardableResult
    func releaseMudAdjacent(to positions: Set<Pos>) -> Set<Int> {
        var freed: Set<Int> = []
        for q in positions {
            for d in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
                let p = Pos(x: q.x + d.0, y: q.y + d.1)
                if let g = gem(at: p), muddyIDs.contains(g.id) {
                    freed.insert(g.id)
                }
            }
        }
        return releaseMud(freed)
    }

    /// Embarra de lodo las gemas pedidas (la escena elige cuáles al azar;
    /// aquí mandan los topes, igual que `rootGems`). Solo gemas de verdad,
    /// sin repetir, nunca más de `maxMuddied` en total y SIEMPRE dejando
    /// al menos `minFree` gemas libres: el tablero no se puede quedar
    /// injugable ni aunque el sapo ataque con la pila baja.
    func mudGems(ids: [Int], maxMuddied: Int, minFree: Int) -> [Int] {
        let byID = Dictionary(uniqueKeysWithValues: allGems.map { ($0.gem.id, $0.gem) })
        var added: [Int] = []
        for id in ids {
            guard let g = byID[id], !g.isRock, !muddyIDs.contains(id) else { continue }
            guard muddyIDs.count < maxMuddied else { break }
            let free = playableGemCount - rootedIDs.count - muddyIDs.count
            guard free > minFree else { break }
            muddyIDs.insert(id)
            added.append(id)
        }
        return added
    }

    // MARK: - Intercambio

    /// La regla que hace que virar el teléfono importe: solo se puede
    /// intercambiar con la celda adyacente en el eje PERPENDICULAR a la
    /// gravedad (lo que el jugador siente como "de lado a lado").
    /// Intercambiar con una celda vacía en ese eje es legal; luego la
    /// gema cae. Y como en Panel de Pon, un intercambio que no hace
    /// match SE QUEDA: estás acomodando la pila, no pidiendo permiso.
    func isLegalSwap(_ a: Pos, _ b: Pos, gravity: Gravity) -> Bool {
        guard inBounds(a), inBounds(b) else { return false }
        if gravity.isVertical {
            return a.y == b.y && abs(a.x - b.x) == 1
        } else {
            return a.x == b.x && abs(a.y - b.y) == 1
        }
    }

    /// Legalidad completa con contenido: geometría de siempre + ni rocas
    /// ni gemas enredadas en ninguno de los dos lados. `nil` = se puede.
    /// Intercambiar una gema libre con un hueco sigue siendo legal.
    func swapBlock(_ a: Pos, _ b: Pos, gravity: Gravity) -> SwapBlock? {
        guard isLegalSwap(a, b, gravity: gravity) else { return .geometry }
        for p in [a, b] {
            if let g = gem(at: p) {
                if g.isRock { return .rock }
                if rootedIDs.contains(g.id) { return .roots }
                if muddyIDs.contains(g.id) { return .mud }
            }
        }
        return nil
    }

    func canSwap(_ a: Pos, _ b: Pos, gravity: Gravity) -> Bool {
        swapBlock(a, b, gravity: gravity) == nil
    }

    func swap(_ a: Pos, _ b: Pos) {
        guard inBounds(a), inBounds(b) else { return }
        let ga = gem(at: a)
        set(gem(at: b), at: a)
        set(ga, at: b)
    }

    // MARK: - Línea nueva / desborde

    /// Mete una línea nueva por el borde de la gravedad, empujando la
    /// pila en contra de la gravedad. `types` lleva una entrada por lane
    /// (6 en vertical, 8 en horizontal), en el orden de `lanes()`.
    ///
    /// DESBORDE — decisión de diseño importante, descubierta probando la
    /// lógica (tools/test_logic.py): "lane llena = fin del juego" es
    /// incompatible con girar. La fila del suelo casi siempre está
    /// completa, y al girar 90° esa fila se convierte en una lane llena
    /// por definición: morirías en la siguiente línea con el tablero
    /// casi vacío, y girar (la mecánica estrella) sería una trampa.
    ///
    /// Regla del prototipo: la línea SIEMPRE entra. Si una lane estaba
    /// llena, la gema del borde contrario sale expulsada del tablero y
    /// eso cuesta un corazón (lo cobra la escena; a cero corazones, fin).
    /// Girar con la pila alta sigue siendo arriesgado —varias lanes
    /// llenas, varios corazones— pero es una decisión, no una sentencia:
    /// tienes el intervalo de la línea para hacer matches o virar de
    /// vuelta. Las cadenas x2+ devuelven un corazón.
    func insertLine(gravity: Gravity, types: [Int]) -> LineResult {
        settle(gravity)
        let allLanes = lanes(gravity)
        guard types.count == allLanes.count else {
            return LineResult(newIDs: [], expelled: [])
        }
        // 0.9.5: Sol y Cemí PERSISTEN con la línea nueva, como
        // cualquier gema: se desplazan con la pila y solo salen si
        // la lane llena las expulsa por el borde contrario (y
        // entonces cuestan 1 corazón, como cada gema expulsada en
        // combate) o si un match/vuelo las cobra.
        var newIDs: [Int] = []
        var expelled: [(pos: Pos, gem: Gem)] = []
        for (i, lane) in allLanes.enumerated() {
            if lane.filter({ gem(at: $0) != nil }).count >= lane.count,
               let far = lane.last, let g = gem(at: far) {
                expelled.append((pos: far, gem: g))
                rootedIDs.remove(g.id)   // la que sale, sale sin raíces
            }
            // Desplazar en contra de la gravedad, de atrás hacia adelante
            // para no pisar gemas que todavía no se han movido. Si la lane
            // estaba llena, este desplazamiento es el que echa fuera a la
            // gema del borde contrario.
            for j in stride(from: lane.count - 1, through: 1, by: -1) {
                set(gem(at: lane[j - 1]), at: lane[j])
            }
            let g = makeGem(type: types[i])
            set(g, at: lane[0])
            newIDs.append(g.id)
        }
        // cemiRemoved/sunRemoved quedan vacíos (compatibilidad):
        // ya ninguna especial desaparece por entrar una línea.
        return LineResult(newIDs: newIDs, expelled: expelled,
                          cemiRemoved: [], sunRemoved: [])
    }
}
