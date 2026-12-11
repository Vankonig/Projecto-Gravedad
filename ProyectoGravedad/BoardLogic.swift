import Foundation

// Proyecto Gravedad — lógica pura del tablero.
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
    let id: Int      // único por gema, para animar el nodo correcto
    let type: Int    // 0...4
}

/// Resultado de meter una línea: las gemas que entraron y las que salieron
/// expulsadas por el borde contrario (cada una cuesta un corazón).
struct LineResult {
    let newIDs: [Int]
    let expelled: [(pos: Pos, gem: Gem)]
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

    private(set) var cells: [Gem?]
    private(set) var nextID = 1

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

        func scan(_ line: [Pos]) {
            var run: [Pos] = []
            var runType: Int? = nil
            func flush() {
                if run.count >= 3 { matched.formUnion(run) }
                run = []
                runType = nil
            }
            for p in line {
                if let g = gem(at: p) {
                    if g.type == runType {
                        run.append(p)
                    } else {
                        flush()
                        run = [p]
                        runType = g.type
                    }
                } else {
                    flush()
                }
            }
            flush()
        }

        for y in 0..<Board.rows { scan((0..<Board.cols).map { Pos(x: $0, y: y) }) }
        for x in 0..<Board.cols { scan((0..<Board.rows).map { Pos(x: x, y: $0) }) }
        return matched
    }

    func clear(_ positions: Set<Pos>) {
        for p in positions { set(nil, at: p) }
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
        var newIDs: [Int] = []
        var expelled: [(pos: Pos, gem: Gem)] = []
        for (i, lane) in allLanes.enumerated() {
            if lane.filter({ gem(at: $0) != nil }).count >= lane.count,
               let far = lane.last, let g = gem(at: far) {
                expelled.append((pos: far, gem: g))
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
        return LineResult(newIDs: newIDs, expelled: expelled)
    }
}
