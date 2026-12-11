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

    /// Mitad de la altura DEL JUGADOR (en lateral, la pantalla es más
    /// baja que la escena: `size.height/2` mentiría 422 donde solo hay
    /// 195). En vertical es lo mismo de siempre.
    var playerHalf: CGFloat { (gravity.isVertical ? size.height : size.width) / 2 }

    /// Fila de 5 fragmentos del corazón (fragmento-corazon.png): lleno y
    /// dorado si está liberado, tenue si no. El corazón del mapa se va
    /// cosiendo a la vista, sin texto largo.
    func fragmentRow(into node: SKNode, at point: CGPoint, size lado: CGFloat = 34) {
        for i in 0..<5 {
            let f = safeSprite("fragmento-corazon", fallback: gemColor(3))
            f.size = CGSize(width: lado, height: lado * 247 / 221)
            f.position = CGPoint(x: point.x + CGFloat(i - 2) * (lado + 10), y: point.y)
            f.alpha = progress.isLiberated(i + 1) ? 1 : 0.22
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
        // 0.6.0: los nodos guardan sus estrellas con clave "n<N>-...",
        // los jefes con "<N>-...".
        let n = level > GameProgress.levelCount
            ? progress.nodeStarsFor(level, hard: hard)
            : progress.starsFor(level: level, hard: hard)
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
        setBackground("intro-0.6")
        let node = makeOverlay(dim: 0.10)
        node.zRotation = 0
        addFireflies(to: node)
        let half = playerHalf

        // 0.6.0, INTRO NUEVA: intro-0.6.png viene SIN corazón ni
        // fragmentos (Caona y Kukú mirando El Yunque). El título es el
        // sprite titulo-boriken.png: el label de código de 54 pt se fue,
        // porque los dos títulos a la vez se duplicaban.
        let titulo = safeSprite("titulo-boriken", fallback: gold)
        titulo.size = CGSize(width: 330, height: 330 * 490.0 / 1245.0)
        titulo.position = CGPoint(x: 0, y: half * 0.62)
        node.addChild(titulo)

        fragmentRow(into: node, at: CGPoint(x: 0, y: half * 0.42 - 78), size: 30)
        let fragLabel = makeLabel("Fragmentos  \(progress.liberated.count) de 5", size: 15, color: gold)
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

        let beta = makeLabel("0.6.0 · 5 niveles · Vankonig Studios", size: 13,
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
        setBackground("intro-0.6")
        let node = makeOverlay(dim: 0.30)
        node.zRotation = 0
        let half = playerHalf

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
        let rol = makeLabel("La que cose el corazón", size: 14,
                            color: ink.withAlphaComponent(0.85), heavy: false)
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
                               height: 52, fontSize: 19)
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
        if devCodeMode {
            // 0.6.0, TECLADO DE DESARROLLADOR: 4 puntos (uno lleno por
            // dígito tecleado) y teclas 0-9. Los dígitos NUNCA se ven: ni
            // aquí, ni en ningún texto visible, ni en el README.
            node.addChild(makeMenuPanel(width: 336, height: 380))
            let title = makeLabel("DESARROLLADOR", size: 24, color: gold)
            title.position = CGPoint(x: 0, y: 156)
            node.addChild(title)
            for i in 0..<4 {
                let punto = SKShapeNode(circleOfRadius: 9)
                punto.fillColor = i < devLock.buffer.count
                    ? gold : UIColor.black.withAlphaComponent(0.6)
                punto.strokeColor = gold.withAlphaComponent(0.7)
                punto.lineWidth = 1.5
                punto.position = CGPoint(x: CGFloat(i) * 30 - 45, y: 118)
                node.addChild(punto)
            }
            let teclas = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "‹"]
            for (i, tecla) in teclas.enumerated() {
                let row = i / 3, col = i % 3
                let name = tecla == "C" ? "btnDevClear"
                    : (tecla == "‹" ? "btnDevClose" : "btnDevDigit\(tecla)")
                let b = makeButton(name: name, text: tecla, width: 76, height: 44, fontSize: 20)
                b.position = CGPoint(x: CGFloat(col - 1) * 88, y: 76 - CGFloat(row) * 52)
                node.addChild(b)
            }
            let nota = makeLabel("Teclea el código para abrir la sección Desarrollador.",
                                 size: 13, color: ink.withAlphaComponent(0.75),
                                 heavy: false, wrapWidth: 300)
            nota.position = CGPoint(x: 0, y: -132)
            node.addChild(nota)
            return
        }
        node.addChild(makeMenuPanel(width: 336, height: 380))
        let title = makeLabel("AJUSTES", size: 27, color: gold)
        title.position = CGPoint(x: 0, y: 156)
        node.addChild(title)
        let desbloqueado = devLock.unlocked
        let items: [(String, String)] = [
            ("btnSound", "Sonido: \(SoundEngine.shared.enabled ? "Sí" : "No")"),
            ("btnHaptics", "Vibración: \(vibracion ? "Sí" : "No")"),
            ("btnSens", "Sensibilidad del giro: \(sensibilidadAlta ? "Alta" : "Normal")"),
            ("btnDelete", deleteArmed ? "¿SEGURO? Toca otra vez para borrar" : "Borrar progreso"),
            (desbloqueado ? "btnDevWipe" : "btnDevLock",
             desbloqueado
                ? (devWipeArmed ? "¿SEGURO? Toca otra vez para borrarlo TODO"
                                : "Desarrollador: borrar TODO")
                : "Desarrollador 🔒"),
            ("btnMenu", "‹ Menú"),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 276, height: 44, fontSize: 16)
            b.position = CGPoint(x: 0, y: 108 - CGFloat(i) * 48)
            node.addChild(b)
        }
        let notaText = devWipeArmed
            ? DeveloperWipe.confirmationText
            : "Borrar quita liberados, Hard, estrellas, diario, nodos y sombras. El récord de la Mina se queda."
        let nota = makeLabel(notaText,
                             size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 280)
        nota.position = CGPoint(x: 0, y: -168)
        node.addChild(nota)
    }

    /// Bestiario de 5, una entrada por página: corrupta a la izquierda
    /// (siempre visible) y sana a la derecha (con candado hasta liberar).
    /// La línea de info real solo existe tras liberar: antes, solo nombre
    /// "???" y corrupta.
    func showBestiary() {
        state = .bestiary
        let node = makeOverlay(dim: 0.78)
        node.addChild(makeMenuPanel(width: 336, height: 380))
        let title = makeLabel("BESTIARIO", size: 27, color: gold)
        title.position = CGPoint(x: 0, y: 158)
        node.addChild(title)
        let level = bestiaryPage
        let entry = progress.bestiaryEntry(level)
        let abierto = entry != nil
        let imgs = BestiaryEntry.images(for: level)
        let corrupta = safeSprite(imgs.corrupt,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        corrupta.size = CGSize(width: 110, height: 110)
        corrupta.position = CGPoint(x: -82, y: 88)
        node.addChild(corrupta)
        let sana = safeSprite(imgs.healthy,
                              fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        sana.size = CGSize(width: 110, height: 110)
        sana.position = CGPoint(x: 82, y: 88)
        sana.alpha = abierto ? 1 : 0.25
        node.addChild(sana)
        if !abierto {
            let candado = makeLabel("🔒", size: 30)
            candado.position = CGPoint(x: 82, y: 88)
            node.addChild(candado)
        }
        let nombre = makeLabel(abierto ? (entry?.name ?? "???") : "???", size: 20, color: gold)
        nombre.position = CGPoint(x: 0, y: 16)
        node.addChild(nombre)
        let info = makeLabel(abierto ? (entry?.infoLine ?? "") : "Libera al animal para verlo.",
                             size: 14, heavy: false, wrapWidth: 300)
        info.position = CGPoint(x: 0, y: -18)
        node.addChild(info)
        let truco = makeLabel(abierto ? (entry?.trickLine ?? "") : "",
                              size: 14, color: ink.withAlphaComponent(0.8),
                              heavy: false, wrapWidth: 300)
        truco.position = CGPoint(x: 0, y: -52)
        node.addChild(truco)
        let pista = makeLabel(abierto ? (entry?.nextHint ?? "") : "",
                              size: 13, color: HUDPalette.cristal,
                              heavy: false, wrapWidth: 300)
        pista.position = CGPoint(x: 0, y: -82)
        node.addChild(pista)
        let pagina = makeLabel("\(level) / 5", size: 14,
                               color: ink.withAlphaComponent(0.8), heavy: false)
        pagina.position = CGPoint(x: 0, y: -108)
        node.addChild(pagina)
        let prev = makeButton(name: "btnBestPrev", text: "‹", width: 64, height: 44, fontSize: 20)
        prev.position = CGPoint(x: -110, y: -140)
        node.addChild(prev)
        let next = makeButton(name: "btnBestNext", text: "›", width: 64, height: 44, fontSize: 20)
        next.position = CGPoint(x: 110, y: -140)
        node.addChild(next)
        let back = makeButton(name: "btnMenu", text: "‹ Menú", width: 150, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: -140)
        node.addChild(back)
    }

    /// Elegir dificultad en el mapa: Normal siempre; Hard solo si ese
    /// nivel ya se completó en Normal (candado visible + texto claro).
    /// 0.6.0: también vale para nodos del loop (6...55), con su Hard por
    /// nodo y su grupo de sombras.
    func showDifficulty(level: Int) {
        pendingLevel = level
        let spec: LevelSpec?
        let hardAbierto: Bool
        if level > GameProgress.levelCount {
            spec = ShadowFight.forNode(level, hard: false, groupSize: 1).asLevelSpec()
            hardAbierto = progress.canPlayHardNode(level)
        } else {
            spec = LevelSpec.spec(level)
            hardAbierto = progress.canPlayHard(level)
        }
        guard let spec = spec else { return }
        let node = makeOverlay(dim: 0.72)
        node.addChild(makeMenuPanel(width: 326, height: 330))
        let title = makeLabel(spec.enemy, size: 24, color: gold, wrapWidth: 300)
        title.position = CGPoint(x: 0, y: 128)
        node.addChild(title)
        let normal = makeButton(name: "btnDiffNormal", text: "NORMAL  \(starsText(level: level, hard: false))",
                                width: 260, height: 52, fontSize: 19)
        normal.position = CGPoint(x: 0, y: 52)
        node.addChild(normal)
        let hard = makeButton(name: "btnDiffHard",
                              text: hardAbierto ? "HARD  \(starsText(level: level, hard: true))"
                                                : "HARD 🔒",
                              width: 260, height: 52, fontSize: 19)
        hard.position = CGPoint(x: 0, y: -14)
        node.addChild(hard)
        let nota = makeLabel(hardAbierto
            ? (level > GameProgress.levelCount
                ? "Hard: más vida, líneas más rápidas, en pareja o en trío."
                : "Hard: más vida, líneas más rápidas, ataques más duros.")
            : (level > GameProgress.levelCount
                ? "Hard se desbloquea al completar este nodo en Normal."
                : "Hard se desbloquea al completar este nivel en Normal."),
            size: 14, color: ink.withAlphaComponent(0.8), heavy: false, wrapWidth: 280)
        nota.position = CGPoint(x: 0, y: -72)
        node.addChild(nota)
        let back = makeButton(name: "btnDiffBack", text: "‹ Mapa", width: 180, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: -128)
        node.addChild(back)
    }

    // MARK: - Mapa de 55 nodos (0.6.0)

    /// Aventura en 5 tramos de 11 nodos: 10 spawns (Sombras del
    /// Quebrantador) y un jefe al final de cada tramo (11/22/33/44/55).
    /// Una página por tramo, en serpiente de 2 columnas; las pestañas
    /// cambian de tramo sin salir del mapa.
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
        let half = playerHalf

        let title = makeLabel("AVENTURA", size: 33, color: gold, display: true)
        title.position = CGPoint(x: 0, y: half - 64)
        node.addChild(title)
        let sombras = makeLabel(progress.shadowsFreedText, size: 15, color: gold)
        sombras.position = CGPoint(x: 0, y: half - 96)
        node.addChild(sombras)
        fragmentRow(into: node, at: CGPoint(x: 0, y: half - 122), size: 22)

        for t in 0..<5 {
            let b = makeButton(name: "btnSeg\(t)", text: "TRAMO \(t + 1)",
                               width: 60, height: 36, fontSize: 13)
            b.position = CGPoint(x: CGFloat(t - 2) * 66, y: half - 158)
            node.addChild(b)
        }
        let marca = SKShapeNode(rectOf: CGSize(width: 52, height: 3), cornerRadius: 1.5)
        marca.fillColor = gold
        marca.strokeColor = .clear
        marca.position = CGPoint(x: CGFloat(mapSegment - 2) * 66, y: half - 180)
        node.addChild(marca)

        // Nodos del tramo: 11 en serpiente de 2 columnas (76 pt por
        // fila: el anillo, el número y las estrellas no se pisan).
        let base = mapSegment * 11 + 1
        let topY = half - 214
        var spots: [CGPoint] = []
        for i in 0..<11 {
            let row = i / 2
            let col = row % 2 == 0 ? i % 2 : 1 - i % 2
            let p = CGPoint(x: col == 0 ? -82 : 82, y: topY - CGFloat(row) * 76)
            spots.append(p)
            node.addChild(makeAdventureNode(base + i, at: p))
        }
        for i in 0..<10 {
            for step in 1...2 {
                let f = CGFloat(step) / 3
                let dot = SKShapeNode(circleOfRadius: 3)
                dot.fillColor = gold.withAlphaComponent(0.85)
                dot.strokeColor = UIColor.black.withAlphaComponent(0.45)
                dot.lineWidth = 1.2
                dot.position = CGPoint(
                    x: spots[i].x + (spots[i + 1].x - spots[i].x) * f,
                    y: spots[i].y + (spots[i + 1].y - spots[i].y) * f)
                node.addChild(dot)
            }
        }

        let home = makeButton(name: "btnHome", text: "‹ Título", width: 150, height: 46, fontSize: 17)
        home.position = CGPoint(x: 0, y: -half + 44)
        node.addChild(home)
    }

    /// Un nodo del loop de 55: sombra pequeña para spawns, medallón del
    /// jefe para 11/22/33/44/55, candado si está cerrado, número y
    /// estrellas (Normal y Hard) debajo.
    func makeAdventureNode(_ n: Int, at point: CGPoint) -> SKNode {
        let node = SKNode()
        node.name = "btnNode\(n)"
        node.position = point
        let isBoss = AdventureLoop.isBossNode(n)
        let open = progress.canPlayNode(n)
        let done = progress.isNodeLiberated(n)
        let radio: CGFloat = isBoss ? 30 : 24

        let ring = SKShapeNode(circleOfRadius: radio)
        ring.fillColor = UIColor(red: 0.07, green: 0.06, blue: 0.14, alpha: 0.90)
        ring.strokeColor = done ? gold : (open ? ink.withAlphaComponent(0.85)
                                          : ink.withAlphaComponent(0.30))
        ring.lineWidth = done || open ? 2.5 : 1.5
        node.addChild(ring)

        let arte: String
        if isBoss {
            arte = ["enemy1", "enemy2", "enemy3", "mucaro-mapa", "sapo-mapa"][
                AdventureLoop.bossLevel(forNode: n) - 1]
        } else {
            arte = "sombra-spawn"
        }
        let icon = safeSprite(arte,
                              fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        icon.size = CGSize(width: radio * 2 - 6, height: radio * 2 - 6)
        icon.alpha = open ? 1 : 0.32
        node.addChild(icon)

        if !open {
            let lock = makeLabel("🔒", size: 20)
            node.addChild(lock)
        } else if done {
            let check = makeLabel("◆", size: 18, color: gold)
            check.position = CGPoint(x: radio - 4, y: radio - 4)
            node.addChild(check)
        }
        if open && !done {
            ring.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.scale(to: 1.06, duration: 0.7),
                SKAction.scale(to: 1.0, duration: 0.7),
            ])))
        }
        if isBoss {
            let jefe = makeLabel("JEFE", size: 11, color: HUDPalette.cristal)
            jefe.position = CGPoint(x: 0, y: radio + 10)
            node.addChild(jefe)
        }
        let num = makeLabel("\(n)", size: 12, color: ink.withAlphaComponent(open ? 0.9 : 0.5),
                            heavy: false)
        num.position = CGPoint(x: 0, y: -radio - 9)
        node.addChild(num)
        let est = makeLabel(nodeStarsText(n), size: 11,
                            color: gold.withAlphaComponent(open ? 1 : 0.5), heavy: false)
        est.position = CGPoint(x: 0, y: -radio - 21)
        node.addChild(est)
        return node
    }

    /// Estrellas de un nodo, Normal y Hard ("★★☆ · H ★☆☆").
    func nodeStarsText(_ n: Int) -> String {
        let norm = progress.nodeStarsFor(n, hard: false)
        let hard = progress.nodeStarsFor(n, hard: true)
        func t(_ s: Int) -> String {
            (1...3).map { $0 <= s ? "★" : "☆" }.joined()
        }
        guard norm > 0 else { return "Sin estrellas aún" }
        return hard > 0 ? "\(t(norm)) · H \(t(hard))" : t(norm)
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

        let portrait = safeSprite(spec.number > 100 ? "sombra-spawn" : spec.enemyImage,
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
            spec.number > 100
                ? "Sombras ×\(combat?.shadowGroup?.hp.count ?? 1) · HP \(spec.enemyHP) · ataca cada \(Int(spec.attackInterval)) s · línea cada \(spec.lineInterval) s"
                : "Fragmento \(spec.enemyHP) · ataca cada \(Int(spec.attackInterval)) s · línea cada \(spec.lineInterval) s",
            size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 292)
        numbers.position = CGPoint(x: 0, y: -112)
        node.addChild(numbers)

        let start = makeButton(name: "btnStartLevel", text: "A LIBERARLO", width: 260,
                               height: 54, fontSize: 21)
        start.position = CGPoint(x: 0, y: -172)
        node.addChild(start)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 150, height: 44, fontSize: 16)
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
            let b = makeButton(name: item.0, text: item.1, width: 276, height: 44, fontSize: 16)
            b.position = CGPoint(x: 0, y: 108 - CGFloat(i) * 42)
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

        let again = makeButton(name: "btnAgain", text: "Otra vez", width: 260, height: 52, fontSize: 20)
        again.position = CGPoint(x: 0, y: -62)
        node.addChild(again)
        let home = makeButton(name: "btnHome", text: "Título", width: 260, height: 44, fontSize: 17)
        home.position = CGPoint(x: 0, y: -122)
        node.addChild(home)
    }

    // MARK: - Liberado / derrota

    func showCombatVictory(_ spec: LevelSpec, newFragment: Bool) {
        // 0.6.0: panel de 384 (cabe también de lado, 390 de alto útil) y
        // rama de nodo: sin fragmento, con el contador de sombras.
        let isNode = spec.number > 100
        let node = makeOverlay(dim: 0.72)
        node.addChild(makeMenuPanel(width: 334, height: 384))

        let title = makeLabel("¡LIBRE!", size: 34, color: gold)
        title.position = CGPoint(x: 0, y: 160)
        node.addChild(title)
        let portrait = safeSprite(isNode ? "sombra-spawn" : spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 96, height: 96)
        portrait.position = CGPoint(x: -78, y: 84)
        node.addChild(portrait)
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 82, height: 82)
        heart.position = CGPoint(x: 78, y: 84)
        heart.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.10, duration: 0.55),
            SKAction.scale(to: 1.0, duration: 0.55),
        ])))
        node.addChild(heart)

        let freed = makeLabel(spec.freedLine, size: 16, heavy: false, wrapWidth: 292)
        freed.position = CGPoint(x: 0, y: -10)
        node.addChild(freed)
        let frag = makeLabel(
            isNode
                ? "Nodo \(spec.number - 100) liberado · \(progress.shadowsFreedText)"
                : (progress.allLiberated
                    ? "Los cinco fragmentos laten juntos. Borikén respira."
                    : (newFragment ? "Fragmento \(progress.liberated.count) de 5"
                                   : "Ya tenías este fragmento · \(progress.liberated.count) de 5")),
            size: 16, color: gold, wrapWidth: 292)
        frag.position = CGPoint(x: 0, y: -56)
        node.addChild(frag)
        // 0.6.0: estrellas de ESTA pelea (las calculó checkCombatEnd con
        // el objetivo de nodo, 45 s Normal / 60 s Hard) + el fragmento
        // que vuela y se cose (solo jefes, sin texto largo).
        let starsLabel = makeLabel((1...3).map { $0 <= lastStars ? "★" : "☆" }.joined(separator: " "),
                                   size: 24, color: gold)
        starsLabel.position = CGPoint(x: 0, y: -84)
        node.addChild(starsLabel)
        if newFragment && !isNode {
            let f = safeSprite("fragmento-corazon", fallback: gemColor(3))
            f.size = CGSize(width: 40, height: 45)
            f.position = CGPoint(x: 78, y: 84)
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
        let amenaza = makeLabel(isNode
            ? "El Quebrantador pierde otra sombra. Sigue."
            : "En la oscuridad, El Quebrantador ríe. Esto no ha terminado.",
            size: 13, color: HUDPalette.cristal, heavy: false, wrapWidth: 292)
        amenaza.position = CGPoint(x: 0, y: -110)
        node.addChild(amenaza)

        if isNode {
            let n = spec.number - 100
            if n < 55 && progress.canPlayNode(n + 1) {
                let next = makeButton(name: "btnNext", text: "Siguiente nodo ›", width: 260,
                                      height: 52, fontSize: 19)
                next.position = CGPoint(x: 0, y: -140)
                node.addChild(next)
            } else {
                let again = makeButton(name: "btnRetry", text: "Rejugar el nodo", width: 260,
                                       height: 52, fontSize: 18)
                again.position = CGPoint(x: 0, y: -140)
                node.addChild(again)
            }
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 44, fontSize: 17)
            map.position = CGPoint(x: 0, y: -178)
            node.addChild(map)
        } else if spec.number < 5 {
            let next = makeButton(name: "btnNext", text: "Siguiente vereda ›", width: 260,
                                  height: 52, fontSize: 19)
            next.position = CGPoint(x: 0, y: -140)
            node.addChild(next)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 44, fontSize: 17)
            map.position = CGPoint(x: 0, y: -178)
            node.addChild(map)
        } else {
            let again = makeButton(name: "btnRetry", text: "Rejugar este nivel", width: 260,
                                   height: 52, fontSize: 18)
            again.position = CGPoint(x: 0, y: -140)
            node.addChild(again)
            let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 44, fontSize: 17)
            map.position = CGPoint(x: 0, y: -178)
            node.addChild(map)
        }
    }

    func showCombatDefeat(_ spec: LevelSpec) {
        let isNode = spec.number > 100
        let node = makeOverlay(dim: 0.78)
        node.addChild(makeMenuPanel(width: 334, height: 320))
        let title = makeLabel(isNode ? "LA SOMBRA AGUANTÓ" : "EL CRISTAL AGUANTÓ",
                              size: 26, color: gold)
        title.position = CGPoint(x: 0, y: 122)
        node.addChild(title)
        let portrait = safeSprite(isNode ? "sombra-spawn" : spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 92, height: 92)
        portrait.position = CGPoint(x: 0, y: 52)
        node.addChild(portrait)
        let line = makeLabel(isNode
            ? "La sombra sigue en el nodo \(spec.number - 100). Respira, acomoda las gemas y vira con intención."
            : "El fragmento sigue en \(spec.place). Respira, acomoda las gemas y vira con intención.",
            size: 16, heavy: false, wrapWidth: 292)
        line.position = CGPoint(x: 0, y: -24)
        node.addChild(line)
        let retry = makeButton(name: "btnRetry", text: "OTRA VEZ, YA", width: 260,
                               height: 52, fontSize: 20)
        retry.position = CGPoint(x: 0, y: -86)
        node.addChild(retry)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 44, fontSize: 17)
        map.position = CGPoint(x: 0, y: -138)
        node.addChild(map)
    }

    // MARK: - Botones de menú

    func handleMenuButton(_ name: String) {
        let defaults = UserDefaults.standard
        // 0.6.0, botones por prefijo: nodos del mapa y teclado de
        // Desarrollador (el switch de abajo no los cubre).
        if name.hasPrefix("btnNode"), let n = Int(name.dropFirst(7)) {
            if progress.canPlayNode(n) {
                SoundEngine.shared.play("click")
                showDifficulty(level: n)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Libera primero el nodo anterior",
                             at: boardCenter, size: 17, color: ink)
            }
            return
        }
        if name.hasPrefix("btnDevDigit"), let d = name.last, d.isNumber {
            let ok = devLock.enterDigit(d)
            if ok {
                UserDefaults.standard.set(true, forKey: GameKeys.developerUnlocked)
                devCodeMode = false
                SoundEngine.shared.play("click")
            } else {
                SoundEngine.shared.play("denied")
            }
            showSettings()
            return
        }
        switch name {
        case "btnPressStart":
            SoundEngine.shared.play("click")
            SoundEngine.shared.play("coqui", volume: 0.5)
            showMenu()
        case "btnMenu":
            SoundEngine.shared.play("click")
            deleteArmed = false
            devWipeArmed = false
            devCodeMode = false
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
            // 0.6.0: el reto de hoy es un SPAWN (nodo), no un jefe. Si
            // el nodo está bloqueado no se juega a escondidas ni se salta
            // la progresión; se dice y ya.
            if progress.canPlayNode(reto.node) {
                SoundEngine.shared.play("click")
                startCombat(level: reto.node, daily: reto)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("El reto de hoy es el nodo \(reto.node): libéralo primero en Aventura",
                             at: boardCenter, size: 16, color: ink)
            }
        case "btnDiffNormal":
            SoundEngine.shared.play("click")
            startCombat(level: pendingLevel, hard: false)
        case "btnDiffHard":
            // 0.6.0: Hard por nodo (canPlayHardNode) o por jefe.
            let abierto = pendingLevel > GameProgress.levelCount
                ? progress.canPlayHardNode(pendingLevel)
                : progress.canPlayHard(pendingLevel)
            if abierto {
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
                // 0.6.0: el borrado NORMAL también quita nodos y sombras
                // (GameKeys.normalWipeKeys). El récord de la Mina SE QUEDA,
                // como siempre; el borrado TOTAL es solo de Desarrollador.
                let defaults = UserDefaults.standard
                for key in GameKeys.normalWipeKeys {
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
        case "btnDevClear":
            devLock.lock()
            SoundEngine.shared.play("click")
            showSettings()
        case "btnDevClose":
            devCodeMode = false
            SoundEngine.shared.play("click")
            showSettings()
        case "btnDevLock":
            devCodeMode = true
            SoundEngine.shared.play("click")
            showSettings()
        case "btnDevWipe":
            if devWipeArmed {
                // Segundo toque: BORRAR TODO (13 claves, incluido el
                // récord de la Mina y los ajustes) y volver al intro con
                // todo a cero. La sección vuelve a bloquearse.
                for key in GameKeys.allKeys {
                    defaults.removeObject(forKey: key)
                }
                progress = GameProgress()
                devLock.lock()
                devCodeMode = false
                devWipeArmed = false
                deleteArmed = false
                SoundEngine.shared.enabled = true
                vibracion = true
                sensibilidadAlta = false
                SoundEngine.shared.play("click")
                showTitle()
            } else {
                devWipeArmed = true
                SoundEngine.shared.play("warning", volume: 0.6)
                showSettings()
            }
        case "btnBestPrev":
            bestiaryPage = bestiaryPage <= 1 ? 5 : bestiaryPage - 1
            SoundEngine.shared.play("click")
            showBestiary()
        case "btnBestNext":
            bestiaryPage = bestiaryPage >= 5 ? 1 : bestiaryPage + 1
            SoundEngine.shared.play("click")
            showBestiary()
        case "btnSeg0", "btnSeg1", "btnSeg2", "btnSeg3", "btnSeg4":
            mapSegment = Int(name.suffix(1)) ?? 0
            SoundEngine.shared.play("click")
            showMap()
        case "btnPlay":
            SoundEngine.shared.play("click")
            // El mapa abre en el tramo del primer nodo sin liberar.
            let primero = (1...55).first { !progress.isNodeLiberated($0) } ?? 55
            mapSegment = (primero - 1) / 11
            showMap()
        case "btnMina", "btnAgain":
            SoundEngine.shared.play("click")
            setBoardVisible(true)
            startGame()
        case "btnStartLevel":
            SoundEngine.shared.play("click")
            beginCombat()
        case "btnNext":
            SoundEngine.shared.play("click")
            if let n = levelSpec?.number, n > 100 {
                startCombat(level: min(55, n - 100 + 1))
            } else {
                startCombat(level: min(5, (levelSpec?.number ?? 1) + 1))
            }
        case "btnRetry":
            // Reintentar YA: sin pasar otra vez por la intro, con la
            // misma dificultad y el mismo reto diario si los había.
            SoundEngine.shared.play("click")
            if let n = levelSpec?.number, n > 100 {
                startCombat(level: n - 100, hard: combatHard, daily: dailyChallenge)
            } else {
                let level = levelSpec?.number ?? 1
                startCombat(level: level, hard: combatHard, daily: dailyChallenge)
            }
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
                // 0.6.0: en pelea de nodo (diario o loop) el nivel es el
                // nodo, no un jefe: reiniciar pasa por el diario o por el
                // nodo, no por canPlay.
                if let daily = dailyChallenge {
                    startCombat(level: daily.node, hard: combatHard, daily: daily)
                } else if let n = levelSpec?.number, n > 100 {
                    startCombat(level: n - 100, hard: combatHard, daily: nil)
                } else {
                    let level = levelSpec?.number ?? 1
                    startCombat(level: level, hard: combatHard, daily: nil)
                }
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
