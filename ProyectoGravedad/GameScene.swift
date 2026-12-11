import SpriteKit
import UIKit
import CoreMotion

// Borikén: El Corazón Roto — beta 0.2.0 (Vankonig Studios).
// El prototipo Proyecto Gravedad 0.1.0 contestó su pregunta: William lo
// jugó y dijo "me parece una locura, me encanta". La mecánica NO se toca
// en su esencia; esta beta le pone encima 3 niveles de combate (juey,
// guabá, culebrón) y conserva el prototipo entero como MINA LIBRE.
//
// Reparto de archivos: este es el núcleo (tablero, giro, sensor, líneas,
// cascadas, tacto); GameSceneMenus.swift son las pantallas y
// GameSceneCombat.swift el combate y su HUD. La lógica pura vive en
// BoardLogic.swift + CombatLogic.swift, con espejos y pruebas en tools/.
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

    enum GameState { case splash, title, map, intro, playing, paused, gameOver, combatEnd }

    enum Mode: Equatable {
        case mina          // el prototipo, con corazones y récord
        case combat(Int)   // nivel 1...3
    }

    /// De dónde salió una cascada. Importa por una sola regla: solo la
    /// cascada inmediata tras un cambio de gravedad es GOLPE DE GRAVEDAD
    /// (definición completa en CombatLogic.swift).
    enum ResolveCause { case swap, line, gravityTurn, power }

    // MARK: - Estado

    var state: GameState = .splash
    var board = Board()
    var gravity: Gravity = .down          // gravedad del juego
    var physicalGravity: Gravity = .down  // lo que dice el sensor
    var manualOffset = 0                  // cuartos de vuelta de ↺ ↻
    var bossOffset = 0                    // viraje forzado del culebrón (temporal)
    var mode: Mode = .mina
    var combat: CombatState?
    var levelSpec: LevelSpec?
    var progress = GameProgress()
    var attackTimer: TimeInterval = 0
    var bossTimer: TimeInterval = 0       // hasta el próximo viraje
    var bossWindow: TimeInterval = 0      // >0 = viraje del jefe en curso
    var bossDirection = 1                 // alterna ↻ / ↺ en cada viraje
    var attackTelegraphed = false
    var bossTelegraphed = false
    var rootsExplained = false
    var centerRequestedInPause = false
    var combatLayout = false              // celda algo menor: sitio para el combate

    var inCombat: Bool { if case .combat(_) = mode { return true }; return false }
    var pendingGravity: Gravity?          // giro encolado durante animación
    var busy = false                      // animando: input de tablero en espera

    var score = 0
    var hearts = 10   // cada gema expulsada cuesta uno; cadena x2+ devuelve uno
    var maxChain = 0
    var elapsed: TimeInterval = 0         // tiempo activo (sin animaciones)
    var lineTimer: TimeInterval = 0
    var lastLevel = 1
    var wasDanger = false
    var graceUsed = false   // gracia de línea tras girar, una por ciclo
    var lastUpdate: TimeInterval = 0

    // Ajustes (pausa)
    var sensibilidadAlta = false
    var vibracion = true

    // Sensor
    let motion = CMMotionManager()
    var candidate: Gravity?
    var candidateSince: TimeInterval = 0

    // MARK: - Nodos y medidas

    var cell: CGFloat = 50
    var boardCenter = CGPoint.zero
    let gemLayer = SKNode()
    let effectsLayer = SKNode()
    let hudNode = SKNode()                // rota para leerse derecho
    var overlay: SKNode?
    var backgroundNode: SKSpriteNode?
    var panelNode: SKSpriteNode?
    var frameNode: SKShapeNode?
    var cellNodes: [(Pos, SKShapeNode)] = []
    var didBuildLayout = false
    var nodesByID: [Int: SKSpriteNode] = [:]
    var gravityEdge = SKSpriteNode(color: .systemYellow, size: CGSize(width: 10, height: 6))

    let scoreLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    var progressBG = SKSpriteNode(color: UIColor.white.withAlphaComponent(0.15),
                                          size: CGSize(width: 220, height: 5))
    var progressBar = SKSpriteNode(color: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1.0),
                                           size: CGSize(width: 220, height: 5))
    var btnCCW = SKNode()
    var btnCW = SKNode()
    var btnLine = SKNode()
    var btnPause = SKNode()

    // HUD de combate (se construye y coloca en GameSceneCombat.swift)
    let combatNode = SKNode()
    var enemyCard = SKShapeNode()
    var enemyPortrait = SKSpriteNode()
    let enemyNameLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let enemyHPLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let attackLabel = SKLabelNode(fontNamed: "AvenirNext-DemiBold")
    let bossLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let playerHPLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let shieldLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    var enemyHPBG = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.55), size: CGSize(width: 160, height: 14))
    var enemyHPFill = SKSpriteNode(color: UIColor(red: 0.85, green: 0.22, blue: 0.20, alpha: 1), size: CGSize(width: 160, height: 14))
    var attackBG = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.55), size: CGSize(width: 160, height: 7))
    var attackFill = SKSpriteNode(color: UIColor(red: 1.0, green: 0.62, blue: 0.20, alpha: 1), size: CGSize(width: 160, height: 7))
    var playerHPBG = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.55), size: CGSize(width: 180, height: 15))
    var playerHPFill = SKSpriteNode(color: UIColor(red: 0.25, green: 0.78, blue: 0.38, alpha: 1), size: CGSize(width: 180, height: 15))
    var heartPowerBtn = SKNode()
    var gravityPowerBtn = SKNode()
    var heartPowerBG = SKShapeNode()
    var gravityPowerBG = SKShapeNode()
    var heartChargeBG = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.55), size: CGSize(width: 64, height: 6))
    var heartChargeFill = SKSpriteNode(color: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1), size: CGSize(width: 64, height: 6))
    var gravityChargeBG = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.55), size: CGSize(width: 64, height: 6))
    var gravityChargeFill = SKSpriteNode(color: UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1), size: CGSize(width: 64, height: 6))
    let heartPowerLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let gravityPowerLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")

    let gold = UIColor(red: 1.0, green: 0.82, blue: 0.35, alpha: 1.0)
    let ink = UIColor(red: 0.96, green: 0.93, blue: 0.86, alpha: 1.0)
    let scoreFormatter: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .decimal
        return f
    }()

    // Tacto
    var touchStart: CGPoint?
    var touchCell: Pos?
    var didSwipe = false
    var selectedID: Int?

    // MARK: - Ritmo / balance

    var level: Int { 1 + Int(elapsed / 55.0) }

    /// Segundos entre líneas nuevas. Empieza tranquilo y aprieta poco a
    /// poco. Con gravedad lateral la profundidad baja de 8 a 6 y la línea
    /// trae 8 gemas en vez de 6, así que el intervalo se estira x1.5:
    /// girar de lado tiene que ser una decisión interesante, no una trampa.
    var lineInterval: TimeInterval {
        // En combate el ritmo es del nivel y no aprieta con el tiempo: la
        // tensión la pone el animal, no un reloj que se acelera solo.
        let base = levelSpec?.lineInterval ?? max(3.5, 9.0 - elapsed / 50.0)
        return gravity.isVertical ? base : base * 1.5
    }

    /// Gravedad del juego = física (sensor) + manual (↺ ↻) + jefe.
    /// El offset del culebrón es SEPARADO y temporal (6 s y vuelve solo):
    /// si se quedara, el HUD nunca volvería a leerse derecho por mucho
    /// que viraras el teléfono, y eso sería pelear con el sensor.
    var effectiveGravity: Gravity {
        physicalGravity.rotated(by: manualOffset + bossOffset)
    }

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
        progress = GameProgress(liberated: Set(defaults.array(forKey: "borikenLiberados") as? [Int] ?? []))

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
        buildCombatHUD()

        if motion.isDeviceMotionAvailable {
            motion.deviceMotionUpdateInterval = 1.0 / 30.0
            motion.startDeviceMotionUpdates()
        }

        showSplash()
    }

    func updateBoardMetrics() {
        if combatLayout {
            // Combate: la celda cede unos puntos para que quepan retrato,
            // vidas y poderes SIN tapar el tablero en ninguna gravedad.
            // En un iPhone de 390x844: celda 47.7 (la Mina usa 50.3),
            // tablero 286x381, panel 314x409; quedan franjas de 217 pt en
            // los extremos largos y 38 en los cortos. El HUD de combate se
            // muda a los extremos largos según la gravedad (ver
            // placeCombatHUD): ahí está el sitio de verdad.
            let raw = min((size.width - 104) / CGFloat(Board.cols),
                          (size.height - 300) / CGFloat(Board.rows))
            cell = max(38, min(50, raw.isFinite ? raw : 38))
        } else {
            let raw = min((size.width - 88) / CGFloat(Board.cols),
                          (size.height - 240) / CGFloat(Board.rows))
            cell = max(40, min(58, raw.isFinite ? raw : 40))
        }
        // Clamp duro en los dos modos: ningún tamaño cero/negativo a un nodo.
        boardCenter = CGPoint(x: size.width / 2, y: size.height / 2)
    }

    /// Cambia entre celda de Mina y celda de combate recolocando el
    /// mobiliario. Se llama solo entre partidas, nunca a mitad.
    func setCombatLayout(_ on: Bool) {
        guard combatLayout != on else { return }
        combatLayout = on
        updateBoardMetrics()
        relayoutBoard()
    }

    override func didChangeSize(_ oldSize: CGSize) {
        super.didChangeSize(oldSize)
        guard didBuildLayout, size.width >= 100, size.height >= 100,
              size != oldSize else { return }
        // Recolocar lo esencial sin tocar tablero lógico ni partida.
        updateBoardMetrics()
        relayoutBoard()
    }

    func relayoutBoard() {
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

    /// Arte por contrato de nombres, pero el juego SOBREVIVE si falta un
    /// asset: color plano en su sitio, nunca la X roja de SpriteKit ni un
    /// crash. (El arte de la beta se hizo en paralelo contra este contrato.)
    func safeSprite(_ name: String, fallback: UIColor = UIColor(red: 0.16, green: 0.13, blue: 0.28, alpha: 1)) -> SKSpriteNode {
        if UIImage(named: name) != nil { return SKSpriteNode(imageNamed: name) }
        return SKSpriteNode(color: fallback, size: CGSize(width: 64, height: 64))
    }

    func gemColor(_ type: Int) -> UIColor {
        switch type {
        case 0: return UIColor(red: 0.85, green: 0.22, blue: 0.20, alpha: 1)   // hematita
        case 1: return UIColor(red: 0.20, green: 0.55, blue: 0.90, alpha: 1)   // crisocola
        case 2: return UIColor(red: 0.25, green: 0.72, blue: 0.38, alpha: 1)   // serpentinita
        case 3: return UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1)    // guanín
        default: return UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1)  // amatista
        }
    }

    func fitBackground(_ bg: SKSpriteNode) {
        let tex = bg.texture?.size() ?? size
        let tw = max(1, tex.width), th = max(1, tex.height)
        let scale = max(size.width / tw, size.height / th)
        bg.size = CGSize(width: max(1, tw * scale), height: max(1, th * scale))
        bg.position = CGPoint(x: size.width / 2, y: size.height / 2)
    }

    /// Cambia el fondo de pantalla; si ese arte no está, se queda el que
    /// había (mejor un fondo repetido que un hueco).
    func setBackground(_ name: String) {
        guard let bg = backgroundNode, UIImage(named: name) != nil else { return }
        bg.texture = SKTexture(imageNamed: name)
        bg.color = .white
        bg.colorBlendFactor = 0
        fitBackground(bg)
    }

    func buildBackground() {
        let bg = safeSprite("background",
                            fallback: UIColor(red: 0.05, green: 0.07, blue: 0.13, alpha: 1))
        fitBackground(bg)
        bg.zPosition = -10
        backgroundNode = bg
        addChild(bg)
    }

    func buildBoardFurniture() {
        let w = cell * CGFloat(Board.cols)
        let h = cell * CGFloat(Board.rows)

        let panel = safeSprite("panel")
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
    func updateGravityEdge() {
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

    func cellCenter(_ p: Pos) -> CGPoint {
        CGPoint(x: boardCenter.x + (CGFloat(p.x) - 2.5) * cell,
                y: boardCenter.y + (CGFloat(p.y) - 3.5) * cell)
    }

    func cellAt(_ point: CGPoint) -> Pos? {
        let x = Int(floor((point.x - boardCenter.x) / cell + 3.0))
        let y = Int(floor((point.y - boardCenter.y) / cell + 4.0))
        let p = Pos(x: x, y: y)
        return board.inBounds(p) ? p : nil
    }

    // MARK: - HUD que se reorienta

    func hudAngle(_ g: Gravity) -> CGFloat {
        switch g {
        case .down: return 0
        case .right: return .pi / 2
        case .up: return .pi
        case .left: return -.pi / 2
        }
    }

    func buildHUD() {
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
    func placeHUD(animated: Bool) {
        if inCombat {
            placeCombatHUD(animated: animated)
            return
        }
        // La barra de línea cambia de ancho en combate; aquí vuelve a la suya.
        progressBG.size = CGSize(width: 220, height: 5)
        progressBar.size = CGSize(width: 220, height: 5)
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

    /// Qué HUD se ve: puntos y +LÍNEA son de la Mina; retrato, vidas y
    /// poderes, del combate. La barra de la próxima línea y los botones
    /// de giro/pausa se comparten.
    func refreshHUDMode() {
        scoreLabel.isHidden = inCombat
        btnLine.isHidden = inCombat
        combatNode.isHidden = !inCombat
    }

    func updateHUD() {
        if inCombat {
            updateCombatHUD()
            return
        }
        let pts = scoreFormatter.string(from: NSNumber(value: score)) ?? "\(score)"
        let chain = maxChain > 1 ? "  ·  x\(maxChain)" : ""
        scoreLabel.text = "♥ \(hearts)  ·  \(pts) pts\(chain)  ·  nivel \(level)"
    }

    // MARK: - Botones y texto

    func makeLabel(_ text: String, size fontSize: CGFloat,
                           color: UIColor? = nil, heavy: Bool = true,
                           wrapWidth: CGFloat = 0) -> SKLabelNode {
        let l = SKLabelNode(fontNamed: heavy ? "AvenirNext-Heavy" : "AvenirNext-DemiBold")
        l.text = text
        l.fontSize = fontSize
        l.fontColor = color ?? ink
        l.verticalAlignmentMode = .center
        l.horizontalAlignmentMode = .center
        if wrapWidth > 0 {
            l.numberOfLines = 0
            l.preferredMaxLayoutWidth = wrapWidth
        }
        return l
    }

    func makeButton(name: String, text: String, width: CGFloat,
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

    func makeCircleButton(name: String, text: String) -> SKNode {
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

    func buttonName(at point: CGPoint) -> String? {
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

    func clearOverlay() {
        overlay?.removeFromParent()
        overlay = nil
    }

    /// Capa de menú centrada y rotada como el HUD, para que pausa y fin del
    /// juego se lean derechos aunque el teléfono esté de lado.
    func makeOverlay(dim: CGFloat = 0.72) -> SKNode {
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

    // MARK: - Partida

    func clearGems() {
        for (_, node) in nodesByID { node.removeFromParent() }
        nodesByID = [:]
    }

    func randomLineTypes(count: Int) -> [Int] {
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

    /// Deja todo como al principio: orientación, relojes, offsets (también
    /// el del jefe) y tablero sembrado. Lo comparten la Mina y el combate,
    /// y salir a mitad de un nivel pasa por `resetOrientation()` para que
    /// no quede ningún temporizador zombi ni un offset fantasma.
    func resetOrientation() {
        pendingGravity = nil
        candidate = nil
        manualOffset = 0
        bossOffset = 0
        bossWindow = 0
        bossTimer = 0
        attackTimer = 0
        attackTelegraphed = false
        bossTelegraphed = false
        centerRequestedInPause = false
        physicalGravity = .down
        gravity = .down
        hudNode.removeAllActions()
        hudNode.zRotation = 0
        updateGravityEdge()
        gravityEdge.color = .systemYellow
        gravityEdge.alpha = 1
    }

    func seedBoard() {
        clearGems()
        score = 0
        hearts = 10
        maxChain = 0
        elapsed = 0
        lineTimer = 0
        lastLevel = 1
        wasDanger = false
        graceUsed = false
        rootsExplained = false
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
    }

    /// Las gemas de arranque caen desde arriba y entonces se juega.
    func dropInBoard() {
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

    /// MINA LIBRE: el prototipo tal cual William lo jugó.
    func startGame() {
        clearOverlay()
        mode = .mina
        combat = nil
        levelSpec = nil
        setCombatLayout(false)
        setBoardVisible(true)
        setBackground("background")
        resetOrientation()
        seedBoard()
        hudNode.isHidden = false
        refreshHUDMode()
        placeHUD(animated: false)
        state = .playing
        recalibrateSensorKeepingBoard()
        dropInBoard()
    }

    func endGame() {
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
    func ensureNode(for gem: Gem, spawn: CGPoint) -> SKSpriteNode {
        if let node = nodesByID[gem.id] { return node }
        let node = gem.isRock
            ? safeSprite("rock", fallback: UIColor(red: 0.42, green: 0.38, blue: 0.36, alpha: 1))
            : safeSprite("gem\(gem.type)", fallback: gemColor(gem.type))
        node.size = CGSize(width: max(10, cell * 0.96), height: max(10, cell * 0.96))
        node.position = spawn
        node.color = .white
        node.colorBlendFactor = 0
        gemLayer.addChild(node)
        nodesByID[gem.id] = node
        return node
    }

    /// Pone y quita el overlay de raíces según la lógica. Se llama tras
    /// enredar, girar, cobrar o limpiar: una sola fuente de verdad.
    func refreshRootOverlays() {
        for (id, node) in nodesByID {
            let had = node.childNode(withName: "raices")
            if board.isRooted(id) {
                if had == nil {
                    let r = safeSprite("roots",
                                       fallback: UIColor(red: 0.30, green: 0.20, blue: 0.10, alpha: 0.75))
                    r.name = "raices"
                    r.size = CGSize(width: max(10, cell * 1.08), height: max(10, cell * 1.08))
                    r.zPosition = 2
                    node.addChild(r)
                }
            } else {
                had?.removeFromParent()
            }
        }
    }

    /// Lleva cada nodo a donde la lógica dice que está su gema. La caída
    /// acelera (easeIn), sale escalonada si se pide y aterriza con un
    /// aplastado corto: peso, no teletransporte.
    func syncGemNodes(duration: TimeInterval, stagger: Bool, landing: Bool,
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

    func glow(_ ids: Set<Int>) {
        // Las que acaban de caer brillan un instante: telegrafía de cadena.
        for id in ids {
            guard let node = nodesByID[id] else { continue }
            node.colorBlendFactor = 0.55
            node.run(SKAction.colorize(withColorBlendFactor: 0, duration: 0.45))
        }
    }

    func sparks(at point: CGPoint, count: Int = 7) {
        for _ in 0..<count {
            let s = safeSprite("spark", fallback: gold)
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

    func floatingText(_ text: String, at point: CGPoint, size fontSize: CGFloat = 30,
                      color: UIColor? = nil) {
        let l = makeLabel(text, size: fontSize, color: color ?? gold)
        l.zPosition = 30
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

    func haptic(_ style: UIImpactFeedbackGenerator.FeedbackStyle) {
        guard vibracion else { return }
        let g = UIImpactFeedbackGenerator(style: style)
        g.prepare()
        g.impactOccurred()
    }

    // MARK: - Resolución de matches y cadenas

    /// Resuelve la cascada entera, escalón a escalón. `cause` decide si
    /// esto es un GOLPE DE GRAVEDAD (solo `.gravityTurn`); `charged` es la
    /// Gravedad Cargada que había al empezar la cascada, para que doble
    /// todos sus escalones y se consuma una sola vez al final si cobró
    /// algo. El cierre recibe si hubo algún match.
    func resolveMatches(chain: Int, cause: ResolveCause, charged: Bool = false,
                        matched: Bool = false, completion: @escaping (Bool) -> Void) {
        let matches = board.findMatches()
        if matches.isEmpty {
            completion(matched)
            return
        }
        maxChain = max(maxChain, chain)
        let rocksHit = board.rocksAdjacent(to: matches)
        SoundEngine.shared.play("match\(min(chain, 5))")
        haptic(chain >= 2 ? .heavy : .medium)

        var cx: CGFloat = 0
        var cy: CGFloat = 0
        var counts: [Int: Int] = [:]
        for p in matches {
            let c = cellCenter(p)
            cx += c.x
            cy += c.y
            sparks(at: c, count: chain >= 2 ? 10 : 7)
            if let g = board.gem(at: p) {
                counts[g.type, default: 0] += 1
                if let node = nodesByID[g.id] {
                    node.removeAllActions()
                    node.run(SKAction.group([
                        SKAction.scale(to: 1.35, duration: 0.18),
                        SKAction.fadeOut(withDuration: 0.18),
                    ]))
                }
            }
        }
        let center = CGPoint(x: cx / CGFloat(matches.count), y: cy / CGFloat(matches.count))

        if inCombat {
            let fx = MatchEffects.compute(countsByType: counts, chain: chain,
                                          gravityHit: cause == .gravityTurn,
                                          gravityCharged: charged)
            let heartWasReady = combat?.heartReady ?? false
            let gravityWasReady = combat?.gravityPowerReady ?? false
            if let applied = combat?.apply(fx) {
                showCombatEffects(applied, chain: chain, cause: cause, at: center)
            }
            if !heartWasReady && (combat?.heartReady ?? false) {
                SoundEngine.shared.play("special")
                floatingText("¡CORAZÓN LISTO!", at: boardCenter, size: 20, color: gold)
            } else if !gravityWasReady && (combat?.gravityPowerReady ?? false) {
                SoundEngine.shared.play("special")
                floatingText("¡GRAVEDAD LISTA!", at: boardCenter, size: 20,
                             color: gemColor(4))
            }
        } else {
            if chain >= 2 { hearts = min(10, hearts + 1) }   // la cadena paga un corazón
            let gained = matches.count * 100 * chain + max(0, matches.count - 3) * 150 * chain
            score += gained
            if chain >= 2 {
                floatingText("¡CADENA x\(chain)!", at: center, size: 32)
            } else {
                floatingText("+\(gained)", at: center, size: 20)
            }
        }
        updateHUD()

        if !rocksHit.isEmpty {
            SoundEngine.shared.play("rock")
            for p in rocksHit {
                sparks(at: cellCenter(p), count: 9)
                if let g = board.gem(at: p), let node = nodesByID[g.id] {
                    node.removeAllActions()
                    node.run(SKAction.group([
                        SKAction.scale(to: 1.25, duration: 0.18),
                        SKAction.rotate(byAngle: 0.7, duration: 0.18),
                        SKAction.fadeOut(withDuration: 0.18),
                    ]))
                }
            }
        }

        run(SKAction.sequence([SKAction.wait(forDuration: 0.20), SKAction.run { [weak self] in
            guard let self = self else { return }
            for p in matches.union(rocksHit) {
                if let g = self.board.gem(at: p) {
                    self.nodesByID[g.id]?.removeFromParent()
                    self.nodesByID[g.id] = nil
                }
            }
            self.board.clear(matches)
            self.board.breakRocks(at: rocksHit)
            self.refreshRootOverlays()
            let moved = self.board.settle(self.gravity)
            self.glow(moved)
            self.syncGemNodes(duration: 0.20, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty { SoundEngine.shared.play("thud", volume: 0.55) }
                self.resolveMatches(chain: chain + 1, cause: cause, charged: charged,
                                    matched: true, completion: completion)
            }
        }]))
    }

    /// Cierre de cualquier acción: se suelta el input, se revisa el peligro
    /// y si había un giro encolado, se aplica ahora.
    func finishAction() {
        busy = false
        updateHUD()
        updateDanger()
        if inCombat && checkCombatEnd() { return }
        if state == .playing, let pending = pendingGravity {
            pendingGravity = nil
            if pending != gravity { applyGravity(pending) }
        }
    }

    func updateDanger() {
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

    func applyGravity(_ newGravity: Gravity) {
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

        // Cambiar la gravedad suelta las raíces de la guabá, venga el giro
        // del sensor, de los botones o del culebrón.
        let freed = board.onGravityChanged()
        if !freed.isEmpty {
            refreshRootOverlays()
            SoundEngine.shared.play("roots")
            floatingText("¡Raíces sueltas!", at: boardCenter, size: 20,
                         color: gemColor(2))
        }
        let charged = combat?.gravityCharged ?? false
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
                // Y lo importante: si el giro creó matches, se cobran —
                // en combate eso es el GOLPE DE GRAVEDAD, y si la Gravedad
                // Cargada cobró algo, se consume aquí y solo aquí.
                self.resolveMatches(chain: 1, cause: .gravityTurn,
                                    charged: charged) { [weak self] matched in
                    guard let self = self else { return }
                    if matched && charged {
                        self.combat?.gravityCharged = false
                        self.updateHUD()
                    }
                    self.finishAction()
                }
            }
        }]))
    }

    /// Lo que el sensor dice AHORA, con umbral e histéresis, o `nil` si el
    /// teléfono está plano o en diagonal. Sin efectos: lo usan el sondeo
    /// de cada frame y la recalibración al volver de pausa.
    func sensedGravity() -> Gravity? {
        guard let data = motion.deviceMotion else { return nil }
        let g = data.gravity   // x: derecha del aparato, y: arriba, z: hacia ti
        if abs(g.z) > 0.78 { return nil }   // plano: no hay "abajo" que valga
        let ax = abs(g.x)
        let ay = abs(g.y)
        let dominant = max(ax, ay)
        let other = min(ax, ay)
        // Umbral + histéresis: el eje nuevo tiene que ganar por margen,
        // no por un pelo en la diagonal. Eso mata los giros accidentales
        // y el rebote entre dos direcciones.
        let threshold = sensibilidadAlta ? 0.60 : 0.74
        let ratio = sensibilidadAlta ? 1.18 : 1.40
        guard dominant > threshold, dominant > other * ratio else { return nil }
        return ax > ay
            ? (g.x > 0 ? .right : .left)
            : (g.y > 0 ? .up : .down)
    }

    func pollSensor(now: TimeInterval) {
        guard let sensed = sensedGravity() else {
            candidate = nil
            return
        }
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

    /// Al empezar una partida o volver de pausa: el tablero se queda EXACTO
    /// como estaba y el sensor se re-sincroniza por debajo (se adopta la
    /// orientación física actual y el offset manual se recalcula para que
    /// la gravedad efectiva siga siendo la de pantalla). Sin esto, virar
    /// el teléfono en pausa encolaría un giro sorpresa al volver. Si en
    /// pausa pediste "Centrar sensor", eso manda y no se llama a esto.
    func recalibrateSensorKeepingBoard() {
        if let sensed = sensedGravity() { physicalGravity = sensed }
        let want = gravity.rawValue - physicalGravity.rawValue - bossOffset
        manualOffset = ((want % 4) + 4) % 4
        candidate = nil
        pendingGravity = nil
    }

    // MARK: - Líneas nuevas

    func insertLine(manual: Bool) {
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

        // Las expulsadas salen volando por el borde contrario. En la Mina
        // cuestan un corazón cada una; en combate, 6 de daño (el escudo
        // absorbe primero). Una roca expulsada no cuesta nada: hasta
        // alegra verla salir. Ver la nota en BoardLogic.swift: muerte
        // instantánea por lane llena haría que girar fuera trampa.
        let gemsOut = result.expelled.filter { !$0.gem.isRock }.count
        if !result.expelled.isEmpty {
            if !inCombat { hearts = max(0, hearts - gemsOut) }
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
            if inCombat {
                if gemsOut > 0 {
                    let hit = combat?.hurtPlayer(gemsOut * CombatBalance.expelledDamage)
                    showPlayerDamage(hit, at: boardCenter)
                } else {
                    floatingText("¡Roca fuera!", at: boardCenter, size: 19)
                }
            } else {
                floatingText("-\(gemsOut) ♥", at: boardCenter, size: 30)
            }
            refreshRootOverlays()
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
            // La cascada de una línea NO es Golpe de Gravedad, y puede
            // rescatarte: el fin se comprueba después de cobrarla.
            self.resolveMatches(chain: 1, cause: .line) { [weak self] _ in
                guard let self = self else { return }
                if !self.inCombat && self.hearts <= 0 {
                    self.endGame()
                } else {
                    self.finishAction()   // en combate, aquí se mira el fin
                }
            }
        }
    }

    func shakeBoard() {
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
        // Pausa, menús y fin de combate congelan TODO: ni líneas, ni
        // ataques, ni sensor. No hay temporizadores sueltos que puedan
        // disparar después de salir al mapa.
        guard state == .playing else { return }

        pollSensor(now: currentTime)   // también durante animaciones: se encola

        if !busy {
            elapsed += dt
            lineTimer += dt
            if inCombat {
                // Ataques y viraje del jefe van antes que la línea si todo
                // vence a la vez; los relojes solo corren con el tablero
                // quieto, así una cadena larga nunca te castiga dos veces.
                updateCombatTimers(dt)
            } else if level != lastLevel {
                lastLevel = level
                floatingText("NIVEL \(level)", at: boardCenter, size: 28)
                SoundEngine.shared.play("warning", volume: 0.5)
                updateHUD()
            }
            if !busy && state == .playing && lineTimer >= lineInterval {
                insertLine(manual: false)
            }
        }
        progressBar.xScale = CGFloat(min(1.0, lineTimer / max(0.1, lineInterval)))
        if inCombat { refreshCombatTimerBars() }
    }

    // MARK: - Tacto

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let touch = touches.first else { return }
        let point = touch.location(in: self)

        switch state {
        case .splash:
            showTitle()
        case .title, .map, .intro, .paused, .gameOver, .combatEnd:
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

    func endTouch() {
        if let id = selectedID, !busy {
            nodesByID[id]?.run(SKAction.scale(to: 1.0, duration: 0.08))
        }
        selectedID = nil
        touchStart = nil
        touchCell = nil
        didSwipe = false
    }

    func attemptSwap(from: Pos, to: Pos) {
        // Nada que mover: ni gema de salida ni de llegada.
        if board.gem(at: from) == nil && board.gem(at: to) == nil { return }

        if let block = board.swapBlock(from, to, gravity: gravity) {
            // Feedback claro, nunca silencio — y distinto según el porqué.
            haptic(.rigid)
            switch block {
            case .geometry:
                SoundEngine.shared.play("denied", volume: 0.8)
            case .rock:
                SoundEngine.shared.play("rock", volume: 0.7)
                floatingText("Roca: rómpela con un match pegado",
                             at: cellCenter(from), size: 15, color: ink)
            case .roots:
                SoundEngine.shared.play("roots", volume: 0.8)
                floatingText("Enredada: vira el teléfono",
                             at: cellCenter(from), size: 15, color: gemColor(2))
            }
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
            // Ojo: que las gemas caigan tras un swap NO lo convierte en
            // Golpe de Gravedad; el golpe es de virar.
            let moved = self.board.settle(self.gravity)
            self.glow(moved)
            self.syncGemNodes(duration: 0.18, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty { SoundEngine.shared.play("thud", volume: 0.5) }
                self.resolveMatches(chain: 1, cause: .swap) { [weak self] _ in
                    self?.finishAction()
                }
            }
        }
    }

    // MARK: - Botones

    func handleHUDButton(_ name: String) -> Bool {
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
            if !inCombat { insertLine(manual: true) }
            return true
        case "btnHeartPower":
            useHeartPower()
            return true
        case "btnGravityPower":
            useGravityPower()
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

}
