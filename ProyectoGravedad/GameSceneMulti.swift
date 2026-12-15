import SpriteKit
import UIKit

// 1.0.1 — Multijugador REAL en la misma pantalla.
// Guerra de Sombras: sombra negra (abajo) vs violeta (arriba),
// cada quien su tablero, sin gravedad ni giro; los matches
// atacan a la sombra contraria. Cooperativo: dos tableros
// contra El Quebrantador, 3 fases con vida x4 compartida y
// corazones de equipo. Nada de free mode ni 1P: dos dedos,
// dos tableros, al mismo tiempo.
var mpActive = false
var mpMode = ""                 // guerra / coop
var mpRoot: SKNode? = nil
var mpGrid: [[Int]] = [[], []]  // tipos 0...4, índice r*6+c (r0 = borde del jugador)
var mpNodes: [[SKSpriteNode?]] = [[], []]
var mpHP = [300, 300]           // guerra: cada sombra; coop: [Quebrantador, fase]
var mpMaxHP = [300, 300]
var mpHearts = 10               // coop: corazones compartidos
var mpBusy = [false, false]
var mpOver = false
var mpAttackTimer = 0.0
var mpCell: CGFloat = 52
var mpTouch: [ObjectIdentifier: (p: Int, start: CGPoint, r: Int, c: Int, swiped: Bool)] = [:]
var mpBarFill: [SKSpriteNode?] = [nil, nil]
var mpHPLabel: [SKLabelNode?] = [nil, nil]
var mpCenterLabel: SKLabelNode? = nil
var mpAttackRing: SKShapeNode? = nil
var mpAttackInterval = 14.0
var mpSelected: [(r: Int, c: Int)?] = [nil, nil]
var mpSelectRing: [SKShapeNode?] = [nil, nil]

extension GameScene {
    var mpCols: Int { 6 }
    var mpRows: Int { 6 }
    func mpCenterY(_ p: Int) -> CGFloat { size.height * (p == 0 ? 0.255 : 0.745) }
    func mpPos(_ p: Int, _ r: Int, _ c: Int) -> CGPoint {
        let x = size.width / 2 + (CGFloat(c) - 2.5) * mpCell
        let off = (CGFloat(r) - 2.5) * mpCell
        return CGPoint(x: x, y: mpCenterY(p) + (p == 0 ? off : -off))
    }
    func mpCellAt(_ point: CGPoint) -> (p: Int, r: Int, c: Int)? {
        let p = point.y < size.height / 2 ? 0 : 1
        let c = Int(floor((point.x - (size.width / 2 - 3 * mpCell)) / mpCell))
        let dy = p == 0 ? point.y - (mpCenterY(p) - 3 * mpCell)
                        : (mpCenterY(p) + 3 * mpCell) - point.y
        let r = Int(floor(dy / mpCell))
        guard (0..<mpCols).contains(c), (0..<mpRows).contains(r) else { return nil }
        return (p, r, c)
    }

    func startMulti(_ mode: String) {
        playStone()
        clearOverlay()   // 1.0.2: el menú NO se queda en el medio
        mpMode = mode; v100Mode = mode; mpActive = true; mpOver = false
        mpHearts = 10; mpBusy = [false, false]; mpTouch = [:]; mpSelected = [nil, nil]
        mpAttackTimer = 14; mpAttackInterval = 14
        if mode == "guerra" { mpHP = [300, 300]; mpMaxHP = [300, 300] }
        else { mpHP = [1200, 1]; mpMaxHP = [1200, 3] }   // 1.0.3 fase 1: 300 x4
        state = .playing; combat = nil; levelSpec = nil; gravity = .down
        hudNode.isHidden = true; setCaonaHUDVisible(false)
        clearGems(); setBoardVisible(false)
        setBackground("fondo-menu-noche")
        mpRoot?.removeFromParent()
        let root = SKNode(); root.zPosition = 20; addChild(root); mpRoot = root
        mpCell = min((size.width - 24) / 6, (size.height / 2 - 118) / 6)
        // Divisor central de piedra.
        let div = SKSpriteNode(color: UIColor(red: 0.30, green: 0.24, blue: 0.16, alpha: 1),
                               size: CGSize(width: size.width, height: 5))
        div.position = CGPoint(x: size.width / 2, y: size.height / 2)
        root.addChild(div)
        for p in 0...1 { mpBuildBoard(p, root) }
        mpBuildHeaders(root)
        for p in 0...1 {
            let ring = SKShapeNode(rectOf: CGSize(width: mpCell * 0.98, height: mpCell * 0.98),
                                   cornerRadius: 10)
            ring.fillColor = .clear; ring.strokeColor = gold; ring.lineWidth = 3
            ring.zPosition = 5; ring.isHidden = true
            root.addChild(ring); mpSelectRing[p] = ring
        }
        // 1.0.5: botón de PAUSA piedra en vez de la X (William),
        // en el divisor, alcanzable por ambos jugadores.
        let exit = makeButton(name: "btnMPPause", text: "❚❚", width: 52, height: 42, fontSize: 16)
        exit.position = CGPoint(x: size.width - 32, y: size.height / 2)
        exit.name = "btnMPPause"; root.addChild(exit)
        mpRefreshBars()
        if mode == "guerra" {
            floatingText(t100("Sombra VS · ¡a jugar los dos!", "Sombra VS · both play!"),
                at: CGPoint(x: size.width / 2, y: size.height / 2 + 34), size: 17, color: gold)
        }
    }

    func mpBuildBoard(_ p: Int, _ root: SKNode) {
        // Marco de piedra del tablero.
        let frame = SKShapeNode(rectOf: CGSize(width: mpCell * 6 + 14, height: mpCell * 6 + 14),
                                cornerRadius: 14)
        frame.position = CGPoint(x: size.width / 2, y: mpCenterY(p))
        frame.fillColor = piedra.withAlphaComponent(0.92)
        frame.strokeColor = p == 0 ? UIColor(red: 0.55, green: 0.48, blue: 0.38, alpha: 1)
                                   : UIColor(red: 0.62, green: 0.42, blue: 0.95, alpha: 1)
        frame.lineWidth = 3
        root.addChild(frame)
        // Tablero inicial sin matches regalados.
        var g = [Int](repeating: 0, count: mpCols * mpRows)
        for r in 0..<mpRows { for c in 0..<mpCols {
            var t = Int.random(in: 0...4)
            while (c >= 2 && g[r * 6 + c - 1] == t && g[r * 6 + c - 2] == t)
               || (r >= 2 && g[(r - 1) * 6 + c] == t && g[(r - 2) * 6 + c] == t) {
                t = Int.random(in: 0...4)
            }
            g[r * 6 + c] = t
        } }
        mpGrid[p] = g
        mpNodes[p] = [SKSpriteNode?](repeating: nil, count: mpCols * mpRows)
        for r in 0..<mpRows { for c in 0..<mpCols {
            let n = mpGemNode(g[r * 6 + c], p)
            n.position = mpPos(p, r, c)
            root.addChild(n); mpNodes[p][r * 6 + c] = n
        } }
    }

    func mpGemNode(_ type: Int, _ p: Int) -> SKSpriteNode {
        let n = safeSprite(type == Board.cemiType ? "gema-cemi"
                           : type == Board.sunType ? "gema-sol" : "gem\(type)",
                           fallback: gemColor(type))
        n.size = CGSize(width: mpCell * 0.94, height: mpCell * 0.94)
        n.zRotation = p == 0 ? 0 : .pi   // derechas para su jugador
        n.zPosition = 2
        return n
    }

    func mpHeader(_ root: SKNode, y: CGFloat, rotated: Bool,
                  art: String, tint: UIColor?, title: String, bar: Int) {
        let box = SKNode()
        box.position = CGPoint(x: size.width / 2, y: y)
        box.zRotation = rotated ? .pi : 0
        root.addChild(box)
        // 1.0.3: portrait redondo premium, marco piedra/oro centrado.
        let ringBack = SKShapeNode(circleOfRadius: 31)
        ringBack.position = CGPoint(x: -132, y: 0)
        ringBack.fillColor = piedra
        ringBack.strokeColor = gold.withAlphaComponent(0.85)
        ringBack.lineWidth = 3
        box.addChild(ringBack)
        let crop = SKCropNode()
        crop.position = CGPoint(x: -132, y: 0)
        let mask = SKShapeNode(circleOfRadius: 27)
        mask.fillColor = .white; mask.strokeColor = .white
        crop.maskNode = mask
        let face = safeSprite(art)
        face.size = CGSize(width: 58, height: 58)
        if let tint { face.color = tint; face.colorBlendFactor = 0.55 }
        crop.addChild(face); box.addChild(crop)
        if mpMode == "coop" {
            // Barra de ataque: anillo naranja alrededor del portrait.
            let track = SKShapeNode(circleOfRadius: 34)
            track.position = CGPoint(x: -132, y: 0)
            track.fillColor = .clear
            track.strokeColor = UIColor.black.withAlphaComponent(0.55)
            track.lineWidth = 4
            box.addChild(track)
            let ring = SKShapeNode()
            ring.position = CGPoint(x: -132, y: 0)
            ring.fillColor = .clear
            ring.strokeColor = UIColor(red: 1, green: 0.55, blue: 0.15, alpha: 1)
            ring.lineWidth = 4; ring.lineCap = .round
            box.addChild(ring); mpAttackRing = ring
        }
        let coop = mpMode == "coop"
        let ttl = makeLabel(title, size: coop ? 18 : 16, color: gold, display: true)
        ttl.position = CGPoint(x: 20, y: coop ? 30 : 20); box.addChild(ttl)
        if coop {
            let info = makeLabel("", size: 14, color: gold)
            info.position = CGPoint(x: 20, y: 9); box.addChild(info)
            mpCenterLabel = info
        }
        let back = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.65),
                                size: CGSize(width: 190, height: 15))
        back.position = CGPoint(x: 20, y: coop ? -12 : -6); box.addChild(back)
        let fill = SKSpriteNode(color: bar == 0 && mpMode == "guerra"
            ? UIColor(red: 0.75, green: 0.72, blue: 0.68, alpha: 1)
            : UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1),
            size: CGSize(width: 186, height: 11))
        fill.anchorPoint = CGPoint(x: 0, y: 0.5)
        fill.position = CGPoint(x: 20 - 93, y: coop ? -12 : -6); box.addChild(fill)
        mpBarFill[bar] = fill
        let hp = makeLabel("", size: 14, color: ink)
        hp.position = CGPoint(x: 20, y: coop ? -32 : -27); box.addChild(hp)
        mpHPLabel[bar] = hp
    }

    func mpBuildHeaders(_ root: SKNode) {
        if mpMode == "guerra" {
            mpHeader(root, y: mpCenterY(0) - mpCell * 3 - 52, rotated: false,
                     art: "sombra-negra", tint: nil,
                     title: t100("SOMBRA NEGRA", "BLACK SHADOW"), bar: 0)
            mpHeader(root, y: mpCenterY(1) + mpCell * 3 + 52, rotated: true,
                     art: "sombra-negra",
                     tint: UIColor(red: 0.62, green: 0.42, blue: 0.95, alpha: 1),
                     title: t100("SOMBRA VIOLETA", "VIOLET SHADOW"), bar: 1)
        } else {
            // Centro: Quebrantador compartido; jugadores a los lados.
            mpHeader(root, y: size.height / 2, rotated: false,
                     art: "diario-quebrantador", tint: nil,
                     title: "EL QUEBRANTADOR", bar: 0)
            for p in 0...1 {
                let l = makeLabel(p == 0 ? t100("JUGADOR 1", "PLAYER 1")
                                         : t100("JUGADOR 2", "PLAYER 2"),
                                  size: 15, color: gold, display: true)
                l.position = CGPoint(x: size.width / 2,
                    y: mpCenterY(p) + (p == 0 ? -mpCell * 3 - 30 : mpCell * 3 + 30))
                l.zRotation = p == 0 ? 0 : .pi
                root.addChild(l)
            }
        }
    }

    func mpRefreshBars() {
        if mpMode == "guerra" {
            for p in 0...1 {
                let f = max(0, CGFloat(mpHP[p]) / CGFloat(max(1, mpMaxHP[p])))
                mpBarFill[p]?.size.width = 186 * f
                mpHPLabel[p]?.text = "\(max(0, mpHP[p])) / \(mpMaxHP[p])"
            }
        } else {
            let f = max(0, CGFloat(mpHP[0]) / CGFloat(max(1, mpMaxHP[0])))
            mpBarFill[0]?.size.width = 186 * f
            mpHPLabel[0]?.text = "\(max(0, mpHP[0])) / \(mpMaxHP[0])"
            mpCenterLabel?.text = t100("Fase \(mpHP[1])/3 · ♥ \(mpHearts)",
                                       "Phase \(mpHP[1])/3 · ♥ \(mpHearts)")
            mpRefreshAttackRing()
        }
    }

    func mpRefreshAttackRing() {
        guard let ring = mpAttackRing else { return }
        let f = max(0.001, min(1, mpAttackTimer / max(0.001, mpAttackInterval)))
        // Se vacía según se acerca el ataque: lleno = falta mucho.
        let path = CGMutablePath()
        path.addArc(center: .zero, radius: 34, startAngle: .pi / 2,
                    endAngle: .pi / 2 + CGFloat(f) * 2 * .pi, clockwise: false)
        ring.path = path
        ring.strokeColor = f < 0.25
            ? UIColor(red: 1, green: 0.3, blue: 0.2, alpha: 1)
            : UIColor(red: 1, green: 0.55, blue: 0.15, alpha: 1)
    }

    // MARK: - Toques (dos dedos a la vez)
    func mpTouchesBegan(_ touches: Set<UITouch>) {
        for touch in touches {
            let point = touch.location(in: self)
            if !mpOver, abs(point.x - (size.width - 32)) < 32,
               abs(point.y - size.height / 2) < 28 { playStone(); showPause(); return }
            if mpOver {
                if abs(point.x - size.width / 2) < 90,
                   abs(point.y - (size.height / 2 - 8)) < 26 { startMulti(mpMode); return }
                if abs(point.x - size.width / 2) < 90,
                   abs(point.y - (size.height / 2 - 68)) < 26 { mpExit(); return }
                continue
            }
            guard let cell = mpCellAt(point), !mpBusy[cell.p] else { continue }
            mpTouch[ObjectIdentifier(touch)] =
                (cell.p, point, cell.r, cell.c, false)
        }
    }
    func mpTouchesMoved(_ touches: Set<UITouch>) {
        for touch in touches {
            let id = ObjectIdentifier(touch)
            guard var t = mpTouch[id], !t.swiped, !mpBusy[t.p], !mpOver else { continue }
            let point = touch.location(in: self)
            // 1.0.3: el dedo manda en pantalla para AMBOS. Violeta está
            // frente a frente: su fila crece hacia el centro (dy se
            // invierte), pero las columnas NO se invierten — invertir dx
            // hacía que la gema se moviera contra su dedo.
            let dx = point.x - t.start.x
            var dy = point.y - t.start.y
            if t.p == 1 { dy = -dy }
            guard max(abs(dx), abs(dy)) > 12 else { continue }
            let r2 = abs(dx) > abs(dy) ? t.r : t.r + (dy > 0 ? 1 : -1)
            let c2 = abs(dx) > abs(dy) ? t.c + (dx > 0 ? 1 : -1) : t.c
            guard (0..<mpRows).contains(r2), (0..<mpCols).contains(c2) else { continue }
            t.swiped = true; mpTouch[id] = t
            mpClearSelection(t.p)
            mpSwap(t.p, t.r, t.c, r2, c2)
        }
    }
    func mpClearSelection(_ p: Int) {
        mpSelected[p] = nil; mpSelectRing[p]?.isHidden = true
    }
    func mpTouchesEnded(_ touches: Set<UITouch>) {
        for touch in touches {
            let id = ObjectIdentifier(touch)
            defer { mpTouch[id] = nil }
            guard let t = mpTouch[id], !t.swiped, !mpBusy[t.p], !mpOver,
                  let cell = mpCellAt(touch.location(in: self)),
                  cell.p == t.p, cell.r == t.r, cell.c == t.c else { continue }
            // Toque-toque como alternativa al swipe, igual para violeta.
            if let sel = mpSelected[t.p],
               abs(sel.r - t.r) + abs(sel.c - t.c) == 1 {
                mpClearSelection(t.p)
                mpSwap(t.p, sel.r, sel.c, t.r, t.c)
            } else {
                mpSelected[t.p] = (t.r, t.c)
                mpSelectRing[t.p]?.position = mpPos(t.p, t.r, t.c)
                mpSelectRing[t.p]?.isHidden = false
                playStone()
            }
        }
    }

    func mpSwap(_ p: Int, _ r: Int, _ c: Int, _ r2: Int, _ c2: Int) {
        mpBusy[p] = true
        let a = r * 6 + c, b = r2 * 6 + c2
        mpGrid[p].swapAt(a, b); mpNodes[p].swapAt(a, b)
        SoundEngine.shared.play("swap", volume: 0.7)
        mpAnimate(p, [a, b], 0.14) { [weak self] in
            guard let self, mpActive else { return }
            if self.mpMatches(p).isEmpty {
                // Sin match: se devuelve (sin gravedad que acomode).
                mpGrid[p].swapAt(a, b); mpNodes[p].swapAt(a, b)
                SoundEngine.shared.play("denied", volume: 0.6)
                self.mpAnimate(p, [a, b], 0.14) { mpBusy[p] = false }
            } else {
                self.mpResolve(p, chain: 1)
            }
        }
    }

    func mpAnimate(_ p: Int, _ idx: [Int], _ dur: TimeInterval,
                   done: @escaping () -> Void) {
        var pending = idx.count
        if pending == 0 { done(); return }
        for i in idx {
            guard let n = mpNodes[p][i] else { pending -= 1; continue }
            n.run(SKAction.move(to: mpPos(p, i / 6, i % 6), duration: dur)) {
                pending -= 1; if pending == 0 { done() }
            }
        }
        if pending == 0 { done() }
    }

    func mpMatches(_ p: Int) -> Set<Int> {
        // Cemí/sol comodines como en Adventure: ventana de 3 con al
        // menos 2 gemas normales iguales; la especial completa.
        var out = Set<Int>()
        let g = mpGrid[p]
        func window(_ idx: [Int]) {
            let normals = idx.map { g[$0] }.filter { (0...4).contains($0) }
            if normals.count >= 2, Set(normals).count == 1 { out.formUnion(idx) }
        }
        for r in 0..<mpRows { for c in 0..<(mpCols - 2) {
            window([r * 6 + c, r * 6 + c + 1, r * 6 + c + 2])
        } }
        for r in 0..<(mpRows - 2) { for c in 0..<mpCols {
            window([r * 6 + c, (r + 1) * 6 + c, (r + 2) * 6 + c])
        } }
        return out
    }

    func mpResolve(_ p: Int, chain: Int) {
        let hits = mpMatches(p)
        if hits.isEmpty || mpOver { mpBusy[p] = false; return }
        let perGem = [5, 3, 3, 3, 3]
        var dmg = 0, greens = 0, cemis = 0, suns = 0
        for i in hits {
            let t = mpGrid[p][i]
            if t == Board.cemiType { cemis += 1; dmg += 40 }
            else if t == Board.sunType { suns += 1; dmg += 25 }
            else if (0...4).contains(t) { dmg += perGem[t] }
            if t == 2 { greens += 1 }
        }
        dmg *= chain
        if cemis > 0 || suns > 0 {
            SoundEngine.shared.play("special", volume: 0.85)
            floatingText(cemis > 0 ? t100("¡CEMÍ!", "CEMÍ!") : t100("¡SOL!", "SUN!"),
                at: CGPoint(x: size.width / 2, y: mpCenterY(p)), size: 26, color: gold)
        }
        SoundEngine.shared.play(chain > 1 ? "chain" : "match", volume: 0.8)
        haptic(.light)
        mpDamage(from: p, amount: dmg, greens: greens, chain: chain, suns: suns)
        for i in hits {
            mpGrid[p][i] = -1
            if let n = mpNodes[p][i] {
                n.run(SKAction.sequence([
                    SKAction.group([SKAction.scale(to: 1.25, duration: 0.10),
                                    SKAction.fadeOut(withDuration: 0.16)]),
                    SKAction.removeFromParent()]))
                mpNodes[p][i] = nil
            }
        }
        run(SKAction.sequence([SKAction.wait(forDuration: 0.18), SKAction.run { [weak self] in
            guard let self, mpActive, !mpOver else { mpBusy[p] = false; return }
            // Caen hacia su jugador y entra relleno por el borde contrario.
            var moved: [Int] = []
            var refill: [Int] = []
            for c in 0..<self.mpCols {
                var write = 0
                for r in 0..<self.mpRows where mpGrid[p][r * 6 + c] >= 0 {
                    if write != r {
                        mpGrid[p][write * 6 + c] = mpGrid[p][r * 6 + c]
                        mpNodes[p][write * 6 + c] = mpNodes[p][r * 6 + c]
                        mpGrid[p][r * 6 + c] = -1; mpNodes[p][r * 6 + c] = nil
                    }
                    write += 1
                }
                for r in write..<self.mpRows {
                    refill.append(r * 6 + c)
                    let t = Int.random(in: 0...4)
                    mpGrid[p][r * 6 + c] = t
                    let n = self.mpGemNode(t, p)
                    let target = self.mpPos(p, r, c)
                    n.position = CGPoint(x: target.x,
                        y: target.y + (p == 0 ? mpCell * 2 : -mpCell * 2))
                    mpRoot?.addChild(n); mpNodes[p][r * 6 + c] = n
                }
                for r in 0..<self.mpRows { moved.append(r * 6 + c) }
            }
            // 1.0.3: cemí/sol entran con el relleno (máx. 1 de cada
            // una por tablero, 18% por relleno como en Adventure).
            if !refill.isEmpty, Double.random(in: 0...1) < 0.18 {
                let hasCemi = mpGrid[p].contains(Board.cemiType)
                let hasSun = mpGrid[p].contains(Board.sunType)
                var options: [Int] = []
                if !hasCemi { options.append(Board.cemiType) }
                if !hasSun { options.append(Board.sunType) }
                if let special = options.randomElement(),
                   let slot = refill.randomElement() {
                    mpGrid[p][slot] = special
                    mpNodes[p][slot]?.removeFromParent()
                    let n = self.mpGemNode(special, p)
                    let target = self.mpPos(p, slot / 6, slot % 6)
                    n.position = CGPoint(x: target.x,
                        y: target.y + (p == 0 ? mpCell * 2 : -mpCell * 2))
                    mpRoot?.addChild(n); mpNodes[p][slot] = n
                }
            }
            self.mpAnimate(p, moved, 0.20) { [weak self] in
                self?.mpResolve(p, chain: chain + 1)
            }
        }]))
    }

    func mpDamage(from p: Int, amount: Int, greens: Int, chain: Int, suns: Int = 0) {
        if mpMode == "guerra" {
            let foe = 1 - p
            mpHP[foe] -= amount
            if greens >= 4 { mpHP[p] = min(mpMaxHP[p], mpHP[p] + 10) }
            if suns > 0 { mpHP[p] = min(mpMaxHP[p], mpHP[p] + 15 * suns) }
            floatingText("-\(amount)" + (chain > 1 ? " x\(chain)" : ""),
                at: CGPoint(x: size.width / 2,
                            y: mpCenterY(foe) + (foe == 0 ? -mpCell * 3 - 52
                                                         : mpCell * 3 + 52)),
                size: 22, color: gold)
            mpRefreshBars()
            if mpHP[foe] <= 0 {
                mpEnd(title: p == 0 ? t100("¡GANA LA NEGRA!", "BLACK WINS!")
                                    : t100("¡GANA LA VIOLETA!", "VIOLET WINS!"))
            }
        } else {
            mpHP[0] -= amount
            if greens >= 4 { mpHearts = min(10, mpHearts + 1) }
            if suns > 0 { mpHearts = min(10, mpHearts + suns) }
            floatingText("-\(amount)" + (chain > 1 ? " x\(chain)" : ""),
                at: CGPoint(x: size.width / 2 - 132, y: size.height / 2 - 48),
                size: 22, color: gold)
            mpRefreshBars()
            if mpHP[0] <= 0 {
                if mpHP[1] >= 3 {
                    mpEnd(title: t100("¡QUEBRANTADOR DERROTADO!",
                                      "QUEBRANTADOR DEFEATED!"))
                } else {
                    mpHP[1] += 1
                    let base = [0, 300, 400, 500][mpHP[1]]
                    mpMaxHP[0] = base * 4; mpHP[0] = mpMaxHP[0]
                    mpHearts = min(10, mpHearts + 2)
                    mpAttackInterval = [0, 14, 12, 10][mpHP[1]]; mpAttackTimer = mpAttackInterval
                    SoundEngine.shared.play("warning", volume: 0.8)
                    floatingText(t100("¡Fase \(mpHP[1])/3!", "Phase \(mpHP[1])/3!"),
                        at: CGPoint(x: size.width / 2 + 20, y: size.height / 2 - 52),
                        size: 24, color: gold)
                    mpRefreshBars()
                }
            }
        }
    }

    func mpTick(_ dt: TimeInterval) {
        guard mpActive, mpMode == "coop", !mpOver else { return }
        mpAttackTimer -= dt
        mpRefreshAttackRing()
        if mpAttackTimer <= 0 {
            mpAttackInterval = [0, 14, 12, 10][max(1, min(3, mpHP[1]))]
            mpAttackTimer = mpAttackInterval
            mpHearts -= 1
            SoundEngine.shared.play("hurt", volume: 0.8); haptic(.rigid)
            floatingText(t100("¡El Quebrantador ataca! ♥ \(mpHearts)",
                              "Quebrantador attacks! ♥ \(mpHearts)"),
                at: CGPoint(x: size.width / 2 + 20, y: size.height / 2 - 52),
                size: 18, color: UIColor(red: 1, green: 0.45, blue: 0.4, alpha: 1))
            mpRefreshBars()
            if mpHearts <= 0 {
                mpEnd(title: t100("EL QUEBRANTADOR GANA", "QUEBRANTADOR WINS"))
            }
        }
    }

    func mpEnd(title: String) {
        guard !mpOver else { return }
        mpOver = true
        SoundEngine.shared.play("victory", volume: 0.8)
        // La X de salir/pausa no compite con el menú final.
        mpRoot?.childNode(withName: "btnMPExit")?.isHidden = true
        for p in 0...1 { mpClearSelection(p) }
        // Panel piedra compacto y centrado; banner más bajo, sin
        // hueco arriba ni solape con tableros/X.
        let panel = SKNode()
        panel.position = CGPoint(x: size.width / 2, y: size.height / 2)
        panel.zPosition = 40
        let fondo = safeSprite(MenuStyle.panelTexture, fallback: piedra)
        fondo.size = CGSize(width: 300, height: 252)
        fondo.centerRect = MenuStyle.panelCenterRect
        panel.addChild(fondo)
        mpRoot?.addChild(panel)
        let ttl = makeLabel(title, size: 23, color: gold, wrapWidth: 260, display: true)
        ttl.position = CGPoint(x: 0, y: 62); panel.addChild(ttl)
        let again = makeButton(name: "btnMPAgain", text: t100("Rejugar", "Play again"),
                               width: 180, height: 46, fontSize: 17, active: true)
        again.position = CGPoint(x: 0, y: -8); panel.addChild(again)
        let menu = makeButton(name: "btnMPMenu", text: tx(.back),
                              width: 180, height: 46, fontSize: 17)
        menu.position = CGPoint(x: 0, y: -68); panel.addChild(menu)
    }

    func mpExit() {
        playStone()
        mpActive = false; mpMode = ""; v100Mode = ""; mpOver = false
        mpRoot?.removeFromParent(); mpRoot = nil
        showMenu()
    }
}
