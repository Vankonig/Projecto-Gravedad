import SpriteKit
import UIKit
import CoreMotion

// Borikén: El Corazón Roto — beta 0.4.0 (Vankonig Studios).
// El prototipo Proyecto Gravedad 0.1.0 contestó su pregunta: William lo
// jugó y dijo "me parece una locura, me encanta". La mecánica NO se toca
// en su esencia; esta beta le pone encima 3 niveles de combate (juey,
// guabá, culebrón) y conserva el prototipo entero como MINA LIBRE.
//
// Reparto de archivos: este es el núcleo (tablero, giro, sensor, líneas,
// cascadas, tacto); GameSceneMenus.swift son las pantallas,
// GameSceneCombat.swift el combate y la colocación de su HUD,
// GameSceneHUD.swift las piezas de ese HUD (tarjeta, píldora con recorte,
// indicadores automáticos) y GameSceneEffects.swift la luz que pega
// (proyectiles, rayo, corazón, cristal que se raja, pista). La lógica pura
// vive en BoardLogic.swift + CombatLogic.swift, con espejos y pruebas en
// tools/.
//
// 0.4.0, lo que pidió William tras jugar la 0.3.0: el tablero GRANDE (la
// celda de 47.7 a 59.0 en 390x844; el límite con números está en
// tools/layout_040.py), un HUD contenido en tarjetas donde ninguna barra
// se puede salir de su marco, y cero botones para pegar — todo match manda
// su luz al cristal, el Corazón se dispara solo y el multiplicador de
// amatista se aplica solo.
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
//  · 0.8.5 (William): NO hay botones de virar. La gravedad vira
//    SOLO girando el celular (sensor), más el viraje forzado del
//    culebrón. Sin offset manual. En pausa queda "Centrar sensor"
//    como calibración: al volver, la gravedad se pone como diga
//    el sensor en ese momento.
//  · Si giras a mitad de una animación, el giro se encola y se aplica en
//    cuanto el tablero queda quieto. Nunca se corrompe ni se pierde.

final class GameScene: SKScene {

    enum GameState { case splash, language, title, menu, map, intro, playing, paused, gameOver, combatEnd, settings, freeMode, journal }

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
    /// 0.8.0: idioma elegido (ES/EN). Se lee tras el reseteo único en
    /// didMove y manda en TODAS las pantallas vía `tx(...)`/`L10n.t`.
    var language: GameLanguage = .es
    /// Texto visible en el idioma elegido. Nada de textos a mano en la
    /// escena: si no está en Localization.swift, entra allí primero.
    func tx(_ key: L10nKey) -> String { L10n.t(key, language) }
    func tx(_ key: L10nKey, _ args: [String]) -> String {
        L10n.t(key, language, args)
    }
    /// Sonidito de piedra de los botones de menú (0.8.0), discreto.
    func playStone() {
        SoundEngine.shared.play(ButtonStoneSound.resourceName,
                                volume: Float(ButtonStoneSound.volume))
    }
    var board = Board()
    var gravity: Gravity = .down          // gravedad del juego
    var physicalGravity: Gravity = .down  // lo que dice el sensor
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
    var combatLayout = false              // 0.4.0: misma celda en los dos modos

    var inCombat: Bool { if case .combat(_) = mode { return true }; return false }
    // 0.5.0: dificultad del combate en curso y desafío diario.
    // 0.7.0: TRES dificultades (`combatDifficulty` manda; `combatHard` /
    // `combatChaos` son sus espejos booleanos para el código que los lee).
    var combatHard = false
    var combatChaos = false
    var combatDifficulty: Difficulty { combatChaos ? .chaos : combatHard ? .hard : .normal }
    /// 0.7.0, REINTENTO RÁPIDO: lo que se guarda al empezar CADA pelea
    /// (nodo, dificultad, diario) para que "Reintentar" en derrota y
    /// "Reiniciar" en pausa vuelvan a la MISMA pelea sin pasar por el mapa.
    var retryContext: RetryContext?
    var dailyChallenge: DailyChallenge?
    var dailyDateKey = ""
    // Kukú guía silencioso: sprite temporal que salta a la gema de la pista.
    var kukuNode: SKSpriteNode?
    var pendingLevel = 1          // nivel elegido en el mapa, a la espera de dificultad
    // 0.6.0: trucos de jefe (oscuridad/lodo), cemí por pelea y Desarrollador.
    var trickTimer: TimeInterval = 0
    var fightLines = 0
    var darknessNode: SKShapeNode?
    /// 0.7.0, CAOS: vignette violeta (`tinte-caos`) sobre el tablero
    /// durante una pelea en Caos. Vive junto al velo de oscuridad del
    /// Múcaro (misma z, por debajo del HUD) y nunca bloquea el tacto.
    var chaosTintNode: SKSpriteNode?
    var devLock = DeveloperLock()
    var devCodeMode = false       // Ajustes muestra el teclado de 4 dígitos
    /// 0.9.5: puntos de entrada del teclado dev (se actualizan
    /// en sitio, sin recrear la pantalla en cada tecla).
    var devDotNodes: [SKShapeNode] = []
    /// 0.9.5: «Desbloquear todo» dev, overlay no destructivo.
    var devUnlockAll = false
    /// Progreso que se ENSEÑA (con overlay dev si está encendido
    /// y la sección dev abierta); `progress` sigue siendo el real.
    var visibleProgress: GameProgress {
        progress.withDevUnlockAll(devUnlockAll && devLock.unlocked)
    }
    var devWipeArmed = false      // borrar TODO: primer toque arma, segundo borra
    // 0.7.0: el mapa ya no pagina por tramo (`mapSegment` se fue con las
    // pestañas TRAMO); el tramo EXPANDIDO es el estado (`nil` = ninguno
    // expandido; `showMap` expande el del primer nodo sin liberar).
    var expandedSegment: Int?     // tramo expandido del mapa agrupado (0...4)
    /// 0.7.0, DESTINO DE VICTORIA: lo que `showCombatVictory` calculó
    /// con `victoryDestination(node:)`: jefe -> nivel del Bestiario;
    /// spawn con siguiente -> nodo siguiente. Lo lee `btnNext` /
    /// `btnVictoryBestiary` en `handleMenuButton`.
    var victoryNextNode: Int?
    var victoryJournalLevel: Int?
    // 0.9.0
    var journalPage = 0
    var selectedAmulet: Amulet?
    var freezeTimer: TimeInterval = 0
    var fourSkiesActive = false
    var fourSkiesTurnsLeft = 0
    var pendingFourSkies = false
    var portraitTouchStart: TimeInterval = 0
    var portraitTouchActive = false
    var portraitHoldFired = false
    var shadowTrickTimer: TimeInterval = 0
    var shadowTrickWarned = false
    var darkenRowNode: SKShapeNode?
    var tutorialQueue: [String] = []
    var tutorialCurrent: String?
    var tutorialNode: SKNode?
    var tutorialShownAt: TimeInterval = 0
    let superBar = HUDPill(fill: UIColor(red: 0.20, green: 0.55, blue: 0.90, alpha: 1),
                           ghost: UIColor(red: 1.0, green: 0.82, blue: 0.35, alpha: 1))
    let superGlow = SKShapeNode(circleOfRadius: 34)
    /// 0.9.5: anillo redondo de carga alrededor del retrato de
    /// Caona (sustituye la barra ancha): pista de piedra, arco de
    /// carga y marca de mitad. Azul suave = Tiempo Quieto listo;
    /// violeta suave = Cuatro Cielos listo.
    let caonaRingTrack = SKShapeNode()
    let caonaRingArc = SKShapeNode()
    let caonaRingHalf = SKShapeNode()
    var caonaRingRadius: CGFloat = 24
    // 0.9.3 Kukú junto a Caona: icono marrón sin collar + barrita.
    let kukuWrap = SKNode()
    let kukuMarcoNode = SKNode()
    let kukuCrop = SKCropNode()
    var kukuSprite = SKSpriteNode()
    let kukuBar = HUDPill(fill: UIColor(red: 0.25, green: 0.72, blue: 0.38, alpha: 1),
                          ghost: UIColor(red: 0.20, green: 0.55, blue: 0.90, alpha: 1))
    let kukuGlow = SKShapeNode(circleOfRadius: 26)
    /// 0.9.5: anillo redondo de carga de Kukú, como el de Caona.
    let kukuRingTrack = SKShapeNode()
    let kukuRingArc = SKShapeNode()
    var kukuRingRadius: CGFloat = 20
    // 0.7.0: la victoria ya no tiene estrellas (checks, no estrellas).
    // `lastStars` se fue con ellas; el check grande lo dibuja
    // `showCombatVictory` con `checkMark(node:difficulty:)`.
    // 0.6.0, HUD DE 10 CORAZONES: una fila de sprites (lleno/vacío).
    var heartsRow: [SKSpriteNode] = []
    var heartFullTexture: SKTexture?
    var heartEmptyTexture: SKTexture?
    var pendingGravity: Gravity?          // giro encolado durante animación
    var busy = false                      // animando: input de tablero en espera

    var score = 0
    var hearts = 5   // cada gema expulsada cuesta uno; cadena x2+ devuelve uno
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
    // 0.3.0 rendimiento: texturas una sola vez y pool de chispas con tope.
    // Nada de crear nodos por frame ni de que una cascada grande suelte
    // 150 sprites nuevos de golpe.
    var textureCache: [String: SKTexture] = [:]
    var missingTextures: Set<String> = []
    var sparkPool: [SKSpriteNode] = []
    var sparksVivas = 0
    var menuTapEnCurso = false
    var hapticGenerators: [Int: UIImpactFeedbackGenerator] = [:]

    let scoreLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    /// La próxima línea, en la misma píldora recortada que las vidas
    /// (0.4.0: era un rectángulo suelto pegado al tablero, y en lateral
    /// ya no hay franja corta donde ponerlo — vive en la tarjeta).
    let linePill = HUDPill(fill: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1),
                           ghost: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1))
    let lineLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    var btnLine = SKNode()
    var btnPause = SKNode()

    // HUD de combate (se construye y coloca en GameSceneCombat.swift)
    let combatNode = SKNode()
    let enemyCard = HUDCard()
    let playerCard = HUDCard()
    // Tres niveles a propósito: el wrap lo mueve el layout, el nodo de
    // reacción pulsa/embiste y el retrato respira. Si todo viviera en un
    // nodo, el idle y el aviso se pelearían por la escala cada frame. El
    // anillo de ataque va en el wrap (no respira: es un reloj) y las
    // grietas son hijas del retrato (respiran con él o se desalinearían).
    let enemyPortraitWrap = SKNode()
    let enemyReactNode = SKNode()
    var enemyPortrait = SKSpriteNode()
    var cracksNode = SKSpriteNode()
    // 0.5.0, HARD: overlay violeta + cristal grande sobre el retrato.
    var hardMarcoNode = SKSpriteNode()
    var hardCristalNode = SKSpriteNode()
    /// 0.7.0, CAOS: remolino violeta (`caos-marca`) sobre el retrato
    /// enemigo durante una pelea en Caos. Se construye en
    /// `buildCombatHUD`, junto al marco Hard.
    var chaosMarkNode = SKSpriteNode()
    /// 0.8.0, MARCO ELEMENTAL del animal en combate (marco-juey etc.):
    /// anillo con alfa sobre el retrato, composición de concepts/0.8.0
    /// (retrato D, marco 1,694D x 1,506D). Lo coloca layoutPortrait.
    var enemyFrameNode = SKSpriteNode()
    /// 0.9.5, DÚO HARD: segunda sombra (violeta) con retrato,
    /// anillo de ataque y barra de vida propios. La negra usa
    /// los nodos enemy* de siempre. Solo visible en Hard Sombras.
    let violetWrap = SKNode()
    let violetReactNode = SKNode()
    var violetPortrait = SKSpriteNode()
    let violetRingTrack = SKShapeNode()
    let violetRing = SKShapeNode()
    var violetRingRadius: CGFloat = 26
    let violetHPPill = HUDPill(fill: UIColor(red: 0.62, green: 0.35, blue: 0.95, alpha: 1),
                               ghost: UIColor(red: 0.85, green: 0.65, blue: 1.0, alpha: 0.95))
    /// Temporizadores de ataque del dúo (negra, violeta).
    var shadowAttackTimers: [TimeInterval] = [0, 0]
    var shadowTelegraphed: [Bool] = [false, false]
    var hardDuoActive = false
    var chaosFusionActive = false
    var shadowFight: ShadowFight?
    /// 0.8.0, CAONA EN EL HUD: fuera de los menús (menú A), vive en la
    /// tarjeta del jugador (combate) y en la franja de manos (Mina),
    /// reubicada de lado sin tapar el tablero. Tres niveles como el
    /// enemigo: wrap = layout, react = sacudida/saltito, sprite =
    /// expresión (normal/dolor/celebra). Vuelve a normal sola.
    /// 0.8.3 (§6): un cuarto nivel quieto, `caonaMarcoNode`, la
    /// tableta arqueada de piedra tallada DETRÁS del portrait: vive en
    /// el wrap (no en el react), así las reacciones mueven solo a
    /// Caona y el marco se queda. Lo dibuja `setCaonaPortraitSize`.
    let caonaWrap = SKNode()
    let caonaMarcoNode = SKNode()
    let caonaReactNode = SKNode()
    var caonaSprite = SKSpriteNode()
    var caonaDolorUntil: TimeInterval = 0
    let possessedGlow = SKShapeNode()
    // 0.8.8: brillo telegrafiado antes del ataque (sugerencia 1).
    let telegraphGlow = SKShapeNode()
    let attackRingTrack = SKShapeNode()
    let attackRing = SKShapeNode()
    let attackChip = SKShapeNode()
    let attackCountLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    var attackRingRadius: CGFloat = 40
    var attackRingShown: CGFloat = -1   // última fracción dibujada
    var attackRingColorKey = ""
    let enemyNameLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    let enemyStatusLabel = SKLabelNode(fontNamed: "AvenirNext-DemiBold")
    let crystalStageLabel = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    // Todas las barras son la misma píldora recortada (GameSceneHUD.swift):
    // relleno, fantasma de daño y brillo dentro de una máscara redondeada.
    let enemyHPPill = HUDPill(fill: UIColor(red: 0.85, green: 0.22, blue: 0.20, alpha: 1),
                              ghost: UIColor(red: 1.0, green: 0.75, blue: 0.55, alpha: 0.95))
    let playerHPPill = HUDPill(fill: UIColor(red: 0.25, green: 0.78, blue: 0.38, alpha: 1),
                               ghost: UIColor(red: 1.0, green: 0.60, blue: 0.45, alpha: 0.95))
    // Los dos automáticos, indicadores y no botones. Nacen en
    // buildCombatHUD porque llevan arte (el corazón y la amatista).
    var heartChip: HeartChip?
    var gravityChip: GravityChip?

    // LO QUE SE VE contra lo que la lógica ya cobró (0.4.0). Un escalón se
    // cobra entero en papel ANTES de animarlo — es el contrato de la
    // lógica y lo que hace imposibles los dobles cobros —, pero la luz
    // tarda ~0.25 s en llegar al cristal. Si la barra bajara al cobrar,
    // el daño se vería antes que el golpe y los números llegarían tarde a
    // su propia barra. Así que el HUD pinta ESTOS números: bajan paquete a
    // paquete cuando cada luz impacta, y se igualan a la lógica al cerrar
    // cada escalón, cada golpe directo y cada cascada. La lógica manda
    // siempre; esto solo decide en qué instante se cuenta.
    var shownEnemyHP: Int?
    var shownPlayerHP: Int?
    var shownHeartCharge: Int?
    var shownGravityCharge: Int?
    var shownCrystalStage: CrystalStage = .intact
    /// Sube al empezar cada partida: un efecto en vuelo de la pelea
    /// anterior no puede tocar el HUD de la siguiente.
    var partidaID = 0
    // Luz en vuelo y fragmentos, con pool y tope como las chispas.
    var orbPool: [SKSpriteNode] = []
    var orbesVivas = 0
    var shardPool: [SKSpriteNode] = []
    var shardsVivas = 0
    // Pista tras un rato sin mover: se calcula UNA vez por quietud.
    var idleTime: TimeInterval = 0
    var hintResuelta = false
    var hintNodes: [SKNode] = []
    var hintGemID: Int?
    /// 0.8.5: ayudita de girar en la primera pelea (letrero
    /// discreto con telefonito virando). Se persiste que ya se
    /// vio al primer giro efectivo del sensor.
    var turnHintNode: SKNode?
    static let turnHintSeenKey = "ayudaGiroVista085"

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
        // 0.4.0: los números viven en la lógica (CombatBalance /
        // MinaBalance), no repetidos aquí con un x1.5 a mano.
        if let spec = levelSpec {
            // Parte 2: amuleto de líneas lentas (intervalo x1.12).
            let factor = Parte090.amuletsEnabled
                && selectedAmulet == .slowLines
                ? Amulet.lineIntervalFactor : 1.0
            return CombatBalance.lineInterval(
                base: spec.lineInterval * factor,
                vertical: gravity.isVertical)
        }
        return MinaBalance.lineInterval(elapsed: elapsed,
                                        vertical: gravity.isVertical)
    }

    /// Gravedad del juego = física (sensor) + jefe. Sin offset
    /// manual (0.8.5: fuera los botones de virar).
    /// El offset del culebrón es SEPARADO y temporal (6 s y vuelve solo):
    /// si se quedara, el HUD nunca volvería a leerse derecho por mucho
    /// que viraras el teléfono, y eso sería pelear con el sensor.
    var effectiveGravity: Gravity {
        physicalGravity.rotated(by: bossOffset)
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

        // 0.8.0, ARRANQUE EN ESTE ORDEN: reseteo único (borra progreso
        // e idioma la primera apertura de la 0.8.0, conserva ajustes) y
        // LUEGO idioma, ANTES de cargar progreso o ajustes. Tras el
        // reseteo el progreso cargado abajo es vacío y el nodo 1 queda
        // desbloqueado y brillando en el mapa.
        Reset080.applyIfNeeded()
        language = LanguageStore.current()
        let defaults = UserDefaults.standard
        defaults.register(defaults: ["sonido": true, "vibracion": true, "sensibilidadAlta": false])
        SoundEngine.shared.enabled = defaults.bool(forKey: "sonido")
        vibracion = defaults.bool(forKey: "vibracion")
        sensibilidadAlta = defaults.bool(forKey: "sensibilidadAlta")
        // 0.7.0: se cargan también los nodos 55 (borikenNodos/Hard/Caos)
        // y las sombras (borikenSombras). La clave vieja de estrellas
        // (`borikenEstrellas`) NO se lee: solo se borra con los borrados.
        progress = GameProgress(
            liberated: Set(defaults.array(forKey: GameKeys.liberated) as? [Int] ?? []),
            hardLiberated: Set(defaults.array(forKey: GameKeys.hardLiberated) as? [Int] ?? []),
            chaosLiberated: Set(defaults.array(forKey: GameKeys.chaosLiberated) as? [Int] ?? []),
            dailyDone: Set(defaults.array(forKey: GameKeys.daily) as? [String] ?? []),
            nodesLiberated: Set(defaults.array(forKey: GameKeys.nodes) as? [Int] ?? []),
            nodesHardLiberated: Set(defaults.array(forKey: GameKeys.nodesHard) as? [Int] ?? []),
            nodesChaosLiberated: Set(defaults.array(forKey: GameKeys.nodesChaos) as? [Int] ?? []),
            shadowsLiberated: defaults.integer(forKey: GameKeys.shadows))
        // 0.6.0: Desarrollador desbloqueado persiste en borikenDevUnlocked.
        devLock.unlocked = defaults.bool(forKey: GameKeys.developerUnlocked)
        devUnlockAll = defaults.bool(forKey: GameKeys.developerUnlockAll)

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

        // 0.3.0: William pidió quitar el splash de Vankonig Studios por
        // el momento. El código sigue entero y dormido: el interruptor
        // es Arranque.splashVankonigActivo (GameSceneMenus.swift).
        if Arranque.splashVankonigActivo { showSplash() } else { showTitle() }
    }

    func updateBoardMetrics() {
        // 0.4.0, EL TABLERO GRANDE. William: el recuadro de la 0.3.0 era
        // muy pequeño (celda 47.7 en combate, tablero 286x381 en una
        // pantalla de 390x844 — un tercio del teléfono era fondo). El
        // juego ES el tablero, así que la celda ya no cede sitio a botones
        // de poder que no existen: crece hasta lo que deja el aparato.
        //
        // El límite, con números (390 de ancho, 6 columnas, panel =
        // tablero + 28 con el marco de piedra de 14 pt del arte nuevo):
        // celda 61 pide un panel de 394 y NO CABE; 60 lo deja a 1 pt del
        // borde físico; 59.0 deja 4 pt por lado y franjas de 172 pt en el
        // eje largo. Llegar a 61 pedía recortar el marco a 8 pt y perder
        // medallones y filete por 2 pt de celda: se queda el marco entero.
        // En teléfonos cortos manda el alto y se reservan 112 pt de franja
        // por extremo (375x667: celda 51.9, era 45.2); en grandes manda el
        // ancho hasta 66 (430x932: 65.7; el sprite de gema queda en 190 px
        // @3x, bajo el lienzo de 192 del arte). Una sola celda para combate
        // y Mina: la Mina crece igual y su HUD, más ligero, se acomoda a
        // las mismas franjas. Cuentas y comprobación de las 4 gravedades en
        // ocho tamaños: tools/layout_040.py, que además alimenta las
        // maquetas para que no puedan enseñar otro layout.
        let porAncho = (size.width - 28 - 8) / CGFloat(Board.cols)
        let porAlto = (size.height - 28 - 224) / CGFloat(Board.rows)
        let raw = min(porAncho, porAlto)
        cell = max(38, min(66, raw.isFinite ? raw : 38))
        // Clamp duro: ningún tamaño cero/negativo a un nodo.
        boardCenter = CGPoint(x: size.width / 2, y: size.height / 2)
    }

    /// 0.4.0: la celda ya es la misma en los dos modos, así que esto solo
    /// anota el modo y recoloca el mobiliario por si el tamaño cambió. Se
    /// llama solo entre partidas, nunca a mitad.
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
                node.childNode(withName: "anillo")?.removeFromParent()
                node.setScale(1)
                node.alpha = 1
                node.colorBlendFactor = 0
                node.zRotation = uprightAngle(gravity)
                node.size = CGSize(width: max(10, cell * 0.96), height: max(10, cell * 0.96))
                node.position = cellCenter(entry.pos)
            }
        }
        hudNode.position = boardCenter
        overlay?.position = boardCenter
        placeHUD(animated: false)
    }

    /// Arte por contrato de nombres, pero el juego SOBREVIVE si falta un
    /// asset: color plano en su sitio, nunca la X roja de SpriteKit ni un
    /// crash. (El arte de la beta se hizo en paralelo contra este contrato.)
    func safeTexture(_ name: String) -> SKTexture? {
        if let t = textureCache[name] { return t }
        if missingTextures.contains(name) { return nil }
        guard UIImage(named: name) != nil else {
            missingTextures.insert(name)
            return nil
        }
        let t = SKTexture(imageNamed: name)
        textureCache[name] = t
        return t
    }

    func safeSprite(_ name: String, fallback: UIColor = UIColor(red: 0.16, green: 0.13, blue: 0.28, alpha: 1)) -> SKSpriteNode {
        if let t = safeTexture(name) { return SKSpriteNode(texture: t) }
        return SKSpriteNode(color: fallback, size: CGSize(width: 64, height: 64))
    }

    func gemColor(_ type: Int) -> UIColor {
        switch type {
        case 0: return UIColor(red: 0.85, green: 0.22, blue: 0.20, alpha: 1)   // hematita
        case 1: return UIColor(red: 0.20, green: 0.55, blue: 0.90, alpha: 1)   // crisocola
        case 2: return UIColor(red: 0.25, green: 0.72, blue: 0.38, alpha: 1)   // serpentinita
        case 3: return UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1)    // guanín
        case 6: return UIColor(red: 1.0, green: 0.62, blue: 0.15, alpha: 1)    // sol: dorado/naranja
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
        guard let bg = backgroundNode, let tex = safeTexture(name) else { return }
        bg.texture = tex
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

    /// 0.3.0, EL ARREGLO ESTRELLA. William: "si caen pero no cambian de
    /// dirección en base a la dirección del celular" — las gemas caían
    /// bien pero el sprite miraba siempre para el mismo lado del aparato.
    ///
    /// La orientación derecha de una gema es EXACTAMENTE el ángulo del
    /// HUD, sin segundo sistema de ángulos que se pueda desincronizar.
    /// Derivación (SpriteKit es y-up, zRotation positivo = antihorario;
    /// el "arriba" local del arte —la punta de la gota, el vértice del
    /// triángulo— es +y, y rotado θ queda en (-sin θ, cos θ)):
    ///
    ///   gravedad (aparato)   θ        arriba local ->   punta / base
    ///   abajo     ( 0,-1)    0        ( 0, 1)           contra la gravedad
    ///   derecha   ( 1, 0)   +pi/2     (-1, 0)           contra la gravedad
    ///   arriba    ( 0, 1)    pi       ( 0,-1)           contra la gravedad
    ///   izquierda (-1, 0)   -pi/2     ( 1, 0)           contra la gravedad
    ///
    /// En los 4 casos el arriba local es -gravedad: la punta de la
    /// crisocola apunta en contra de la caída y la base del guanín queda
    /// hacia el suelo, igual que se lee el HUD. Verificado ejecutando la
    /// tabla (y las 16 transiciones) en tools/test_orientacion.py, que
    /// además lee estos valores de ESTE archivo para que código y prueba
    /// no se separen. Vale para gemas, rocas y raíces (las raíces son
    /// hijas del sprite: heredan el giro), y como se usa la gravedad
    /// EFECTIVA, el sensor y el viraje del culebrón reorientan el
    /// mundo igual que el sensor — durante los 6 s del jefe el mundo está
    /// virado a propósito, gemas incluidas, y vuelve solo.
    func uprightAngle(_ g: Gravity) -> CGFloat { hudAngle(g) }

    /// Delta de giro por el camino corto, en (-pi, pi]. Un 180 exacto se
    /// queda en +pi: dirección consistente, nunca un giro de 270.
    func shortestAngleDelta(from: CGFloat, to: CGFloat) -> CGFloat {
        var d = to - from
        while d > .pi { d -= 2 * .pi }
        while d <= -.pi { d += 2 * .pi }
        return d
    }

    /// Ease-out con overshoot sutil (s=1.15, ~4% pasado de largo): la
    /// gema rueda, se pasa un pelo y se asienta. En t=1 vale 1 exacto.
    func easeOutBackSuave(_ action: SKAction) -> SKAction {
        action.timingFunction = { t in
            let s: Float = 1.15
            let u = t - 1
            return 1 + (s + 1) * u * u * u + s * u * u
        }
        return action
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

        linePill.label.isHidden = true
        linePill.setClockFraction(0)
        linePill.zPosition = 3
        hudNode.addChild(linePill)
        lineLabel.text = tx(.lineLabel)
        lineLabel.fontSize = 10.5
        lineLabel.fontColor = ink.withAlphaComponent(0.72)
        lineLabel.verticalAlignmentMode = .center
        lineLabel.horizontalAlignmentMode = .center
        lineLabel.zPosition = 3
        hudNode.addChild(lineLabel)

        // 0.8.5: sin botones de virar; solo pausa (tableta
        // iluminada 0.8.7, PauseTablet087) y +LÍNEA en la Mina.
        btnLine = makeButton(name: "btnLine", text: tx(.addLineButton), width: 92, height: 44, fontSize: 16)
        btnPause = makePauseButton(name: "btnPause", text: "❚❚")
        [btnLine, btnPause].forEach { hudNode.addChild($0) }

        // 0.6.0, OSCURIDAD DEL MÚCARO: velo negro sobre el tablero (z 15:
        // por encima del tablero y los efectos, por debajo del HUD —que
        // vive en hudNode, z 20— y de los menús, z 50). Nunca tapa el
        // botón de pausa ni bloquea el tacto (no tiene nombre de botón).
        let velo = SKShapeNode(rectOf: CGSize(width: 1600, height: 1600))
        velo.fillColor = .black
        velo.strokeColor = .clear
        velo.alpha = 0
        velo.isHidden = true
        velo.zPosition = 15
        velo.position = boardCenter
        addChild(velo)
        darknessNode = velo

        // 0.7.0, CAOS: tinte violeta sobre el tablero en peleas Caos.
        // El PNG ya trae el centro transparente (vignette): no tapa el
        // centro del tablero, solo oscurece los bordes en violeta.
        let tinte = safeSprite("tinte-caos",
                               fallback: UIColor(red: 0.18, green: 0.05, blue: 0.38, alpha: 1))
        tinte.size = CGSize(width: max(100, size.width * 1.4),
                            height: max(100, size.height * 1.4))
        tinte.position = boardCenter
        tinte.zPosition = 15
        tinte.alpha = 0.85
        tinte.isHidden = true
        addChild(tinte)
        chaosTintNode = tinte

        // Caona del HUD (0.8.0): nace oculta; la enseñan beginCombat /
        // startGame y la esconden los menús (makeContainedMenu).
        // 0.8.3: el marco de piedra va primero y un pelo detrás
        // (z -1 dentro del wrap): el portrait reacciona encima y la
        // tableta ni se entera. `placeHUD` de abajo le da su tamaño.
        caonaWrap.zPosition = 2
        caonaWrap.isHidden = true
        caonaMarcoNode.zPosition = -1
        caonaWrap.addChild(caonaMarcoNode)
        caonaWrap.addChild(caonaReactNode)
        caonaReactNode.addChild(caonaSprite)
        setSpriteImage(caonaSprite, "caona-normal", fallback: gemColor(3))
        hudNode.addChild(caonaWrap)

        hudNode.isHidden = true
        placeHUD(animated: false)
        updateHUD()
    }

    /// Expresión de Caona en el HUD. Dolor solo cuando pierde corazón
    /// o escudo de verdad (lo decide quien llama: hpLost > 0); celebra
    /// al liberar, romper la cemí, Corazón o cadena x2+. Vuelve a
    /// normal sola; el dolor no lo pisa una celebración inmediata.
    enum CaonaMood { case normal, dolor, celebra }
    func setCaonaMood(_ mood: CaonaMood) {
        let now = ProcessInfo.processInfo.systemUptime
        if mood == .celebra && now < caonaDolorUntil { return }
        caonaReactNode.removeAction(forKey: "caonaMood")
        caonaReactNode.removeAction(forKey: "caonaGesto")
        caonaReactNode.position = .zero
        caonaReactNode.setScale(1)
        switch mood {
        case .normal:
            setSpriteImage(caonaSprite, "caona-normal", fallback: gemColor(3))
        case .dolor:
            caonaDolorUntil = now + 0.9
            setSpriteImage(caonaSprite, "caona-dolor", fallback: gemColor(3))
            // Sacudida corta + encoge un pelo, sin bloquear input.
            caonaReactNode.run(SKAction.group([
                SKAction.sequence([
                    SKAction.moveBy(x: -4, y: 0, duration: 0.045),
                    SKAction.moveBy(x: 8, y: 0, duration: 0.045),
                    SKAction.moveBy(x: -6, y: 0, duration: 0.045),
                    SKAction.move(to: .zero, duration: 0.045),
                ]),
                SKAction.sequence([
                    SKAction.scale(to: 0.92, duration: 0.09),
                    easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.16)),
                ]),
            ]), withKey: "caonaGesto")
            caonaReactNode.run(SKAction.sequence([
                SKAction.wait(forDuration: 0.9),
                SKAction.run { [weak self] in self?.setCaonaMood(.normal) },
            ]), withKey: "caonaMood")
        case .celebra:
            setSpriteImage(caonaSprite, "caona-celebra", fallback: gemColor(3))
            // Saltito con destello dorado en el propio retrato.
            caonaSprite.color = gold
            caonaSprite.colorBlendFactor = 0.35
            caonaSprite.run(SKAction.colorize(withColorBlendFactor: 0,
                                              duration: 0.45),
                            withKey: "caonaBrillo")
            caonaReactNode.run(SKAction.sequence([
                SKAction.moveBy(x: 0, y: 8, duration: 0.15),
                SKAction.moveBy(x: 0, y: -8, duration: 0.15),
            ]), withKey: "caonaGesto")
            caonaReactNode.run(SKAction.sequence([
                SKAction.wait(forDuration: 1.1),
                SKAction.run { [weak self] in self?.setCaonaMood(.normal) },
            ]), withKey: "caonaMood")
        }
    }

    /// Caona visible solo jugando: los menús (menú A) no la enseñan.
    func setCaonaHUDVisible(_ visible: Bool) {
        caonaWrap.isHidden = !visible
        kukuWrap.isHidden = !visible || !inCombat
        if visible { setCaonaMood(.normal) }
    }

    /// 0.8.3 (§6, pedido de William): el portrait de Caona y su marco
    /// de piedra se miden en un solo sitio. Sustituye a los 4 ajustes
    /// directos de `caonaSprite.size` (44 combate vertical, 56
    /// combate lateral, 52/56 Mina): el arte no se toca (misma cara,
    /// mismo vestuario, 3 reacciones sobre `caonaReactNode`) y detrás,
    /// en `caonaMarcoNode`, se redibuja la tableta arqueada de piedra
    /// tallada a las proporciones de `CaonaFrame083` (1,22x1,24 del
    /// portrait: crece ~5-6 pt por lado, sin tapar tablero ni
    /// salirse de su hueco). Diseño geométrico original: arco de
    /// piedra marrón con filo de oro grueso, hueco y anillo interior
    /// tallados alrededor del arte circular, disco dorado pequeño en
    /// lo alto del arco, dos rombitos de oro a los lados cosiendo el
    /// anillo y plinto de piedra abajo, como base. Sin símbolos
    /// sagrados copiados, sin soles con cara, sin texto. Se redibuja
    /// en cada layout (gravedad/modo), nunca por frame: son 8 formas.
    func setCaonaPortraitSize(_ lado: CGFloat) {
        caonaSprite.size = CGSize(width: lado, height: lado)
        caonaMarcoNode.removeAllChildren()
        let marco = CaonaFrame083.frameSize(portraitSize: Double(lado))
        let hw = CGFloat(marco.width) / 2
        let hh = CGFloat(marco.height) / 2
        // Tableta arqueada: lados rectos y semicírculo arriba; el
        // arranque del arco cae casi en el centro (hh - hw = 0,01x).
        func arcoPath(semiancho: CGFloat, semialto: CGFloat) -> CGPath {
            let p = CGMutablePath()
            let arranque = semialto - semiancho
            p.move(to: CGPoint(x: -semiancho, y: -semialto))
            p.addLine(to: CGPoint(x: -semiancho, y: arranque))
            p.addArc(center: CGPoint(x: 0, y: arranque),
                     radius: semiancho,
                     startAngle: .pi, endAngle: 0, clockwise: true)
            p.addLine(to: CGPoint(x: semiancho, y: -semialto))
            p.closeSubpath()
            return p
        }
        let tableta = SKShapeNode(path: arcoPath(semiancho: hw, semialto: hh))
        tableta.fillColor = piedra
        // 0.9.4: sin borde dorado (William); filo de piedra oscura.
        tableta.strokeColor = HUDPalette.piedraHondo
        tableta.lineWidth = max(1.2, lado * 0.03)
        caonaMarcoNode.addChild(tableta)
        // Hueco tallado tras el arte circular y su anillo de filo
        // tenue: el portrait (radio 0,50x) respira dentro del anillo
        // (0,54x) sin tocarlo.
        let radioAnillo = CGFloat(CaonaFrame083.innerRingRadiusRatio) * lado
        let hueco = SKShapeNode(circleOfRadius: radioAnillo)
        hueco.fillColor = HUDPalette.piedraHondo.withAlphaComponent(0.55)
        hueco.strokeColor = .clear
        caonaMarcoNode.addChild(hueco)
        let anillo = SKShapeNode(circleOfRadius: radioAnillo)
        anillo.fillColor = .clear
        // 0.9.5: sin borde dorado permanente; filo de piedra. El
        // color lo pone el anillo de carga (azul/violeta) al llenarse.
        anillo.strokeColor = HUDPalette.piedraHondo.withAlphaComponent(0.85)
        anillo.lineWidth = CGFloat(CaonaFrame085.innerRingWidthRatio) * lado
        caonaMarcoNode.addChild(anillo)
        // Plinto: losa oscura con filo de oro bajo el portrait; su
        // techo (-0,50x) toca el borde inferior del arte y su fondo
        // (-0,62x) coincide con el fondo de la tableta. Va tras el
        // anillo: el anillo se mete detrás del plinto, no lo cruza.
        let plintoAlto = CGFloat(CaonaFrame083.plinthHeightRatio) * lado
        let plinto = SKShapeNode(
            rectOf: CGSize(
                width: CGFloat(CaonaFrame083.plinthWidthRatio) * lado,
                height: plintoAlto),
            cornerRadius: plintoAlto * 0.35)
        plinto.fillColor = HUDPalette.piedra
        plinto.strokeColor = HUDPalette.piedraHondo
        plinto.lineWidth = max(1.2, lado * 0.03)
        plinto.position = CGPoint(
            x: 0, y: CGFloat(CaonaFrame083.plinthCenterYRatio) * lado)
        caonaMarcoNode.addChild(plinto)
        // Disco dorado en lo alto del arco, con el borde sombreado:
        // remache de oro sobre la banda de piedra, sin cara ni rayos.
        let disco = SKShapeNode(
            circleOfRadius: CGFloat(CaonaFrame085.discRadiusRatio) * lado)
        disco.fillColor = gold
        disco.strokeColor = HUDPalette.oroSombra
        disco.lineWidth = max(0.8, lado * 0.018)
        disco.position = CGPoint(
            x: 0, y: CGFloat(CaonaFrame083.discCenterYRatio) * lado)
        caonaMarcoNode.addChild(disco)
        // Rombitos de oro a los lados, sobre el anillo: la punta de
        // dentro se mete tras el arte circular y la de fuera queda
        // dentro del filo de la tableta (0,605x < 0,61x).
        let romboLado = lado
            * CGFloat(CaonaFrame083.diamondDiagonalRatio)
            / CGFloat(2).squareRoot()
        for signo in [-1, 1] {
            let rombo = SKShapeNode(
                rectOf: CGSize(width: romboLado, height: romboLado))
            rombo.fillColor = gold
            rombo.strokeColor = HUDPalette.oroSombra.withAlphaComponent(0.9)
            rombo.lineWidth = max(0.7, lado * 0.015)
            rombo.zRotation = .pi / 4
            rombo.position = CGPoint(
                x: CGFloat(signo)
                    * CGFloat(CaonaFrame083.diamondCenterXRatio) * lado,
                y: 0)
            caonaMarcoNode.addChild(rombo)
        }
    }

    /// El HUD vive en "coordenadas del jugador" dentro de hudNode: arriba
    /// es en contra de la gravedad, abajo es hacia la gravedad. Al girar,
    /// hudNode rota y estos puestos se recalculan, porque con el tablero
    /// grande de la 0.4.0 ya no hay franja corta que valga (4 pt a los
    /// lados en 390x844): TODO el HUD vive en las dos franjas largas, y de
    /// lado esas franjas son la izquierda y la derecha del jugador.
    func placeHUD(animated: Bool) {
        if inCombat {
            placeCombatHUD(animated: animated)
            return
        }
        // MINA LIBRE: marcador y próxima línea en una franja, manos en la
        // otra, medidos desde el hueco seguro real igual que el combate
        // (la isla se muda de franja en cada gravedad).
        let vertical = gravity.isVertical
        let playerW = vertical ? size.width : size.height
        let playerH = vertical ? size.height : size.width
        let panelW = CGFloat(vertical ? Board.cols : Board.rows) * cell + 28
        let panelD = CGFloat(vertical ? Board.rows : Board.cols) * cell + 28
        let ins = playerInsets()
        scoreLabel.numberOfLines = 0

        if vertical {
            let arriba = playerH / 2 - margenSeguro(ins.top)
            let zonaArriba = (arriba + panelD / 2 + 7) / 2
            let abajo = -playerH / 2 + margenSeguro(ins.bottom)
            let zonaAbajo = (abajo - panelD / 2 - 7) / 2
            scoreLabel.fontSize = 20
            scoreLabel.preferredMaxLayoutWidth = playerW - 32
            moveHUD(scoreLabel, to: CGPoint(x: 0, y: zonaArriba + 17), animated: animated)
            let ancho = min(240, panelW - 110)
            linePill.resize(width: ancho, height: 12)
            // Etiqueta + píldora como un solo bloque centrado.
            moveHUD(lineLabel, to: CGPoint(x: -(ancho + 52) / 2 + 22, y: zonaArriba - 15),
                    animated: animated)
            moveHUD(linePill, to: CGPoint(x: (ancho + 52) / 2 - ancho / 2,
                                          y: zonaArriba - 15), animated: animated)
            // 0.8.5: sin botones de virar; grupo +LÍNEA + pausa +
            // Caona centrado como grupo (-113..113), sin huecos.
            // 0.8.7: la pausa va centrada en su hueco del grupo
            // (x=14, entre +LÍNEA y Caona) y en el centro de la
            // franja de abajo (zonaAbajo), igual que el grupo.
            moveHUD(btnLine, to: CGPoint(x: -67, y: zonaAbajo), animated: animated)
            moveHUD(btnPause, to: CGPoint(x: 14, y: zonaAbajo), animated: animated)
            setCaonaPortraitSize(52)
            moveHUD(caonaWrap, to: CGPoint(x: 81, y: zonaAbajo), animated: animated)
        } else {
            let izq = -playerW / 2 + margenSeguro(ins.left)
            let izqPanel = -panelW / 2 - 7
            let xIzq = (izq + izqPanel) / 2
            let anchoIzq = izqPanel - izq
            let derPanel = panelW / 2 + 7
            let der = playerW / 2 - margenSeguro(ins.right)
            let xDer = (derPanel + der) / 2
            scoreLabel.fontSize = 17
            scoreLabel.preferredMaxLayoutWidth = max(70, anchoIzq - 10)
            moveHUD(scoreLabel, to: CGPoint(x: xIzq, y: 58), animated: animated)
            moveHUD(lineLabel, to: CGPoint(x: xIzq, y: -6), animated: animated)
            linePill.resize(width: max(60, anchoIzq - 16), height: 12)
            moveHUD(linePill, to: CGPoint(x: xIzq, y: -28), animated: animated)
            // 0.8.5: sin fila de virar; pausa y +LÍNEA bajan un
            // pelo para balancear la franja. 0.8.7: pausa
            // centrada en el ancho de su franja (xDer) y en su
            // hueco sobre +LÍNEA (y=84).
            moveHUD(btnPause, to: CGPoint(x: xDer, y: 84), animated: animated)
            moveHUD(btnLine, to: CGPoint(x: xDer, y: 18), animated: animated)
            // De lado, Caona baja a la franja del marcador, bajo la línea.
            setCaonaPortraitSize(56)
            moveHUD(caonaWrap, to: CGPoint(x: xIzq, y: -84), animated: animated)
        }
    }

    /// Qué HUD se ve: puntos y +LÍNEA son de la Mina; tarjetas y
    /// automáticos, del combate. La barra de la próxima línea y el
    /// botón de pausa se comparten.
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
        scoreLabel.text = tx(.scoreLine, ["\(hearts)", pts, chain, "\(level)"])
    }

    // MARK: - Botones y texto

    /// Texto estático con sombra de verdad (SKLabelNode no trae): una
    /// copia oscura 1.5 pt abajo, hija de la etiqueta, así rota y se
    /// mueve con ella. 0.8.0, MENÚ A: `display` es la serif monumental
    /// grabada (MenuStyle.fontDisplay) de títulos y botones; el resto
    /// va en Avenir Next. OJO: solo para texto que no
    /// cambia; las etiquetas vivas del HUD se configuran aparte y no
    /// llevan copia que se quede con el texto viejo.
    func makeLabel(_ text: String, size fontSize: CGFloat,
                           color: UIColor? = nil, heavy: Bool = true,
                           wrapWidth: CGFloat = 0, display: Bool = false) -> SKLabelNode {
        // Menú A: títulos en serif monumental grabada; el resto, Avenir.
        let font = display ? MenuStyle.fontDisplay
            : (heavy ? MenuStyle.fontHeavy : MenuStyle.fontMedium)
        func una(_ c: UIColor) -> SKLabelNode {
            let l = SKLabelNode(fontNamed: font)
            l.text = text
            l.fontSize = fontSize
            l.fontColor = c
            l.verticalAlignmentMode = .center
            l.horizontalAlignmentMode = .center
            if wrapWidth > 0 {
                l.numberOfLines = 0
                l.preferredMaxLayoutWidth = wrapWidth
            }
            return l
        }
        let l = una(color ?? ink)
        let sombra = una(UIColor.black.withAlphaComponent(0.62))
        sombra.position = CGPoint(x: 0, y: -1.5)
        sombra.zPosition = -1
        l.addChild(sombra)
        return l
    }

    // 0.8.0, MENÚ A: botón de losa de piedra tallada con rombos
    // laterales y letras doradas grabadas (`boton-piedra`, 9-slice;
    // `boton-piedra-activo` con el oro encendido para el botón
    // principal/de acento y al presionarlo).
    //
    // 0.8.2 (foto de William: el «Menu» del Bestiario se veía como
    // la losa azul del menú viejo): un botón estrecho con texto
    // CORTO usa la textura igual que los anchos — desde 110 pt si
    // el texto medido cabe en el ancho útil de la textura
    // (ancho - 70 de rombos), p. ej. Menú 128x50. Solo queda losa
    // dibujada donde el texto no cabe con rombos (pareja de
    // victoria 120, Título 104 del mapa, teclas, +LÍNEA del HUD) y
    // esa losa es piedra marrón monumental con filo de oro, nunca
    // azul. `forceDrawnSlab` iguala una pareja en losa dibujada
    // (opciones de dificultad con filo de color, 0.8.6).
    //
    // 0.8.7 (feedback de William): la pareja Mapa/Rejugar de la
    // victoria ya NO va en losa dibujada oscura con rombos; va en
    // piedra monumental como «Siguiente nodo», con la textura
    // `boton-piedra` forzada (`forceTexture`) a 120x52. A ese
    // ancho la textura se comprime entera (el centerRect mapea
    // fracciones: los extremos tallados quedan en ~20 pt por
    // lado y el marco interior útil mide ~79 pt), así que el
    // texto se auto-ajusta a 72 pt útiles y «Rejugar»/«Replay»
    // caben centrados sin pisar el tallado. Hit completo 120x52,
    // se hunde en `btnInner`, se enciende en oro al tocar
    // (`pressFeedback` cambia a la textura activa) y suena a
    // piedra en su handler, como el botón principal.
    //
    // 0.8.1, HIT BOX COMPLETO (feedback de William: los botones solo
    // respondían en el centro). Causa raíz: `buttonHit` dependía de
    // `nodes(at:)`, que acierta contra lo DIBUJADO — el alfa de la
    // textura de la losa (esquinas y rombos laterales transparentes),
    // el trazo de las formas y los glifos de la etiqueta — y el nodo
    // contenedor del botón no tiene geometría propia. Tocar una
    // esquina, el borde derecho o el rombo caía en «nada». Arreglo en
    // el componente común, no por pantalla: cada botón registra su
    // rectángulo táctil entero (`registerHit`, en `userData`) y
    // `buttonHit` convierte el punto a coordenadas locales del botón
    // y comprueba el rectángulo completo, centro, derecha y esquinas
    // incluidos. Lo visual vive en un hijo `btnInner`: el hundimiento
    // al tocar anima ese hijo y el rectángulo táctil no se mueve.
    // 0.8.2: marrón cálido del centro de la textura `boton-piedra`
    // (53,47,38 medido en el asset). Antes era azul oscuro
    // (0.10,0.09,0.16): la losa dibujada de los botones estrechos
    // se veía como el botón viejo de las fotos de William.
    let piedra = UIColor(red: 53 / 255, green: 47 / 255,
                         blue: 38 / 255, alpha: 0.98)
    // 0.8.4: SIN sombra/placa negra detras de panel ni botones
    // (foto de William: rectangulo oscuro tras el panel, franjas
    // tras los botones y rectangulo tras Back). MenuShadow084.

    /// Registra el rectángulo táctil ENTERO de un botón (0.8.1).
    /// Mínimo 44 pt de alto de dedo aunque lo dibujado sea menor.
    func registerHit(_ node: SKNode, width: CGFloat, height: CGFloat) {
        node.userData = NSMutableDictionary(dictionary: [
            "hitW": max(width, 44), "hitH": max(height, 44),
        ])
    }

    /// Losa dibujada piedra+oro para botones estrechos: mismo
    /// lenguaje que la textura (filo de oro, rombitos laterales).
    func drawnSlab(width: CGFloat, height: CGFloat,
                   accent: UIColor? = nil,
                   sinRombos: Bool = false) -> SKNode {
        let inner = SKNode()
        inner.name = "btnInner"
        let borde = accent ?? gold
        let bg = SKShapeNode(rectOf: CGSize(width: width, height: height),
                             cornerRadius: min(12, height / 2))
        bg.fillColor = piedra
        bg.strokeColor = borde.withAlphaComponent(0.95)
        bg.lineWidth = 2.2
        inner.addChild(bg)
        let filo = SKShapeNode(rectOf: CGSize(width: max(8, width - 8),
                                              height: max(8, height - 8)),
                               cornerRadius: max(4, min(9, (height - 8) / 2)))
        filo.fillColor = .clear
        filo.strokeColor = gold.withAlphaComponent(0.38)
        filo.lineWidth = 1
        inner.addChild(filo)
        if width >= 70 && !sinRombos {
            for lado in [-1, 1] {
                let rombo = SKShapeNode(rectOf: CGSize(width: 7, height: 7))
                // Rombo un punto más hondo que la losa, filo de oro:
                // el mismo detalle tallado de la textura (0.8.2).
                rombo.fillColor = HUDPalette.piedraHondo
                rombo.strokeColor = gold.withAlphaComponent(0.9)
                rombo.lineWidth = 1.2
                rombo.zRotation = .pi / 4
                rombo.position = CGPoint(x: CGFloat(lado) * (width / 2 - 13), y: 0)
                inner.addChild(rombo)
            }
        }
        return inner
    }

    func makeButton(name: String, text: String, width: CGFloat,
                            height: CGFloat = 46, fontSize: CGFloat = 18,
                            accent: UIColor? = nil, textColor: UIColor? = nil,
                            active: Bool = false,
                            forceDrawnSlab: Bool = false,
                            forceTexture: Bool = false,
                            smallText: Bool = false) -> SKNode {
        let node = SKNode()
        node.name = name
        registerHit(node, width: width, height: height)
        // Letras doradas grabadas (serif monumental), como la
        // referencia A. Se miden ANTES de elegir losa: la regla
        // 0.8.2 de textura en estrechos depende del texto medido.
        let label = makeLabel(text, size: fontSize,
                              color: textColor ?? MenuStyle.titleColor,
                              display: true)
        label.name = "btnLabel"
        let anchoTexto = label.frame.width
        let usaTextura = !forceDrawnSlab
            && safeTexture(MenuStyle.buttonTexture) != nil
            && (forceTexture
                || width >= MenuStyle.buttonTextureMinWidth
                || (width >= MenuStyle.buttonTextureShortTextMinWidth
                    && anchoTexto <= width - 70))
        let inner: SKNode
        if usaTextura {
            inner = SKNode()
            inner.name = "btnInner"
            let bg = safeSprite(active || accent != nil
                                ? MenuStyle.buttonActiveTexture
                                : MenuStyle.buttonTexture,
                                fallback: piedra)
            bg.name = "piedraBg"
            bg.size = CGSize(width: width, height: height)
            bg.centerRect = MenuStyle.buttonCenterRect
            inner.addChild(bg)
        } else {
            // Sin textura (bundle viejo), la pareja monumental cae
            // a losa dibujada SIN rombos, nunca a la oscura de antes.
            inner = drawnSlab(width: width, height: height,
                              accent: accent,
                              sinRombos: forceTexture || smallText)
        }
        // Auto-ajuste con suelo (0.8.1): un texto largo se encoge en
        // horizontal antes que salirse de la losa, pero nunca por
        // debajo de MenuStyle.buttonFontMin reales — si no cabe a ese
        // tamaño, el texto de esa pantalla se acorta, no se encoge
        // hasta ilegible (así se rompió la pausa de la 0.8.0).
        // Con textura forzada a 120 pt el marco interior útil es
        // ~79 pt (ancho - 48 con respiro = 72, VictoryLayout087).
        // 0.9.3 chips (smallText): sin rombos, el texto usa casi
        // todo el ancho y SÍ encoge hasta caber centrado (antes el
        // suelo buttonFontMin dejaba xScale=1 y el texto pisaba los
        // rombos: foto de los amuletos).
        let disponible = max(24, width - (smallText ? 14
            : (forceTexture && usaTextura ? 48 : (usaTextura ? 70 : 30))))
        if anchoTexto > disponible {
            label.xScale = smallText
                ? max(0.55, disponible / anchoTexto)
                : max(disponible / anchoTexto,
                      min(1.0, MenuStyle.buttonFontMin / fontSize))
        }
        inner.addChild(label)
        node.addChild(inner)
        return node
    }

    /// Flecha del Bestiario (0.8.1): medallón de piedra monumental
    /// con chevron de oro (`flecha-piedra-*`), 56 pt dibujados y
    /// 64x64 de dedo. Sin la textura (bundle viejo) cae a la losa
    /// dibujada con el glifo grande en oro, nunca a la flecha oscura
    /// del menú viejo.
    func makeArrowButton(name: String, left: Bool) -> SKNode {
        let node = SKNode()
        node.name = name
        registerHit(node, width: 64, height: 64)
        let inner = SKNode()
        inner.name = "btnInner"
        let textura = left ? MenuStyle.arrowLeftTexture
                           : MenuStyle.arrowRightTexture
        if safeTexture(textura) != nil {
            let medallon = safeSprite(textura, fallback: piedra)
            medallon.name = "piedraBg"
            medallon.size = CGSize(width: 56, height: 56)
            inner.addChild(medallon)
        } else {
            let bg = SKShapeNode(circleOfRadius: 28)
            bg.fillColor = piedra
            bg.strokeColor = gold.withAlphaComponent(0.95)
            bg.lineWidth = 2.4
            inner.addChild(bg)
            let glifo = makeLabel(left ? "‹" : "›", size: 36,
                                  color: MenuStyle.titleColor, display: true)
            glifo.position = CGPoint(x: left ? -1 : 1, y: 2)
            inner.addChild(glifo)
        }
        node.addChild(inner)
        return node
    }

    /// Candado piedra+oro dibujado (0.8.1): fuera el emoji 🔒 de los
    /// menús, que era detalle del menú viejo. Arco + cuerpo + ojo.
    func makeLockIcon(size lado: CGFloat) -> SKNode {
        let node = SKNode()
        let arco = SKShapeNode(circleOfRadius: lado * 0.30)
        arco.fillColor = .clear
        arco.strokeColor = gold.withAlphaComponent(0.95)
        arco.lineWidth = max(1.6, lado * 0.11)
        arco.position = CGPoint(x: 0, y: lado * 0.22)
        node.addChild(arco)
        let cuerpo = SKShapeNode(rectOf: CGSize(width: lado * 0.78,
                                                height: lado * 0.62),
                                 cornerRadius: lado * 0.12)
        cuerpo.fillColor = piedra
        cuerpo.strokeColor = gold.withAlphaComponent(0.95)
        cuerpo.lineWidth = max(1.4, lado * 0.08)
        cuerpo.position = CGPoint(x: 0, y: -lado * 0.14)
        node.addChild(cuerpo)
        let ojo = SKShapeNode(circleOfRadius: max(1.6, lado * 0.09))
        ojo.fillColor = gold
        ojo.strokeColor = .clear
        ojo.position = CGPoint(x: 0, y: -lado * 0.10)
        node.addChild(ojo)
        return node
    }

    /// Botón de pausa del juego (❚❚), 0.8.7: SIN círculo ni
    /// anillo (0.8.6) e ILUMINADO y centrado (feedback de
    /// William: se veía apagado, «greyed out», abajo a la
    /// derecha del HUD). Tableta rectangular 52x44 de piedra
    /// CLARA legible (`PauseTablet087`: 96,80,58 contra la
    /// tarjeta 38,32,28), filo de oro vivo a alfa 1, filo
    /// interior a 0,75 y glifo ❚❚ dibujado como dos barras
    /// sólidas de oro brillante centradas exactas (centros
    /// x=±6, y=0), no con la fuente: el ❚ de Avenir caía fino
    /// y gris. Alfa 1 y z 6 sobre las tarjetas, para que nada
    /// lo apague ni lo tape. Hit completo 52x44 registrado; lo
    /// visual vive en `btnInner` para hundirse al tocar, con su
    /// sonidito de piedra. El sitio centrado en su espacio HUD
    /// lo dan `placeCombatHUD`/`placeHUD` en cada modo y
    /// gravedad. `text` se conserva en la firma por los
    /// llamadores; el glifo ya no es texto.
    func makePauseButton(name: String, text: String) -> SKNode {
        let node = SKNode()
        node.name = name
        node.alpha = CGFloat(PauseTablet087.alpha)
        node.zPosition = CGFloat(PauseTablet087.zPosition)
        registerHit(node, width: CGFloat(PauseTablet087.width),
                    height: CGFloat(PauseTablet087.height))
        let inner = SKNode()
        inner.name = "btnInner"
        let bg = SKShapeNode(
            rectOf: CGSize(width: CGFloat(PauseTablet087.width),
                           height: CGFloat(PauseTablet087.height)),
            cornerRadius: CGFloat(PauseTablet087.cornerRadius))
        bg.fillColor = UIColor(
            red: CGFloat(PauseTablet087.fillRed) / 255,
            green: CGFloat(PauseTablet087.fillGreen) / 255,
            blue: CGFloat(PauseTablet087.fillBlue) / 255, alpha: 1)
        bg.strokeColor = gold.withAlphaComponent(
            CGFloat(PauseTablet087.goldBorderAlpha))
        bg.lineWidth = CGFloat(PauseTablet087.goldBorderWidth)
        inner.addChild(bg)
        // Filo interior tallado, rectangular como la tableta.
        let filo = SKShapeNode(
            rectOf: CGSize(
                width: CGFloat(PauseTablet087.width
                               - PauseTablet087.innerInset * 2),
                height: CGFloat(PauseTablet087.height
                                - PauseTablet087.innerInset * 2)),
            cornerRadius: CGFloat(PauseTablet087.innerCornerRadius))
        filo.fillColor = .clear
        filo.strokeColor = gold.withAlphaComponent(
            CGFloat(PauseTablet087.innerBorderAlpha))
        filo.lineWidth = CGFloat(PauseTablet087.innerBorderWidth)
        inner.addChild(filo)
        // ❚❚ como dos barras sólidas de oro brillante, centradas
        // exactas en la tableta (sin fuente que lo apague).
        let oroBrillante = UIColor(
            red: CGFloat(PauseTablet087.glyphRed) / 255,
            green: CGFloat(PauseTablet087.glyphGreen) / 255,
            blue: CGFloat(PauseTablet087.glyphBlue) / 255, alpha: 1)
        for signo in [-1, 1] {
            let barra = SKShapeNode(
                rectOf: CGSize(width: CGFloat(PauseTablet087.barWidth),
                               height: CGFloat(PauseTablet087.barHeight)),
                cornerRadius: CGFloat(PauseTablet087.barCornerRadius))
            barra.fillColor = oroBrillante
            barra.strokeColor = HUDPalette.oroSombra
            barra.lineWidth = 0.8
            barra.position = CGPoint(
                x: CGFloat(signo) * CGFloat(PauseTablet087.barCenterX),
                y: 0)
            inner.addChild(barra)
        }
        node.addChild(inner)
        return node
    }

    /// Acierto táctil por rectángulo registrado (0.8.1), no por alfa
    /// dibujado: se recorren los botones `btn*` con hit registrado
    /// del overlay y del HUD, el punto se convierte a coordenadas
    /// locales de cada botón (así las 4 gravedades y el panel derecho
    /// de lado salen solos) y gana el de menor área entre los que
    /// contienen el punto (un nodo sombra dentro de su fila, el
    /// botón de retar dentro del tramo). Si hay menú abierto, sus
    /// botones mandan y el HUD de debajo no roba toques.
    func buttonHit(at point: CGPoint) -> (name: String, node: SKNode)? {
        func buscar(en raiz: SKNode) -> (name: String, node: SKNode)? {
            var mejor: (name: String, node: SKNode, area: CGFloat)?
            var pila: [SKNode] = [raiz]
            while let actual = pila.popLast() {
                pila.append(contentsOf: actual.children)
                guard let nombre = actual.name, nombre.hasPrefix("btn"),
                      let datos = actual.userData,
                      let w = datos["hitW"] as? CGFloat,
                      let h = datos["hitH"] as? CGFloat else { continue }
                let local = actual.convert(point, from: self)
                if abs(local.x) <= w / 2, abs(local.y) <= h / 2 {
                    let area = w * h
                    if mejor == nil || area < mejor!.area {
                        mejor = (nombre, actual, area)
                    }
                }
            }
            return mejor.map { (name: $0.name, node: $0.node) }
        }
        if let overlay = overlay { return buscar(en: overlay) }
        return buscar(en: hudNode)
    }

    func buttonName(at point: CGPoint) -> String? { buttonHit(at: point)?.name }

    /// El botón se hunde un poquito bajo el dedo (0.8.1): lo visual
    /// (`btnInner`) baja 2 pt y encoge a 0,94, la losa se enciende en
    /// oro y vuelve con rebote suave. El rectángulo táctil vive en el
    /// nodo de fuera y no se mueve: el hit box sigue entero durante
    /// el gesto. En menús se espera a que suelte (50 ms) antes de
    /// actuar, para que el gesto se VEA; en el HUD no se espera nada:
    /// virar tiene que ser al instante. El sonidito de piedra lo pone
    /// quien actúa (`handleMenuButton`/`handleHUDButton`), una vez.
    func pressFeedback(_ node: SKNode, then: (() -> Void)? = nil) {
        // Filas/nodos del mapa no tienen btnInner: se hunde el nodo
        // sin tocar su posición (resetearla lo mandaría al centro).
        let inner = node.childNode(withName: "btnInner") ?? node
        inner.removeAction(forKey: "toque")
        if inner !== node {
            inner.position = .zero
            inner.setScale(1)
        }
        if let bg = inner.childNode(withName: "piedraBg") as? SKSpriteNode,
           let activo = safeTexture(MenuStyle.buttonActiveTexture),
           bg.texture != activo {
            let antes = bg.texture
            bg.texture = activo
            bg.removeAction(forKey: "piedraActiva")
            bg.run(SKAction.sequence([
                SKAction.wait(forDuration: 0.22),
                SKAction.run { [weak bg] in bg?.texture = antes },
            ]), withKey: "piedraActiva")
        }
        let baja = inner !== node
            ? SKAction.group([
                SKAction.scale(to: 0.94, duration: 0.05),
                SKAction.moveBy(x: 0, y: -2, duration: 0.05),
            ])
            : SKAction.scale(to: 0.94, duration: 0.05)
        baja.timingMode = .easeOut
        let sube = easeOutBackSuave(inner !== node
            ? SKAction.group([
                SKAction.scale(to: 1.0, duration: 0.14),
                SKAction.moveBy(x: 0, y: 2, duration: 0.14),
            ])
            : SKAction.scale(to: 1.0, duration: 0.14))
        var pasos = [baja]
        if let then = then { pasos.append(SKAction.run(then)) }
        pasos.append(sube)
        inner.run(SKAction.sequence(pasos), withKey: "toque")
    }


    /// Cucubanos: vida ambiental acotada para título y mapa. 14 sprites
    /// aditivos que derivan y laten, creados con la pantalla y muertos
    /// con ella. Nada por frame.
    func addFireflies(to node: SKNode) {
        for _ in 0..<14 {
            let f = safeSprite("spark", fallback: gold)
            let lado = CGFloat.random(in: 8...20)
            f.size = CGSize(width: lado, height: lado)
            f.blendMode = .add
            f.color = UIColor(red: 0.65, green: 1.0, blue: 0.55, alpha: 1)
            f.colorBlendFactor = 0.7
            f.alpha = 0
            f.position = CGPoint(x: CGFloat.random(in: (-size.width / 2)...(size.width / 2)),
                                 y: CGFloat.random(in: (-size.height / 2)...(size.height / 2)))
            f.zPosition = -1
            node.addChild(f)
            let dx = CGFloat.random(in: -46...46)
            let dy = CGFloat.random(in: 18...64)
            let t = Double.random(in: 2.6...4.6)
            let ida = SKAction.moveBy(x: dx, y: dy, duration: t)
            ida.timingMode = .easeInEaseOut
            let vuelta = SKAction.moveBy(x: -dx, y: -dy, duration: t)
            vuelta.timingMode = .easeInEaseOut
            let deriva = SKAction.sequence([ida, vuelta])
            let late = SKAction.sequence([
                SKAction.fadeAlpha(to: CGFloat.random(in: 0.35...0.8), duration: t / 2),
                SKAction.fadeAlpha(to: 0.05, duration: t / 2),
            ])
            f.run(SKAction.sequence([
                SKAction.wait(forDuration: Double.random(in: 0...1.6)),
                SKAction.repeatForever(SKAction.group([deriva, late])),
            ]))
        }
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
        node.zRotation = uprightAngle(gravity)   // objetivo, no el HUD a mitad de giro
        node.zPosition = 50
        let shade = SKSpriteNode(color: UIColor.black.withAlphaComponent(dim),
                                 size: CGSize(width: 1600, height: 1600))
        node.addChild(shade)
        addChild(node)
        overlay = node
        // Transición corta: la pantalla entra, no aparece de golpe. Los
        // botones ya responden durante el fundido; nadie espera.
        menuTapEnCurso = false
        node.alpha = 0
        let entra = SKAction.fadeIn(withDuration: 0.18)
        entra.timingMode = .easeOut
        node.run(entra, withKey: "entrada")
        return node
    }

    // MARK: - Partida

    func clearGems() {
        clearHint()   // el anillo de la pista no viaja al mapa ni al título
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
        bossOffset = 0
        bossWindow = 0
        bossTimer = 0
        attackTimer = 0
        attackTelegraphed = false
        bossTelegraphed = false
        trickTimer = 0
        darknessNode?.removeAction(forKey: "oscuridad")
        darknessNode?.isHidden = true
        darknessNode?.alpha = 0
        chaosTintNode?.isHidden = true   // 0.7.0: el tinte Caos muere con la pelea
        centerRequestedInPause = false
        // La ayudita no viaja fuera de la pelea (sin persistir:
        // si no giró, vuelve en la próxima primera pelea).
        turnHintNode?.removeFromParent()
        turnHintNode = nil
        physicalGravity = .down
        gravity = .down
        hudNode.removeAllActions()
        hudNode.zRotation = 0
    }

    func seedBoard() {
        clearGems()
        score = 0
        hearts = CombatBalance.playerMaxHP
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
    /// Modo Libre es SOLO la Mina Libre (William, 0.5.0: sin Modo Caos).
    func startGame() {
        partidaID += 1
        clearHint()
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
        setCaonaHUDVisible(true)
        state = .playing
        syncGravityWithSensor(atStart: true)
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
        // 0.6.0, CEMÍ: el tipo 5 es la piedra de tres puntas
        // (gema-cemi.png); "gem5" no existe y saldría un cuadrado de color.
        // 0.7.0, SOL: el tipo 6 es la piedra del sol (gema-sol.png),
        // disco con rayos triangulares, SIN cara.
        let node = gem.isRock
            ? safeSprite("rock", fallback: UIColor(red: 0.42, green: 0.38, blue: 0.36, alpha: 1))
            : safeSprite(gem.type == Board.cemiType ? "gema-cemi"
                         : gem.type == Board.sunType ? "gema-sol" : "gem\(gem.type)",
                         fallback: gemColor(gem.type))
        node.size = CGSize(width: max(10, cell * 0.96), height: max(10, cell * 0.96))
        node.position = spawn
        node.zRotation = uprightAngle(gravity)   // nace derecha, siempre
        node.color = .white
        node.colorBlendFactor = 0
        // 0.9.5: brillo suave pulsante tras Sol (dorado) y Cemí
        // (violeta), sin tapar la gema: halo aditivo detrás.
        if gem.type == Board.cemiType || gem.type == Board.sunType {
            let halo = SKShapeNode(circleOfRadius: max(10, cell * 0.58))
            halo.name = "brilloEspecial"
            halo.fillColor = (gem.type == Board.sunType
                ? UIColor(red: 1.0, green: 0.72, blue: 0.20, alpha: 1)
                : UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1))
                .withAlphaComponent(0.30)
            halo.strokeColor = .clear
            halo.blendMode = .add
            halo.zPosition = -1
            halo.alpha = 0.55
            node.addChild(halo)
            halo.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.fadeAlpha(to: 1.0, duration: 0.9),
                SKAction.fadeAlpha(to: 0.45, duration: 0.9),
            ])))
        }
        gemLayer.addChild(node)
        nodesByID[gem.id] = node
        return node
    }

    /// Pone y quita el overlay de lodo según la lógica. Se llama tras
    /// embarrar, girar, cobrar o limpiar: una sola fuente de verdad.
    func refreshMudOverlays() {
        for (id, node) in nodesByID {
            let had = node.childNode(withName: "lodo")
            if board.isMuddy(id) {
                if had == nil {
                    let lodo = SKShapeNode(circleOfRadius: max(10, cell * 0.44))
                    lodo.name = "lodo"
                    lodo.fillColor = UIColor(red: 0.32, green: 0.23, blue: 0.11, alpha: 0.82)
                    lodo.strokeColor = UIColor(red: 0.20, green: 0.13, blue: 0.05, alpha: 1)
                    lodo.lineWidth = 2
                    lodo.zPosition = 2
                    node.addChild(lodo)
                }
            } else {
                had?.removeFromParent()
            }
        }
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

    /// Lleva cada nodo a donde la lógica dice que está su gema, DERECHA.
    ///
    /// ESTRUCTURA DE NODOS (decisión 0.3.0): un solo sprite por pieza,
    /// sin contenedor. No hace falta: SpriteKit compone la transformada
    /// como posición · rotación · escala, así que la escala del nodo ya
    /// vive en su espacio LOCAL — con el sprite rotado a la gravedad,
    /// `scaleY` aplasta a lo largo de la gravedad y `scaleX` a lo ancho,
    /// en las 4 direcciones, y la posición se anima en coordenadas del
    /// padre sin enterarse del giro. Un contenedor+ hijo daría lo mismo
    /// con el doble de nodos y todos los sitios que tocan `nodesByID`
    /// (raíces, brillo, expulsadas, poderes) por reescribir.
    ///
    /// TIEMPOS: la caída acelera de verdad (posición = t², aceleración
    /// constante desde el reposo) y dura según la RAÍZ de la distancia,
    /// como una caída real: 1 celda ~0.17 s en cascada, 3 ~0.24, 6 en un
    /// giro ~0.44. Stagger por lane y profundidad (tope ~0.06 s, el suelo
    /// primero), estirón en el aire, aplastado de 0.055 s y rebote que se
    /// pasa un pelo. Total de una cascada típica MENOR que en la 0.2.0
    /// (que sumaba hasta 0.11 de stagger al azar + 0.16 de squash), y el
    /// input se bloquea solo lo que dura la gema más lenta.
    ///
    /// ESTADO FINAL DETERMINISTA: al terminar, cada pieza del tablero se
    /// clava a su celda, su ángulo derecho, escala 1 y alfa 1. Si algo
    /// interrumpió una acción a mitad (un didChangeSize, por ejemplo), el
    /// cierre lo deja exacto igual. Los giros durante la animación se
    /// encolan en `pendingGravity` y se aplican con el tablero ya quieto:
    /// nunca hay una gema a mitad de rotación recibiendo otro giro.
    ///
    /// `arcOffsets`: puntos de arco en contra de la gravedad por id, para
    /// que en un swap una gema pase por encima y la otra por debajo.
    func syncGemNodes(duration: TimeInterval, stagger: Bool, landing: Bool,
                      arcOffsets: [Int: CGFloat] = [:],
                      completion: @escaping () -> Void) {
        let objetivo = uprightAngle(gravity)
        var longest: TimeInterval = 0.01
        for entry in board.allGems {
            let target = cellCenter(entry.pos)
            let node = ensureNode(for: entry.gem, spawn: target)
            node.removeAction(forKey: "viaje")
            node.removeAction(forKey: "pista")
            node.removeAction(forKey: "sacudida")
            node.removeAction(forKey: "seleccion")
            node.childNode(withName: "anillo")?.removeFromParent()
            let giro = shortestAngleDelta(from: node.zRotation, to: objetivo)
            let dx = target.x - node.position.x
            let dy = target.y - node.position.y
            let distance = sqrt(dx * dx + dy * dy)
            let celdas = distance / max(1, cell)

            if distance < 1.5 && abs(giro) < 0.01 {
                node.position = target
                node.zRotation = objetivo
                node.setScale(1)
                node.alpha = 1
                continue
            }
            node.setScale(1)
            node.alpha = 1
            // Stagger con sentido: lane a lane y desde el suelo, no al azar.
            let lane = gravity.isVertical ? entry.pos.x : entry.pos.y
            let fondo: Int
            switch gravity {
            case .down: fondo = entry.pos.y
            case .up: fondo = Board.rows - 1 - entry.pos.y
            case .left: fondo = entry.pos.x
            case .right: fondo = Board.cols - 1 - entry.pos.x
            }
            let delay = stagger ? Double(lane) * 0.006 + Double(min(fondo, 7)) * 0.0035 : 0
            var pasos: [SKAction] = []
            if delay > 0 { pasos.append(SKAction.wait(forDuration: delay)) }
            var total = delay

            if distance < 1.5 {
                node.position = target
                // No cambia de celda pero el mundo viró: rueda en su sitio,
                // con un respiro de escala para que se vea el peso.
                // 0.8.8: rodada en el sitio más rápida (tope 0.44 -> 0.30).
                let t = min(0.30, 0.14 + 0.08 * Double(abs(giro) / (.pi / 2)))
                let rueda = easeOutBackSuave(SKAction.rotate(byAngle: giro, duration: t))
                let respiro = SKAction.sequence([
                    SKAction.scale(to: 1.07, duration: t * 0.45),
                    SKAction.scale(to: 1.0, duration: t * 0.55),
                ])
                pasos.append(SKAction.group([rueda, respiro]))
                total += t
            } else {
                let travel: TimeInterval
                if landing {
                    let base = (0.085 + 0.10 * Double(sqrt(max(0.25, celdas))))
                        * (duration / 0.22)
                    travel = min(0.52, max(0.13, base))
                } else {
                    travel = duration
                }
                // ¿Cae A FAVOR de la gravedad? Entonces acelera (t²). Si la
                // empuja una línea en contra, o va de lado, ease normal: un
                // empujón no es una caída.
                let aFavor = dx * CGFloat(gravity.dx) + dy * CGFloat(gravity.dy) > 2
                var enElAire: [SKAction] = []
                if let arco = arcOffsets[entry.gem.id], arco != 0 {
                    node.zPosition = arco > 0 ? 3 : 0   // la que sube pasa por encima
                    let desde = node.position
                    let gx = CGFloat(gravity.dx), gy = CGFloat(gravity.dy)
                    let dur = travel
                    enElAire.append(SKAction.customAction(withDuration: dur) { n, t in
                        let f: CGFloat = min(1, max(0, t / CGFloat(max(0.01, dur))))
                        let suave: CGFloat = f * f * (3 - 2 * f)
                        let alto: CGFloat = sin(f * .pi) * arco
                        n.position = CGPoint(
                            x: desde.x + (target.x - desde.x) * suave - gx * alto,
                            y: desde.y + (target.y - desde.y) * suave - gy * alto)
                    })
                    enElAire.append(SKAction.sequence([
                        SKAction.scale(to: arco > 0 ? 1.14 : 0.94, duration: travel / 2),
                        SKAction.scale(to: 1.0, duration: travel / 2),
                    ]))
                } else {
                    let move = SKAction.move(to: target, duration: travel)
                    if landing && aFavor {
                        move.timingFunction = { t in t * t }
                    } else {
                        move.timingMode = .easeInEaseOut
                    }
                    enElAire.append(move)
                    if landing && aFavor && celdas > 0.8 {
                        // Estirón en el aire a lo largo de la gravedad (la
                        // escala es local: ver la nota de estructura).
                        let k = min(1, (celdas - 0.8) / 3)
                        let estira = SKAction.group([
                            SKAction.scaleY(to: 1 + 0.09 * k, duration: travel),
                            SKAction.scaleX(to: 1 - 0.06 * k, duration: travel),
                        ])
                        enElAire.append(estira)
                    }
                }
                if abs(giro) >= 0.01 {
                    // Rueda sobre sí misma MIENTRAS viaja, camino corto, y
                    // se asienta justo al aterrizar.
                    enElAire.append(easeOutBackSuave(
                        SKAction.rotate(byAngle: giro, duration: travel)))
                }
                pasos.append(SKAction.group(enElAire))
                total += travel
                if landing {
                    let k = min(1, 0.35 + celdas / 4)
                    let aplasta = SKAction.group([
                        SKAction.scaleX(to: 1 + 0.12 * k, duration: 0.055),
                        SKAction.scaleY(to: 1 - 0.14 * k, duration: 0.055),
                    ])
                    let rebota = SKAction.group([
                        SKAction.scaleX(to: 1 - 0.03 * k, duration: 0.06),
                        SKAction.scaleY(to: 1 + 0.04 * k, duration: 0.06),
                    ])
                    let asienta = SKAction.group([
                        SKAction.scaleX(to: 1.0, duration: 0.05),
                        SKAction.scaleY(to: 1.0, duration: 0.05),
                    ])
                    pasos.append(aplasta)
                    pasos.append(rebota)
                    pasos.append(asienta)
                    total += 0.165
                }
            }
            node.run(SKAction.sequence(pasos), withKey: "viaje")
            longest = max(longest, total)
        }
        run(SKAction.sequence([SKAction.wait(forDuration: longest), SKAction.run { [weak self] in
            guard let self = self else { return }
            self.snapGemsToLogic()
            completion()
        }]))
    }

    /// La lógica manda: cada pieza en su celda, derecha, escala y alfa 1.
    /// Cierre de toda sincronización y red de seguridad tras cualquier
    /// interrupción. No toca el brillo (colorize va por su llave y acaba
    /// solo en 0).
    func snapGemsToLogic() {
        let objetivo = uprightAngle(gravity)
        for entry in board.allGems {
            guard let node = nodesByID[entry.gem.id] else { continue }
            node.removeAction(forKey: "viaje")
            node.position = cellCenter(entry.pos)
            node.zRotation = objetivo
            node.setScale(1)
            node.alpha = 1
            node.zPosition = 0
        }
    }

    func glow(_ ids: Set<Int>) {
        // Las que acaban de caer brillan un instante: telegrafía de cadena.
        for id in ids {
            guard let node = nodesByID[id] else { continue }
            node.color = .white
            node.colorBlendFactor = 0.45
            node.run(SKAction.colorize(withColorBlendFactor: 0, duration: 0.40),
                     withKey: "brillo")
        }
    }

    /// Chispas y fragmentos del color de la gema, de un pool con tope
    /// duro de 110 vivas: una cascada enorme pide más y recibe 110, no
    /// un tirón. Salen con velocidad, frenan (easeOut), giran y caen un
    /// pelo a favor de la gravedad antes de apagarse.
    func sparks(at point: CGPoint, count: Int = 7, color: UIColor? = nil) {
        for _ in 0..<count {
            guard sparksVivas < 110 else { return }
            let sp: SKSpriteNode
            if let reusada = sparkPool.popLast() {
                sp = reusada
            } else {
                sp = safeSprite("spark", fallback: gold)
                sp.blendMode = .add
            }
            sparksVivas += 1
            sp.removeAllActions()
            let side = CGFloat.random(in: 12...30)
            sp.size = CGSize(width: side, height: side)
            sp.setScale(1)
            sp.alpha = 1
            sp.zRotation = CGFloat.random(in: 0...(2 * .pi))
            sp.color = color ?? gold
            sp.colorBlendFactor = color == nil ? 0.25 : 0.85
            sp.position = point
            if sp.parent == nil { effectsLayer.addChild(sp) }
            let angle = CGFloat.random(in: 0...(2 * .pi))
            let dist = CGFloat.random(in: 26...78)
            let t = Double.random(in: 0.34...0.50)
            let sale = SKAction.moveBy(x: cos(angle) * dist, y: sin(angle) * dist,
                                       duration: t)
            sale.timingMode = .easeOut
            let cae = SKAction.moveBy(x: CGFloat(gravity.dx) * 16,
                                      y: CGFloat(gravity.dy) * 16, duration: t)
            cae.timingFunction = { x in x * x }
            sp.run(SKAction.sequence([
                SKAction.group([
                    sale, cae,
                    SKAction.rotate(byAngle: CGFloat.random(in: -3...3), duration: t),
                    SKAction.fadeOut(withDuration: t),
                    SKAction.scale(to: 0.25, duration: t),
                ]),
                SKAction.run { [weak self, weak sp] in
                    guard let self = self, let sp = sp else { return }
                    sp.removeFromParent()
                    self.sparksVivas = max(0, self.sparksVivas - 1)
                    if self.sparkPool.count < 110 { self.sparkPool.append(sp) }
                },
            ]))
        }
    }

    /// Impacto del Golpe de Gravedad: sacudida y vibración
    /// (0.9.4: sin destello de borde; línea amarilla fuera).
    func gravityHitImpact(chain: Int) {
        let k = min(1.6, 1 + CGFloat(max(0, chain - 1)) * 0.25)
        shakeBoard(strength: 0.55 * k)
        haptic(.heavy)
    }

    func floatingText(_ text: String, at point: CGPoint, size fontSize: CGFloat = 30,
                      color: UIColor? = nil) {
        let l = makeLabel(text, size: fontSize, color: color ?? gold)
        l.zPosition = 30
        l.position = point
        // Ángulo objetivo, no el del HUD a mitad de su giro: derecho ya.
        l.zRotation = uprightAngle(gravity)
        l.setScale(0.55)
        effectsLayer.addChild(l)
        // Sube en contra de la gravedad, como debe ser, frenando al final.
        let rise = CGPoint(x: point.x - CGFloat(gravity.dx) * 48,
                           y: point.y - CGFloat(gravity.dy) * 48)
        let sube = SKAction.move(to: rise, duration: 0.78)
        sube.timingMode = .easeOut
        l.run(SKAction.sequence([
            SKAction.group([
                easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.20)),
                sube,
            ]),
            SKAction.fadeOut(withDuration: 0.22),
            SKAction.removeFromParent(),
        ]))
    }

    func haptic(_ style: UIImpactFeedbackGenerator.FeedbackStyle) {
        guard vibracion else { return }
        let g = hapticGenerators[style.rawValue]
            ?? UIImpactFeedbackGenerator(style: style)
        hapticGenerators[style.rawValue] = g
        g.prepare()
        g.impactOccurred()
    }

    // MARK: - Resolución de matches y cadenas

    /// Resuelve la cascada entera, escalón a escalón. `cause` decide si
    /// esto es un GOLPE DE GRAVEDAD (solo `.gravityTurn`) y
    /// `multiplierTenths` es el multiplicador de amatista que el giro
    /// apartó al empezar, para que valga en todos sus escalones y se gaste
    /// una sola vez si cobró algo. El cierre recibe si hubo algún match.
    ///
    /// 0.4.0: esto resuelve SOLO escalones. Los Corazones automáticos no
    /// salen de aquí ni de ningún escalón: salen de `cerrarCascada`, con
    /// el tablero asentado, que es el contrato de la lógica. Y los dos
    /// modos se separan de verdad: en combate manda la forma real
    /// (`findMatchStep`, rayos y corazones, en GameSceneEffects.swift) y
    /// la Mina se queda con su `findMatches()` y su puntuación de siempre,
    /// porque los especiales son de combate y moverle el feel y el récord
    /// a la Mina no lo pidió nadie.
    func resolveMatches(chain: Int, cause: ResolveCause, multiplierTenths: Int = 10,
                        matched: Bool = false, completion: @escaping (Bool) -> Void) {
        if inCombat {
            resolveCombatCascade(chain: chain, cause: cause,
                                 multiplierTenths: multiplierTenths,
                                 matched: matched, completion: completion)
            return
        }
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
        for p in matches {
            let c = cellCenter(p)
            cx += c.x
            cy += c.y
            if let g = board.gem(at: p) {
                // Fragmentos DE SU COLOR, acotados: un escalón enorme no
                // multiplica partículas sin fin (y el pool tiene tope).
                let porGema = matches.count > 8 ? 4 : (chain >= 2 ? 8 : 6)
                sparks(at: c, count: porGema, color: gemColor(g.type))
                if let node = nodesByID[g.id] {
                    node.removeAllActions()
                    node.zPosition = 4
                    node.color = .white
                    node.colorBlendFactor = 0.75   // destello y pop
                    let pop = SKAction.scale(
                        to: min(1.55, 1.32 + CGFloat(chain - 1) * 0.08), duration: 0.17)
                    pop.timingMode = .easeOut
                    node.run(SKAction.group([
                        pop,
                        SKAction.fadeOut(withDuration: 0.17),
                    ]))
                }
            }
        }
        let center = CGPoint(x: cx / CGFloat(matches.count), y: cy / CGFloat(matches.count))

        if chain >= 2 { hearts = min(CombatBalance.playerMaxHP, hearts + 1) }   // la cadena paga un corazón
        let gained = matches.count * 100 * chain + max(0, matches.count - 3) * 150 * chain
        score += gained
        if chain >= 2 {
            setCaonaMood(.celebra)
            floatingText(tx(.chainText, ["\(chain)"]), at: center,
                         size: min(42, 30 + CGFloat(chain) * 3),
                         color: chain >= 3 ? gemColor(4) : gold)
        } else {
            floatingText("+\(gained)", at: center, size: 20)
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
                self.resolveMatches(chain: chain + 1, cause: cause,
                                    multiplierTenths: multiplierTenths,
                                    matched: true, completion: completion)
            }
        }]))
    }

    /// Cierre de cualquier acción: se suelta el input, se revisa el peligro
    /// y si había un giro encolado, se aplica ahora.
    func finishAction() {
        busy = false
        // Tablero quieto nuevo: la pista de antes ya no vale y el reloj de
        // inactividad empieza de cero.
        clearHint()
        idleTime = 0
        hintResuelta = false
        updateHUD()
        updateDanger()
        if inCombat && checkCombatEnd() { return }
        if state == .playing, let pending = pendingGravity {
            pendingGravity = nil
            if pending != gravity { applyGravity(pending) }
        }
        // Parte 2: Cuatro Cielos sigue virando / gasto encolado cobra.
        afterFinishAction090()
    }

    func updateDanger() {
        let danger = state == .playing && board.maxHeight(gravity) >= board.depth(gravity)
        let lineWarning = state == .playing && freezeTimer <= 0
            && LinePacing090.isWarning(remaining: lineInterval - lineTimer)
        if lineWarning { tutorialEvent("lineWarning") }
        if danger && !wasDanger {
            SoundEngine.shared.play("warning")
            haptic(.rigid)
        }
        wasDanger = danger
        // 0.9.4: sin línea visual de peligro; quedan sonido,
        // háptico, tutorial y barra de LÍNEA del HUD.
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
        clearHint()
        gravity = newGravity
        tutorialEvent("rotate")
        // Gracia tras el giro: la próxima línea no cae antes de 3.5 s, para
        // que dé tiempo a arreglar lanes o virar de vuelta. Una vez por
        // ciclo de línea, para que girar sin parar no congele el reloj.
        if !graceUsed {
            graceUsed = true
            let gracia = levelSpec?.graceSeconds ?? CombatBalance.lineGraceSeconds
            lineTimer = min(lineTimer, max(0, lineInterval - gracia))
        }
        SoundEngine.shared.play("rotate")
        haptic(.medium)

        // 0.5.0/0.8.8, GIRO FLUIDO: ~0.30 s con easing (ver
        // CombatBalance.turnTransitionSeconds). El HUD rota por el camino
        // corto y SE DESLIZA a su sitio nuevo en vez de brincar
        // (placeHUD animado mueve cada pieza con ease), el panel respira
        // (se ensancha un pelo y vuelve) y las gemas ya ruedan por arco
        // con aceleración en syncGemNodes. La LÓGICA no cambia: el
        // tablero se asienta determinista al cerrar (snapGemsToLogic) y
        // un giro a mitad de cascada sigue encolado en pendingGravity.
        let delta = shortestAngleDelta(from: hudNode.zRotation, to: hudAngle(gravity))
        let giroHUD = SKAction.rotate(byAngle: delta, duration: CombatBalance.turnTransitionSeconds)
        giroHUD.timingMode = .easeInEaseOut
        hudNode.run(giroHUD, withKey: "giro")
        panelNode?.run(SKAction.sequence([
            SKAction.scale(to: 1.015, duration: CombatBalance.turnTransitionSeconds / 2),
            SKAction.scale(to: 1.0, duration: CombatBalance.turnTransitionSeconds / 2),
        ]), withKey: "respira")
        placeHUD(animated: true)

        // Cambiar la gravedad suelta las raíces de la guabá y el lodo
        // del sapo, venga el giro del sensor o del culebrón.
        let habiaLodo = !board.muddyIDs.isEmpty
        let freed = board.onGravityChanged()
        if !freed.isEmpty || habiaLodo {
            refreshRootOverlays()
            refreshMudOverlays()
            SoundEngine.shared.play("roots")
            floatingText(tx(!freed.isEmpty && habiaLodo ? .rootsAndMudFree
                            : (!freed.isEmpty ? .rootsFree : .mudFree)),
                         at: boardCenter, size: 20, color: gemColor(2))
        }
        // El multiplicador de amatista se aparta ANTES de asentar: la
        // amatista que caiga durante este Golpe carga el siguiente, no
        // este, y si el giro no cobra nada se devuelve entero al cerrar.
        // Vale para el sensor, el viraje del culebrón y su vuelta:
        // el jefe te puede disparar tu propio x2, a propósito.
        let cascada = inCombat ? combat?.beginGravityCascade() : nil
        let moved = board.settle(gravity)
        glow(moved)
        // Un instante de "se despegan" y luego la caída con peso.
        run(SKAction.sequence([SKAction.wait(forDuration: 0.02), SKAction.run { [weak self] in
            guard let self = self else { return }
            self.syncGemNodes(duration: 0.24, stagger: true, landing: true) { [weak self] in
                guard let self = self else { return }
                if !moved.isEmpty {
                    SoundEngine.shared.play("thud")
                    self.haptic(.heavy)
                }
                // Y lo importante: si el giro creó matches, se cobran —
                // en combate eso es el GOLPE DE GRAVEDAD, con el
                // multiplicador apartado. Al cerrar se devuelve si no
                // cobró y solo entonces salen los Corazones.
                // Desafío diario, regla Golpes ×2: el multiplicador del
                // Golpe se duplica (10 sin amatista = x2, con x1.5 = x3).
                let mult = (cascada?.multiplierTenths ?? 10)
                    * (self.dailyChallenge?.rule == .doubleGravity ? 2 : 1)
                self.resolveMatches(chain: 1, cause: .gravityTurn,
                                    multiplierTenths: mult) { [weak self] matched in
                    guard let self = self else { return }
                    self.cerrarCascada(matched: matched, gravityCascade: cascada) { [weak self] in
                        self?.finishAction()
                    }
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
        // Parte 2: durante Cuatro Cielos el sensor espera (se anota la
        // postura, pero no vira el tablero; al acabar se sincroniza).
        if fourSkiesActive {
            physicalGravity = sensed
            candidate = nil
            return
        }
        if candidate != sensed {
            candidate = sensed
            candidateSince = now
            return
        }
        // Confirmación breve + deadzone anti-temblor (0.5.0): el candidato
        // tiene que mantenerse y el eje dominante ya pasó el umbral con
        // margen en sensedGravity; un temblor no gira el mundo, un giro sí.
        // 0.8.8: confirmación más corta (0.16/0.10 -> 0.11/0.07)
        // con la misma histéresis de umbral: responde antes sin
        // giros accidentales.
        let confirm: TimeInterval = sensibilidadAlta ? 0.07 : 0.11
        if now - candidateSince >= confirm {
            physicalGravity = sensed
            candidate = nil
            dismissTurnHint()   // primer giro efectivo del sensor
            applyGravity(effectiveGravity)
        }
    }

    /// 0.8.5: ayudita de girar, solo en la primera pelea y solo
    /// si nunca se ha visto. Letrero discreto de piedra/oro sobre
    /// el tablero (sin taparlo: vive en la franja de arriba del
    /// aparato) con un telefonito que vira de un lado a otro.
    /// Desaparece al primer giro efectivo del sensor y se
    /// persiste que ya se vio.
    func showTurnHintIfFirstFight() {
        guard turnHintNode == nil,
              !UserDefaults.standard.bool(forKey: Self.turnHintSeenKey)
        else { return }
        let node = SKNode()
        node.name = "turnHint"
        node.zPosition = 30
        node.position = CGPoint(x: 0, y: -size.height / 2 + 44)
        let losa = drawnSlab(width: 196, height: 36, accent: gold)
        node.addChild(losa)
        // Telefonito de piedra/oro virando: rectángulo redondeado
        // con pantalla hundida, balanceándose ±0,45 rad.
        let phone = SKNode()
        phone.position = CGPoint(x: -68, y: 0)
        let cuerpo = SKShapeNode(rectOf: CGSize(width: 17, height: 28),
                                 cornerRadius: 5)
        cuerpo.fillColor = piedra
        cuerpo.strokeColor = gold.withAlphaComponent(0.95)
        cuerpo.lineWidth = 2
        phone.addChild(cuerpo)
        let pantalla = SKShapeNode(rectOf: CGSize(width: 11, height: 20),
                                   cornerRadius: 3)
        pantalla.fillColor = HUDPalette.piedraHondo.withAlphaComponent(0.7)
        pantalla.strokeColor = gold.withAlphaComponent(0.45)
        pantalla.lineWidth = 1
        pantalla.position = CGPoint(x: 0, y: 2)
        phone.addChild(pantalla)
        let balanceo = SKAction.sequence([
            SKAction.rotate(toAngle: 0.45, duration: 0.55),
            SKAction.rotate(toAngle: -0.45, duration: 1.1),
            SKAction.rotate(toAngle: 0, duration: 0.55),
        ])
        balanceo.timingMode = .easeInEaseOut
        phone.run(SKAction.repeatForever(balanceo))
        node.addChild(phone)
        let texto = makeLabel(tx(.turnPhoneHint), size: 15, color: gold)
        texto.position = CGPoint(x: 18, y: 0)
        node.addChild(texto)
        node.alpha = 0
        addChild(node)
        node.run(SKAction.fadeIn(withDuration: 0.4))
        turnHintNode = node
    }

    /// Primer giro efectivo del sensor: la ayudita se va y no
    /// vuelve (persistido).
    func dismissTurnHint() {
        guard let node = turnHintNode else { return }
        turnHintNode = nil
        UserDefaults.standard.set(true, forKey: Self.turnHintSeenKey)
        node.run(SKAction.sequence([
            SKAction.fadeOut(withDuration: 0.3),
            SKAction.removeFromParent(),
        ]))
    }

    /// 0.8.5: sin botones de virar ni offset manual, la gravedad
    /// es la del sensor (+ jefe). Al empezar (`atStart`), se adopta
    /// la orientación física actual y el tablero sembrado se
    /// asienta a esa gravedad con el HUD derecho, sin cascada
    /// inicial. Al volver de pausa, si viraste el celular, el
    /// mundo vira como un giro normal del sensor.
    func syncGravityWithSensor(atStart: Bool) {
        if let sensed = sensedGravity() { physicalGravity = sensed }
        candidate = nil
        pendingGravity = nil
        if atStart {
            gravity = effectiveGravity
            hudNode.removeAllActions()
            hudNode.zRotation = hudAngle(gravity)
            _ = board.settle(gravity)
            placeHUD(animated: false)
        } else {
            applyGravity(effectiveGravity)
        }
    }

    // MARK: - Líneas nuevas

    func insertLine(manual: Bool) {
        guard state == .playing, !busy else { return }
        busy = true
        clearHint()
        lineTimer = 0
        graceUsed = false
        let count = board.lanes(gravity).count
        let result = board.insertLine(gravity: gravity, types: randomLineTypes(count: count))
        // 0.9.5: Sol y Cemí PERSISTEN con la línea nueva (se
        // desplazan como cualquier gema; solo salen por match o
        // expulsadas, y expulsadas cuestan 1 corazón como toda
        // gema). Tope por pelea: 1 en Sombras, 2 en jefe.
        fightLines += 1
        refreshMudOverlays()
        // 0.9.5: tiradas INDEPENDIENTES 18% Cemí y 18% Sol desde
        // la 2ª línea; pueden coexistir, máx 1 de cada una.
        if inCombat, fightLines >= 2 {
            let tiradas = SpecialGem090.rolls(
                cemiRoll: Double.random(in: 0...1),
                sunRoll: Double.random(in: 0...1))
            var lanesUsadas = Set<Int>()
            func sembrar(_ esCemi: Bool) {
                let libres = (0..<count).filter { !lanesUsadas.contains($0) }
                guard let lane = libres.randomElement() else { return }
                let placed = esCemi
                    ? board.spawnCemi(gravity: gravity, laneIndex: lane,
                                      firstLine: false)
                    : board.spawnSun(gravity: gravity, laneIndex: lane,
                                     firstLine: false)
                if let placed = placed {
                    lanesUsadas.insert(lane)
                    let target = cellCenter(placed.pos)
                    let spawn = CGPoint(
                        x: target.x + CGFloat(gravity.dx) * cell * 1.25,
                        y: target.y + CGFloat(gravity.dy) * cell * 1.25)
                    _ = ensureNode(for: placed.gem, spawn: spawn)
                    tutorialEvent("cemiSun")
                }
            }
            if tiradas.cemi { sembrar(true) }
            if tiradas.sun { sembrar(false) }
        }
        if manual {
            score += 75
            floatingText("+75", at: boardCenter, size: 19)
        }
        SoundEngine.shared.play("line", volume: 0.8)
        haptic(.light)

        // Las expulsadas salen volando por el borde contrario. En la Mina
        // cuestan un corazón cada una; en combate, 1 corazón cada una
        // (0.6.0: el escudo absorbe primero, tope 5 escudos). Una roca
        // expulsada no cuesta nada: hasta alegra verla salir. Ver la nota
        // en BoardLogic.swift: muerte instantánea por lane llena haría que
        // girar fuera trampa.
        let gemsOut = result.expelled.filter { !$0.gem.isRock }.count
        if !result.expelled.isEmpty {
            // Dolor solo si perdió corazón de verdad (Mina: gemsOut > 0
            // y quedaban corazones que perder).
            if !inCombat && gemsOut > 0 && hearts > 0 { setCaonaMood(.dolor) }
            if !inCombat { hearts = max(0, hearts - CombatBalance.expelledHearts(gemsOut: gemsOut)) }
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
                    let hit = combat?.hurtPlayer(CombatBalance.expelledHearts(gemsOut: gemsOut))
                    syncShownCombat()
                    showPlayerDamage(hit, at: boardCenter)
                } else {
                    floatingText(tx(.rockOut), at: boardCenter, size: 19)
                }
            } else {
                floatingText("-\(CombatBalance.expelledHearts(gemsOut: gemsOut)) ♥", at: boardCenter, size: 30)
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
            self.resolveMatches(chain: 1, cause: .line) { [weak self] matched in
                guard let self = self else { return }
                // Aunque la expulsada te dejara a cero, la cascada y los
                // Corazones se resuelven enteros antes de mirar el fin:
                // la victoria manda, como siempre.
                self.cerrarCascada(matched: matched) { [weak self] in
                    guard let self = self else { return }
                    if !self.inCombat && self.hearts <= 0 {
                        self.endGame()
                    } else {
                        self.finishAction()   // en combate, aquí se mira el fin
                    }
                }
            }
        }
    }

    func shakeBoard(strength: CGFloat = 1) {
        let layers = [gemLayer, effectsLayer]
        for layer in layers {
            layer.removeAction(forKey: "shake")
            layer.position = .zero
            layer.run(SKAction.sequence([
                SKAction.moveBy(x: 7 * strength, y: -4 * strength, duration: 0.045),
                SKAction.moveBy(x: -13 * strength, y: 7 * strength, duration: 0.045),
                SKAction.moveBy(x: 9 * strength, y: -5 * strength, duration: 0.045),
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
        // Parte 2: mantener el portrait con barra llena = Cuatro
        // Cielos. Parte 3: la ayudita del tutorial avanza sola si
        // la acción no llega (saltable con su botón).
        checkPortraitHold()
        updateTutorial()
        if freezeTimer > 0 { freezeTimer = max(0, freezeTimer - dt) }

        if !busy {
            elapsed += dt
            if freezeTimer <= 0 {
                lineTimer += dt
                // 0.9.0 anti-vacío: muy pocas gemas, la línea entra antes.
                lineTimer = LinePacing090.adjustedTimer(
                    timer: lineTimer, interval: lineInterval,
                    playableGems: board.playableGemCount)
            }
            updateDanger()
            // Pista a los 5 s sin mover. Cinco y no seis porque las líneas
            // de combate van a 6.5-7.5 s: una pista que llega cuando la
            // línea ya está cayendo no es una pista. Se calcula una sola
            // vez por quietud (`hintResuelta`), nunca por frame.
            idleTime += dt
            if idleTime >= 5.0 && !hintResuelta {
                hintResuelta = true
                mostrarPista()
            }
            if inCombat {
                // Ataques y viraje del jefe van antes que la línea si todo
                // vence a la vez; los relojes solo corren con el tablero
                // quieto, así una cadena larga nunca te castiga dos veces.
                updateCombatTimers(dt)
            } else if level != lastLevel {
                lastLevel = level
                floatingText(tx(.levelText, ["\(level)"]), at: boardCenter, size: 28)
                SoundEngine.shared.play("warning", volume: 0.5)
                updateHUD()
            }
            if !busy && state == .playing && freezeTimer <= 0
                && lineTimer >= lineInterval {
                insertLine(manual: false)
            }
        }
        linePill.setClockFraction(CGFloat(lineTimer / max(0.1, lineInterval)))
        if inCombat { refreshCombatTimerBars() }
    }

    // MARK: - Tacto

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let touch = touches.first else { return }
        let point = touch.location(in: self)

        switch state {
        case .splash:
            // Saltar el splash va al selector si toca idioma, no al título.
            if LanguageStore.needsChoice() { showLanguage() } else { showTitle() }
        case .title:
            // 0.7.2: en la intro, tocar en CUALQUIER parte lleva al
            // menú, no solo el botón PRESS START. Si el toque cayó en
            // el botón, se hunde como siempre; si no, entra directo.
            // El candado se queda un instante puesto para que el
            // segundo toque de un doble toque no caiga ya en el menú.
            guard !menuTapEnCurso else { return }
            menuTapEnCurso = true
            if let hit = buttonHit(at: point) {
                pressFeedback(hit.node) { [weak self] in
                    guard let self = self else { return }
                    self.menuTapEnCurso = false
                    self.handleMenuButton(hit.name)
                }
            } else {
                handleMenuButton("btnPressStart")
                run(SKAction.sequence([
                    SKAction.wait(forDuration: 0.35),
                    SKAction.run { [weak self] in self?.menuTapEnCurso = false },
                ]))
            }
        case .menu, .map, .intro, .paused, .gameOver, .combatEnd, .settings, .freeMode, .language, .journal:
            // El botón se hunde y a los 50 ms actúa; el candado evita que
            // un doble toque rápido dispare dos pantallas.
            guard !menuTapEnCurso, let hit = buttonHit(at: point) else { return }
            menuTapEnCurso = true
            pressFeedback(hit.node) { [weak self] in
                guard let self = self else { return }
                self.menuTapEnCurso = false
                self.handleMenuButton(hit.name)
            }
        case .playing:
            // Parte 2: tocar el portrait de Caona gasta el super
            // (toque mitad = Tiempo Quieto; mantener llena = Cuatro
            // Cielos; toque corto con llena no gasta).
            // 0.9.5: Kukú vuela solo al llenarse; tocarlo no hace
            // nada (sin hit propio que robe toques al tablero).
            if caonaPortraitHit(point) {
                portraitTouchBegan()
                return
            }
            clearHint()
            idleTime = 0
            hintResuelta = false
            if let hit = buttonHit(at: point) {
                pressFeedback(hit.node)   // se ve, pero no se espera
                if handleHUDButton(hit.name) { return }
            }
            touchStart = point
            touchCell = cellAt(point)
            didSwipe = false
            if let p = touchCell, let g = board.gem(at: p), !busy {
                selectedID = g.id
                if let node = nodesByID[g.id] {
                    // Respira bajo el dedo, con anillo dorado que late. El
                    // anillo es hijo: rota con la gema y muere al soltar,
                    // al deslizar o en la próxima sincronización.
                    let lado = max(12, cell * 1.02)
                    let anillo = SKShapeNode(rectOf: CGSize(width: lado, height: lado),
                                             cornerRadius: 11)
                    anillo.name = "anillo"
                    anillo.fillColor = gold.withAlphaComponent(0.14)
                    anillo.strokeColor = gold
                    anillo.lineWidth = 2.2
                    anillo.zPosition = 3
                    node.addChild(anillo)
                    anillo.run(SKAction.repeatForever(SKAction.sequence([
                        SKAction.fadeAlpha(to: 0.45, duration: 0.38),
                        SKAction.fadeAlpha(to: 1.0, duration: 0.38),
                    ])))
                    node.zPosition = 3
                    node.run(SKAction.sequence([
                        SKAction.scale(to: 1.12, duration: 0.08),
                        SKAction.repeatForever(SKAction.sequence([
                            SKAction.scale(to: 1.17, duration: 0.38),
                            SKAction.scale(to: 1.11, duration: 0.38),
                        ])),
                    ]), withKey: "seleccion")
                }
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
        if portraitTouchActive { portraitTouchEnded() }
        endTouch()
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        portraitTouchActive = false
        endTouch()
    }

    func endTouch() {
        if let id = selectedID, let node = nodesByID[id] {
            node.childNode(withName: "anillo")?.removeFromParent()
            if !busy {
                node.removeAction(forKey: "seleccion")
                node.zPosition = 0
                node.run(SKAction.scale(to: 1.0, duration: 0.09), withKey: "seleccion")
            }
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
                floatingText(tx(.rockHint),
                             at: cellCenter(from), size: 15, color: ink)
            case .roots:
                SoundEngine.shared.play("roots", volume: 0.8)
                floatingText(tx(.tangledHint),
                             at: cellCenter(from), size: 15, color: gemColor(2))
            case .mud:
                SoundEngine.shared.play("denied", volume: 0.8)
                floatingText(tx(.muddyHint),
                             at: cellCenter(from), size: 15, color: ink)
            }
            if let g = board.gem(at: from), let node = nodesByID[g.id] {
                let nudge = CGVector(dx: CGFloat(to.x - from.x) * 9,
                                     dy: CGFloat(to.y - from.y) * 9)
                node.removeAction(forKey: "seleccion")
                node.removeAction(forKey: "sacudida")
                node.childNode(withName: "anillo")?.removeFromParent()
                node.setScale(1.0)
                node.zPosition = 0
                node.position = cellCenter(from)
                // Empuja, rebota y tiembla un pelo: "por ahí no", sin
                // dudas. Los desplazamientos suman cero exacto.
                node.run(SKAction.sequence([
                    SKAction.moveBy(x: nudge.dx, y: nudge.dy, duration: 0.055),
                    SKAction.moveBy(x: -nudge.dx * 1.35, y: -nudge.dy * 1.35, duration: 0.075),
                    SKAction.moveBy(x: nudge.dx * 0.45, y: nudge.dy * 0.45, duration: 0.06),
                    SKAction.moveBy(x: -nudge.dx * 0.10, y: -nudge.dy * 0.10, duration: 0.05),
                ]), withKey: "sacudida")
            }
            return
        }

        busy = true
        // Arco: la que agarraste pasa por encima (en contra de la
        // gravedad), la otra se aparta por debajo. Si el destino era un
        // hueco, solo viaja una y también sube.
        var arcos: [Int: CGFloat] = [:]
        if let a = board.gem(at: from) { arcos[a.id] = cell * 0.30 }
        if let b = board.gem(at: to) { arcos[b.id] = -cell * 0.16 }
        tutorialEvent("swap")
        board.swap(from, to)
        SoundEngine.shared.play("swap")
        haptic(.light)
        syncGemNodes(duration: 0.16, stagger: false, landing: false,
                     arcOffsets: arcos) { [weak self] in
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
                self.resolveMatches(chain: 1, cause: .swap) { [weak self] matched in
                    guard let self = self else { return }
                    self.cerrarCascada(matched: matched) { [weak self] in
                        self?.finishAction()
                    }
                }
            }
        }
    }

    // MARK: - Botones

    func handleHUDButton(_ name: String) -> Bool {
        switch name {
        case "btnTutorialSkip":
            playStone()
            completeTutorialStep()
            return true
        case "btnLine":
            if !inCombat {
                playStone()
                insertLine(manual: true)
            }
            return true
        // 0.4.0: aquí vivían los dos botones de poder. William no quiere
        // presionar nada para pegar ni para multiplicar: el Corazón y el
        // multiplicador son automáticos y sus indicadores no se tocan.
        case "btnPause":
            if !busy {
                playStone()
                tutorialEvent("pause")
                showPause()
            }
            return true
        default:
            return false
        }
    }

}
