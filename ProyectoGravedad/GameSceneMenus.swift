import SpriteKit
import UIKit

// Borikén — pantallas: splash, título, mapa de 3 niveles, intro de nivel,
// pausa, fin de la Mina, animal liberado y derrota.
//
// Texto mínimo y con raíz, sin apresurar la historia (regla de William):
// guanín, ciba, jagüey, coquí, juey, guabá, culebrón. Sin protagonista con
// nombre, sin palabras inventadas y sin matar animales: se liberan.

/// INTERRUPTOR DEL SPLASH (0.3.0). William pidió quitar el splash de
/// Vankonig Studios "por el momento": el juego abre directo al título.
/// El splash sigue entero en `showSplash()` aquí abajo, dormido. Para
/// traerlo de vuelta cuando William lo pida: `true` y ya — el arranque
/// (GameScene.didMove) y el toque para saltarlo siguen conectados.
enum Arranque {
    static let splashVankonigActivo = false
}

extension GameScene {

    /// El mobiliario del tablero se esconde en título y mapa para que el
    /// arte respire; vuelve en cuanto se juega.
    func setBoardVisible(_ visible: Bool) {
        panelNode?.isHidden = !visible
        frameNode?.isHidden = !visible
        gravityEdge.isHidden = !visible
        for (_, node) in cellNodes { node.isHidden = !visible }
    }

    func makeMenuPanel(width: CGFloat, height: CGFloat) -> SKShapeNode {
        let panel = SKShapeNode(rectOf: CGSize(width: width, height: height), cornerRadius: 22)
        panel.fillColor = UIColor(red: 0.08, green: 0.07, blue: 0.15, alpha: 0.97)
        panel.strokeColor = gold.withAlphaComponent(0.8)
        panel.lineWidth = 2
        // Filo interior de luz tallada, como los botones.
        let filo = SKShapeNode(rectOf: CGSize(width: max(10, width - 10),
                                              height: max(10, height - 10)),
                               cornerRadius: 18)
        filo.fillColor = .clear
        filo.strokeColor = UIColor.white.withAlphaComponent(0.10)
        filo.lineWidth = 1
        panel.addChild(filo)
        let sombra = SKShapeNode(rectOf: CGSize(width: width, height: height),
                                 cornerRadius: 22)
        sombra.fillColor = piedraSombra
        sombra.strokeColor = .clear
        sombra.position = CGPoint(x: 0, y: -5)
        sombra.zPosition = -1
        panel.addChild(sombra)
        return panel
    }

    // MARK: - Splash (dormido en la 0.3.0, ver Arranque) y título

    func showSplash() {
        state = .splash
        hudNode.isHidden = true
        setBoardVisible(false)
        let node = makeOverlay(dim: 0.90)
        node.zRotation = 0
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 96, height: 96)
        heart.position = CGPoint(x: 0, y: 74)
        node.addChild(heart)
        let name = makeLabel("VANKONIG", size: 34, color: gold)
        name.position = CGPoint(x: 0, y: -18)
        node.addChild(name)
        let studios = makeLabel("S T U D I O S", size: 17)
        studios.position = CGPoint(x: 0, y: -54)
        node.addChild(studios)
        run(SKAction.sequence([SKAction.wait(forDuration: 1.15), SKAction.run { [weak self] in
            guard let self = self, self.state == .splash else { return }
            self.showTitle()
        }]))
    }

    func showTitle() {
        state = .title
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("bg_title")
        SoundEngine.shared.startAmbience()
        SoundEngine.shared.play("coqui", volume: 0.45)   // un coquí, bajito
        let node = makeOverlay(dim: 0.30)
        node.zRotation = 0
        addFireflies(to: node)
        let half = size.height / 2

        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 104, height: 104)
        heart.position = CGPoint(x: 0, y: half * 0.74)
        let late = SKAction.scale(to: 1.07, duration: 0.42)
        late.timingMode = .easeOut
        let calma = SKAction.scale(to: 1.0, duration: 1.1)
        calma.timingMode = .easeInEaseOut
        heart.run(SKAction.repeatForever(SKAction.sequence([late, calma])))
        node.addChild(heart)

        let title = makeLabel("BORIKÉN", size: 54, color: gold, display: true)
        title.position = CGPoint(x: 0, y: half * 0.50)
        node.addChild(title)
        let sub = makeLabel("El Corazón Roto", size: 24, display: true)
        sub.position = CGPoint(x: 0, y: half * 0.50 - 50)
        node.addChild(sub)
        let line = makeLabel("El corazón de cuarzo se partió y los fragmentos tienen a los animales poseídos. Libéralos virando el mundo.",
                             size: 16, color: ink.withAlphaComponent(0.92),
                             heavy: false, wrapWidth: 310)
        line.position = CGPoint(x: 0, y: half * 0.50 - 104)
        node.addChild(line)

        let fragments = (1...3).map { progress.isLiberated($0) ? "◆" : "◇" }
            .joined(separator: " ")
        let frag = makeLabel("Fragmentos  \(fragments)", size: 17, color: gold)
        frag.position = CGPoint(x: 0, y: half * 0.50 - 152)
        node.addChild(frag)

        let play = makeButton(name: "btnPlay", text: "JUGAR", width: 248, height: 58, fontSize: 25)
        play.position = CGPoint(x: 0, y: -half * 0.16)
        node.addChild(play)
        let mina = makeButton(name: "btnMina", text: "MINA LIBRE", width: 248, height: 50, fontSize: 19)
        mina.position = CGPoint(x: 0, y: -half * 0.16 - 76)
        node.addChild(mina)

        let record = UserDefaults.standard.integer(forKey: "record")
        let hint = makeLabel(record > 0
            ? "Vira el teléfono: la gravedad obedece · Récord de la Mina: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)")"
            : "Vira el teléfono: la gravedad obedece",
            size: 14, color: ink.withAlphaComponent(0.8), heavy: false, wrapWidth: 320)
        hint.position = CGPoint(x: 0, y: -half * 0.16 - 140)
        node.addChild(hint)

        let beta = makeLabel("beta 0.4.0 · 3 niveles · Vankonig Studios", size: 13,
                             color: ink.withAlphaComponent(0.65), heavy: false)
        beta.position = CGPoint(x: 0, y: -half + 34)
        node.addChild(beta)
    }

    // MARK: - Mapa

    func showMap() {
        state = .map
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("bg_map")
        // 0.3.0: el mapa nuevo es de día (verde y vereda clara); con el
        // velo viejo de 0.26 el oro y la tinta peleaban con el fondo.
        // 0.38 + la sombra que ya trae makeLabel se lee sin apagar el arte.
        let node = makeOverlay(dim: 0.38)
        node.zRotation = 0
        addFireflies(to: node)
        let half = size.height / 2

        let title = makeLabel("BORIKÉN", size: 33, color: gold, display: true)
        title.position = CGPoint(x: 0, y: half - 76)
        node.addChild(title)
        let sub = makeLabel(progress.allLiberated
            ? "Los tres fragmentos laten juntos. Rejuega el que quieras."
            : "Tres animales, tres fragmentos.",
            size: 15, color: ink.withAlphaComponent(0.9), heavy: false, wrapWidth: 320)
        sub.position = CGPoint(x: 0, y: half - 112)
        node.addChild(sub)

        // La vereda, EN EL ORDEN DEL ARTE NUEVO (0.3.0): bg_map baja
        // catarata y jagüey arriba -> la ceiba al centro -> la cueva
        // abajo, así que el juey va ARRIBA y el culebrón ABAJO (la 0.2.0
        // los tenía al revés porque su mapa subía). Colocados mirando el
        // arte real, sin tapar el sitio que nombran: el juey sobre la
        // vereda que baja del jagüey, a la izquierda; el guabá a la
        // derecha del tronco, con las raíces de la ceiba a la vista; el
        // culebrón a la izquierda de la boca, con la cueva encendida al
        // lado. En 390x844 los centros caen a 205 / 408 / 642 pt desde
        // arriba: título y subtítulo quedan libres (acaban ~132 aun con
        // el subtítulo de dos líneas), las etiquetas del culebrón acaban
        // ~760 y el botón de título empieza en 777. Los topes de ±200
        // son para iPhones cortos (375x667: 200 / 323 / 467), donde la
        // fracción sola metería el primer anillo en el subtítulo y las
        // etiquetas del tercero en el botón; el zigzag en x es lo que
        // evita que etiquetas y anillos vecinos se pisen en corto.
        // La línea de puntos, las etiquetas, el candado y el tacto salen
        // todos de `spots` y del nodo, así que se mueven con esto.
        let spots = [CGPoint(x: -82, y: min(half * 0.514, half - 200)),
                     CGPoint(x: 88, y: half * 0.033),
                     CGPoint(x: -60, y: max(-half * 0.521, -half + 200))]
        for i in 0..<2 {
            for step in 1...7 {
                let f = CGFloat(step) / 8
                let dot = SKShapeNode(circleOfRadius: 3.5)
                dot.fillColor = gold.withAlphaComponent(0.90)
                // Halo oscuro: oro solo se perdía sobre la vereda clara.
                dot.strokeColor = UIColor.black.withAlphaComponent(0.45)
                dot.lineWidth = 1.5
                dot.position = CGPoint(
                    x: spots[i].x + (spots[i + 1].x - spots[i].x) * f,
                    y: spots[i].y + (spots[i + 1].y - spots[i].y) * f)
                node.addChild(dot)
            }
        }
        for (i, spec) in LevelSpec.all.enumerated() {
            node.addChild(makeMapNode(spec, at: spots[i]))
        }

        let home = makeButton(name: "btnHome", text: "‹ Título", width: 150, height: 46, fontSize: 17)
        home.position = CGPoint(x: 0, y: -half + 44)
        node.addChild(home)
    }

    func makeMapNode(_ spec: LevelSpec, at point: CGPoint) -> SKNode {
        let node = SKNode()
        node.name = "btnLevel\(spec.number)"
        node.position = point
        let open = progress.canPlay(spec.number)
        let done = progress.isLiberated(spec.number)

        let ring = SKShapeNode(circleOfRadius: 59)
        ring.fillColor = UIColor(red: 0.07, green: 0.06, blue: 0.14, alpha: 0.90)
        ring.strokeColor = done ? gold : (open ? ink.withAlphaComponent(0.85)
                                          : ink.withAlphaComponent(0.30))
        ring.lineWidth = done || open ? 2.5 : 1.5
        node.addChild(ring)

        let portrait = safeSprite(spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 110, height: 110)   // medallón ya enmarcado en el arte; el anillo es solo el nodo, bien por encima de las gemitas del fondo
        portrait.alpha = open ? 1 : 0.32
        node.addChild(portrait)

        if !open {
            let lock = makeLabel("🔒", size: 26)
            node.addChild(lock)
        } else if done {
            let check = makeLabel("◆", size: 24, color: gold)
            check.position = CGPoint(x: 40, y: 40)
            node.addChild(check)
        }
        if open && !done {
            ring.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.scale(to: 1.06, duration: 0.7),
                SKAction.scale(to: 1.0, duration: 0.7),
            ])))
        }

        let place = makeLabel(spec.place, size: 16, color: open ? ink : ink.withAlphaComponent(0.55),
                              wrapWidth: 168)
        place.position = CGPoint(x: 0, y: -82)
        node.addChild(place)
        let who = makeLabel(done ? "\(spec.enemy) · libre" : spec.enemy, size: 13,
                            color: gold.withAlphaComponent(open ? 1 : 0.5), heavy: false,
                            wrapWidth: 168)
        who.position = CGPoint(x: 0, y: -110)
        node.addChild(who)
        return node
    }

    // MARK: - Intro de nivel (tutorial de dos líneas, sin novela)

    func showLevelIntro(_ spec: LevelSpec) {
        setBoardVisible(true)
        let node = makeOverlay(dim: 0.62)
        node.zRotation = 0
        node.addChild(makeMenuPanel(width: 334, height: 452))

        let place = makeLabel(spec.place, size: 15, color: ink.withAlphaComponent(0.8))
        place.position = CGPoint(x: 0, y: 198)
        node.addChild(place)
        let name = makeLabel(spec.enemy, size: 27, color: gold, wrapWidth: 300)
        name.position = CGPoint(x: 0, y: 166)
        node.addChild(name)

        let portrait = safeSprite(spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 128, height: 128)
        portrait.position = CGPoint(x: 0, y: 80)
        node.addChild(portrait)

        for (i, text) in spec.tutorial.enumerated() {
            let l = makeLabel(text, size: 17, heavy: false, wrapWidth: 292)
            l.position = CGPoint(x: 0, y: -12 - CGFloat(i) * 46)
            node.addChild(l)
        }
        let numbers = makeLabel(
            // 0.4.0, las reglas nuevas en una línea y sin botones que
            // explicar: la forma manda y los dos automáticos se disparan
            // solos. Corto a propósito: esto se aprende jugando.
            "4 en línea = rayo · 5 = corazón · guanín y amatista cargan solos · fragmento \(spec.enemyHP), ataca cada \(Int(spec.attackInterval)) s",
            size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 292)
        numbers.position = CGPoint(x: 0, y: -112)
        node.addChild(numbers)

        let start = makeButton(name: "btnStartLevel", text: "A LIBERARLO", width: 248,
                               height: 54, fontSize: 21)
        start.position = CGPoint(x: 0, y: -172)
        node.addChild(start)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 150, height: 40, fontSize: 16)
        map.position = CGPoint(x: 0, y: -204)
        node.addChild(map)
    }

    // MARK: - Pausa

    func showPause() {
        state = .paused
        let node = makeOverlay()
        // 356 de alto: cabe también de lado, donde la pantalla del jugador
        // mide 390 (o 375) de alto. Por eso los botones van juntitos.
        node.addChild(makeMenuPanel(width: 326, height: 356))
        let title = makeLabel("PAUSA", size: 27, color: gold)
        title.position = CGPoint(x: 0, y: 148)
        node.addChild(title)

        let items: [(String, String)] = [
            ("btnResume", "Seguir jugando"),
            ("btnRestart", inCombat ? "Reiniciar el nivel" : "Reiniciar"),
            ("btnSens", "Sensibilidad del giro: \(sensibilidadAlta ? "Alta" : "Normal")"),
            ("btnSound", "Sonido: \(SoundEngine.shared.enabled ? "Sí" : "No")"),
            ("btnHaptics", "Vibración: \(vibracion ? "Sí" : "No")"),
            ("btnCenter", manualOffset == 0 ? "Sensor centrado" : "Centrar sensor"),
            ("btnExit", inCombat ? "Salir al mapa" : "Salir al título"),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 276, height: 38, fontSize: 16)
            b.position = CGPoint(x: 0, y: 108 - CGFloat(i) * 44)
            node.addChild(b)
        }
    }

    // MARK: - Fin de la Mina

    func showGameOver(newRecord: Bool) {
        let node = makeOverlay(dim: 0.78)
        node.addChild(makeMenuPanel(width: 322, height: 330))
        let title = makeLabel("LA MINA NO AGUANTÓ", size: 25, color: gold)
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
        let r = makeLabel(newRecord ? "¡NUEVO RÉCORD!"
            : "Récord: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts",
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

    // MARK: - Liberado / derrota

    func showCombatVictory(_ spec: LevelSpec, newFragment: Bool) {
        let node = makeOverlay(dim: 0.72)
        node.addChild(makeMenuPanel(width: 334, height: 356))

        let title = makeLabel("¡LIBRE!", size: 34, color: gold)
        title.position = CGPoint(x: 0, y: 146)
        node.addChild(title)
        let portrait = safeSprite(spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 96, height: 96)
        portrait.position = CGPoint(x: -78, y: 72)
        node.addChild(portrait)
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 82, height: 82)
        heart.position = CGPoint(x: 78, y: 72)
        heart.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.10, duration: 0.55),
            SKAction.scale(to: 1.0, duration: 0.55),
        ])))
        node.addChild(heart)

        let freed = makeLabel(spec.freedLine, size: 16, heavy: false, wrapWidth: 292)
        freed.position = CGPoint(x: 0, y: -2)
        node.addChild(freed)
        let frag = makeLabel(
            progress.allLiberated
                ? "Los tres fragmentos laten juntos. Borikén respira."
                : (newFragment ? "Fragmento \(progress.liberated.count) de 3"
                               : "Ya tenías este fragmento · \(progress.liberated.count) de 3"),
            size: 16, color: gold, wrapWidth: 292)
        frag.position = CGPoint(x: 0, y: -48)
        node.addChild(frag)

        if spec.number < 3 {
            let next = makeButton(name: "btnNext", text: "Siguiente vereda ›", width: 252,
                                  height: 50, fontSize: 19)
            next.position = CGPoint(x: 0, y: -102)
            node.addChild(next)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 42, fontSize: 17)
            map.position = CGPoint(x: 0, y: -154)
            node.addChild(map)
        } else {
            let again = makeButton(name: "btnRetry", text: "Rejugar al culebrón", width: 252,
                                   height: 50, fontSize: 18)
            again.position = CGPoint(x: 0, y: -102)
            node.addChild(again)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 42, fontSize: 17)
            map.position = CGPoint(x: 0, y: -154)
            node.addChild(map)
        }
    }

    func showCombatDefeat(_ spec: LevelSpec) {
        let node = makeOverlay(dim: 0.78)
        node.addChild(makeMenuPanel(width: 334, height: 320))
        let title = makeLabel("EL CRISTAL AGUANTÓ", size: 26, color: gold)
        title.position = CGPoint(x: 0, y: 122)
        node.addChild(title)
        let portrait = safeSprite(spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 92, height: 92)
        portrait.position = CGPoint(x: 0, y: 52)
        node.addChild(portrait)
        let line = makeLabel("El fragmento sigue en \(spec.place). Respira, acomoda las gemas y vira con intención.",
                             size: 16, heavy: false, wrapWidth: 292)
        line.position = CGPoint(x: 0, y: -24)
        node.addChild(line)
        let retry = makeButton(name: "btnRetry", text: "OTRA VEZ, YA", width: 248,
                               height: 52, fontSize: 20)
        retry.position = CGPoint(x: 0, y: -86)
        node.addChild(retry)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 42, fontSize: 17)
        map.position = CGPoint(x: 0, y: -138)
        node.addChild(map)
    }

    // MARK: - Botones de menú

    func handleMenuButton(_ name: String) {
        let defaults = UserDefaults.standard
        switch name {
        case "btnPlay":
            SoundEngine.shared.play("click")
            showMap()
        case "btnMina", "btnAgain":
            SoundEngine.shared.play("click")
            setBoardVisible(true)
            startGame()
        case "btnLevel1", "btnLevel2", "btnLevel3":
            let level = Int(name.suffix(1)) ?? 1
            if progress.canPlay(level) {
                SoundEngine.shared.play("click")
                startCombat(level: level)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Libera primero al animal anterior",
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnStartLevel":
            SoundEngine.shared.play("click")
            beginCombat()
        case "btnNext":
            SoundEngine.shared.play("click")
            startCombat(level: min(3, (levelSpec?.number ?? 1) + 1))
        case "btnRetry":
            // Reintentar YA: sin pasar otra vez por la intro.
            SoundEngine.shared.play("click")
            let level = levelSpec?.number ?? 1
            startCombat(level: level)
            beginCombat()
        case "btnMap":
            SoundEngine.shared.play("click")
            showMap()   // resetea offsets y relojes: nada zombi
        case "btnHome":
            SoundEngine.shared.play("click")
            showTitle()
        case "btnExit":
            SoundEngine.shared.play("click")
            if inCombat { showMap() } else { showTitle() }
        case "btnResume":
            SoundEngine.shared.play("click")
            clearOverlay()
            state = .playing
            candidate = nil
            if centerRequestedInPause {
                centerRequestedInPause = false
                applyGravity(effectiveGravity)   // pediste centrar: se aplica
            } else {
                // Viraste el teléfono en pausa: el tablero se queda como
                // estaba y el sensor se re-sincroniza por debajo.
                recalibrateSensorKeepingBoard()
            }
        case "btnRestart":
            SoundEngine.shared.play("click")
            if inCombat {
                let level = levelSpec?.number ?? 1
                startCombat(level: level)
                beginCombat()
            } else {
                startGame()
            }
        case "btnSens":
            sensibilidadAlta.toggle()
            defaults.set(sensibilidadAlta, forKey: "sensibilidadAlta")
            SoundEngine.shared.play("click")
            showPause()
        case "btnSound":
            SoundEngine.shared.enabled.toggle()
            defaults.set(SoundEngine.shared.enabled, forKey: "sonido")
            if SoundEngine.shared.enabled {
                SoundEngine.shared.startAmbience()
                SoundEngine.shared.play("click")
            } else {
                SoundEngine.shared.stopAmbience()
            }
            showPause()
        case "btnHaptics":
            vibracion.toggle()
            defaults.set(vibracion, forKey: "vibracion")
            haptic(.medium)
            showPause()
        case "btnCenter":
            manualOffset = 0
            if let sensed = sensedGravity() { physicalGravity = sensed }
            centerRequestedInPause = true
            SoundEngine.shared.play("click")
            showPause()
        default:
            break
        }
    }
}
