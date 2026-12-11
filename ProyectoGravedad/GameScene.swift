import SpriteKit
import UIKit
import CoreMotion

// Proyecto Gravedad — prototipo 0.1.0. Solo mecánica, sin RPG todavía.
// La pregunta que este prototipo tiene que contestar es una: ¿el giro se
// SIENTE brutal en la mano? Todo lo demás (arte, puntos, niveles) está al
// servicio de eso.
//
// Cómo funciona el giro, en corto:
//  · La app nunca rota la interfaz (portrait bloqueado en iOS). El tablero
//    está fijo al aparato y CoreMotion dice hacia dónde apunta la gravedad
//    real. Cuando el eje dominante cambia con suficiente ángulo, suficiente
//    margen sobre el otro eje (histéresis) y se mantiene un instante, la
//    gravedad del juego cambia: las gemas se despegan, caen escalonadas,
//    aterrizan con rebote corto y se resuelven los matches/cadenas que el
//    giro haya creado. Girar PARA provocar matches es la jugada estrella.
//  · Teléfono plano (gravedad en z) = no pasa nada.
//  · Los botones ↺ ↻ no apagan el sensor: suman un offset manual de
//    cuartos de vuelta a la orientación física. Predecible siempre:
//    gravedad del juego = gravedad física + offset. En pausa hay
//    "Centrar sensor" para volver el offset a cero.
//  · Si giras a mitad de una animación, el giro se encola y se aplica en
//    cuanto el tablero queda quieto. Nunca se corrompe ni se pierde.

final class GameScene: SKScene {

    private enum GameState { case splash, title, playing, paused, gameOver }

    // MARK: - Estado

    private var state: GameState = .splash
    private var board = Board()
    private var gravity: Gravity = .down          // gravedad del juego
    private var physicalGravity: Gravity = .down  // lo que dice el sensor
    private var manualOffset = 0                  // cuartos de vuelta de ↺ ↻
    private var pendingGravity: Gravity?          // giro encolado durante animación
    private var busy = false                      // animando: input de tablero en espera

    private var score = 0
    private var hearts = 10   // cada gema expulsada cuesta uno; cadena x2+ devuelve uno
    private var maxChain = 0
    private var elapsed: TimeInterval = 0         // tiempo activo (sin animaciones)
    private var lineTimer: TimeInterval = 0
    private var lastLevel = 1
    private var wasDanger = false
    private var graceUsed = false   // gracia de línea tras girar, una por ciclo
    private var lastUpdate: TimeInterval = 0

    // Ajustes (pausa)
    private var sensibilidadAlta = false
    private var vibracion = true

    // Sensor
    private let motion = CMMotionManager()
    private var candidate: Gravity?
    private var candidateSince: TimeInterval = 0

    // MARK: - Nodos y medidas

    private var cell: CGFloat = 50
    private var boardCenter = CGPoint.zero
    private let gemLayer = SKNode()
    private let effectsLayer = SKNode()
    private let hudNode = SKNode()                // rota para leerse derecho
    private var overlay: SKNode?
    private var backgroundNode: SKSpriteNode?
    private var panelNode: SKSpriteNode?
    private var frameNode: SKShapeNode?
    private var cellNodes: [(Pos, SKShapeNode)] = []
    private var didBuildLayout = false
    private var nodesByID: [Int: SKSpriteNode] = [:]
    private var gravityEdge = SKSpriteNode(color: .systemYellow, size: CGSize(width: 10, height: 6))

    private let scoreLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    private var progressBG = SKSpriteNode(color: UIColor.white.withAlphaComponent(0.15),
                                          size: CGSize(width: 220, height: 5))
    private var progressBar = SKSpriteNode(color: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1.0),
                                           size: CGSize(width: 220, height: 5))
    private var btnCCW = SKNode()
    private var btnCW = SKNode()
    private var btnLine = SKNode()
    private var btnPause = SKNode()

    private let gold = UIColor(red: 1.0, green: 0.82, blue: 0.35, alpha: 1.0)
    private let ink = UIColor(red: 0.96, green: 0.93, blue: 0.86, alpha: 1.0)
    private let scoreFormatter: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .decimal
        return f
    }()

    // Tacto
    private var touchStart: CGPoint?
    private var touchCell: Pos?
    private var didSwipe = false
    private var selectedID: Int?

    // MARK: - Ritmo / balance

    private var level: Int { 1 + Int(elapsed / 55.0) }

    /// Segundos entre líneas nuevas. Empieza tranquilo y aprieta poco a
    /// poco. Con gravedad lateral la profundidad baja de 8 a 6 y la línea
    /// trae 8 gemas en vez de 6, así que el intervalo se estira x1.5:
    /// girar de lado tiene que ser una decisión interesante, no una trampa.
    private var lineInterval: TimeInterval {
        let base = max(3.5, 9.0 - elapsed / 50.0)
        return gravity.isVertical ? base : base * 1.5
    }

    private var effectiveGravity: Gravity { physicalGravity.rotated(by: manualOffset) }

    // MARK: - Arranque

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        if didBuildLayout { return }
        // Última línea de defensa: nunca construir layout con tamaño cero.
        if size.width < 100 || size.height < 100 {
            size = UIScreen.main.bounds.size
        }
        didBuildLayout = true
        backgroundColor = UIColor(red: 0.04, green: 0.03, blue: 0.08, alpha: 1.0)

        let defaults = UserDefaults.standard
        defaults.register(defaults: ["sonido": true, "vibracion": true, "sensibilidadAlta": false])
        SoundEngine.shared.enabled = defaults.bool(forKey: "sonido")
        vibracion = defaults.bool(forKey: "vibracion")
        sensibilidadAlta = defaults.bool(forKey: "sensibilidadAlta")

        // Tablero fijo al centro del aparato. El ancho manda: tienen que
        // quedar márgenes laterales para el HUD cuando la gravedad es de
        // lado (ahí el "arriba" del jugador es un borde lateral estrecho).
        updateBoardMetrics()

        buildBackground()
        buildBoardFurniture()
        gemLayer.zPosition = 5
        effectsLayer.zPosition = 10
        addChild(gemLayer)
        addChild(effectsLayer)
        buildHUD()

        if motion.isDeviceMotionAvailable {
            motion.deviceMotionUpdateInterval = 1.0 / 30.0
            motion.startDeviceMotionUpdates()
        }

        showSplash()
    }

    private func updateBoardMetrics() {
        let raw = min((size.width - 88) / CGFloat(Board.cols),
                      (size.height - 240) / CGFloat(Board.rows))
        // Clamp duro: ningún tamaño derivado cero/negativo llega a un nodo.
        cell = max(40, min(58, raw.isFinite ? raw : 40))
        boardCenter = CGPoint(x: size.width / 2, y: size.height / 2)
    }

    override func didChangeSize(_ oldSize: CGSize) {
        super.didChangeSize(oldSize)
        guard didBuildLayout, size.width >= 100, size.height >= 100,
              size != oldSize else { return }
        // Recolocar lo esencial sin tocar tablero lógico ni partida.
        updateBoardMetrics()
        if let bg = backgroundNode {
            let tex = bg.texture?.size() ?? size
            let tw = max(1, tex.width), th = max(1, tex.height)
            let scale = max(size.width / tw, size.height / th)
            bg.size = CGSize(width: max(1, tw * scale), height: max(1, th * scale))
            bg.position = boardCenter
        }
        let w = cell * CGFloat(Board.cols), h = cell * CGFloat(Board.rows)
        panelNode?.size = CGSize(width: w + 28, height: h + 28)
        panelNode?.position = boardCenter
        frameNode?.path = CGPath(roundedRect: CGRect(x: -(w + 28) / 2, y: -(h + 28) / 2,
                                                     width: w + 28, height: h + 28),
                                 cornerWidth: 18, cornerHeight: 18, transform: nil)
        frameNode?.position = boardCenter
        let side = max(10, cell - 5)
        for (pos, node) in cellNodes {
            node.path = CGPath(roundedRect: CGRect(x: -side / 2, y: -side / 2,
                                                   width: side, height: side),
                               cornerWidth: 9, cornerHeight: 9, transform: nil)
            node.position = cellCenter(pos)
        }
        for entry in board.allGems {
            if let node = nodesByID[entry.gem.id] {
                node.removeAllActions()
                node.setScale(1)
                node.alpha = 1
                node.size = CGSize(width: max(10, cell * 0.96), height: max(10, cell * 0.96))
                node.position = cellCenter(entry.pos)
            }
        }
        hudNode.position = boardCenter
        overlay?.position = boardCenter
        placeHUD(animated: false)
        updateGravityEdge()
    }

    private func buildBackground() {
        let bg = SKSpriteNode(imageNamed: "background")
        let tex = bg.texture?.size() ?? size
        let tw = max(1, tex.width), th = max(1, tex.height)
        let scale = max(size.width / tw, size.height / th)
        bg.size = CGSize(width: max(1, tw * scale), height: max(1, th * scale))
        bg.position = CGPoint(x: size.width / 2, y: size.height / 2)
        bg.zPosition = -10
        backgroundNode = bg
        addChild(bg)
    }

    private func buildBoardFurniture() {
        let w = cell * CGFloat(Board.cols)
        let h = cell * CGFloat(Board.rows)

        let panel = SKSpriteNode(imageNamed: "panel")
        panel.size = CGSize(width: w + 28, height: h + 28)
        panel.position = boardCenter
        panel.zPosition = 0
        panelNode = panel
        addChild(panel)

        for y in 0..<Board.rows {
            for x in 0..<Board.cols {
                let side = max(10, cell - 5)
                let c = SKShapeNode(rectOf: CGSize(width: side, height: side), cornerRadius: 9)
                c.fillColor = UIColor.black.withAlphaComponent(0.38)
                c.strokeColor = UIColor.white.withAlphaComponent(0.07)
                c.lineWidth = 1
                c.position = cellCenter(Pos(x: x, y: y))
                c.zPosition = 1
                cellNodes.append((Pos(x: x, y: y), c))
                addChild(c)
            }
        }

        let frame = SKShapeNode(rectOf: CGSize(width: w + 28, height: h + 28), cornerRadius: 18)
        frame.fillColor = .clear
        frame.strokeColor = gold.withAlphaComponent(0.55)
        frame.lineWidth = 2
        frame.position = boardCenter
        frame.zPosition = 2
        frameNode = frame
        addChild(frame)

        gravityEdge.zPosition = 3
        addChild(gravityEdge)
        updateGravityEdge()
    }

    /// Barra dorada en el borde hacia el que cae todo. Es el indicador de
    /// gravedad: sutil, pero siempre sabes dónde está el "abajo". En
    /// peligro se pone roja y pulsa.
    private func updateGravityEdge() {
        let w = cell * CGFloat(Board.cols)
        let h = cell * CGFloat(Board.rows)
        switch gravity {
        case .down:
            gravityEdge.size = CGSize(width: w + 10, height: 6)
            gravityEdge.position = CGPoint(x: boardCenter.x, y: boardCenter.y - h / 2 - 11)
        case .up:
            gravityEdge.size = CGSize(width: w + 10, height: 6)
            gravityEdge.position = CGPoint(x: boardCenter.x, y: boardCenter.y + h / 2 + 11)
        case .left:
            gravityEdge.size = CGSize(width: 6, height: h + 10)
            gravityEdge.position = CGPoint(x: boardCenter.x - w / 2 - 11, y: boardCenter.y)
        case .right:
            gravityEdge.size = CGSize(width: 6, height: h + 10)
            gravityEdge.position = CGPoint(x: boardCenter.x + w / 2 + 11, y: boardCenter.y)
        }
    }

    private func cellCenter(_ p: Pos) -> CGPoint {
        CGPoint(x: boardCenter.x + (CGFloat(p.x) - 2.5) * cell,
                y: boardCenter.y + (CGFloat(p.y) - 3.5) * cell)
    }

    private func cellAt(_ point: CGPoint) -> Pos? {
        let x = Int(floor((point.x - boardCenter.x) / cell + 3.0))
        let y = Int(floor((point.y - boardCenter.y) / cell + 4.0))
        let p = Pos(x: x, y: y)
        return board.inBounds(p) ? p : nil
    }

    // MARK: - HUD que se reorienta

    private func hudAngle(_ g: Gravity) -> CGFloat {
        switch g {
        case .down: return 0
        case .right: return .pi / 2
        case .up: return .pi
        case .left: return -.pi / 2
        }
    }

    private func buildHUD() {
        hudNode.position = boardCenter
        hudNode.zPosition = 20
        addChild(hudNode)

        scoreLabel.fontSize = 19
        scoreLabel.fontColor = ink
        scoreLabel.verticalAlignmentMode = .center
        scoreLabel.horizontalAlignmentMode = .center
        hudNode.addChild(scoreLabel)

        progressBar.anchorPoint = CGPoint(x: 0, y: 0.5)
        progressBar.xScale = 0
        hudNode.addChild(progressBG)
        hudNode.addChild(progressBar)

        btnCCW = makeCircleButton(name: "btnCCW", text: "↺")
        btnCW = makeCircleButton(name: "btnCW", text: "↻")
        btnLine = makeButton(name: "btnLine", text: "+ LÍNEA", width: 96, height: 42, fontSize: 16)
        btnPause = makeCircleButton(name: "btnPause", text: "❚❚")
        [btnCCW, btnCW, btnLine, btnPause].forEach { hudNode.addChild($0) }

        hudNode.isHidden = true
        placeHUD(animated: false)
        updateHUD()
    }

    /// El HUD vive en "coordenadas del jugador" dentro de hudNode: arriba
    /// es en contra de la gravedad, abajo es hacia la gravedad. Al girar,
    /// hudNode rota y estos puestos se recalculan porque los márgenes
    /// laterales son mucho más estrechos que los de arriba/abajo.
    private func placeHUD(animated: Bool) {
        let vertical = gravity.isVertical
        let half = (vertical ? size.height : size.width) / 2
        let scoreY = half - (vertical ? 62 : 21)
        let barY = half - (vertical ? 88 : 39)
        let buttonsY = -(half - (vertical ? 54 : 23))

        let spots: [(SKNode, CGPoint)] = [
            (scoreLabel, CGPoint(x: 0, y: scoreY)),
            (progressBG, CGPoint(x: 0, y: barY)),
            (progressBar, CGPoint(x: -110, y: barY)),
            (btnCCW, CGPoint(x: -152, y: buttonsY)),
            (btnLine, CGPoint(x: -54, y: buttonsY)),
            (btnPause, CGPoint(x: 50, y: buttonsY)),
            (btnCW, CGPoint(x: 152, y: buttonsY)),
        ]
        for (node, point) in spots {
            if animated {
                node.run(SKAction.move(to: point, duration: 0.30))
            } else {
                node.position = point
            }
        }
    }

    private func updateHUD() {
        let pts = scoreFormatter.string(from: NSNumber(value: score)) ?? "\(score)"
        let chain = maxChain > 1 ? "  ·  x\(maxChain)" : ""
        scoreLabel.text = "♥ \(hearts)  ·  \(pts) pts\(chain)  ·  nivel \(level)"
    }

    // MARK: - Botones y texto

    private func makeLabel(_ text: String, size fontSize: CGFloat,
                           color: UIColor? = nil, heavy: Bool = true) -> SKLabelNode {
        let l = SKLabelNode(fontNamed: heavy ? "AvenirNext-Heavy" : "AvenirNext-DemiBold")
        l.text = text
        l.fontSize = fontSize
        l.fontColor = color ?? ink
        l.verticalAlignmentMode = .center
        l.horizontalAlignmentMode = .center
        return l
    }

    private func makeButton(name: String, text: String, width: CGFloat,
                            height: CGFloat = 46, fontSize: CGFloat = 18) -> SKNode {
        let node = SKNode()
        node.name = name
        let bg = SKShapeNode(rectOf: CGSize(width: width, height: height), cornerRadius: height / 2)
        bg.fillColor = UIColor(red: 0.13, green: 0.10, blue: 0.24, alpha: 0.92)
        bg.strokeColor = gold.withAlphaComponent(0.8)
        bg.lineWidth = 1.5
        node.addChild(bg)
        node.addChild(makeLabel(text, size: fontSize))
        return node
    }

    private func makeCircleButton(name: String, text: String) -> SKNode {
        let node = SKNode()
        node.name = name
        let bg = SKShapeNode(circleOfRadius: 21)
        bg.fillColor = UIColor(red: 0.13, green: 0.10, blue: 0.24, alpha: 0.92)
        bg.strokeColor = gold.withAlphaComponent(0.8)
        bg.lineWidth = 1.5
        node.addChild(bg)
        node.addChild(makeLabel(text, size: 19))
        return node
    }

    private func buttonName(at point: CGPoint) -> String? {
        // Si hay menú abierto, sus botones mandan: el HUD sigue debajo del
        // velo y no debe robar toques (de lado, los márgenes son estrechos
        // y alguna zona puede solaparse).
        var fallback: String?
        for node in nodes(at: point) {
            var current: SKNode? = node
            var found: String?
            var inOverlay = false
            while let c = current {
                if found == nil, let name = c.name, name.hasPrefix("btn") { found = name }
                if c === overlay { inOverlay = true }
                current = c.parent
            }
            if let found = found {
                if inOverlay { return found }
                if fallback == nil { fallback = found }
            }
        }
        return overlay == nil ? fallback : nil
    }

    // MARK: - Pantallas

    private func clearOverlay() {
        overlay?.removeFromParent()
        overlay = nil
    }

    /// Capa de menú centrada y rotada como el HUD, para que pausa y fin del
    /// juego se lean derechos aunque el teléfono esté de lado.
    private func makeOverlay(dim: CGFloat = 0.72) -> SKNode {
        clearOverlay()
        let node = SKNode()
        node.position = boardCenter
        node.zRotation = hudNode.zRotation
        node.zPosition = 50
        let shade = SKSpriteNode(color: UIColor.black.withAlphaComponent(dim),
                                 size: CGSize(width: 1600, height: 1600))
        node.addChild(shade)
        addChild(node)
        overlay = node
        return node
    }

    private func showSplash() {
        state = .splash
        hudNode.isHidden = true
        let node = makeOverlay(dim: 0.88)
        node.zRotation = 0
        let gem = SKSpriteNode(imageNamed: "gem4")
        gem.size = CGSize(width: 92, height: 92)
        gem.position = CGPoint(x: 0, y: 70)
        node.addChild(gem)
        let name = makeLabel("VANKONIG", size: 34, color: gold)
        name.position = CGPoint(x: 0, y: -18)
        node.addChild(name)
        let studios = makeLabel("S T U D I O S", size: 17)
        studios.position = CGPoint(x: 0, y: -52)
        node.addChild(studios)
        run(SKAction.sequence([SKAction.wait(forDuration: 1.15), SKAction.run { [weak self] in
            guard let self = self, self.state == .splash else { return }
            self.showTitle()
        }]))
    }

    private func showTitle() {
        state = .title
        hudNode.isHidden = true
        clearGems()
        let node = makeOverlay(dim: 0.45)
        node.zRotation = 0

        let proyecto = makeLabel("PROYECTO", size: 30, color: ink)
        proyecto.position = CGPoint(x: 0, y: 238)
        node.addChild(proyecto)
        let gravedad = makeLabel("GRAVEDAD", size: 54, color: gold)
        gravedad.position = CGPoint(x: 0, y: 186)
        node.addChild(gravedad)
        let proto = makeLabel("prototipo de mecánica · 0.1.0", size: 14,
                              color: ink.withAlphaComponent(0.7), heavy: false)
        proto.position = CGPoint(x: 0, y: 146)
        node.addChild(proto)

        for i in 0..<Board.gemTypes {
            let gem = SKSpriteNode(imageNamed: "gem\(i)")
            gem.size = CGSize(width: 58, height: 58)
            gem.position = CGPoint(x: CGFloat(i - 2) * 66, y: 82)
            let bob = SKAction.sequence([
                SKAction.wait(forDuration: Double(i) * 0.13),
                SKAction.repeatForever(SKAction.sequence([
                    SKAction.moveBy(x: 0, y: 7, duration: 0.9),
                    SKAction.moveBy(x: 0, y: -7, duration: 0.9),
                ])),
            ])
            gem.run(bob)
            node.addChild(gem)
        }

        let lines = [
            "Desliza las gemas de lado a lado",
            "Vira el teléfono para cambiar la gravedad",
            "Si una gema se sale, pierdes un corazón",
        ]
        for (i, text) in lines.enumerated() {
            let l = makeLabel(text, size: 17, heavy: false)
            l.position = CGPoint(x: 0, y: 6 - CGFloat(i) * 32)
            node.addChild(l)
        }

        let record = UserDefaults.standard.integer(forKey: "record")
        if record > 0 {
            let r = makeLabel("Récord: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts",
                              size: 16, color: gold)
            r.position = CGPoint(x: 0, y: -116)
            node.addChild(r)
        }

        let tap = makeLabel("TOCA PARA JUGAR", size: 24, color: gold)
        tap.position = CGPoint(x: 0, y: -186)
        tap.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.25, duration: 0.65),
            SKAction.fadeAlpha(to: 1.0, duration: 0.65),
        ])))
        node.addChild(tap)
    }

    private func showPause() {
        state = .paused
        let node = makeOverlay()
        let panel = SKShapeNode(rectOf: CGSize(width: 322, height: 372), cornerRadius: 22)
        panel.fillColor = UIColor(red: 0.09, green: 0.07, blue: 0.18, alpha: 0.97)
        panel.strokeColor = gold.withAlphaComponent(0.7)
        panel.lineWidth = 1.5
        node.addChild(panel)

        let title = makeLabel("PAUSA", size: 28, color: gold)
        title.position = CGPoint(x: 0, y: 152)
        node.addChild(title)

        let items: [(String, String)] = [
            ("btnResume", "Seguir jugando"),
            ("btnRestart", "Reiniciar"),
            ("btnSens", "Sensibilidad del giro: \(sensibilidadAlta ? "Alta" : "Normal")"),
            ("btnSound", "Sonido: \(SoundEngine.shared.enabled ? "Sí" : "No")"),
            ("btnHaptics", "Vibración: \(vibracion ? "Sí" : "No")"),
            ("btnCenter", manualOffset == 0 ? "Sensor centrado" : "Centrar sensor"),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 272, height: 42, fontSize: 16)
            b.position = CGPoint(x: 0, y: 102 - CGFloat(i) * 50)
            node.addChild(b)
        }
    }

    private func showGameOver(newRecord: Bool) {
        let node = makeOverlay(dim: 0.78)
        let panel = SKShapeNode(rectOf: CGSize(width: 322, height: 330), cornerRadius: 22)
        panel.fillColor = UIColor(red: 0.09, green: 0.07, blue: 0.18, alpha: 0.97)
        panel.strokeColor = gold.withAlphaComponent(0.7)
        panel.lineWidth = 1.5
        node.addChild(panel)

        let title = makeLabel("LA MINA NO AGUANTÓ", size: 26, color: gold)
        title.position = CGPoint(x: 0, y: 128)
        node.addChild(title)

        let pts = scoreFormatter.string(from: NSNumber(value: score)) ?? "\(score)"
        let big = makeLabel("\(pts) pts", size: 40)
        big.position = CGPoint(x: 0, y: 76)
        node.addChild(big)

        let chain = makeLabel(maxChain > 1 ? "Cadena máxima: x\(maxChain)" : "Sin cadenas esta vez",
                              size: 17, heavy: false)
        chain.position = CGPoint(x: 0, y: 36)
        node.addChild(chain)

        let record = UserDefaults.standard.integer(forKey: "record")
        let r = makeLabel(newRecord ? "¡NUEVO RÉCORD!" : "Récord: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts",
                          size: 17, color: gold)
        r.position = CGPoint(x: 0, y: 4)
        node.addChild(r)

        let again = makeButton(name: "btnAgain", text: "Otra vez", width: 240, height: 50, fontSize: 20)
        again.position = CGPoint(x: 0, y: -62)
        node.addChild(again)
        let home = makeButton(name: "btnHome", text: "Título", width: 240, height: 44, fontSize: 17)
        home.position = CGPoint(x: 0, y: -122)
        node.addChild(home)
    }

    // MARK: - Partida

    private func clearGems() {
        for (_, node) in nodesByID { node.removeFromParent() }
        nodesByID = [:]
    }

    private func randomLineTypes(count: Int) -> [Int] {
        // Sin 3 iguales seguidas dentro de la línea misma; los matches que
        // la línea forme contra la pila se quedan: son recompensa, no bug.
        var types: [Int] = []
        while types.count < count {
            let t = Int.random(in: 0..<Board.gemTypes)
            let n = types.count
            if n >= 2 && types[n - 1] == t && types[n - 2] == t { continue }
            types.append(t)
        }
        return types
    }

    private func startGame() {
        clearOverlay()
        clearGems()
        score = 0
        hearts = 10
        maxChain = 0
        elapsed = 0
        lineTimer = 0
        lastLevel = 1
        wasDanger = false
        pendingGravity = nil
        candidate = nil
        manualOffset = 0
        physicalGravity = .down
        gravity = .down
        hudNode.zRotation = 0
        hudNode.isHidden = false
        placeHUD(animated: false)
        updateGravityEdge()
        gravityEdge.color = .systemYellow
        gravityEdge.alpha = 1

        // Cuatro líneas de arranque, sin matches ya hechos.
        // Acotado: en la práctica sale en pocos intentos; si el azar se
        // pusiera imposible, mejor arrancar con un match que colgarse.
        for _ in 0..<200 {
            board = Board()
            for _ in 0..<4 {
                _ = board.insertLine(gravity: .down, types: randomLineTypes(count: Board.cols))
            }
            if board.findMatches().isEmpty { break }
        }

        state = .playing
        busy = true
        updateHUD()
        for entry in board.allGems {
            let target = cellCenter(entry.pos)
            _ = ensureNode(for: entry.gem, spawn: CGPoint(x: target.x, y: target.y + size.height * 0.45))
        }
        syncGemNodes(duration: 0.42, stagger: true, landing: true) { [weak self] in
            guard let self = self else { return }
            SoundEngine.shared.play("thud")
            self.haptic(.medium)
            self.finishAction()
        }
    }

    private func endGame() {
        state = .gameOver
        busy = false
        pendingGravity = nil
        SoundEngine.shared.play("gameover")
        haptic(.heavy)
        let defaults = UserDefaults.standard
        let newRecord = score > defaults.integer(forKey: "record")
        if newRecord { defaults.set(score, forKey: "record") }
        if maxChain > defaults.integer(forKey: "recordCadena") {
            defaults.set(maxChain, forKey: "recordCadena")
        }
        // Un respiro para ver la pila que te mató antes del panel.
        run(SKAction.sequence([SKAction.wait(forDuration: 0.65), SKAction.run { [weak self] in
            guard let self = self, self.state == .gameOver else { return }
            self.showGameOver(newRecord: newRecord)
        }]))
    }

    // MARK: - Nodos de gemas y animación

    @discardableResult
    private func ensureNode(for gem: Gem, spawn: CGPoint) -> SKSpriteNode {
        if let node = nodesByID[gem.id] { return node }
        let node = SKSpriteNode(imageNamed: "gem\(gem.type)")
        node.size = CGSize(width: max(10, cell * 0.96), height: max(10, cell * 0.96))
        node.position = spawn
        node.color = .white
        node.colorBlendFactor = 0
        gemLayer.addChild(node)
        nodesByID[gem.id] = node
        return node
    }

    /// Lleva cada nodo a donde la lógica dice que está su gema. La caída
    /// acelera (easeIn), sale escalonada si se pide y aterriza con un
    /// aplastado corto: peso, no teletransporte.
    private func syncGemNodes(duration: TimeInterval, stagger: Bool, landing: Bool,
                              completion: @escaping () -> Void) {
        var longest: TimeInterval = 0.01
        for entry in board.allGems {
            let target = cellCenter(entry.pos)
            let node = ensureNode(for: entry.gem, spawn: target)
            let dx = target.x - node.position.x
            let dy = target.y - node.position.y
            let distance = sqrt(dx * dx + dy * dy)
            if distance < 1.5 {
                node.position = target
                continue
            }
            node.removeAllActions()
            node.setScale(1.0)
            node.alpha = 1
            let delay = stagger ? Double((entry.pos.x * 3 + entry.pos.y * 5) % 6) * 0.022 : 0
            let travel = duration + Double(distance / cell) * 0.045
            let move = SKAction.move(to: target, duration: travel)
            move.timingMode = landing ? .easeIn : .easeInEaseOut
            var steps: [SKAction] = []
            if delay > 0 { steps.append(SKAction.wait(forDuration: delay)) }
            steps.append(move)
            var total = delay + travel
            if landing {
                let squash = SKAction.group([
                    SKAction.scaleX(to: 1.10, duration: 0.06),
                    SKAction.scaleY(to: 0.88, duration: 0.06),
                ])
                let recover = SKAction.group([
                    SKAction.scaleX(to: 1.0, duration: 0.10),
                    SKAction.scaleY(to: 1.0, duration: 0.10),
                ])
                steps.append(squash)
                steps.append(recover)
                total += 0.16
            }
            node.run(SKAction.sequence(steps))
            longest = max(longest, total)
        }
        run(SKAction.sequence([SKAction.wait(forDuration: longest), SKAction.run { completion() }]))
    }

    private func glow(_ ids: Set<Int>) {
        // Las que acaban de caer brillan un instante: telegrafía de cadena.
        for id in ids {
            guard let node = nodesByID[id] else { continue }
            node.colorBlendFactor = 0.55
            node.run(SKAction.colorize(withColorBlendFactor: 0, duration: 0.45))
        }
    }

    private func sparks(at point: CGPoint, count: Int = 7) {
        for _ in 0..<count {
            let s = SKSpriteNode(imageNamed: "spark")
            let side = CGFloat.random(in: 14...30)
            s.size = CGSize(width: side, height: side)
            s.position = point
            s.blendMode = .add
            effectsLayer.addChild(s)
            let angle = CGFloat.random(in: 0...(2 * .pi))
            let dist = CGFloat.random(in: 26...72)
            let dest = CGPoint(x: point.x + cos(angle) * dist,
                               y: point.y + sin(angle) * dist)
            s.run(SKAction.sequence([
                SKAction.group([
                    SKAction.move(to: dest, duration: 0.42),
                    SKAction.fadeOut(withDuration: 0.42),
                    SKAction.scale(to: 0.3, duration: 0.42),
                ]),
                SKAction.removeFromParent(),
            ]))
        }
    }

    private func floatingText(_ text: String, at point: CGPoint, size fontSize: CGFloat = 30) {
        let l = makeLabel(text, size: fontSize, color: gold)
        l.position = point
        l.zRotation = hudNode.zRotation   // derecho para el jugador
        l.setScale(0.6)
        effectsLayer.addChild(l)
        // Sube en contra de la gravedad, como debe ser.
        let rise = CGPoint(x: point.x - CGFloat(gravity.dx) * 46,
                           y: point.y - CGFloat(gravity.dy) * 46)
        l.run(SKAction.sequence([
            SKAction.group([
                SKAction.scale(to: 1.12, duration: 0.16),
                SKAction.move(to: rise, duration: 0.75),
            ]),
            SKAction.fadeOut(withDuration: 0.25),
            SKAction.removeFromParent(),
        ]))
    }

    private func haptic(_ style: UIImpactFeedbackGenerator.FeedbackStyle) {
        guard vibracion else { return }
        let g = UIImpactFeedbackGenerator(style: style)
        g.prepare()
        g.impactOccurred()
    }

    // MARK: - Resolución de matches y cadenas

    private func resolveMatches(chain: Int, completion: @escaping () -> Void) {
        let matches = board.findMatches()
        if matches.isEmpty {
            completion()
            return
        }
        maxChain = max(maxChain, chain)
        if chain >= 2 { hearts = min(10, hearts + 1) }   // la cadena paga un corazón
        let gained = matches.count * 100 * chain + max(0, matches.count - 3) * 150 * chain
        score += gained
        updateHUD()
        SoundEngine.shared.play("match\(min(chain, 5))")
        haptic(chain >= 2 ? .heavy : .medium)

        var cx: CGFloat = 0
        var cy: CGFloat = 0
        for p in matches {
            let c = cellCenter(p)
            cx += c.x
            cy += c.y
            sparks(at: c, count: chain >= 2 ? 10 : 7)
            if let g = board.gem(at: p), let node = nodesByID[g.id] {
                node.removeAllActions()
                node.run(SKAction.group([
                    SKAction.scale(to: 1.35, duration: 0.18),
                    SKAction.fadeOut(withDuration: 0.18),
                ]))
            }
        }
        let center = CGPoint(x: cx / CGFloat(matches.count), y: cy / CGFloat(matches.count))
        if chain >= 2 {
            floatingText("¡CADENA x\(chain)!", at: center, size: 32)
        } else {
            floatingText("+\(gained)", at: center, size: 20)
        }

        run(SKAction.sequence([SKAction.wait(forDuration: 0.20), SKAction.run { [weak self] in
            guard let self = self else { return }
            for p in matches {
                if let g = self.board.gem(at: p) {
                    self.nodesByID[g.id]?.removeFromParent()
                    self.nodesByID[g.id] = nil
                }
            }
            self.board.clear(matches)
            let moved = self.board.settle(self.gravity)
            self.glow(moved)
            self.syncGemNodes(duration: 0.20, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty { SoundEngine.shared.play("thud", volume: 0.55) }
                self.resolveMatches(chain: chain + 1, completion: completion)
            }
        }]))
    }

    /// Cierre de cualquier acción: se suelta el input, se revisa el peligro
    /// y si había un giro encolado, se aplica ahora.
    private func finishAction() {
        busy = false
        updateHUD()
        updateDanger()
        if state == .playing, let pending = pendingGravity {
            pendingGravity = nil
            if pending != gravity { applyGravity(pending) }
        }
    }

    private func updateDanger() {
        let danger = state == .playing && board.maxHeight(gravity) >= board.depth(gravity)
        if danger && !wasDanger {
            SoundEngine.shared.play("warning")
            haptic(.rigid)
        }
        wasDanger = danger
        gravityEdge.removeAction(forKey: "pulse")
        if danger {
            gravityEdge.color = .systemRed
            gravityEdge.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.fadeAlpha(to: 0.25, duration: 0.28),
                SKAction.fadeAlpha(to: 1.0, duration: 0.28),
            ])), withKey: "pulse")
        } else {
            gravityEdge.color = .systemYellow
            gravityEdge.alpha = 1
        }
    }

    // MARK: - El giro

    private func applyGravity(_ newGravity: Gravity) {
        guard state == .playing else { return }
        if busy {
            pendingGravity = newGravity   // el último giro manda
            return
        }
        guard newGravity != gravity else { return }
        busy = true
        gravity = newGravity
        // Gracia tras el giro: la próxima línea no cae antes de 4 s, para
        // que dé tiempo a arreglar lanes o virar de vuelta. Una vez por
        // ciclo de línea, para que girar sin parar no congele el reloj.
        if !graceUsed {
            graceUsed = true
            lineTimer = min(lineTimer, max(0, lineInterval - 4.0))
        }
        SoundEngine.shared.play("rotate")
        haptic(.medium)

        // El HUD rota por el camino corto hasta leerse derecho.
        var delta = hudAngle(gravity) - hudNode.zRotation
        while delta > .pi { delta -= 2 * .pi }
        while delta < -.pi { delta += 2 * .pi }
        hudNode.run(SKAction.rotate(byAngle: delta, duration: 0.34))
        placeHUD(animated: true)
        updateGravityEdge()

        let moved = board.settle(gravity)
        glow(moved)
        // Un instante de "se despegan" y luego la caída con peso.
        run(SKAction.sequence([SKAction.wait(forDuration: 0.05), SKAction.run { [weak self] in
            guard let self = self else { return }
            self.syncGemNodes(duration: 0.30, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty {
                    SoundEngine.shared.play("thud")
                    self.haptic(.heavy)
                    // Polvito de aterrizaje en el borde nuevo.
                    self.sparks(at: self.gravityEdge.position, count: 12)
                }
                // Y lo importante: si el giro creó matches, se cobran.
                self.resolveMatches(chain: 1) { [weak self] in
                    self?.finishAction()
                }
            }
        }]))
    }

    private func pollSensor(now: TimeInterval) {
        guard let data = motion.deviceMotion else { return }
        let g = data.gravity   // x: derecha del aparato, y: arriba, z: hacia ti
        if abs(g.z) > 0.78 {
            candidate = nil    // teléfono plano: no hay "abajo" que valga
            return
        }
        let ax = abs(g.x)
        let ay = abs(g.y)
        let dominant = max(ax, ay)
        let other = min(ax, ay)
        // Umbral + histéresis: el eje nuevo tiene que ganar por margen,
        // no por un pelo en la diagonal. Eso mata los giros accidentales
        // y el rebote entre dos direcciones.
        let threshold = sensibilidadAlta ? 0.60 : 0.74
        let ratio = sensibilidadAlta ? 1.18 : 1.40
        guard dominant > threshold, dominant > other * ratio else {
            candidate = nil
            return
        }
        let sensed: Gravity = ax > ay
            ? (g.x > 0 ? .right : .left)
            : (g.y > 0 ? .up : .down)
        if sensed == physicalGravity {
            candidate = nil
            return
        }
        if candidate != sensed {
            candidate = sensed
            candidateSince = now
            return
        }
        // Confirmación breve: un temblor no gira el mundo, un giro sí.
        let confirm: TimeInterval = sensibilidadAlta ? 0.07 : 0.13
        if now - candidateSince >= confirm {
            physicalGravity = sensed
            candidate = nil
            applyGravity(effectiveGravity)
        }
    }

    // MARK: - Líneas nuevas

    private func insertLine(manual: Bool) {
        guard state == .playing, !busy else { return }
        busy = true
        lineTimer = 0
        graceUsed = false
        let count = board.lanes(gravity).count
        let result = board.insertLine(gravity: gravity, types: randomLineTypes(count: count))
        if manual {
            score += 75
            floatingText("+75", at: gravityEdge.position, size: 19)
        }
        SoundEngine.shared.play("line", volume: 0.8)
        haptic(.light)

        // Las expulsadas salen volando por el borde contrario y cuestan
        // un corazón cada una. Ver la nota de diseño en BoardLogic.swift:
        // muerte instantánea por lane llena haría que girar fuera trampa.
        if !result.expelled.isEmpty {
            hearts = max(0, hearts - result.expelled.count)
            SoundEngine.shared.play("warning")
            haptic(.heavy)
            shakeBoard()
            for entry in result.expelled {
                if let node = nodesByID[entry.gem.id] {
                    nodesByID[entry.gem.id] = nil
                    node.removeAllActions()
                    node.zPosition = 8
                    let out = CGPoint(x: node.position.x - CGFloat(gravity.dx) * cell * 1.6,
                                      y: node.position.y - CGFloat(gravity.dy) * cell * 1.6)
                    node.run(SKAction.sequence([
                        SKAction.group([
                            SKAction.move(to: out, duration: 0.38),
                            SKAction.rotate(byAngle: 2.4, duration: 0.38),
                            SKAction.fadeOut(withDuration: 0.38),
                        ]),
                        SKAction.removeFromParent(),
                    ]))
                }
                sparks(at: cellCenter(entry.pos), count: 9)
            }
            floatingText("-\(result.expelled.count) ♥", at: boardCenter, size: 30)
            updateHUD()
        }

        let newSet = Set(result.newIDs)
        for entry in board.allGems where newSet.contains(entry.gem.id) {
            let target = cellCenter(entry.pos)
            // Entran empujando desde fuera del borde de la gravedad.
            let spawn = CGPoint(x: target.x + CGFloat(gravity.dx) * cell * 1.25,
                                y: target.y + CGFloat(gravity.dy) * cell * 1.25)
            _ = ensureNode(for: entry.gem, spawn: spawn)
        }
        syncGemNodes(duration: 0.24, stagger: false, landing: true) { [weak self] in
            guard let self = self else { return }
            self.resolveMatches(chain: 1) { [weak self] in
                guard let self = self else { return }
                if self.hearts <= 0 {
                    self.endGame()
                } else {
                    self.finishAction()
                }
            }
        }
    }

    private func shakeBoard() {
        let layers = [gemLayer, effectsLayer]
        for layer in layers {
            layer.removeAction(forKey: "shake")
            layer.position = .zero
            layer.run(SKAction.sequence([
                SKAction.moveBy(x: 7, y: -4, duration: 0.045),
                SKAction.moveBy(x: -13, y: 7, duration: 0.045),
                SKAction.moveBy(x: 9, y: -5, duration: 0.045),
                SKAction.move(to: .zero, duration: 0.05),
            ]), withKey: "shake")
        }
    }

    // MARK: - Reloj

    override func update(_ currentTime: TimeInterval) {
        let dt = lastUpdate == 0 ? 0 : min(0.1, currentTime - lastUpdate)
        lastUpdate = currentTime
        guard state == .playing else { return }

        pollSensor(now: currentTime)   // también durante animaciones: se encola

        if !busy {
            elapsed += dt
            lineTimer += dt
            if level != lastLevel {
                lastLevel = level
                floatingText("NIVEL \(level)", at: boardCenter, size: 28)
                SoundEngine.shared.play("warning", volume: 0.5)
                updateHUD()
            }
            if lineTimer >= lineInterval {
                insertLine(manual: false)
            }
        }
        progressBar.xScale = CGFloat(min(1.0, lineTimer / lineInterval))
    }

    // MARK: - Tacto

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let touch = touches.first else { return }
        let point = touch.location(in: self)

        switch state {
        case .splash:
            showTitle()
        case .title:
            SoundEngine.shared.play("click")
            startGame()
        case .paused, .gameOver:
            if let name = buttonName(at: point) { handleMenuButton(name) }
        case .playing:
            if let name = buttonName(at: point), handleHUDButton(name) { return }
            touchStart = point
            touchCell = cellAt(point)
            didSwipe = false
            if let p = touchCell, let g = board.gem(at: p) {
                selectedID = g.id
                nodesByID[g.id]?.run(SKAction.scale(to: 1.10, duration: 0.08))
            }
        }
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard state == .playing, !busy, !didSwipe,
              let touch = touches.first, let start = touchStart, let from = touchCell else { return }
        let point = touch.location(in: self)
        let dx = point.x - start.x
        let dy = point.y - start.y
        guard max(abs(dx), abs(dy)) > 20 else { return }
        didSwipe = true
        let to: Pos
        if abs(dx) > abs(dy) {
            to = Pos(x: from.x + (dx > 0 ? 1 : -1), y: from.y)
        } else {
            to = Pos(x: from.x, y: from.y + (dy > 0 ? 1 : -1))
        }
        attemptSwap(from: from, to: to)
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        endTouch()
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        endTouch()
    }

    private func endTouch() {
        if let id = selectedID, !busy {
            nodesByID[id]?.run(SKAction.scale(to: 1.0, duration: 0.08))
        }
        selectedID = nil
        touchStart = nil
        touchCell = nil
        didSwipe = false
    }

    private func attemptSwap(from: Pos, to: Pos) {
        // Nada que mover: ni gema de salida ni de llegada.
        if board.gem(at: from) == nil && board.gem(at: to) == nil { return }

        guard board.isLegalSwap(from, to, gravity: gravity) else {
            // Eje de la gravedad o fuera del tablero: feedback claro,
            // nunca silencio. Sacudida corta hacia donde intentaste.
            SoundEngine.shared.play("denied", volume: 0.8)
            haptic(.rigid)
            if let g = board.gem(at: from), let node = nodesByID[g.id] {
                let nudge = CGVector(dx: CGFloat(to.x - from.x) * 9,
                                     dy: CGFloat(to.y - from.y) * 9)
                node.removeAllActions()
                node.setScale(1.0)
                node.run(SKAction.sequence([
                    SKAction.moveBy(x: nudge.dx, y: nudge.dy, duration: 0.06),
                    SKAction.moveBy(x: -nudge.dx, y: -nudge.dy, duration: 0.10),
                ]))
            }
            return
        }

        busy = true
        board.swap(from, to)
        SoundEngine.shared.play("swap")
        haptic(.light)
        syncGemNodes(duration: 0.13, stagger: false, landing: false) { [weak self] in
            guard let self = self else { return }
            // Tras el intercambio todo cae a su sitio (clave al mover una
            // gema sobre un hueco) y se cobran matches y cadenas. Si no
            // hubo match, el intercambio se queda: así se acomoda la pila.
            let moved = self.board.settle(self.gravity)
            self.glow(moved)
            self.syncGemNodes(duration: 0.18, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty { SoundEngine.shared.play("thud", volume: 0.5) }
                self.resolveMatches(chain: 1) { [weak self] in
                    self?.finishAction()
                }
            }
        }
    }

    // MARK: - Botones

    private func handleHUDButton(_ name: String) -> Bool {
        switch name {
        case "btnCCW":
            manualOffset -= 1
            applyGravity(effectiveGravity)
            return true
        case "btnCW":
            manualOffset += 1
            applyGravity(effectiveGravity)
            return true
        case "btnLine":
            insertLine(manual: true)
            return true
        case "btnPause":
            if !busy {
                SoundEngine.shared.play("click")
                showPause()
            }
            return true
        default:
            return false
        }
    }

    private func handleMenuButton(_ name: String) {
        let defaults = UserDefaults.standard
        switch name {
        case "btnResume":
            SoundEngine.shared.play("click")
            clearOverlay()
            state = .playing
            candidate = nil
            applyGravity(effectiveGravity)   // por si centraste el sensor en pausa
        case "btnRestart", "btnAgain":
            SoundEngine.shared.play("click")
            startGame()
        case "btnHome":
            SoundEngine.shared.play("click")
            gravity = .down
            physicalGravity = .down
            manualOffset = 0
            hudNode.zRotation = 0
            updateGravityEdge()
            showTitle()
        case "btnSens":
            sensibilidadAlta.toggle()
            defaults.set(sensibilidadAlta, forKey: "sensibilidadAlta")
            SoundEngine.shared.play("click")
            showPause()
        case "btnSound":
            SoundEngine.shared.enabled.toggle()
            defaults.set(SoundEngine.shared.enabled, forKey: "sonido")
            SoundEngine.shared.play("click")
            showPause()
        case "btnHaptics":
            vibracion.toggle()
            defaults.set(vibracion, forKey: "vibracion")
            haptic(.medium)
            showPause()
        case "btnCenter":
            manualOffset = 0
            SoundEngine.shared.play("click")
            showPause()
        default:
            break
        }
    }
}
