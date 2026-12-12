import SpriteKit
import UIKit

// Borikén — pantallas: splash, título, mapa de 5 nodos grandes, intro de
// nivel, pausa, fin de la Mina, animal liberado y derrota.
//
// 0.7.0, MENÚS A PANTALLA COMPLETA (puerta de calidad, INTEGRACION-070
// §0): cada pantalla ocupa la pantalla entera — fondo de la isla de
// noche (`fondo-menu-noche`) + panel grande de piedra tallada con filo
// de oro grueso —, una sola familia de fuente (Avenir Next, ver
// `MenuStyle`), botones grandes de piedra con texto dorado y nada
// solapado en las 4 gravedades. Los paneles pequeños flotantes de la
// 0.6.0 (`makeOverlay` + panel de 326-336 pt sobre el tablero) son EL
// VIEJO y no quedan en ninguna pantalla: si una pantalla se sigue
// viendo así, no pasa la puerta y no se sube.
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

    // MARK: - Medidas del jugador y pantalla completa (0.7.0)

    /// Ancho/alto DEL JUGADOR: en coordenadas del jugador la pantalla
    /// es 390x844 SIEMPRE (en lateral, hudNode/overlay giran: playerW es
    /// size.height y playerH es size.width). Toda pantalla de menú se
    /// coloca desde estos dos números, anclada a `top`/`bot`.
    var playerW: CGFloat { gravity.isVertical ? size.width : size.height }
    var playerH: CGFloat { gravity.isVertical ? size.height : size.width }
    /// 0.7.0, ÁREA SEGURA: los menús viven en coordenadas del jugador
    /// (390x844 SIEMPRE: hudNode y el overlay giran con la gravedad, así
    /// que en lateral playerH sigue siendo 844 y no hay rama lateral).
    /// `top - N` deja N pt bajo el borde seguro superior y `-bot + N`
    /// deja N pt sobre el inferior. En gravedad down la isla tapa los
    /// 62 pt de arriba (el título "CAONA" quedaba debajo de ella); en
    /// up, los 62 de abajo. `topShift`/`botShift` recentran el bloque.
    var menuTop: CGFloat { playerH / 2 - margenSeguro(playerInsets().top) - 8 }
    var menuBottom: CGFloat { -playerH / 2 + margenSeguro(playerInsets().bottom) + 8 }
    var topShift: CGFloat { (playerH / 2 - menuTop) - 52 }
    var botShift: CGFloat { (menuBottom + playerH / 2) - 45 }

    /// El mobiliario del tablero se esconde en título y mapa para que el
    /// arte respire; vuelve en cuanto se juega.
    func setBoardVisible(_ visible: Bool) {
        panelNode?.isHidden = !visible
        frameNode?.isHidden = !visible
        gravityEdge.isHidden = !visible
        for (_, node) in cellNodes { node.isHidden = !visible }
    }

    /// 0.7.0, PANTALLA COMPLETA: fondo a pantalla completa + panel
    /// grande de piedra con filo de oro grueso que cubre casi toda la
    /// pantalla. Es lo que TODAS las pantallas de menú usan; nada flota
    /// pequeño sobre el tablero. El fondo por defecto es la isla de
    /// noche (`fondo-menu-noche`); el TÍTULO conserva su arte propio
    /// (`intro-0.6`, INTEGRACION-070: el asset no se renombra).
    func makeFullScreenMenu(background: String = "fondo-menu-noche") -> SKNode {
        let node = makeOverlay(dim: 0.0)
        let bg = safeSprite(background,
                            fallback: UIColor(red: 0.05, green: 0.06, blue: 0.12, alpha: 1))
        bg.size = CGSize(width: playerW + 4, height: playerH + 4)
        bg.zPosition = -2
        node.addChild(bg)
        let pw = playerW - 2 * MenuStyle.fullPanelMargin
        let ph = playerH - 2 * MenuStyle.fullPanelMargin
        let sombra = SKShapeNode(rectOf: CGSize(width: pw, height: ph), cornerRadius: 22)
        sombra.fillColor = piedraSombra
        sombra.strokeColor = .clear
        sombra.position = CGPoint(x: 0, y: -5)
        sombra.zPosition = -2
        node.addChild(sombra)
        let panel = SKShapeNode(rectOf: CGSize(width: pw, height: ph), cornerRadius: 22)
        panel.fillColor = UIColor(red: 0.08, green: 0.07, blue: 0.15, alpha: 0.97)
        panel.strokeColor = gold
        panel.lineWidth = MenuStyle.goldBorderWidth
        panel.zPosition = -1
        node.addChild(panel)
        let filo = SKShapeNode(rectOf: CGSize(width: max(10, pw - 10),
                                              height: max(10, ph - 10)),
                               cornerRadius: 18)
        filo.fillColor = .clear
        filo.strokeColor = UIColor.white.withAlphaComponent(0.10)
        filo.lineWidth = 1
        filo.zPosition = -1
        node.addChild(filo)
        addFirefliesPlayer(to: node)
        return node
    }

    /// Cucubanos en coordenadas del jugador (la versión de GameScene
    /// usa `size`, que de lado no es el rectángulo del jugador).
    func addFirefliesPlayer(to node: SKNode) {
        for _ in 0..<14 {
            let f = safeSprite("spark", fallback: gold)
            let lado = CGFloat.random(in: 8...20)
            f.size = CGSize(width: lado, height: lado)
            f.blendMode = .add
            f.color = UIColor(red: 0.65, green: 1.0, blue: 0.55, alpha: 1)
            f.colorBlendFactor = 0.7
            f.alpha = 0
            f.position = CGPoint(x: CGFloat.random(in: (-playerW / 2)...(playerW / 2)),
                                 y: CGFloat.random(in: (-playerH / 2)...(playerH / 2)))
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

    /// Panel pequeño de piedra (SOLO dentro de una pantalla completa,
    /// p. ej. el teclado de Desarrollador). Nunca es la pantalla entera.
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

    // MARK: - Checks y arte de nodo grande (0.7.0)

    /// Un check: dorado en Normal/Hard, violeta en Caos; vacío si el
    /// nodo no está completado en esa dificultad (assets check-*).
    func checkSprite(done: Bool, chaos: Bool, size lado: CGFloat) -> SKSpriteNode {
        let name = !done ? "check-vacio" : chaos ? "check-violeta" : "check-dorado"
        let s = safeSprite(name, fallback: done ? gold : UIColor.gray)
        s.size = CGSize(width: lado, height: lado)
        return s
    }

    /// 3 checks pequeños por nodo (Normal, Hard, Caos), en ese orden.
    func checksRow(node n: Int, size lado: CGFloat = 16, gap: CGFloat = 6) -> SKNode {
        let row = SKNode()
        let checks = progress.checksFor(n)
        let estados = [(checks.normal, false), (checks.hard, false), (checks.chaos, true)]
        let total = CGFloat(3) * lado + CGFloat(2) * gap
        for (i, estado) in estados.enumerated() {
            let s = checkSprite(done: estado.0, chaos: estado.1, size: lado)
            s.position = CGPoint(x: -total / 2 + lado / 2 + CGFloat(i) * (lado + gap), y: 0)
            row.addChild(s)
        }
        return row
    }

    /// Nombre del animal de un tramo (nivel 1...5).
    func bossName(level: Int) -> String {
        ["Juey Enredado", "Guabá de las Raíces", "El Culebrón",
         "Múcaro", "Sapo Concho"][max(0, min(4, level - 1))]
    }

    /// 0.7.0, EL BOSS TE MIRA: sin liberar, el animal corrupto en
    /// sombra con los ojos violetas (`boss-mira-*`, el PNG ya trae la
    /// sombra y los ojos); liberado, su versión sana. Sin texto extra.
    func bigNodeImageName(level: Int) -> String {
        if progress.isLiberated(level) {
            return ["juey-sano", "guaba-sana", "culebron-sano",
                    "mucaro-sano", "sapo-sano"][max(0, min(4, level - 1))]
        }
        return ["boss-mira-juey", "boss-mira-guaba", "boss-mira-culebron",
                "boss-mira-mucaro", "boss-mira-sapo"][max(0, min(4, level - 1))]
    }

    /// Medallón circular: la imagen recortada en círculo (el PNG
    /// cuadrado de `boss-mira-*` no deja borde de losa) + anillo de
    /// piedra y oro. `pulse` lo hace brillar y pulsar si es el nodo
    /// disponible.
    func medallion(image name: String, radius r: CGFloat,
                   ringColor: UIColor, lineWidth: CGFloat = 2.5) -> SKNode {
        let node = SKNode()
        let ring = SKShapeNode(circleOfRadius: r)
        ring.fillColor = UIColor(red: 0.07, green: 0.06, blue: 0.14, alpha: 0.90)
        ring.strokeColor = ringColor
        ring.lineWidth = lineWidth
        node.addChild(ring)
        let crop = SKCropNode()
        let mask = SKShapeNode(circleOfRadius: max(4, r - 2))
        mask.fillColor = .white
        mask.strokeColor = .clear
        crop.maskNode = mask
        let img = safeSprite(name, fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        img.size = CGSize(width: max(8, (r - 2) * 2), height: max(8, (r - 2) * 2))
        crop.addChild(img)
        node.addChild(crop)
        return node
    }

    /// El nodo disponible brilla y pulsa (el anillo viejo, en el nodo).
    func pulseNode(_ node: SKNode) {
        node.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.06, duration: 0.7),
            SKAction.scale(to: 1.0, duration: 0.7),
        ])))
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
        let node = makeFullScreenMenu(background: "intro-0.6")
        node.zRotation = 0
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift

        // 0.6.0, INTRO NUEVA: intro-0.6.png viene SIN corazón ni
        // fragmentos (Caona y Kukú mirando El Yunque). El título es el
        // sprite titulo-boriken.png: el label de código de 54 pt se fue,
        // porque los dos títulos a la vez se duplicaban.
        let titulo = safeSprite("titulo-boriken", fallback: gold)
        let tw: CGFloat = 330
        titulo.size = CGSize(width: tw, height: tw * 490.0 / 1245.0)
        titulo.position = CGPoint(x: 0, y: top - 150)
        node.addChild(titulo)

        let version = makeLabel("0.7.0 · 5 niveles · Vankonig Studios", size: 14,
                                color: MenuStyle.titleColor, heavy: false)
        version.position = CGPoint(x: 0, y: titulo.position.y - titulo.size.height / 2 - 26)
        node.addChild(version)
        fragmentRow(into: node, at: CGPoint(x: 0, y: version.position.y - 34), size: 30)
        let fragLabel = makeLabel("Fragmentos  \(progress.liberated.count) de 5", size: 15, color: gold)
        fragLabel.position = CGPoint(x: 0, y: version.position.y - 72)
        node.addChild(fragLabel)

        let press = makeButton(name: "btnPressStart", text: "PRESS START", width: 248, height: 58, fontSize: 25)
        press.position = CGPoint(x: 0, y: -70)
        press.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.45, duration: 0.7),
            SKAction.fadeAlpha(to: 1.0, duration: 0.7),
        ])))
        node.addChild(press)

        let kuku = kukuSprite(size: 66)
        kuku.position = CGPoint(x: -playerW / 2 + 62, y: -bot + 92)
        node.addChild(kuku)
        kuku.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.moveBy(x: 0, y: 10, duration: 0.5),
            SKAction.moveBy(x: 0, y: -10, duration: 0.5),
            SKAction.wait(forDuration: 1.6),
        ])))

        let sombra = safeSprite("quebrantador-sombra", fallback: UIColor.black)
        sombra.size = CGSize(width: 52, height: 77)
        sombra.alpha = 0.5
        sombra.position = CGPoint(x: playerW / 2 - 54, y: -bot + 92)
        node.addChild(sombra)
    }

    // MARK: - Menú principal (0.7.0): 4 botones grandes + Desafío Diario aparte

    /// Reto de hoy, para enseñarlo en la tarjeta del menú.
    func dailyChallengeToday() -> DailyChallenge {
        let cal = Calendar.current
        let now = Date()
        return DailyChallenge.forDate(
            dayOfYear: cal.ordinality(of: .day, in: .year, for: now) ?? 1,
            dayOfMonth: cal.component(.day, from: now))
    }

    /// Tarjeta del Desafío Diario: NO es un quinto botón grande (eso
    /// rompería la rejilla de 4), es una tarjeta aparte debajo, con su
    /// regla y su nodo. Tocar la tarjeta juega el reto (`btnDaily`).
    func dailyCard(reto: DailyChallenge, width w: CGFloat, height h: CGFloat) -> SKNode {
        let node = SKNode()
        node.name = "btnDaily"
        let bg = SKShapeNode(rectOf: CGSize(width: w, height: h), cornerRadius: 16)
        bg.fillColor = HUDPalette.piedraHondo
        bg.strokeColor = gold.withAlphaComponent(0.9)
        bg.lineWidth = 2
        node.addChild(bg)
        let filo = SKShapeNode(rectOf: CGSize(width: w - 7, height: h - 7), cornerRadius: 13)
        filo.fillColor = .clear
        filo.strokeColor = UIColor.white.withAlphaComponent(0.10)
        filo.lineWidth = 1
        node.addChild(filo)
        let titulo = makeLabel("DESAFÍO DIARIO", size: 19, color: gold)
        titulo.position = CGPoint(x: 0, y: h / 2 - 22)
        node.addChild(titulo)
        let abierto = progress.canPlayNode(reto.node)
        let regla = makeLabel("\(reto.ruleText) · Nodo \(reto.node)" + (abierto ? "" : " · bloqueado"),
                              size: 13, color: ink.withAlphaComponent(0.85), heavy: false)
        regla.position = CGPoint(x: 0, y: -h / 2 + 20)
        node.addChild(regla)
        return node
    }

    func showMenu() {
        state = .menu
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-menu-noche")
        let node = makeFullScreenMenu()
        node.zRotation = 0
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let reto = dailyChallengeToday()

        // Cabecera: Caona + fragmentos, en franja, no en tarjeta flotante.
        let caona = safeSprite("caona-retrato", fallback: gemColor(3))
        let nombre = makeLabel("CAONA", size: 24, color: gold, display: true)
        let rol = makeLabel("La que cose el corazón", size: 14,
                            color: ink.withAlphaComponent(0.85), heavy: false)
        let record = UserDefaults.standard.integer(forKey: "record")
        let hint = makeLabel(record > 0
            ? "Récord de la Mina: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts"
            : "Vira el teléfono: la gravedad obedece",
            size: 14, color: ink.withAlphaComponent(0.8), heavy: false)

        // 4 botones grandes: AVENTURA, MODO LIBRE, BESTIARIO, AJUSTES.
        let items: [(String, String)] = [
            ("btnPlay", "AVENTURA"),
            ("btnFree", "MODO LIBRE"),
            ("btnBestiary", "BESTIARIO"),
            ("btnSettings", "AJUSTES"),
        ]
        caona.size = CGSize(width: 92, height: 92)
        caona.position = CGPoint(x: -112, y: top - 80)
        node.addChild(caona)
        nombre.position = CGPoint(x: 16, y: top - 52)
        node.addChild(nombre)
        rol.position = CGPoint(x: 16, y: top - 82)
        node.addChild(rol)
        fragmentRow(into: node, at: CGPoint(x: 16, y: top - 116), size: 28)
        for (i, item) in items.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 260,
                               height: 52, fontSize: 19)
            b.position = CGPoint(x: 0, y: top - 226 - CGFloat(i) * 60)
            node.addChild(b)
        }
        let tarjeta = dailyCard(reto: reto, width: 300, height: 76)
        tarjeta.position = CGPoint(x: 0, y: top - 226 - 3 * 60 - 72)
        node.addChild(tarjeta)
        hint.position = CGPoint(x: 0, y: -bot + 52)
        node.addChild(hint)
        let kuku = kukuSprite(size: 60)
        // Abajo a la izquierda, fuera del camino de los botones.
        kuku.position = CGPoint(x: -playerW / 2 + 56, y: -bot + 120)
        node.addChild(kuku)
    }

    // MARK: - Ajustes / Bestiario / Dificultad (0.7.0, pantalla completa)

    func showSettings() {
        state = .settings
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        if devCodeMode {
            // TECLADO DE DESARROLLADOR: 4 puntos (uno lleno por dígito
            // tecleado) y teclas 0-9. Los dígitos NUNCA se ven: ni aquí,
            // ni en ningún texto visible, ni en el README. El teclado es
            // un panel pequeño DENTRO de la pantalla completa.
            let title = makeLabel("DESARROLLADOR", size: 24, color: gold)
            title.position = CGPoint(x: 0, y: top - 52)
            node.addChild(title)
            for i in 0..<4 {
                let punto = SKShapeNode(circleOfRadius: 9)
                punto.fillColor = i < devLock.buffer.count
                    ? gold : UIColor.black.withAlphaComponent(0.6)
                punto.strokeColor = gold.withAlphaComponent(0.7)
                punto.lineWidth = 1.5
                punto.position = CGPoint(x: CGFloat(i) * 30 - 45, y: top - 92)
                node.addChild(punto)
            }
            let teclas = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "‹"]
            let keyY0 = top - 150
            let keyGap: CGFloat = 52
            for (i, tecla) in teclas.enumerated() {
                let row = i / 3, col = i % 3
                let name = tecla == "C" ? "btnDevClear"
                    : (tecla == "‹" ? "btnDevClose" : "btnDevDigit\(tecla)")
                let b = makeButton(name: name, text: tecla, width: 76, height: 44, fontSize: 20)
                b.position = CGPoint(x: CGFloat(col - 1) * 88, y: keyY0 - CGFloat(row) * keyGap)
                node.addChild(b)
            }
            let nota = makeLabel("Teclea el código para abrir la sección Desarrollador.",
                                 size: 13, color: ink.withAlphaComponent(0.75),
                                 heavy: false, wrapWidth: 300)
            nota.position = CGPoint(x: 0, y: keyY0 - 3 * keyGap - 44)
            node.addChild(nota)
            return
        }
        let title = makeLabel("AJUSTES", size: MenuStyle.displayTitleSize, color: gold)
        title.position = CGPoint(x: 0, y: top - 52)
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
            b.position = CGPoint(x: 0, y: top - 116 - CGFloat(i) * 48)
            node.addChild(b)
        }
        let notaText = devWipeArmed
            ? DeveloperWipe.confirmationText
            : "Borrar quita liberados, Hard, Caos, diario, nodos y sombras. El récord de la Mina se queda."
        let nota = makeLabel(notaText,
                             size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 300)
        nota.position = CGPoint(x: 0, y: -bot + 56)
        node.addChild(nota)
    }

    /// Bestiario de 5, una entrada por página: corrupta a la izquierda
    /// (siempre visible) y sana a la derecha (con candado hasta liberar).
    /// La línea de info real solo existe tras liberar: antes, solo nombre
    /// "???" y corrupta. Abajo, la Piedra del Sol con su línea.
    func showBestiary() {
        state = .bestiary
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let level = bestiaryPage
        let entry = progress.bestiaryEntry(level)
        let abierto = entry != nil
        let imgs = BestiaryEntry.images(for: level)

        let title = makeLabel("BESTIARIO", size: MenuStyle.displayTitleSize, color: gold)
        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)
        let pagina = makeLabel("\(level) / 5", size: 14,
                               color: ink.withAlphaComponent(0.8), heavy: false)
        pagina.position = CGPoint(x: 0, y: top - 92)
        node.addChild(pagina)

        let corrupta = safeSprite(imgs.corrupt,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        let sana = safeSprite(imgs.healthy,
                              fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        let nombre = makeLabel(abierto ? (entry?.name ?? "???") : "???", size: 20, color: gold)
        let fragmento = makeLabel(abierto ? (entry?.fragmentLine ?? "") : "",
                                  size: 14, color: gold, heavy: false)
        let info = makeLabel(abierto ? (entry?.infoLine ?? "") : "Libera al animal para verlo.",
                             size: 14, heavy: false, wrapWidth: 320)
        let truco = makeLabel(abierto ? (entry?.trickLine ?? "") : "",
                              size: 14, color: ink.withAlphaComponent(0.8),
                              heavy: false, wrapWidth: 320)
        let pista = makeLabel(abierto ? (entry?.nextHint ?? "") : "",
                              size: 13, color: HUDPalette.cristal,
                              heavy: false, wrapWidth: 320)
        corrupta.size = CGSize(width: 150, height: 150)
        corrupta.position = CGPoint(x: -82, y: top - 190)
        node.addChild(corrupta)
        sana.size = CGSize(width: 150, height: 150)
        sana.position = CGPoint(x: 82, y: top - 190)
        sana.alpha = abierto ? 1 : 0.25
        node.addChild(sana)
        if !abierto {
            let candado = makeLabel("🔒", size: 30)
            candado.position = sana.position
            node.addChild(candado)
        }
        nombre.position = CGPoint(x: 0, y: top - 292)
        node.addChild(nombre)
        fragmento.position = CGPoint(x: 0, y: top - 322)
        node.addChild(fragmento)
        info.position = CGPoint(x: 0, y: top - 358)
        node.addChild(info)
        truco.position = CGPoint(x: 0, y: top - 396)
        node.addChild(truco)
        pista.position = CGPoint(x: 0, y: top - 430)
        node.addChild(pista)
        // 0.7.0, PIEDRA DEL SOL: la gema grande + su línea, en el
        // Bestiario (y en el tutorial del nodo 1, ver showLevelIntro).
        let sol = safeSprite("gema-sol-grande", fallback: gemColor(3))
        sol.size = CGSize(width: 44, height: 44)
        let solLinea = makeLabel(BestiaryEntry.sunLine, size: 13,
                                 color: gold, heavy: false, wrapWidth: 280)
        sol.position = CGPoint(x: -150, y: top - 480)
        node.addChild(sol)
        solLinea.position = CGPoint(x: 10, y: top - 480)
        node.addChild(solLinea)
        fragmentRow(into: node, at: CGPoint(x: 0, y: top - 540), size: 30)
        let fragLabel = makeLabel("Fragmentos  \(progress.liberated.count) de 5", size: 14,
                                  color: ink.withAlphaComponent(0.8), heavy: false)
        fragLabel.position = CGPoint(x: 0, y: top - 578)
        node.addChild(fragLabel)
        let prev = makeButton(name: "btnBestPrev", text: "‹", width: 64, height: 44, fontSize: 20)
        prev.position = CGPoint(x: -110, y: top - 640)
        node.addChild(prev)
        let back = makeButton(name: "btnMenu", text: "‹ Menú", width: 150, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: top - 640)
        node.addChild(back)
        let next = makeButton(name: "btnBestNext", text: "›", width: 64, height: 44, fontSize: 20)
        next.position = CGPoint(x: 110, y: top - 640)
        node.addChild(next)
    }

    /// Elegir dificultad en el mapa: Normal siempre; Hard solo si ese
    /// nodo ya se completó en Normal; CAOS solo si se completó en Hard
    /// (candado visible + texto claro). Cada botón enseña su check.
    /// Solo "Caos" como texto visible, nunca "Modo Caos".
    func showDifficulty(level: Int) {
        pendingLevel = level
        let isBoss = AdventureLoop.isBossNode(level)
        let seg = AdventureLoop.segmentOf(node: level)
        let titleText = isBoss
            ? (LevelSpec.spec(AdventureLoop.bossLevel(forNode: level))?.enemy ?? "Jefe")
            : "Sombras del Quebrantador"
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift

        let title = makeLabel(titleText, size: 24, color: gold, wrapWidth: playerW - 60)
        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)
        let subtitulo = makeLabel("Nodo \(level) · Tramo \(seg + 1)" + (isBoss ? " · Jefe" : ""),
                                  size: 15, color: ink.withAlphaComponent(0.85), heavy: false)
        subtitulo.position = CGPoint(x: 0, y: top - 88)
        node.addChild(subtitulo)
        let checks = checksRow(node: level, size: 20, gap: 8)
        checks.position = CGPoint(x: 0, y: top - 122)
        node.addChild(checks)

        let dificultades: [(String, String, Difficulty, Bool, Bool)] = [
            ("btnDiffNormal", "NORMAL", .normal, progress.canPlayNode(level, difficulty: .normal),
             progress.checkMark(node: level, difficulty: .normal).done),
            ("btnDiffHard", "HARD", .hard, progress.canPlayNode(level, difficulty: .hard),
             progress.checkMark(node: level, difficulty: .hard).done),
            ("btnDiffChaos", "CAOS", .chaos, progress.canPlayNode(level, difficulty: .chaos),
             progress.checkMark(node: level, difficulty: .chaos).done),
        ]
        for (i, d) in dificultades.enumerated() {
            let y = top - 190 - CGFloat(i) * 64
            let b = makeButton(name: d.0, text: d.3 ? d.1 : "\(d.1) 🔒",
                               width: 300, height: 56, fontSize: 19,
                               accent: d.2 == .chaos ? HUDPalette.cristal : nil,
                               textColor: d.2 == .chaos ? HUDPalette.cristal : nil)
            b.position = CGPoint(x: 0, y: y)
            node.addChild(b)
            if d.4 {
                let check = checkSprite(done: true, chaos: d.2 == .chaos, size: 26)
                check.position = CGPoint(x: 118, y: y + 22)
                node.addChild(check)
            }
        }
        let notaText: String
        if !dificultades[2].3 {
            notaText = "Caos se desbloquea al completar este nodo en Hard."
        } else if !dificultades[1].3 {
            notaText = "Hard se desbloquea al completar este nodo en Normal."
        } else if isBoss {
            notaText = "Caos: más vida, líneas rapidísimas, trucos cada 10–12 s."
        } else {
            notaText = "Caos: más vida, líneas rapidísimas, en grupos de 3 o 4 sombras."
        }
        let nota = makeLabel(notaText, size: 14, color: ink.withAlphaComponent(0.8),
                             heavy: false, wrapWidth: playerW - 80)
        nota.position = CGPoint(x: 0, y: top - 190 - 2 * 64 - 52)
        node.addChild(nota)
        let back = makeButton(name: "btnDiffBack", text: "‹ Mapa", width: 180, height: 44, fontSize: 17)
        back.position = CGPoint(x: 0, y: -bot + 52)
        node.addChild(back)
    }

    // MARK: - Mapa agrupado: 5 nodos grandes (0.7.0)

    /// Un nodo sombra dentro de un tramo expandido: círculo con número
    /// (o candado), sus 3 checks pequeños dentro y pulso si es el nodo
    /// disponible. Revelar NO es desbloquear: el candado se enseña.
    func mapShadowNode(_ n: Int, available: Bool) -> SKNode {
        let node = SKNode()
        node.name = "btnNode\(n)"
        let open = progress.canPlayNode(n)
        let done = progress.isNodeLiberated(n)
        let ring = SKShapeNode(circleOfRadius: 19)
        ring.fillColor = UIColor(red: 0.07, green: 0.06, blue: 0.14, alpha: 0.90)
        ring.strokeColor = done ? gold : (open ? ink.withAlphaComponent(0.85)
                                          : ink.withAlphaComponent(0.30))
        ring.lineWidth = done || open ? 2.5 : 1.5
        node.addChild(ring)
        if open {
            let num = makeLabel("\(n)", size: 12, color: ink.withAlphaComponent(0.9), heavy: false)
            num.position = CGPoint(x: 0, y: 7)
            node.addChild(num)
        } else {
            let lock = makeLabel("🔒", size: 13)
            lock.position = CGPoint(x: 0, y: 3)
            node.addChild(lock)
        }
        let checks = checksRow(node: n, size: 11, gap: 2)
        checks.position = CGPoint(x: 0, y: -9)
        node.addChild(checks)
        if available { pulseNode(node) }
        return node
    }

    /// Aventura en 5 NODOS GRANDES, uno por animal. Tocar un nodo grande
    /// revela sus 10 sombras dentro del tramo; el boss se reta solo con
    /// 10/10; los tramos van en orden. Contador "Sombras liberadas: X/10"
    /// por tramo y X/50 global arriba.
    func showMap() {
        state = .map
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-menu-noche")
        let node = makeFullScreenMenu()
        node.zRotation = 0
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        if expandedSegment == nil {
            expandedSegment = AdventureLoop.segmentOf(node: progress.firstIncompleteNode())
        }

        let home = makeButton(name: "btnHome", text: "‹ Título", width: 96, height: 36, fontSize: 15)
        home.position = CGPoint(x: -playerW / 2 + 60, y: top - 48)
        node.addChild(home)
        let title = makeLabel("AVENTURA", size: 30,
                              color: gold, display: true)
        title.position = CGPoint(x: 0, y: top - 50)
        node.addChild(title)
        let sombras = makeLabel(progress.shadowsFreedText, size: 15, color: gold)
        sombras.position = CGPoint(x: 0, y: top - 86)
        node.addChild(sombras)
        fragmentRow(into: node, at: CGPoint(x: 0, y: top - 116), size: 22)


        // En vertical: 5 filas; la expandida crece y enseña sus sombras.
        var y = top - 140
        for seg in 0..<5 {
            let st = progress.segmentState(seg)
            let level = seg + 1
            let expandido = expandedSegment == seg
            let h: CGFloat = expandido ? 260 : 72
            let cy = y - h / 2
            let fila = SKNode()
            fila.name = "btnBigSeg\(seg)"
            fila.position = CGPoint(x: 0, y: cy)
            node.addChild(fila)
            if expandido {
                let med = medallion(image: bigNodeImageName(level: level), radius: 42,
                                    ringColor: gold)
                med.position = CGPoint(x: 0, y: h / 2 - 43)
                if st.locked { med.alpha = 0.55 }
                fila.addChild(med)
                if st.bossDone {
                    let check = checkSprite(done: true, chaos: false, size: 28)
                    check.position = CGPoint(x: 36, y: h / 2 - 16)
                    fila.addChild(check)
                }
                let nombre = makeLabel(bossName(level: level), size: 20, color: gold)
                nombre.position = CGPoint(x: 0, y: h / 2 - 100)
                fila.addChild(nombre)
                let contador = makeLabel(progress.segmentShadowsText(seg), size: 13,
                                         color: ink.withAlphaComponent(0.85), heavy: false)
                contador.position = CGPoint(x: -70, y: h / 2 - 128)
                fila.addChild(contador)
                let checks = checksRow(node: AdventureLoop.bossNode(inSegment: seg) ?? 11,
                                       size: 16, gap: 6)
                checks.position = CGPoint(x: 75, y: h / 2 - 128)
                fila.addChild(checks)
                for (i, n) in AdventureLoop.spawnNodes(inSegment: seg).enumerated() {
                    let row = i / 5, col = i % 5
                    let s = mapShadowNode(n, available: st.availableNode == n)
                    s.position = CGPoint(x: CGFloat(col - 2) * 44,
                                         y: h / 2 - 162 - CGFloat(row) * 48)
                    fila.addChild(s)
                }
                if st.bossDone {
                    let done = makeLabel("Jefe liberado", size: 14, color: gold)
                    done.position = CGPoint(x: 0, y: -h / 2 + 18)
                    fila.addChild(done)
                } else if st.bossReady {
                    let retar = makeButton(name: "btnBoss\(seg)", text: "RETAR AL JEFE ›",
                                           width: 240, height: 40, fontSize: 16,
                                           accent: HUDPalette.cristal, textColor: HUDPalette.cristal)
                    retar.position = CGPoint(x: 0, y: -h / 2 + 18)
                    fila.addChild(retar)
                    pulseNode(med)
                } else {
                    let espera = makeLabel("El jefe se reta con 10/10 sombras", size: 13,
                                           color: ink.withAlphaComponent(0.75), heavy: false)
                    espera.position = CGPoint(x: 0, y: -h / 2 + 18)
                    fila.addChild(espera)
                }
            } else {
                let med = medallion(image: bigNodeImageName(level: level), radius: 30,
                                    ringColor: st.bossDone ? gold
                                        : (st.locked ? ink.withAlphaComponent(0.3) : gold))
                med.position = CGPoint(x: -140, y: 0)
                if st.locked { med.alpha = 0.55 }
                fila.addChild(med)
                if st.bossDone {
                    let check = checkSprite(done: true, chaos: false, size: 26)
                    check.position = CGPoint(x: -116, y: 24)
                    fila.addChild(check)
                }
                if st.locked {
                    let lock = makeLabel("🔒", size: 20)
                    lock.position = med.position
                    fila.addChild(lock)
                }
                let nombre = makeLabel(bossName(level: level), size: 19, color: gold)
                nombre.position = CGPoint(x: 10, y: 18)
                fila.addChild(nombre)
                let contador = makeLabel(progress.segmentShadowsText(seg), size: 12,
                                         color: ink.withAlphaComponent(0.85), heavy: false)
                contador.position = CGPoint(x: 10, y: -6)
                fila.addChild(contador)
                let checks = checksRow(node: AdventureLoop.bossNode(inSegment: seg) ?? 11,
                                       size: 14, gap: 5)
                checks.position = CGPoint(x: 10, y: -22)
                fila.addChild(checks)
            }
            y -= h + 6
        }
    }

    // MARK: - Intro de nivel (tutorial de dos líneas, sin novela)

    func showLevelIntro(_ spec: LevelSpec, hard: Bool = false) {
        setBoardVisible(true)
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let isSpawn = spec.number > 100
        let nodo = currentNode()
        let caos = combatDifficulty == .chaos

        let place = makeLabel(spec.place, size: 15, color: ink.withAlphaComponent(0.8))
        // 0.7.0: el nombre de los spawns ("Sombras del Quebrantador",
        // 364 pt a 27 pt) no cabe en una línea de 330 pt y se partía en
        // dos, pisando el lugar de arriba. A 23 pt cabe (310 pt).
        let name = makeLabel(spec.enemy, size: isSpawn ? 23 : 27, color: gold,
                             wrapWidth: playerW - 60)
        let portrait = safeSprite(isSpawn ? "sombra-spawn" : spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        let misterio = makeLabel(spec.mysteryLine, size: 19, heavy: false, wrapWidth: 292)
        let numbers = makeLabel(
            isSpawn
                ? "Sombras ×\(combat?.shadowGroup?.hp.count ?? 1) · HP \(spec.enemyHP) · ataca cada \(Int(spec.attackInterval)) s · línea cada \(spec.lineInterval) s"
                : "HP \(spec.enemyHP) · ataca cada \(Int(spec.attackInterval)) s · línea cada \(spec.lineInterval) s",
            size: 13, color: ink.withAlphaComponent(0.75), heavy: false, wrapWidth: 292)
        let start = makeButton(name: "btnStartLevel", text: "A LIBERARLO", width: 260,
                               height: 54, fontSize: 21)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 150, height: 44, fontSize: 16)
        place.position = CGPoint(x: 0, y: top - 64)
        node.addChild(place)
        name.position = CGPoint(x: 0, y: top - 96)
        node.addChild(name)
        portrait.size = CGSize(width: 128, height: 128)
        portrait.position = CGPoint(x: 0, y: top - 192)
        node.addChild(portrait)
        if hard {
            // Sello Hard violeta y legible sobre el retrato.
            let marco = safeSprite("hard-marco", fallback: UIColor(red: 0.5, green: 0.2, blue: 0.8, alpha: 1))
            marco.size = CGSize(width: 150, height: 150)
            marco.position = portrait.position
            node.addChild(marco)
        }
        if caos {
            let marca = safeSprite("caos-marca", fallback: HUDPalette.cristal)
            marca.size = CGSize(width: 60, height: 60)
            marca.position = CGPoint(x: 56, y: top - 136)
            node.addChild(marca)
        }
        let sello = makeLabel(caos ? "CAOS" : (hard ? "HARD" : ""), size: 20,
                              color: HUDPalette.cristal)
        sello.position = CGPoint(x: 0, y: top - 272)
        node.addChild(sello)
        misterio.position = CGPoint(x: 0, y: top - 308)
        node.addChild(misterio)
        if nodo == 1 {
            // Tutorial del primer nodo: la Piedra del Sol, una línea.
            let sol = safeSprite("gema-sol", fallback: gemColor(3))
            sol.size = CGSize(width: 40, height: 40)
            sol.position = CGPoint(x: -120, y: top - 360)
            node.addChild(sol)
            let solLinea = makeLabel(BestiaryEntry.sunLine, size: 13, color: gold,
                                     heavy: false, wrapWidth: 240)
            solLinea.position = CGPoint(x: 20, y: top - 360)
            node.addChild(solLinea)
        }
        numbers.position = CGPoint(x: 0, y: top - (nodo == 1 ? 404 : 352))
        node.addChild(numbers)
        // Caona, pequeña, en la esquina inferior: ella es quien va.
        let caona = safeSprite("caona-retrato", fallback: gemColor(3))
        caona.size = CGSize(width: 44, height: 44)
        caona.position = CGPoint(x: -playerW / 2 + 50, y: -bot + 60)
        node.addChild(caona)
        start.position = CGPoint(x: 0, y: -bot + 140)
        node.addChild(start)
        map.position = CGPoint(x: 0, y: -bot + 82)
        node.addChild(map)
    }

    // MARK: - Pausa

    func showPause() {
        state = .paused
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let title = makeLabel("PAUSA", size: MenuStyle.displayTitleSize, color: gold)
        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)

        let primarios: [(String, String)] = [
            ("btnResume", "Seguir jugando"),
            ("btnRestart", inCombat ? "Reiniciar el nivel" : "Reiniciar"),
            ("btnExit", inCombat ? "Salir al mapa" : "Salir al título"),
        ]
        let secundarios: [(String, String)] = [
            ("btnSens", "Giro: \(sensibilidadAlta ? "Alta" : "Normal")"),
            ("btnSound", "Sonido: \(SoundEngine.shared.enabled ? "Sí" : "No")"),
            ("btnHaptics", "Vibración: \(vibracion ? "Sí" : "No")"),
            ("btnCenter", manualOffset == 0 ? "Sensor centrado" : "Centrar sensor"),
        ]
        for (i, item) in primarios.enumerated() {
            let b = makeButton(name: item.0, text: item.1, width: 260, height: 52, fontSize: 18)
            b.position = CGPoint(x: 0, y: top - 130 - CGFloat(i) * 60)
            node.addChild(b)
        }
        for (i, item) in secundarios.enumerated() {
            let col = i % 2, row = i / 2
            let b = makeButton(name: item.0, text: item.1, width: 160, height: 44, fontSize: 14)
            b.position = CGPoint(x: CGFloat(col == 0 ? -85 : 85),
                                 y: top - 340 - CGFloat(row) * 52)
            node.addChild(b)
        }
        fragmentRow(into: node, at: CGPoint(x: 0, y: -bot + 120), size: 28)
        let fragLabel = makeLabel("Fragmentos  \(progress.liberated.count) de 5", size: 14,
                                  color: ink.withAlphaComponent(0.8), heavy: false)
        fragLabel.position = CGPoint(x: 0, y: -bot + 82)
        node.addChild(fragLabel)
    }

    // MARK: - Fin de la Mina

    func showGameOver(newRecord: Bool) {
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let title = makeLabel("LA MINA NO AGUANTÓ", size: 28, color: gold)
        let pts = scoreFormatter.string(from: NSNumber(value: score)) ?? "\(score)"
        let big = makeLabel("\(pts) pts", size: 40)
        let chain = makeLabel(maxChain > 1 ? "Cadena máxima: x\(maxChain)" : "Sin cadenas esta vez",
                              size: 17, heavy: false)
        let record = UserDefaults.standard.integer(forKey: "record")
        let r = makeLabel(newRecord ? "¡NUEVO RÉCORD!"
            : "Récord: \(scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)") pts",
            size: 17, color: gold)
        let again = makeButton(name: "btnAgain", text: "Otra vez", width: 260, height: 52, fontSize: 20)
        let home = makeButton(name: "btnHome", text: "Título", width: 260, height: 44, fontSize: 17)
        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)
        big.position = CGPoint(x: 0, y: top - 122)
        node.addChild(big)
        chain.position = CGPoint(x: 0, y: top - 172)
        node.addChild(chain)
        r.position = CGPoint(x: 0, y: top - 208)
        node.addChild(r)
        again.position = CGPoint(x: 0, y: top - 300)
        node.addChild(again)
        home.position = CGPoint(x: 0, y: top - 360)
        node.addChild(home)
    }

    // MARK: - Liberado / derrota (0.7.0: "¡Completado!", checks, reintento rápido)

    func showCombatVictory(_ spec: LevelSpec, newFragment: Bool) {
        // 0.7.0: título "¡Completado!" + check GRANDE (dorado, o violeta
        // si la victoria fue en Caos). CERO estrellas. El destino lo
        // manda `victoryDestination`: jefe -> su entrada del Bestiario
        // (liberación automática, sin pantalla de selección); spawn con
        // siguiente -> siguiente nodo.
        let nodo = currentNode()
        let isBoss = AdventureLoop.isBossNode(nodo)
        let dest = progress.victoryDestination(node: nodo)
        victoryNextNode = nil
        victoryBestiaryLevel = nil
        let caos = combatDifficulty == .chaos
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift

        let title = makeLabel(VictoryText.title, size: MenuStyle.displayTitleSize,
                              color: caos ? HUDPalette.cristal : gold)
        let check = checkSprite(done: true, chaos: caos, size: 90)
        let portrait: SKSpriteNode
        if isBoss {
            // Liberación: el cristal violeta se rompe y aparece la
            // versión sana. La imagen `liberacion` es del juey (boss 1);
            // los demás usan su versión sana.
            let level = AdventureLoop.bossLevel(forNode: nodo)
            portrait = safeSprite(level == 1 ? "liberacion"
                : BestiaryEntry.images(for: level).healthy,
                fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        } else {
            portrait = safeSprite("sombra-spawn",
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        }
        portrait.size = CGSize(width: 96, height: 96)
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: 82, height: 82)
        heart.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.10, duration: 0.55),
            SKAction.scale(to: 1.0, duration: 0.55),
        ])))
        let freed = makeLabel(spec.freedLine, size: 16, heavy: false, wrapWidth: 292)
        let frag = makeLabel(
            isBoss
                ? (progress.allLiberated
                    ? "Los cinco fragmentos laten juntos. Borikén respira."
                    : (newFragment ? "Fragmento \(progress.liberated.count) de 5"
                                   : "Ya tenías este fragmento · \(progress.liberated.count) de 5"))
                : "Nodo \(nodo) liberado · \(progress.shadowsFreedText)",
            size: 16, color: gold, wrapWidth: 292)
        let amenaza = makeLabel(isBoss
            ? "En la oscuridad, El Quebrantador ríe. Esto no ha terminado."
            : "El Quebrantador pierde otra sombra. Sigue.",
            size: 13, color: HUDPalette.cristal, heavy: false, wrapWidth: 292)

        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)
        check.position = CGPoint(x: 0, y: top - 128)
        node.addChild(check)
        portrait.position = CGPoint(x: -78, y: top - 232)
        node.addChild(portrait)
        heart.position = CGPoint(x: 78, y: top - 232)
        node.addChild(heart)
        freed.position = CGPoint(x: 0, y: top - 308)
        node.addChild(freed)
        frag.position = CGPoint(x: 0, y: top - 344)
        node.addChild(frag)
        amenaza.position = CGPoint(x: 0, y: top - 380)
        node.addChild(amenaza)
        if newFragment && isBoss {
            let f = safeSprite("fragmento-corazon", fallback: gemColor(3))
            f.size = CGSize(width: 40, height: 45)
            f.position = heart.position
            f.alpha = 0
            node.addChild(f)
            f.run(SKAction.sequence([
                SKAction.fadeIn(withDuration: 0.3),
                SKAction.group([
                    SKAction.move(to: CGPoint(x: 0, y: title.position.y + 30), duration: 0.7),
                    SKAction.scale(to: 0.6, duration: 0.7),
                    SKAction.rotate(byAngle: 1.2, duration: 0.7),
                ]),
                SKAction.fadeOut(withDuration: 0.3),
            ]))
        }
        // Botones según el destino (nunca "Siguiente vereda": los jefes
        // van al Bestiario y los spawns al nodo siguiente, no al jefe).
        var primary: SKNode?
        switch dest {
        case .bestiary(let level):
            victoryBestiaryLevel = level
            primary = makeButton(name: "btnVictoryBestiary", text: "Ver en el Bestiario ›",
                                 width: 260, height: 52, fontSize: 19)
        case .nextNode(let n):
            victoryNextNode = n
            primary = makeButton(name: "btnNext", text: "Siguiente nodo ›",
                                 width: 260, height: 52, fontSize: 19)
        case .map:
            primary = nil
        }
        if let p = primary {
            p.position = CGPoint(x: 0, y: -40)
            node.addChild(p)
        }
        let mapBtn = makeButton(name: "btnMap", text: "Mapa", width: 170, height: 44, fontSize: 15)
        mapBtn.position = CGPoint(x: -95, y: -110)
        node.addChild(mapBtn)
        let again = makeButton(name: "btnRetry", text: "Rejugar el nodo", width: 170, height: 44, fontSize: 15)
        again.position = CGPoint(x: 95, y: -110)
        node.addChild(again)
    }

    func showCombatDefeat(_ spec: LevelSpec) {
        let isBoss = AdventureLoop.isBossNode(currentNode())
        let caos = combatDifficulty == .chaos
        let node = makeFullScreenMenu()
        let top = playerH / 2 - topShift
        let bot = playerH / 2 - botShift
        let title = makeLabel(isBoss ? "EL CRISTAL AGUANTÓ" : "LA SOMBRA AGUANTÓ",
                              size: 26, color: caos ? HUDPalette.cristal : gold)
        let portrait = safeSprite(spec.number > 100 ? "sombra-spawn" : spec.enemyImage,
                                  fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        portrait.size = CGSize(width: 92, height: 92)
        let line = makeLabel(isBoss
            ? "El fragmento sigue en \(spec.place). Respira, acomoda las gemas y vira con intención."
            : "La sombra sigue en el nodo \(currentNode()). Respira, acomoda las gemas y vira con intención.",
            size: 16, heavy: false, wrapWidth: 292)
        let retry = makeButton(name: "btnRetry", text: "OTRA VEZ, YA", width: 260,
                               height: 52, fontSize: 20)
        let map = makeButton(name: "btnMap", text: "Mapa", width: 180, height: 44, fontSize: 17)
        title.position = CGPoint(x: 0, y: top - 52)
        node.addChild(title)
        portrait.position = CGPoint(x: 0, y: top - 150)
        node.addChild(portrait)
        if caos {
            let marca = safeSprite("caos-marca", fallback: HUDPalette.cristal)
            marca.size = CGSize(width: 52, height: 52)
            marca.position = CGPoint(x: 48, y: top - 102)
            node.addChild(marca)
        }
        line.position = CGPoint(x: 0, y: top - 240)
        node.addChild(line)
        retry.position = CGPoint(x: 0, y: top - 320)
        node.addChild(retry)
        map.position = CGPoint(x: 0, y: top - 380)
        node.addChild(map)
        let kuku = kukuSprite(size: 64)
        kuku.position = CGPoint(x: -playerW / 2 + 60, y: -bot + 80)
        node.addChild(kuku)
        let animo = makeLabel("Caona no se rinde.", size: 15,
                              color: ink.withAlphaComponent(0.85), heavy: false)
        animo.position = CGPoint(x: 0, y: -bot + 80)
        node.addChild(animo)
    }

    // MARK: - Botones de menú

    func handleMenuButton(_ name: String) {
        let defaults = UserDefaults.standard
        // 0.7.0, botones por prefijo: nodos del mapa (sombras y jefes),
        // nodos grandes (tramos), botón de retar al jefe y teclado de
        // Desarrollador (el switch de abajo no los cubre).
        if name.hasPrefix("btnNode"), let n = Int(name.dropFirst(7)) {
            if progress.canPlayNode(n) {
                SoundEngine.shared.play("click")
                showDifficulty(level: n)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText(AdventureLoop.isBossNode(n)
                    ? "Completa las 10 sombras primero"
                    : "Libera primero el nodo anterior",
                    at: boardCenter, size: 17, color: ink)
            }
            return
        }
        if name.hasPrefix("btnBigSeg"), let seg = Int(name.dropFirst(9)) {
            if !progress.isSegmentOpen(seg, difficulty: .normal) {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Libera al animal anterior primero",
                             at: boardCenter, size: 17, color: ink)
            } else {
                SoundEngine.shared.play("click")
                expandedSegment = expandedSegment == seg ? nil : seg
                showMap()
            }
            return
        }
        if name.hasPrefix("btnBoss"), let seg = Int(name.dropFirst(7)) {
            guard let boss = AdventureLoop.bossNode(inSegment: seg) else { return }
            if progress.canChallengeBoss(level: seg + 1, difficulty: .normal) {
                SoundEngine.shared.play("click")
                showDifficulty(level: boss)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Completa las 10 sombras primero",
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
            let reto = dailyChallengeToday()
            // 0.7.0: el reto de hoy es un SPAWN (nodo), no un jefe. Si
            // el nodo está bloqueado no se juega a escondidas ni se salta
            // la progresión; se dice y ya.
            if progress.canPlayNode(reto.node) {
                SoundEngine.shared.play("click")
                startCombat(level: reto.node, difficulty: .normal, daily: reto)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("El reto de hoy es el nodo \(reto.node): libéralo primero en Aventura",
                             at: boardCenter, size: 16, color: ink)
            }
        case "btnDiffNormal":
            SoundEngine.shared.play("click")
            startCombat(level: pendingLevel, difficulty: .normal)
        case "btnDiffHard":
            if progress.canPlayNode(pendingLevel, difficulty: .hard) {
                SoundEngine.shared.play("click")
                startCombat(level: pendingLevel, difficulty: .hard)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Completa el Normal primero",
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnDiffChaos":
            if progress.canPlayNode(pendingLevel, difficulty: .chaos) {
                SoundEngine.shared.play("click")
                startCombat(level: pendingLevel, difficulty: .chaos)
            } else {
                SoundEngine.shared.play("denied")
                haptic(.rigid)
                floatingText("Completa el Hard primero",
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnDiffBack":
            SoundEngine.shared.play("click")
            showMap()
        case "btnDelete":
            if deleteArmed {
                // Segundo toque: borra progreso de Borikén (no el récord
                // de la Mina) y vuelve al menú con todo a cero.
                // 0.7.0: el borrado NORMAL también quita nodos y sombras
                // (GameKeys.normalWipeKeys, 9 claves). El récord de la
                // Mina SE QUEDA, como siempre; el borrado TOTAL es solo
                // de Desarrollador.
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
                // Segundo toque: BORRAR TODO (15 claves, incluido el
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
        case "btnPlay":
            SoundEngine.shared.play("click")
            // El mapa abre en el tramo del primer nodo sin liberar.
            expandedSegment = AdventureLoop.segmentOf(node: progress.firstIncompleteNode())
            showMap()
        case "btnMina", "btnAgain":
            SoundEngine.shared.play("click")
            setBoardVisible(true)
            startGame()
        case "btnStartLevel":
            SoundEngine.shared.play("click")
            beginCombat()
        case "btnNext":
            // 0.7.0: "Siguiente nodo ›" abre el SELECTOR de ese nodo
            // (el jugador elige Normal/Hard/Caos), no una pelea directa.
            SoundEngine.shared.play("click")
            if let n = victoryNextNode {
                victoryNextNode = nil
                showDifficulty(level: n)
            }
        case "btnVictoryBestiary":
            // 0.7.0, LIBERACIÓN AUTOMÁTICA: directo a su entrada del
            // Bestiario (sin pantalla de selección: no existe).
            SoundEngine.shared.play("click")
            if let level = victoryBestiaryLevel {
                bestiaryPage = level
            }
            showBestiary()
        case "btnRetry":
            // 0.7.0, REINTENTO RÁPIDO: sin pasar otra vez por la intro
            // ni por el mapa, con la misma dificultad y el mismo reto
            // diario si los había (lo guardó `startCombat`).
            SoundEngine.shared.play("click")
            if let ctx = retryContext {
                startCombat(level: ctx.node, difficulty: ctx.difficulty,
                            daily: ctx.isDaily ? dailyChallenge : nil)
                beginCombat()
            } else if let n = levelSpec?.number, n > 100 {
                startCombat(level: n - 100, difficulty: combatDifficulty, daily: dailyChallenge)
                beginCombat()
            } else {
                let level = levelSpec?.number ?? 1
                let node = AdventureLoop.bossNode(forLevel: level) ?? level
                startCombat(level: node, difficulty: combatDifficulty, daily: dailyChallenge)
                beginCombat()
            }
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
                // 0.7.0: mismo reintento rápido que en derrota.
                if let ctx = retryContext {
                    startCombat(level: ctx.node, difficulty: ctx.difficulty,
                                daily: ctx.isDaily ? dailyChallenge : nil)
                    beginCombat()
                } else if let daily = dailyChallenge {
                    startCombat(level: daily.node, difficulty: .normal, daily: daily)
                    beginCombat()
                } else if let n = levelSpec?.number, n > 100 {
                    startCombat(level: n - 100, difficulty: combatDifficulty, daily: nil)
                    beginCombat()
                } else {
                    let level = levelSpec?.number ?? 1
                    let node = AdventureLoop.bossNode(forLevel: level) ?? level
                    startCombat(level: node, difficulty: combatDifficulty, daily: nil)
                    beginCombat()
                }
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
