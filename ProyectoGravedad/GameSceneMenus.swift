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
    static let splashVankonigActivo = true   // 0.5.0: vuelve, con su arte nuevo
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

    // 0.5.0, SPLASH: ~2 s, toque para saltar (touchesBegan, estado
    // .splash). Logo VANKONIG STUDIOS tallado en oro que se enciende
    // sobre splash-vankonig.png, Kukú dice «co-quí» dos veces y un fragmento
    // cae y se parte en dos esquirlas. Sin texto largo.
    func showSplash() {
        state = .splash
        hudNode.isHidden = true
        setBoardVisible(false)
        setBackground("splash-vankonig")
        let node = makeOverlay(dim: 0.12)
        node.zRotation = 0
        let name = makeLabel("VANKONIG", size: 36, color: gold, display: true)
        name.alpha = 0
        name.position = CGPoint(x: 0, y: 30)
        node.addChild(name)
        name.run(SKAction.fadeIn(withDuration: 0.6))
        let studios = makeLabel("S T U D I O S", size: 17)
        studios.alpha = 0
        studios.position = CGPoint(x: 0, y: -8)
        node.addChild(studios)
        studios.run(SKAction.sequence([SKAction.wait(forDuration: 0.3),
                                       SKAction.fadeIn(withDuration: 0.5)]))
        let frag = safeSprite("fragmento-corazon", fallback: gemColor(3))
        frag.size = CGSize(width: 44, height: 49)
        frag.position = CGPoint(x: 0, y: size.height / 2 + 60)
        frag.zPosition = 2
        node.addChild(frag)
        let cae = SKAction.move(to: CGPoint(x: 0, y: -90), duration: 0.9)
        cae.timingMode = .easeIn
        frag.run(SKAction.sequence([SKAction.wait(forDuration: 0.55), cae,
            SKAction.run { [weak self] in
                guard let self = self else { return }
                SoundEngine.shared.play("thud", volume: 0.6)
                frag.isHidden = true
                for (i, nombre) in ["shard1", "shard2"].enumerated() {
                    let esq = self.safeSprite(nombre, fallback: self.gemColor(3))
                    esq.size = CGSize(width: 30, height: 30)
                    esq.position = CGPoint(x: 0, y: -90)
                    node.addChild(esq)
                    esq.run(SKAction.group([
                        SKAction.moveBy(x: CGFloat(i == 0 ? -34 : 34), y: -18, duration: 0.35),
                        SKAction.rotate(byAngle: CGFloat(i == 0 ? -0.9 : 0.9), duration: 0.35),
                    ]))
                }
            }]))
        // Kukú dice «co-quí» dos veces, bajito.
        run(SKAction.sequence([
            SKAction.wait(forDuration: 0.45),
            SKAction.run { SoundEngine.shared.play("coqui", volume: 0.4) },
            SKAction.wait(forDuration: 0.55),
            SKAction.run { SoundEngine.shared.play("coqui", volume: 0.4) },
        ]))
        run(SKAction.sequence([SKAction.wait(forDuration: 2.0), SKAction.run { [weak self] in
            guard let self = self, self.state == .splash else { return }
            self.showTitle()
        }]))
    }

    /// Fila de 3 fragmentos del corazón (fragmento-corazon.png): lleno y
    /// dorado si está liberado, tenue si no. El corazón del mapa se va
    /// cosiendo a la vista, sin texto largo.
    func fragmentRow(into node: SKNode, at point: CGPoint, size lado: CGFloat = 34) {
        for i in 1...3 {
            let f = safeSprite("fragmento-corazon", fallback: gemColor(3))
            f.size = CGSize(width: lado, height: lado * 247 / 221)
            f.position = CGPoint(x: point.x + CGFloat(i - 2) * (lado + 14), y: point.y)
            f.alpha = progress.isLiberated(i) ? 1 : 0.22
            node.addChild(f)
        }
    }

    /// Kukú, guía silencioso: sin texto, solo presencia y saltos.
    func kukuSprite(size lado: CGFloat = 64, jumping: Bool = false) -> SKSpriteNode {
        let k = safeSprite(jumping ? "kuku-salta" : "kuku", fallback: gemColor(2))
        k.size = CGSize(width: lado, height: lado * 805 / 969)
        return k
    }

    func starsText(level: Int, hard: Bool) -> String {
        let n = progress.starsFor(level: level, hard: hard)
        guard n > 0 else { return "☆☆☆" }
        return (1...3).map { $0 <= n ? "★" : "☆" }.joined()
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
        SoundEngine.shared.startAmbience()
        SoundEngine.shared.play("coqui", volume: 0.45)   // un coquí, bajito
        // 0.5.0, INTRO: intro-0.5.png ya trae a Caona de espaldas y a
        // Kukú mirando el corazón; el título va en oro tallado en el
        // cielo despejado y PRESS START late abajo. Sin párrafos: una
        // línea basta, el resto se juega.
        setBackground("intro-0.5")
        let node = makeOverlay(dim: 0.10)
        node.zRotation = 0
        addFireflies(to: node)
        let half = size.height / 2

        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 92, height: 92)
        heart.position = CGPoint(x: 0, y: half * 0.42)
        let late = SKAction.scale(to: 1.07, duration: 0.42)
        late.timingMode = .easeOut
        let calma = SKAction.scale(to: 1.0, duration: 1.1)
        calma.timingMode = .easeInEaseOut
        heart.run(SKAction.repeatForever(SKAction.sequence([late, calma])))
        node.addChild(heart)

        let title = makeLabel("BORIKÉN", size: 54, color: gold, display: true)
        title.position = CGPoint(x: 0, y: half * 0.62)
        node.addChild(title)
        let sub = makeLabel("El Corazón Roto", size: 24, display: true)
        sub.position = CGPoint(x: 0, y: half * 0.62 - 50)
        node.addChild(sub)

        fragmentRow(into: node, at: CGPoint(x: 0, y: half * 0.42 - 78))
        let fragLabel = makeLabel("Fragmentos  \(progress.liberated.count) de 3", size: 15, color: gold)
        fragLabel.position = CGPoint(x: 0, y: half * 0.42 - 116)
        node.addChild(fragLabel)

        let kuku = kukuSprite(size: 66)
        kuku.position = CGPoint(x: -size.width / 2 + 62, y: -half + 150)
        node.addChild(kuku)
        kuku.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.moveBy(x: 0, y: 10, duration: 0.5),
            SKAction.moveBy(x: 0, y: -10, duration: 0.5),
            SKAction.wait(forDuration: 1.6),
        ])))

        let press = makeButton(name: "btnPressStart", text: "PRESS START", width: 248, height: 58, fontSize: 25)
        press.position = CGPoint(x: 0, y: -half * 0.30)
        press.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.45, duration: 0.7),
            SKAction.fadeAlpha(to: 1.0, duration: 0.7),
        ])))
        node.addChild(press)

        let sombra = safeSprite("quebrantador-sombra", fallback: UIColor.black)
        sombra.size = CGSize(width: 52, height: 77)
        sombra.alpha = 0.5
        sombra.position = CGPoint(x: size.width / 2 - 54, y: -half + 130)
        node.addChild(sombra)

        let beta = makeLabel("beta 0.5.0 · 3 niveles · Vankonig Studios", size: 13,
                             color: ink.withAlphaComponent(0.65), heavy: false)
        beta.position = CGPoint(x: 0, y: -half + 34)
        node.addChild(beta)
    }

    // MARK: - Menú principal (0.5.0): splash → intro → PRESS START → menú

    func showMenu() {
        state = .menu
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("intro-0.5")
        let node = makeOverlay(dim: 0.30)
        node.zRotation = 0
        let half = size.height / 2

        // Tarjeta del jugador: retrato de Caona + contador de fragmentos.
        let tarjeta = makeMenuPanel(width: 330, height: 150)
        tarjeta.position = CGPoint(x: 0, y: 262)
        node.addChild(tarjeta)
        let caona = safeSprite("caona-retrato", fallback: gemColor(3))
        caona.size = CGSize(width: 92, height: 92)
        caona.position = CGPoint(x: -112, y: 262)
        node.addChild(caona)
        let nombre = makeLabel("CAONA", size: 24, color: gold, display: true)
        nombre.position = CGPoint(x: 16, y: 290)
        node.addChild(nombre)
        let rol = makeLabel("La que cose el corazón", size: 14, heavy: false,
                            color: ink.withAlphaComponent(0.85))
        rol.position = CGPoint(x: 16, y: 260)
        node.addChild(rol)
        fragmentRow(into: node, at: CGPoint(x: 16, y: 226), size: 28)

        let items: [(String, String)] = [
            ("btnPlay", "AVENTURA"),
            ("btnDaily", "DESAFÍO DIARIO"),
            ("btnFree", "MODO LIBRE"),
            ("btnBestiary", "BESTIARIO"),
            ("btnSettings", "AJUSTES"),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 260,
                               height: 48, fontSize: 19)
            b.position = CGPoint(x: 0, y: 168 - CGFloat(i) * 60)
            node.addChild(b)
        }
        let kuku = kukuSprite(size: 60)
        kuku.position = CGPoint(x: -size.width / 2 + 56, y: -half + 120)
        node.addChild(kuku)
        let record = UserDefaults.standard.integer(forKey: "record")
        let hint = makeLabel(record > 0
            ? "Récord de la Mina: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts"
            : "Vira el teléfono: la gravedad obedece",
            size: 14, color: ink.withAlphaComponent(0.8), heavy: false)
        hint.position = CGPoint(x: 0, y: -half + 52)
        node.addChild(hint)
    }

    // MARK: - Ajustes / Modo Libre / Bestiario (0.5.0)

    func showSettings() {
        state = .settings
        let node = makeOverlay(dim: 0.72)
        node.addChild(makeMenuPanel(width: 326, height: 420))
        let title = makeLabel("AJUSTES", size: 27, color: gold)
        title.position = CGPoint(x: 0, y: 176)
        node.addChild(title)
        let items: [(String, String)] = [
            ("btnSound", "Sonido: \(SoundEngine.shared.enabled ? "Sí" : "No")"),
            ("btnHaptics", "Vibración: \(vibracion ? "Sí" : "No")"),
            ("btnSens", "Sensibilidad del giro: \(sensibilidadAlta ? "Alta" : "Normal")"),
            ("btnDelete", deleteArmed ? "¿SEGURO? Toca otra vez para borrar" : "Borrar progreso"),
            ("btnMenu", "‹ Menú"),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 276, height: 44, fontSize: 16)
            b.position = CGPoint(x: 0, y: 118 - CGFloat(i) * 56)
            node.addChild(b)
        }
        let nota = makeLabel("Borrar quita liberados, Hard, estrellas y diario. El récord de la Mina se queda.",
                             size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 280)
        nota.position = CGPoint(x: 0, y: -168)
        node.addChild(nota)
    }

    func showBestiary() {
        state = .bestiary
        let node = makeOverlay(dim: 0.78)
        node.addChild(makeMenuPanel(width: 336, height: 520))
        let title = makeLabel("BESTIARIO", size: 27, color: gold)
        title.position = CGPoint(x: 0, y: 226)
        node.addChild(title)
        let trucos = [
            "Rocas: rómpelas con un match pegado.",
            "Las raíces se sueltan al virar.",
            "El guanín atraviesa el cristal; el Golpe, ×1.5.",
        ]
        for i in 0..<3 {
            let spec = LevelSpec.all[i]
            let y = CGFloat(150 - i * 132)
            let abierto = progress.bestiaryUnlocked(spec.number)
            let arte = ["bestiario-juey", "bestiario-guaba", "bestiario-culebron"][i]
            let medallon = safeSprite(abierto ? arte : "heart",
                                      fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
            medallon.size = CGSize(width: 84, height: 84)
            medallon.alpha = abierto ? 1 : 0.3
            medallon.position = CGPoint(x: -104, y: y)
            node.addChild(medallon)
            let nombre = makeLabel(abierto ? spec.enemy : "???", size: 18, color: gold)
            nombre.position = CGPoint(x: 30, y: y + 26)
            node.addChild(nombre)
            let truco = makeLabel(abierto ? trucos[i] : "Libera al animal para verlo.",
                                  size: 13, heavy: false, wrapWidth: 180)
            truco.position = CGPoint(x: 30, y: y - 12)
            node.addChild(truco)
            let frag = makeLabel(abierto ? "Fragmento \(spec.enemyHP) · libre" : "Fragmento ?",
                                 size: 12, color: ink.withAlphaComponent(0.75), heavy: false)
            frag.position = CGPoint(x: 30, y: y - 40)
            node.addChild(frag)
        }
        let back = makeButton(name: "btnMenu", text: "‹ Menú", width: 180, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: -226)
        node.addChild(back)
    }

    /// Elegir dificultad en el mapa: Normal siempre; Hard solo si ese
    /// nivel ya se completó en Normal (candado visible + texto claro).
    func showDifficulty(level: Int) {
        pendingLevel = level
        guard let spec = LevelSpec.spec(level) else { return }
        let node = makeOverlay(dim: 0.72)
        node.addChild(makeMenuPanel(width: 326, height: 330))
        let title = makeLabel(spec.enemy, size: 24, color: gold, wrapWidth: 300)
        title.position = CGPoint(x: 0, y: 128)
        node.addChild(title)
        let normal = makeButton(name: "btnDiffNormal", text: "NORMAL  \(starsText(level: level, hard: false))",
                                width: 260, height: 52, fontSize: 19)
        normal.position = CGPoint(x: 0, y: 52)
        node.addChild(normal)
        let hardAbierto = progress.canPlayHard(level)
        let hard = makeButton(name: "btnDiffHard",
                              text: hardAbierto ? "HARD  \(starsText(level: level, hard: true))"
                                                : "HARD 🔒",
                              width: 260, height: 52, fontSize: 19)
        hard.position = CGPoint(x: 0, y: -14)
        node.addChild(hard)
        let nota = makeLabel(hardAbierto
            ? "Hard: más vida, líneas más rápidas, ataques más duros."
            : "Hard se desbloquea al completar este nivel en Normal.",
            size: 14, color: ink.withAlphaComponent(0.8), heavy: false, wrapWidth: 280)
        nota.position = CGPoint(x: 0, y: -72)
        node.addChild(nota)
        let back = makeButton(name: "btnDiffBack", text: "‹ Mapa", width: 180, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: -128)
        node.addChild(back)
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

        fragmentRow(into: node, at: CGPoint(x: 0, y: half - 140), size: 26)
        let kuku = kukuSprite(size: 58)
        kuku.position = CGPoint(x: size.width / 2 - 52, y: half - 190)
        node.addChild(kuku)
        let sombra = safeSprite("quebrantador-sombra", fallback: UIColor.black)
        sombra.size = CGSize(width: 46, height: 68)
        sombra.alpha = 0.45
        sombra.position = CGPoint(x: -size.width / 2 + 48, y: -half + 150)
        node.addChild(sombra)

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
        // 0.5.0: estrellas por dificultad, visibles en el mapa. Hard
        // muestra su candado hasta que se completa el Normal.
        let estrellas = makeLabel(
            done ? "\(starsText(level: spec.number, hard: false))  HARD \(progress.canPlayHard(spec.number) ? starsText(level: spec.number, hard: true) : "🔒")"
                 : (open ? "Sin estrellas aún" : "Libera al anterior"),
            size: 12, color: ink.withAlphaComponent(open ? 0.85 : 0.5), heavy: false)
        estrellas.position = CGPoint(x: 0, y: -132)
        node.addChild(estrellas)
        return node
    }

    // MARK: - Intro de nivel (tutorial de dos líneas, sin novela)

    func showLevelIntro(_ spec: LevelSpec, hard: Bool = false) {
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
        if hard {
            // Sello Hard violeta y legible sobre el retrato.
            let marco = safeSprite("hard-marco", fallback: UIColor(red: 0.5, green: 0.2, blue: 0.8, alpha: 1))
            marco.size = CGSize(width: 150, height: 150)
            marco.position = CGPoint(x: 0, y: 80)
            node.addChild(marco)
            let sello = makeLabel("HARD", size: 20, color: HUDPalette.cristal)
            sello.position = CGPoint(x: 0, y: 8)
            node.addChild(sello)
        }
        // 0.5.0, MENOS TEXTO: UNA línea de misterio. El truco se
        // descubre jugando; la pista de 5 s sigue en la pelea.
        let misterio = makeLabel(spec.mysteryLine, size: 19, heavy: false, wrapWidth: 292)
        misterio.position = CGPoint(x: 0, y: -16)
        node.addChild(misterio)
        // Caona, pequeña, en la esquina de la tarjeta: ella es quien va.
        let caona = safeSprite("caona-retrato", fallback: gemColor(3))
        caona.size = CGSize(width: 44, height: 44)
        caona.position = CGPoint(x: -132, y: -112)
        node.addChild(caona)
        let numbers = makeLabel(
            "Fragmento \(spec.enemyHP) · ataca cada \(Int(spec.attackInterval)) s · línea cada \(spec.lineInterval) s",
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
        node.addChild(makeMenuPanel(width: 334, height: 400))

        let title = makeLabel("¡LIBRE!", size: 34, color: gold)
        title.position = CGPoint(x: 0, y: 168)
        node.addChild(title)
        let portrait = safeSprite(spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 96, height: 96)
        portrait.position = CGPoint(x: -78, y: 92)
        node.addChild(portrait)
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 82, height: 82)
        heart.position = CGPoint(x: 78, y: 92)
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
        // 0.5.0: estrellas de esta pelea + el fragmento que vuela y se
        // cose (sin texto largo) + una línea corta del Quebrantador.
        let estrellas = starsFor(playerHP: combat?.playerHP ?? 0, seconds: elapsed,
                                 level: spec.number, hard: combatHard)
        let starsLabel = makeLabel((1...3).map { $0 <= estrellas ? "★" : "☆" }.joined(separator: " "),
                                   size: 24, color: gold)
        starsLabel.position = CGPoint(x: 0, y: -76)
        node.addChild(starsLabel)
        if newFragment {
            let f = safeSprite("fragmento-corazon", fallback: gemColor(3))
            f.size = CGSize(width: 40, height: 45)
            f.position = CGPoint(x: 78, y: 92)
            f.alpha = 0
            node.addChild(f)
            f.run(SKAction.sequence([
                SKAction.fadeIn(withDuration: 0.3),
                SKAction.group([
                    SKAction.move(to: CGPoint(x: 0, y: 150), duration: 0.7),
                    SKAction.scale(to: 0.6, duration: 0.7),
                    SKAction.rotate(byAngle: 1.2, duration: 0.7),
                ]),
                SKAction.fadeOut(withDuration: 0.3),
            ]))
        }
        let amenaza = makeLabel("En la oscuridad, El Quebrantador ríe. Esto no ha terminado.",
                                size: 13, color: HUDPalette.cristal, heavy: false, wrapWidth: 292)
        amenaza.position = CGPoint(x: 0, y: -102)
        node.addChild(amenaza)

        if spec.number < 3 {
            let next = makeButton(name: "btnNext", text: "Siguiente vereda ›", width: 252,
                                  height: 50, fontSize: 19)
            next.position = CGPoint(x: 0, y: -132)
            node.addChild(next)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 42, fontSize: 17)
            map.position = CGPoint(x: 0, y: -172)
            node.addChild(map)
        } else {
            let again = makeButton(name: "btnRetry", text: "Rejugar al culebrón", width: 252,
                                   height: 50, fontSize: 18)
            again.position = CGPoint(x: 0, y: -132)
            node.addChild(again)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 42, fontSize: 17)
            map.position = CGPoint(x: 0, y: -172)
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
        case "btnPressStart":
            SoundEngine.shared.play("click")
            SoundEngine.shared.play("coqui", volume: 0.5)
            showMenu()
        case "btnMenu":
            SoundEngine.shared.play("click")
            deleteArmed = false
            showMenu()
        case "btnSettings":
            SoundEngine.shared.play("click")
            showSettings()
        case "btnFree":
            // Modo Libre es solo la Mina Libre de siempre (sin Caos).
            SoundEngine.shared.play("click")
            setBoardVisible(true)
            startGame()
        case "btnBestiary":
            SoundEngine.shared.play("click")
            showBestiary()
        case "btnDaily":
            let cal = Calendar.current
            let now = Date()
            let reto = DailyChallenge.forDate(
                dayOfYear: cal.ordinality(of: .day, in: .year, for: now) ?? 1,
                dayOfMonth: cal.component(.day, from: now))
            // El reto de hoy es de un nivel bloqueado: no se juega a
            // escondidas ni se salta la progresión; se dice y ya.
            if progress.canPlay(reto.level) {
                SoundEngine.shared.play("click")
                startCombat(level: reto.level, daily: reto)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("El reto de hoy es el nivel \(reto.level): libéralo primero en Aventura",
                             at: boardCenter, size: 16, color: ink)
            }
        case "btnDiffNormal":
            SoundEngine.shared.play("click")
            startCombat(level: pendingLevel, hard: false)
        case "btnDiffHard":
            if progress.canPlayHard(pendingLevel) {
                SoundEngine.shared.play("click")
                startCombat(level: pendingLevel, hard: true)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Completa el Normal primero",
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnDiffBack":
            SoundEngine.shared.play("click")
            showMap()
        case "btnDelete":
            if deleteArmed {
                // Segundo toque: borra progreso de Borikén (no el récord
                // de la Mina) y vuelve al menú con todo a cero.
                let defaults = UserDefaults.standard
                for key in ["borikenLiberados", "borikenHardLiberados",
                            "borikenEstrellas", "borikenDaily"] {
                    defaults.removeObject(forKey: key)
                }
                progress = GameProgress()
                deleteArmed = false
                SoundEngine.shared.play("click")
                showMenu()
            } else {
                deleteArmed = true
                SoundEngine.shared.play("warning", volume: 0.6)
                showSettings()
            }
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
                showDifficulty(level: level)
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
            // Reintentar YA: sin pasar otra vez por la intro, con la
            // misma dificultad y el mismo reto diario si los había.
            SoundEngine.shared.play("click")
            let level = levelSpec?.number ?? 1
            startCombat(level: level, hard: combatHard, daily: dailyChallenge)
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
                startCombat(level: level, hard: combatHard, daily: dailyChallenge)
                beginCombat()
            } else {
                startGame()
            }
        case "btnSens":
            sensibilidadAlta.toggle()
            defaults.set(sensibilidadAlta, forKey: "sensibilidadAlta")
            SoundEngine.shared.play("click")
            if state == .settings { showSettings() } else { showPause() }
        case "btnSound":
            SoundEngine.shared.enabled.toggle()
            defaults.set(SoundEngine.shared.enabled, forKey: "sonido")
            if SoundEngine.shared.enabled {
                SoundEngine.shared.startAmbience()
                SoundEngine.shared.play("click")
            } else {
                SoundEngine.shared.stopAmbience()
            }
            if state == .settings { showSettings() } else { showPause() }
        case "btnHaptics":
            vibracion.toggle()
            defaults.set(vibracion, forKey: "vibracion")
            haptic(.medium)
            if state == .settings { showSettings() } else { showPause() }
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
