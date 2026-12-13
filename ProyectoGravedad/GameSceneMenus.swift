import SpriteKit
import UIKit

// Borikén — pantallas: splash, título, mapa de 5 nodos grandes, intro de
// nivel, pausa, fin de la Mina, animal liberado y derrota.
//
// 0.8.7 (build 19), feedback de William: victoria limpia (solo
// lo esencial centrado dentro del recuadro; fuera línea de
// liberación, contador de nodo/sombras y amenaza violeta, y el
// relleno «Sin cadenas» del fin de la Mina), pareja Mapa/Rejugar
// en piedra monumental como «Siguiente nodo» y pausa iluminada
// y centrada en su espacio HUD. Se conserva todo lo de la
// 0.8.6: título «Sombras»/«Shadows», opciones oscuras sin
// candado con filo en su color y pausa sin círculo. La 0.9.0
// sigue guardada: nada de ella va aquí.
//
// 0.8.5 (build 17), feedback de William tras la 0.8.4 (foto del
// mapa Adventure): título ADVENTURE/AVENTURA más abajo y centrado
// dentro del recuadro (MapLayout085, y=192), FUERA las bolitas/
// checks del mapa (se ven solo al escoger el nivel, en la
// pantalla de dificultad) y número/candado de cada tableta
// centrado. Se conserva todo lo de la 0.8.4: sin sombra negra,
// menú principal sin iconitos ni candado, Daily bloqueado más
// oscuro, mapa sin textos de sombras. La 0.9.0 grande queda
// guardada hasta que William la lance: nada de ella va aquí.
//
// 0.8.3 (build 15), feedback de William tras la 0.8.2 (foto del
// mapa Adventure): mapa re-maquetado (MapLayout083) con el título
// AVENTURA/ADVENTURE centrado DENTRO del marco, UN solo contador
// amarillo X/50, sin contadores blancos por animal, nodos de
// selección como tabletas de piedra 46x40 (fuera los circulitos
// negros), checks/candados sin montarse sobre nombres, la fila de
// Sapo Concho dentro del recuadro y botón Back/Atrás abajo;
// Back/Atrás (tx(.back)) en todos los menús secundarios; splash
// del sol con el brillo SOLO sobre el disco (el nombre queda
// quieto). Sugerencias aprobadas por William: iconitos de piedra
// en el menú principal, golpe sordo `locked-stone` al tocar algo
// bloqueado en el mapa y boss que despierta con resplandor
// violeta a 10/10. Progreso e idioma se conservan: NO hay
// reseteo nuevo.
//
// 0.8.2 (build 14), feedback de William con fotos de Bestiary y
// Settings: TODOS los menús centralizados con el título DENTRO del
// marco interior tallado (layouts 082 de MenuLogic, contrato en
// tools/INTEGRACION-082.md), fuera el título del menú principal,
// fuera la nota inferior de Ajustes y UN solo borrado (el de
// Desarrollador, confirmación corta dentro del botón), botón de
// volver como los demás (textura en estrechos con texto corto y
// losa dibujada marrón monumental, nunca la azul vieja) y splash
// del sol dorado con un brillo que lo cruza (sin Kukú en el
// splash; Kukú sigue en el juego). Progreso e idioma se conservan:
// NO hay reseteo nuevo.
//
// 0.8.1 (build 13), limpieza del feedback de William sobre la
// 0.8.0: fuera TODO detalle del menú viejo (flechas ‹ › oscuras del
// Bestiario -> medallones `flecha-piedra-*`, emoji 🔒 -> candado
// piedra+oro dibujado, fragmentos/piedritas y descripción del
// Desafío Diario fuera del menú principal, pausa re-maquetada con
// texto legible de verdad), hit box completo en el componente común
// de botón y splash nuevo de Kukú (fuera el corazón cayendo).
// Progreso e idioma de la 0.8.0 se conservan: NO hay reseteo nuevo.
//
// 0.8.0, MENÚ A PIEDRA MONUMENTAL en TODAS las pantallas (principal,
// Ajustes, Aventura/mapa, selección de nivel/dificultad, pausa,
// victoria, derrota, Bestiario y selector de idioma): panel
// `panel-piedra` tallado con oro, botones losa `boton-piedra`,
// letras doradas grabadas (ver `MenuStyle`). SIN coquí, SIN retrato
// y SIN info de Caona en los menús: Caona vive en el HUD de combate.
// El panel sigue CONTENIDO como pidió William en la 0.7.1 (nada de
// tapar la pantalla): máximo 85% del ancho y 70% del alto del
// jugador (`makeContainedMenu`), escena visible alrededor por los
// cuatro lados y nada solapado en las 4 gravedades. La intro no
// lleva panel: su arte se ve completo. Todos los textos salen de
// `tx(...)`/`L10n` en el idioma elegido; checks verdes (Caos verde
// con filo violeta); marcos elementales en nodos grandes, Bestiario,
// combate y victoria.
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

    // MARK: - Medidas del jugador y panel contenido (0.7.1)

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

    /// 0.7.1, PANEL CONTENIDO: panel de piedra centrado, máximo 85%
    /// del ancho y 70% del alto del jugador, sobre la escena tal cual
    /// está (sin sprite de fondo que la tape: el fondo de la escena ya
    /// es la isla de noche en menú/mapa, y el tablero en pausa/
    /// victoria/derrota/intro de nivel). `dim` oscurece un poco la
    /// escena para que el panel se lea; la escena se sigue viendo
    /// alrededor por los cuatro lados. Cada pantalla pide su
    /// `panelHeight` y coloca su contenido dentro de ±panelHeight/2.
    /// En 390x844 el techo es 331,5 x 590,8 pt: quedan ~29 pt de
    /// escena a cada lado y ~127 arriba/abajo, lejos de la isla
    /// dinámica. De lado el overlay gira con la gravedad, así que las
    /// fracciones son las mismas en coordenadas del jugador.
    func makeContainedMenu(panelHeight: CGFloat, dim: CGFloat = 0.35) -> SKNode {
        // Menú A: ningún menú enseña a Caona del HUD (ni coquí).
        setCaonaHUDVisible(false)
        let node = makeOverlay(dim: dim)
        // Gravedad lateral (pausa/victoria/derrota de lado): un panel
        // vertical de 331x590 girado 90° no cabe en la pantalla
        // vertical del aparato sin encoger los botones a ~29 pt. El
        // panel va derecho del aparato (como menú/mapa/idioma) y el
        // HUD de combate sigue lateral; con gravedad hacia arriba el
        // panel sí gira con el jugador, que ahí cabe entero.
        let lateral = !gravity.isVertical
        if lateral { node.zRotation = 0 }
        let anchoBase = lateral ? size.width : playerW
        let altoBase = lateral ? size.height : playerH
        let pw = max(120, min(anchoBase * MenuStyle.panelWidthFraction,
                              MenuStyle.panelMaxWidth))
        // El marco tallado se come ~52 pt arriba/abajo: el panel visual
        // crece 80 pt sobre el alto de contenido pedido, sin pasar del
        // techo del 70%. El contenido se coloca dentro de ±ph/2
        // dejando el marco libre (ancho útil ±124 en 390).
        let ph = max(120, min(panelHeight + 80,
                              altoBase * MenuStyle.panelHeightFraction))
        // 0.8.4: sin placa/sombra negra detrás del panel; se ve la
        // escena y el panel de piedra limpios (MenuShadow084).
        if safeTexture(MenuStyle.panelTexture) != nil {
            let panel = safeSprite(MenuStyle.panelTexture, fallback: piedra)
            panel.size = CGSize(width: pw, height: ph)
            panel.centerRect = MenuStyle.panelCenterRect
            panel.zPosition = -1
            node.addChild(panel)
        } else {
            // Respaldo sin arte: losa dibujada, nunca un hueco ni crash.
            let panel = SKShapeNode(rectOf: CGSize(width: pw, height: ph), cornerRadius: 22)
            panel.fillColor = UIColor(red: 43 / 255, green: 35 / 255,
                                      blue: 28 / 255, alpha: 0.97)
            panel.strokeColor = gold
            panel.lineWidth = MenuStyle.goldBorderWidth
            panel.zPosition = -1
            node.addChild(panel)
        }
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

    /// Panel pequeño de piedra monumental (solo dentro de un panel
    /// contenido, si alguna pantalla lo necesita). Nunca es la
    /// pantalla entera, y nunca pasa del techo contenido de MenuStyle.
    func makeMenuPanel(width: CGFloat, height: CGFloat) -> SKNode {
        let width = max(40, min(width, playerW * MenuStyle.panelWidthFraction))
        let height = max(40, min(height, playerH * MenuStyle.panelHeightFraction))
        let node = SKNode()
        if safeTexture(MenuStyle.panelTexture) != nil {
            let panel = safeSprite(MenuStyle.panelTexture, fallback: piedra)
            panel.size = CGSize(width: width, height: height)
            panel.centerRect = MenuStyle.panelCenterRect
            node.addChild(panel)
        } else {
            let panel = SKShapeNode(rectOf: CGSize(width: width, height: height),
                                    cornerRadius: 22)
            panel.fillColor = UIColor(red: 43 / 255, green: 35 / 255,
                                      blue: 28 / 255, alpha: 0.97)
            panel.strokeColor = gold.withAlphaComponent(0.8)
            panel.lineWidth = 2
            node.addChild(panel)
        }
        return node
    }

    // MARK: - Checks y arte de nodo grande (0.7.0)

    /// Un check 0.8.0: VERDE en Normal/Hard, verde con filo violeta
    /// en Caos (arte check-caos), surco vacío si no está completado.
    /// Sin estrellas y sin check dorado en ninguna pantalla.
    func checkSprite(done: Bool, chaos: Bool, size lado: CGFloat) -> SKSpriteNode {
        let dificultad: Difficulty = chaos ? .chaos : .normal
        let name = CheckStyle.assetName(done: done, difficulty: dificultad)
        let rgb = CheckStyle.tintRGB(done: done, difficulty: dificultad)
        let s = safeSprite(name, fallback: UIColor(red: CGFloat(rgb.r),
                                                   green: CGFloat(rgb.g),
                                                   blue: CGFloat(rgb.b), alpha: 1))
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

    /// Nombre del animal de un tramo, en el idioma elegido.
    func bossName(level: Int) -> String {
        LevelSpec.bossName(level: level, in: language)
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

    /// Marco elemental de cada animal (0.8.0): piedras el juey,
    /// raíces la guabá, ramas el culebrón, noche/plumas el múcaro,
    /// lodo/hojas el sapo.
    func frameImageName(level: Int) -> String {
        ["marco-juey", "marco-guaba", "marco-culebron",
         "marco-mucaro", "marco-sapo"][max(0, min(4, level - 1))]
    }

    /// Retrato con marco elemental, composición de concepts/0.8.0:
    /// retrato circular de diámetro D debajo y marco de
    /// 1,694D x 1,506D encima (apertura Ø0,882D: el borde del
    /// retrato queda bajo el filo de oro interior, el animal no se
    /// tapa). El nodo mide lo que el marco: quien coloca reserva
    /// ese sitio (nodo grande del mapa D=52 -> marco 88x78; cerrado
    /// D=30 -> 51x45 en fila de 50; Bestiario D=80 -> 135x121).
    func framedPortrait(image name: String, level: Int,
                        portraitD d: CGFloat, alpha: CGFloat = 1) -> SKNode {
        let node = SKNode()
        let ring = SKShapeNode(circleOfRadius: d / 2)
        ring.fillColor = UIColor(red: 0.10, green: 0.08, blue: 0.06, alpha: 0.90)
        ring.strokeColor = gold.withAlphaComponent(0.55)
        ring.lineWidth = 1.5
        node.addChild(ring)
        let crop = SKCropNode()
        let mask = SKShapeNode(circleOfRadius: max(4, d / 2 - 1))
        mask.fillColor = .white
        mask.strokeColor = .clear
        crop.maskNode = mask
        let img = safeSprite(name, fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        img.size = CGSize(width: d, height: d)
        crop.addChild(img)
        node.addChild(crop)
        if safeTexture(frameImageName(level: level)) != nil {
            let marco = safeSprite(frameImageName(level: level), fallback: gold)
            marco.size = CGSize(width: d * 1.694, height: d * 1.506)
            marco.zPosition = 2
            node.addChild(marco)
        }
        node.alpha = alpha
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

    // 0.8.2, SPLASH DEL SOL DORADO (William lo escogió; fuera el
    // splash anterior): fondo `splash-sol` a pantalla completa (el
    // nombre VANKONIG STUDIOS va pintado en el arte: sin etiquetas
    // encima) y UNA pasada de brillo — banda de luz inclinada que
    // cruza el disco del sol de izquierda a derecha, recortada al
    // disco (SKCropNode) para que la luz solo viva sobre el oro,
    // no sobre el fondo negro. 0.8.3 (añadido de William): fuera
    // la banda que cruzaba el nombre; el nombre queda quieto y el
    // brillo vive SOLO sobre el sol (SplashSol.shineOnName =
    // false). Sin personaje y en silencio: ningún sonido en el
    // splash. Toque en cualquier momento salta (touchesBegan,
    // estado .splash). Línea de tiempo y medidas en SplashSol
    // (CombatLogic) y en el README de arte concepts/0.8.2: disco
    // centro (0.503, 0.430 desde arriba), radio 0.178 del ancho.
    func showSplash() {
        state = .splash
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        setBoardVisible(false)
        // Si el arte del sol no estuviera en el bundle, el fondo
        // viejo de Vankonig sin brillo antes que un hueco o un crash
        // (setBackground no rompe).
        let haySol = safeTexture("splash-sol") != nil
        setBackground(haySol ? "splash-sol" : "splash-vankonig")
        let node = makeOverlay(dim: 0.0)
        node.zRotation = 0
        // El fundido de entrada del overlay (0.18 s) pelearía con el
        // velo del splash: aquí mandan los tiempos de SplashSol.
        node.removeAction(forKey: "entrada")
        node.alpha = 1
        if haySol {
            // Medidas en puntos de pantalla (el fondo llena la
            // pantalla; en vertical es el mismo 390x844 del jugador).
            let lay = SplashSol.layout(playerW: Double(size.width),
                                       playerH: Double(size.height))
            // UNA banda (0.8.3): solo sobre el disco, a alfa pico
            // 0.55 recortada al círculo, para que la luz viva
            // sobre el oro y no se vea el borde de un rectángulo
            // sobre el fondo negro. El nombre no lleva banda.
            func bandaBrillo(mascara: SKNode, centroY: CGFloat,
                             alto: CGFloat, pico: CGFloat) {
                let recorte = SKCropNode()
                recorte.maskNode = mascara
                recorte.zPosition = 5
                node.addChild(recorte)
                // Degradado horizontal cálido (transparente -> oro
                // claro -> transparente), inclinada -18 grados.
                let banda = SKSpriteNode(texture: splashShineTexture())
                banda.size = CGSize(width: CGFloat(lay.shineWidth),
                                    height: alto)
                banda.position = CGPoint(x: CGFloat(lay.shineFromX),
                                         y: centroY)
                banda.zRotation = CGFloat(SplashSol.shineAngleDegrees)
                    * .pi / 180
                // Blend alfa normal (no aditivo): sobre el oro ya
                // brillante, sumar quemaría el centro a blanco; a
                // pico 0.55 la banda aclara sin exagerar.
                banda.blendMode = .alpha
                banda.alpha = 0
                recorte.addChild(banda)
                // Una pasada: entra por la izquierda, sale por la
                // derecha, alfa pico a mitad de camino.
                let mitad = SplashSol.shineDurationSeconds / 2
                let cruza = SKAction.moveTo(
                    x: CGFloat(lay.shineToX),
                    duration: SplashSol.shineDurationSeconds)
                cruza.timingMode = .linear
                let alfa = SKAction.sequence([
                    SKAction.fadeAlpha(to: pico, duration: mitad),
                    SKAction.fadeAlpha(to: 0, duration: mitad),
                ])
                alfa.timingMode = .easeInEaseOut
                banda.run(SKAction.sequence([
                    SKAction.wait(forDuration: SplashSol.shineStartSeconds),
                    SKAction.group([cruza, alfa]),
                ]))
            }
            let disco = SKShapeNode(circleOfRadius: CGFloat(lay.sunDiscRadius))
            disco.fillColor = .white
            disco.strokeColor = .clear
            disco.position = CGPoint(x: lay.sunCenterX, y: lay.sunCenterY)
            bandaBrillo(mascara: disco,
                        centroY: CGFloat(lay.sunCenterY),
                        alto: CGFloat(lay.sunDiscRadius) * 2 + 90,
                        pico: CGFloat(SplashSol.shinePeakAlpha))
        }
        // Velo negro del fade in/out: el fondo es de la escena y lo
        // reutiliza la pantalla siguiente, así que el fundido vive
        // en el overlay (si se salta tocando, el velo muere con él).
        let velo = SKSpriteNode(color: .black,
                                size: CGSize(width: 1600, height: 1600))
        velo.zPosition = 10
        node.addChild(velo)
        velo.run(SKAction.sequence([
            SKAction.fadeOut(withDuration: SplashSol.fadeInSeconds),
            SKAction.wait(forDuration: SplashSol.fadeOutStartSeconds
                          - SplashSol.fadeInSeconds),
            SKAction.fadeIn(withDuration: SplashSol.fadeOutSeconds),
        ]))
        run(SKAction.sequence([
            SKAction.wait(forDuration: SplashSol.totalSeconds),
            SKAction.run { [weak self] in
                guard let self = self, self.state == .splash else { return }
                // Primera apertura: selector de idioma antes del título.
                if LanguageStore.needsChoice() { self.showLanguage() }
                else { self.showTitle() }
            }]))
    }

    /// Degradado de la banda de brillo del splash: oro claro en el
    /// centro, transparente en los bordes (perfil suave, sin filo).
    func splashShineTexture() -> SKTexture {
        let renderer = UIGraphicsImageRenderer(
            size: CGSize(width: 128, height: 16))
        let imagen = renderer.image { ctx in
            let colores = [
                UIColor(red: 1, green: 0.86, blue: 0.55, alpha: 0).cgColor,
                UIColor(red: 1, green: 0.88, blue: 0.58, alpha: 0.45).cgColor,
                UIColor(red: 1, green: 0.92, blue: 0.68, alpha: 1).cgColor,
                UIColor(red: 1, green: 0.88, blue: 0.58, alpha: 0.45).cgColor,
                UIColor(red: 1, green: 0.86, blue: 0.55, alpha: 0).cgColor,
            ] as CFArray
            if let degradado = CGGradient(
                colorsSpace: CGColorSpaceCreateDeviceRGB(),
                colors: colores, locations: [0, 0.25, 0.5, 0.75, 1]) {
                ctx.cgContext.drawLinearGradient(
                    degradado, start: CGPoint(x: 0, y: 8),
                    end: CGPoint(x: 128, y: 8), options: [])
            }
        }
        return SKTexture(image: imagen)
    }

    /// Selector de idioma de la primera apertura (0.8.0): panel
    /// contenido menú A sobre la isla de noche, título bilingüe fijo
    /// y dos losas grandes, cada idioma en su propio nombre. Sin
    /// botón de volver: hay que elegir. No tapa la intro entera
    /// (panel máx. 85% x 70% como todo menú A) y al elegir va al
    /// título ya en ese idioma. Después se cambia en Ajustes.
    func showLanguage() {
        state = .language
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-menu-noche")
        // 0.8.2: bloque centralizado dentro del marco interior
        // (LanguageLayout082, panel 340, interior ±146).
        let node = makeContainedMenu(
            panelHeight: CGFloat(LanguageLayout082.panelContentHeight),
            dim: 0.0)
        node.zRotation = 0
        let tituloES = makeLabel(
            L10n.t(.chooseLanguage, .es),
            size: CGFloat(LanguageLayout082.titleFontSize),
            color: gold, display: true)
        tituloES.position = CGPoint(x: 0, y: CGFloat(LanguageLayout082.titleEsY))
        node.addChild(tituloES)
        let tituloEN = makeLabel(
            L10n.t(.chooseLanguage, .en),
            size: CGFloat(LanguageLayout082.titleFontSize),
            color: gold, display: true)
        tituloEN.position = CGPoint(x: 0, y: CGFloat(LanguageLayout082.titleEnY))
        node.addChild(tituloEN)
        let es = makeButton(
            name: "btnLangES", text: tx(.languageSpanish),
            width: CGFloat(LanguageLayout082.buttonWidth),
            height: CGFloat(LanguageLayout082.buttonHeight),
            fontSize: CGFloat(LanguageLayout082.buttonFontSize),
            active: true)
        es.position = CGPoint(x: 0, y: CGFloat(LanguageLayout082.buttonY(index: 0)))
        node.addChild(es)
        let en = makeButton(
            name: "btnLangEN", text: tx(.languageEnglish),
            width: CGFloat(LanguageLayout082.buttonWidth),
            height: CGFloat(LanguageLayout082.buttonHeight),
            fontSize: CGFloat(LanguageLayout082.buttonFontSize))
        en.position = CGPoint(x: 0, y: CGFloat(LanguageLayout082.buttonY(index: 1)))
        node.addChild(en)
        // 0.8.1: sin fila de fragmentos/piedritas en los menús.
    }

    func showTitle() {
        state = .title
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        SoundEngine.shared.startAmbience()
        SoundEngine.shared.play("coqui", volume: 0.45)   // un coquí, bajito
        // 0.7.2, INTRO NUEVA (William): intro-0.7.2.png es la mina
        // oscura con las gemas flotando y el título BORIKÉN: El
        // Corazón Roto YA PINTADO en el arte, a pantalla completa
        // (aspect fill en `fitBackground`, recorte centrado en el
        // asset: el título no se corta). La intro es SOLO esa imagen:
        // sin panel, sin título en fuente ni sprite encima, sin fila
        // de fragmentos ni piedritas, sin Kukú ni sombra flotando.
        // Encima van solo dos cosas: PRESS START discreto en el
        // tercio inferior, sobre las escaleras de la mina (la gema
        // amatista pintada queda por encima del botón y el título
        // pintado ni se toca), y la versión en una esquinita pequeña
        // abajo. Tocar en cualquier parte de la intro lleva al menú
        // (touchesBegan, estado .title), además del botón.
        setBackground("intro-0.7.2")
        let node = makeOverlay(dim: 0.0)
        node.zRotation = 0

        // PRESS START localizado (0.8.0): TOCA PARA EMPEZAR / TAP TO
        // START, losa ensanchada a 300 para que quepa en español.
        let press = makeButton(name: "btnPressStart", text: tx(.pressStart),
                               width: 300, height: 56, fontSize: 22, active: true)
        press.position = CGPoint(x: 0, y: -playerH * 0.345)
        press.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.55, duration: 0.7),
            SKAction.fadeAlpha(to: 1.0, duration: 0.7),
        ])))
        node.addChild(press)

        let versionText = Bundle.main.object(
            forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "0.8.8"
        let version = makeLabel(versionText, size: 12,
                                color: MenuStyle.titleColor, heavy: false)
        version.alpha = 0.8
        version.position = CGPoint(x: playerW / 2 - 32, y: -playerH / 2 + 24)
        node.addChild(version)
    }

    // MARK: - Menú principal (0.8.4): 5 botones limpios, sin iconos

    /// Reto de hoy (el botón del menú no lleva descripción, 0.8.1).
    func dailyChallengeToday() -> DailyChallenge {
        let cal = Calendar.current
        let now = Date()
        return DailyChallenge.forDate(
            dayOfYear: cal.ordinality(of: .day, in: .year, for: now) ?? 1,
            dayOfMonth: cal.component(.day, from: now))
    }

    func showMenu() {
        state = .menu
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-menu-noche")
        // 0.8.4 (fotos de William): SIN título, SIN iconitos y SIN
        // candado en el menú principal — los iconitos de la 0.8.3
        // no le gustaron en pantalla. Cinco botones de piedra
        // limpios, texto centrado (124/62/0/-62/-124), sin
        // descripción y sin fragmentos/piedritas. Si el Desafío
        // Diario aún no se desbloqueó, su botón se ve MÁS OSCURO
        // (alfa MainMenuLayout084.dailyLockedAlpha) en vez de
        // candado; al tocarlo, golpe sordo de piedra sin entrar.
        let node = makeContainedMenu(
            panelHeight: CGFloat(MainMenuLayout082.panelContentHeight),
            dim: 0.0)
        node.zRotation = 0
        let reto = dailyChallengeToday()
        let items: [(String, L10nKey, Bool)] = [
            ("btnPlay", .adventure, true),
            ("btnFree", .freeMode, false),
            ("btnBestiary", .bestiary, false),
            ("btnDaily", .dailyChallenge, false),
            ("btnSettings", .settings, false),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(
                name: item.0, text: tx(item.1),
                width: CGFloat(MainMenuLayout082.buttonWidth),
                height: CGFloat(MainMenuLayout082.buttonHeight),
                fontSize: CGFloat(MainMenuLayout082.buttonFontSize),
                active: item.2)
            b.position = CGPoint(
                x: 0, y: CGFloat(MainMenuLayout082.buttonY(index: i)))
            if item.0 == "btnDaily", !progress.canPlayNode(reto.node) {
                b.alpha = CGFloat(MainMenuLayout084.dailyLockedAlpha)
            }
            node.addChild(b)
        }
        // Récord de la Mina Libre, solo si existe: una línea discreta
        // en su hueco reservado, SIN mover los botones (con récord o
        // sin él, el bloque queda igual de centrado).
        let record = UserDefaults.standard.integer(forKey: "record")
        if record > 0 {
            let linea = makeLabel(
                tx(.minaRecord, [scoreFormatter.string(
                    from: NSNumber(value: record)) ?? "\(record)"]),
                size: CGFloat(MainMenuLayout082.recordFontSize),
                color: ink.withAlphaComponent(0.85),
                heavy: false, wrapWidth: MenuStyle.contentWidth)
            linea.position = CGPoint(
                x: 0, y: CGFloat(MainMenuLayout082.recordY))
            node.addChild(linea)
        }
    }

    // MARK: - Ajustes / Bestiario / Dificultad (0.7.1, panel contenido)

    func showSettings() {
        state = .settings
        // 0.8.2 (fotos de William): título DENTRO del marco interior,
        // bloque centralizado, SIN nota inferior y UN solo borrado
        // (el de Desarrollador). Panel contenido 510 (visual 590,
        // techo del 70%, marco interior ±231), SettingsLayout082.
        let node = makeContainedMenu(
            panelHeight: CGFloat(SettingsLayout082.panelContentHeight))
        if devCodeMode {
            // TECLADO DE DESARROLLADOR, centralizado como bloque
            // dentro del marco (título y=160, nota y=-150, todo en
            // x=0 y dentro de ±231): 4 puntos (uno lleno por dígito
            // tecleado) y teclas 0-9 en losa de piedra marrón. Los
            // dígitos NUNCA se ven: ni aquí, ni en ningún texto
            // visible, ni en el README.
            let title = makeLabel(tx(.developer), size: 26, color: gold, display: true)
            title.position = CGPoint(x: 0, y: 160)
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
            // 0.8.3: la tecla de cierre dice Back/Atrás (tx(.back))
            // en la misma tecla de siempre; fuente 15 para que
            // quepa en los 76 pt de la tecla. Nombre y handler
            // (btnDevClose) no cambian.
            let teclas = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "back"]
            let keyY0: CGFloat = 64
            let keyGap: CGFloat = 54
            for (i, tecla) in teclas.enumerated() {
                let row = i / 3, col = i % 3
                let name = tecla == "C" ? "btnDevClear"
                    : (tecla == "back" ? "btnDevClose" : "btnDevDigit\(tecla)")
                let b = makeButton(name: name,
                                   text: tecla == "back" ? tx(.back) : tecla,
                                   width: 76, height: 44,
                                   fontSize: tecla == "back" ? 15 : 20)
                b.position = CGPoint(x: CGFloat(col - 1) * 84, y: keyY0 - CGFloat(row) * keyGap)
                node.addChild(b)
            }
            let nota = makeLabel(tx(.developerCodeNote),
                                 size: 14, color: ink.withAlphaComponent(0.85),
                                 heavy: false, wrapWidth: MenuStyle.contentWidth)
            nota.position = CGPoint(x: 0, y: -150)
            node.addChild(nota)
            return
        }
        let title = makeLabel(
            tx(.settingsTitle),
            size: CGFloat(SettingsLayout082.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(SettingsLayout082.titleY))
        node.addChild(title)
        let desbloqueado = devLock.unlocked
        let siNo = { (v: Bool) in self.tx(v ? .yes : .no) }
        // 6 botones: Sonido, Vibración, Sensibilidad, Idioma,
        // Desarrollador (candado / Borrar todo / confirmación corta
        // armada a 16 pt DENTRO del botón) y Back/Atrás (0.8.3,
        // tx(.back); el nombre interno btnMenu no cambia). Nada
        // abajo.
        let fuente = CGFloat(SettingsLayout082.buttonFontSize)
        let items: [(String, String, CGFloat)] = [
            ("btnSound", tx(.soundSetting, [siNo(SoundEngine.shared.enabled)]), fuente),
            ("btnHaptics", tx(.vibrationSetting, [siNo(vibracion)]), fuente),
            ("btnSens", tx(.sensitivitySetting,
                           [tx(sensibilidadAlta ? .sensitivityHigh : .sensitivityNormal)]), fuente),
            ("btnLanguage", tx(.languageSetting, [language.nativeName]), fuente),
            (desbloqueado ? "btnDevWipe" : "btnDevLock",
             desbloqueado
                ? (devWipeArmed ? tx(.developerWipeConfirm) : tx(.developerWipe))
                : tx(.developerLocked),
             desbloqueado && devWipeArmed
                ? CGFloat(SettingsLayout082.wipeConfirmFontSize) : fuente),
            ("btnMenu", tx(.back), fuente),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(
                name: item.0, text: item.1,
                width: CGFloat(SettingsLayout082.buttonWidth),
                height: CGFloat(SettingsLayout082.buttonHeight),
                fontSize: item.2)
            b.position = CGPoint(
                x: 0, y: CGFloat(SettingsLayout082.buttonY(index: i)))
            node.addChild(b)
            if item.0 == "btnDevLock" {
                // Candado piedra+oro dibujado, sin emoji (0.8.1).
                let candado = makeLockIcon(size: 19)
                candado.position = CGPoint(x: MenuStyle.contentWidth / 2 - 26,
                                           y: b.position.y)
                candado.zPosition = 3
                node.addChild(candado)
            }
        }
    }

    /// Bestiario de 5, una entrada por página: corrupta a la izquierda
    /// (siempre visible) y sana a la derecha (con candado hasta liberar).
    /// La línea de info real solo existe tras liberar: antes, solo nombre
    /// "???" y corrupta. Abajo, la Piedra del Sol con su línea.
    func showBestiary() {
        state = .bestiary
        // 0.8.8: TODA la información centrada dentro del
        // recuadro y sin solapamientos (BestiaryLayout088,
        // panel 510, interior ±231): filas con hueco para el
        // alto envuelto del dato y la pista violeta, que en
        // la foto de William se montaba sobre el dorado.
        // Back/Atrás de piedra en la fila inferior.
        let node = makeContainedMenu(
            panelHeight: CGFloat(BestiaryLayout088.panelContentHeight))
        let level = bestiaryPage
        let entry = progress.bestiaryEntry(level, in: language)
        let abierto = entry != nil
        let imgs = BestiaryEntry.images(for: level)

        let title = makeLabel(
            tx(.bestiaryTitle),
            size: CGFloat(BestiaryLayout088.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.titleY))
        node.addChild(title)
        let pagina = makeLabel(tx(.bestiaryPage, ["\(level)"]), size: 15,
                               color: ink.withAlphaComponent(0.8), heavy: false)
        pagina.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.pageY))
        node.addChild(pagina)

        // Corrupta y sana con su marco elemental (D=72 -> marco
        // ~122x108; a x=±62 el conjunto mide ±123, dentro del marco
        // interior ±124).
        let corrupta = framedPortrait(
            image: imgs.corrupt, level: level,
            portraitD: CGFloat(BestiaryLayout088.portraitD))
        corrupta.position = CGPoint(
            x: -CGFloat(BestiaryLayout088.portraitCenterX),
            y: CGFloat(BestiaryLayout088.portraitY))
        node.addChild(corrupta)
        let sana = framedPortrait(
            image: imgs.healthy, level: level,
            portraitD: CGFloat(BestiaryLayout088.portraitD),
            alpha: abierto ? 1 : 0.25)
        sana.position = CGPoint(
            x: CGFloat(BestiaryLayout088.portraitCenterX),
            y: CGFloat(BestiaryLayout088.portraitY))
        node.addChild(sana)
        if !abierto {
            let candado = makeLockIcon(size: 34)
            candado.position = sana.position
            candado.zPosition = 3
            node.addChild(candado)
        }
        let nombre = makeLabel(abierto ? (entry?.name ?? "???") : "???",
                               size: 22, color: gold, display: true)
        nombre.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.nameY))
        node.addChild(nombre)
        let fragmento = makeLabel(abierto ? (entry?.fragmentLine ?? "") : "",
                                  size: 15, color: gold, heavy: false)
        fragmento.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.fragmentY))
        node.addChild(fragmento)
        let info = makeLabel(abierto ? (entry?.infoLine ?? "") : tx(.bestiaryLockedInfo),
                             size: 14.5, heavy: false, wrapWidth: MenuStyle.contentWidth)
        info.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.infoY))
        node.addChild(info)
        let truco = makeLabel(abierto ? (entry?.trickLine ?? "") : "",
                              size: 14.5, color: ink.withAlphaComponent(0.9),
                              heavy: false, wrapWidth: MenuStyle.contentWidth)
        truco.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.trickY))
        node.addChild(truco)
        let pista = makeLabel(abierto ? (entry?.nextHint ?? "") : "",
                              size: 13.5, color: HUDPalette.cristal,
                              heavy: false, wrapWidth: MenuStyle.contentWidth)
        pista.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.hintY))
        node.addChild(pista)
        // Piedra del Sol: la gema grande + su línea localizada.
        let sol = safeSprite("gema-sol-grande", fallback: gemColor(3))
        sol.size = CGSize(width: 36, height: 36)
        sol.position = CGPoint(x: -106, y: CGFloat(BestiaryLayout088.sunRowY))
        node.addChild(sol)
        let solLinea = makeLabel(BestiaryEntry.sunLine(in: language), size: 13.5,
                                 color: gold, heavy: false, wrapWidth: 196)
        solLinea.position = CGPoint(x: 18, y: CGFloat(BestiaryLayout088.sunRowY))
        node.addChild(solLinea)
        // Fragmentos del corazón: quedan en el Bestiario (no en el
        // menú principal), una línea de texto sin piedritas.
        let fragLabel = makeLabel(
            tx(.fragmentsCount, ["\(progress.liberated.count)"]),
            size: 14, color: ink.withAlphaComponent(0.85), heavy: false)
        fragLabel.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.fragmentsY))
        node.addChild(fragLabel)
        // Fila de navegación: medallones flecha-piedra-* y
        // Back/Atrás 128x50 en el centro (0.8.3). Lleva la textura
        // boton-piedra como los botones anchos (regla 0.8.2 de
        // estrecho con texto corto en makeButton): nada de losa
        // azul vieja. Nombre interno btnMenu, sin cambios.
        let prev = makeArrowButton(name: "btnBestPrev", left: true)
        prev.position = CGPoint(
            x: -CGFloat(BestiaryLayout088.arrowCenterX),
            y: CGFloat(BestiaryLayout088.navRowY))
        node.addChild(prev)
        let back = makeButton(
            name: "btnMenu", text: tx(.back),
            width: CGFloat(BestiaryLayout088.menuWidth),
            height: CGFloat(BestiaryLayout088.menuHeight),
            fontSize: CGFloat(BestiaryLayout088.menuFontSize))
        back.position = CGPoint(x: 0, y: CGFloat(BestiaryLayout088.navRowY))
        node.addChild(back)
        let next = makeArrowButton(name: "btnBestNext", left: false)
        next.position = CGPoint(
            x: CGFloat(BestiaryLayout088.arrowCenterX),
            y: CGFloat(BestiaryLayout088.navRowY))
        node.addChild(next)
    }

    /// Elegir dificultad en el mapa: Normal siempre; Hard solo si ese
    /// nodo ya se completó en Normal; CAOS solo si se completó en Hard
    /// (opción oscura sin candado, 0.8.6). Cada botón enseña su check.
    /// Solo "Caos" como texto visible, nunca "Modo Caos".
    func showDifficulty(level: Int) {
        pendingLevel = level
        let isBoss = AdventureLoop.isBossNode(level)
        let seg = AdventureLoop.segmentOf(node: level)
        let titleText = isBoss
            ? LevelSpec.bossName(level: seg + 1, in: language)
            : tx(.shadowsTitle)
        // 0.8.2: bloque centralizado dentro del marco interior
        // (DifficultyLayout082, panel 500, interior ±226).
        let node = makeContainedMenu(
            panelHeight: CGFloat(DifficultyLayout082.panelContentHeight))

        // Retrato con marco elemental del tramo, sobre el título:
        // la selección se lee como el mismo animal del mapa.
        let retrato = framedPortrait(
            image: isBoss ? bigNodeImageName(level: seg + 1) : "sombra-spawn",
            level: seg + 1,
            portraitD: CGFloat(DifficultyLayout082.portraitD))
        retrato.position = CGPoint(x: 0, y: CGFloat(DifficultyLayout082.portraitY))
        node.addChild(retrato)
        // 0.8.6: título centrado en el medio y dentro del recuadro
        // (DifficultyLayout086); «Sombras» corto al tamaño de boss.
        let title = makeLabel(
            titleText,
            size: CGFloat(titleText.count
                > DifficultyLayout086.titleLongThreshold
                ? DifficultyLayout086.titleLongFontSize
                : DifficultyLayout086.titleFontSize),
            color: gold,
            wrapWidth: CGFloat(DifficultyLayout086.titleMaxWidth),
            display: true)
        title.position = CGPoint(
            x: CGFloat(DifficultyLayout086.titleCenterX),
            y: CGFloat(DifficultyLayout082.titleY))
        node.addChild(title)
        let subtitulo = makeLabel(tx(.nodeSegment, ["\(level)", "\(seg + 1)"])
                                  + (isBoss ? tx(.bossSuffix) : ""),
                                  size: 15.5, color: ink.withAlphaComponent(0.9),
                                  heavy: false)
        subtitulo.position = CGPoint(x: 0, y: CGFloat(DifficultyLayout082.subtitleY))
        node.addChild(subtitulo)
        let checks = checksRow(node: level, size: 20, gap: 8)
        checks.position = CGPoint(x: 0, y: CGFloat(DifficultyLayout082.checksY))
        node.addChild(checks)

        let dificultades: [(String, Difficulty, Bool, Bool)] = [
            ("btnDiffNormal", .normal, progress.canPlayNode(level, difficulty: .normal),
             progress.checkMark(node: level, difficulty: .normal).done),
            ("btnDiffHard", .hard, progress.canPlayNode(level, difficulty: .hard),
             progress.checkMark(node: level, difficulty: .hard).done),
            ("btnDiffChaos", .chaos, progress.canPlayNode(level, difficulty: .chaos),
             progress.checkMark(node: level, difficulty: .chaos).done),
        ]
        for (i, d) in dificultades.enumerated() {
            let y = CGFloat(DifficultyLayout082.buttonY(index: i))
            let nombre = LevelSpec.difficultyName(d.1, in: language)
            // 0.8.6 (sugerencia 2 de Segis, escogida por William):
            // filo de cada dificultad en su color, como las
            // tabletas del mapa: Normal verde, Hard rojo, Caos
            // dorado con filo violeta por dentro. Losa dibujada
            // para que el filo sea el borde de la piedra; en
            // opción oscura el color se apaga con el botón.
            let filoColor: UIColor
            switch d.1 {
            case .normal:
                filoColor = UIColor(red: 0.38, green: 0.85,
                                    blue: 0.36, alpha: 1)
            case .hard:
                filoColor = UIColor(red: 0.92, green: 0.30,
                                    blue: 0.24, alpha: 1)
            case .chaos:
                filoColor = gold
            }
            let b = makeButton(
                name: d.0, text: nombre,
                width: CGFloat(DifficultyLayout082.buttonWidth),
                height: CGFloat(DifficultyLayout082.buttonHeight),
                fontSize: CGFloat(DifficultyLayout082.buttonFontSize),
                               accent: filoColor,
                               textColor: d.1 == .chaos ? HUDPalette.cristal : nil,
                               active: d.1 == .normal,
                               forceDrawnSlab: true)
            if d.1 == .chaos,
               let inner = b.childNode(withName: "btnInner") {
                let filoVioleta = SKShapeNode(
                    rectOf: CGSize(
                        width: CGFloat(DifficultyLayout082.buttonWidth
                                       - DifficultyBorder086.innerInset * 2),
                        height: CGFloat(DifficultyLayout082.buttonHeight
                                        - DifficultyBorder086.innerInset * 2)),
                    cornerRadius: CGFloat(
                        DifficultyBorder086.innerCornerRadius))
                filoVioleta.fillColor = .clear
                filoVioleta.strokeColor = HUDPalette.cristal
                    .withAlphaComponent(0.95)
                filoVioleta.lineWidth = CGFloat(
                    DifficultyBorder086.innerLineWidth)
                inner.addChild(filoVioleta)
            }
            b.position = CGPoint(x: 0, y: y)
            // 0.8.6: sin candado en opciones no disponibles; se ven
            // más oscuras hasta ser accesibles (como el Daily).
            b.alpha = CGFloat(d.2
                ? DifficultyLayout086.unlockedOptionAlpha
                : DifficultyLayout086.lockedOptionAlpha)
            node.addChild(b)
            if d.3 {
                // Check verde (Caos: verde con filo violeta) en la losa.
                let check = checkSprite(done: true, chaos: d.1 == .chaos, size: 26)
                check.position = CGPoint(x: 96, y: y + 18)
                check.zPosition = 3
                node.addChild(check)
            }
        }
        let notaText: String
        if !dificultades[2].2 {
            notaText = tx(.chaosUnlockNote)
        } else if !dificultades[1].2 {
            notaText = tx(.hardUnlockNote)
        } else if isBoss {
            notaText = tx(.chaosBossNote)
        } else {
            notaText = tx(.chaosShadowNote)
        }
        let nota = makeLabel(notaText, size: 14.5, color: ink.withAlphaComponent(0.85),
                             heavy: false, wrapWidth: MenuStyle.contentWidth)
        nota.position = CGPoint(x: 0, y: CGFloat(DifficultyLayout082.noteY))
        node.addChild(nota)
        // Back/Atrás 160x48 con textura (0.8.3, tx(.back); el
        // nombre interno btnDiffBack y su handler no cambian).
        let back = makeButton(
            name: "btnDiffBack", text: tx(.back),
            width: CGFloat(DifficultyLayout082.backWidth),
            height: CGFloat(DifficultyLayout082.backHeight),
            fontSize: CGFloat(DifficultyLayout082.backFontSize))
        back.position = CGPoint(x: 0, y: CGFloat(DifficultyLayout082.backY))
        node.addChild(back)
    }

    // MARK: - Mapa agrupado: 5 nodos grandes (0.7.0)

    /// Un nodo sombra dentro de un tramo expandido (0.8.3):
    /// TABLETA de piedra monumental 46x40 — losa dibujada
    /// `drawnSlab` (fondo marrón `piedra`, filo de oro
    /// interior, esquinas redondeadas); fuera el circulito negro
    /// de borde fino de la 0.8.2. Filo verde si está liberada,
    /// oro si está abierta y oro tenue con alfa menor si está
    /// bloqueada. Dentro: SOLO el número (15 pt) o el candado
    /// (17), centrados horizontal y vertical (0.8.5: fuera las
    /// bolitas de Normal/Hard/Caos de la tableta; los checks se
    /// ven solo al escoger el nivel). Todo lo visual vive en
    /// `btnInner` para que el hundimiento al tocar baje la
    /// tableta entera; hit registrado completo 46x42 y pulso si
    /// es el nodo
    /// disponible. Revelar NO es desbloquear: el candado se
    /// enseña.
    func mapShadowNode(_ n: Int, available: Bool) -> SKNode {
        let node = SKNode()
        node.name = "btnNode\(n)"
        registerHit(node,
                    width: CGFloat(MapLayout085.tabletHitWidth),
                    height: CGFloat(MapLayout085.tabletHitHeight))
        let open = progress.canPlayNode(n)
        let done = progress.isNodeLiberated(n)
        // Mejor dificultad ganada manda en el borde (0.8.5).
        let mejor = MapBorder085.bestDifficulty(
            normalDone: done,
            hardDone: progress.isNodeHardLiberated(n),
            chaosDone: progress.isNodeChaosLiberated(n))
        let inner = SKNode()
        inner.name = "btnInner"
        node.addChild(inner)
        // 0.8.5: borde según mejor dificultad ganada, sin bolitas:
        // Normal verde, Hard rojo, Caos dorado con filo violeta
        // por dentro y brillo suave. Disponible pulsa, bloqueada
        // candado centrado.
        let verde = UIColor(red: 0.38, green: 0.85, blue: 0.36, alpha: 1)
        let rojo = UIColor(red: 0.92, green: 0.30, blue: 0.24, alpha: 1)
        let borde: UIColor
        switch mejor {
        case "chaos": borde = gold
        case "hard": borde = rojo
        case "normal": borde = verde
        default: borde = open ? gold : UIColor(
            red: 0.45, green: 0.36, blue: 0.16, alpha: 1)
        }
        // Oro tenue de la bloqueada: drawnSlab pone el filo a alfa
        // 0,95, así que lo tenue va en el tono, y el alfa menor en
        // la losa entera (el candado queda legible).
        let tableta = drawnSlab(
            width: CGFloat(MapLayout085.tabletWidth),
            height: CGFloat(MapLayout085.tabletHeight),
            accent: borde)
        tableta.name = nil   // el btnInner es el envoltorio de arriba
        if !open && !done { tableta.alpha = 0.75 }
        inner.addChild(tableta)
        if mejor == "chaos" {
            // Filo violeta por dentro + brillo suave dorado.
            let brillo = SKShapeNode(
                rectOf: CGSize(
                    width: CGFloat(MapLayout085.tabletWidth) + 6,
                    height: CGFloat(MapLayout085.tabletHeight) + 6),
                cornerRadius: 13)
            brillo.fillColor = gold.withAlphaComponent(0.22)
            brillo.strokeColor = .clear
            brillo.blendMode = .add
            brillo.zPosition = -1
            inner.addChild(brillo)
            let filoVioleta = SKShapeNode(
                rectOf: CGSize(
                    width: CGFloat(MapLayout085.tabletWidth) - 7,
                    height: CGFloat(MapLayout085.tabletHeight) - 7),
                cornerRadius: 9)
            filoVioleta.fillColor = .clear
            filoVioleta.strokeColor = HUDPalette.cristal
                .withAlphaComponent(0.95)
            filoVioleta.lineWidth = 1.8
            inner.addChild(filoVioleta)
        }
        if open {
            let num = makeLabel(
                "\(n)",
                size: CGFloat(MapLayout085.tabletNumberFontSize),
                color: ink.withAlphaComponent(0.9), heavy: false)
            num.position = CGPoint(
                x: CGFloat(MapLayout085.tabletNumberX),
                y: CGFloat(MapLayout085.tabletNumberY))
            inner.addChild(num)
        } else {
            let lock = makeLockIcon(
                size: CGFloat(MapLayout085.tabletLockSize))
            lock.position = CGPoint(
                x: CGFloat(MapLayout085.tabletNumberX),
                y: CGFloat(MapLayout085.tabletNumberY))
            inner.addChild(lock)
        }
        // 0.8.5: sin bolitas en la tableta; los checks se ven
        // solo al escoger el nivel (pantalla de dificultad).
        if available { pulseNode(node) }
        return node
    }

    /// Aventura en 5 NODOS GRANDES, uno por animal. Tocar un nodo
    /// grande revela sus 10 sombras dentro del tramo; el boss se
    /// reta solo con 10/10; los tramos van en orden.
    ///
    /// 0.8.5 (foto de William: «todavía la palabra adventure
    /// está fuera del cuadro»): re-maquetado con MapLayout085
    /// (panel 510, interior ±231 x ±124). Título 26 pt centrado
    /// en x=0, y=192, completo dentro del marco con aire y sin
    /// pisar el adorno; SIN bolitas/checks en el mapa (solo en
    /// dificultad), sin contador de sombras ni texto de
    /// boss-opens; filas desde y=168 (expandida 180, cerradas
    /// 38, hueco 2, fondo -172) y Back/Atrás 160x40 en y=-202,
    /// dentro del recuadro con aire. Cabecera expandida y filas
    /// cerradas centradas como grupo, sin solapes.
    /// Color del resplandor del boss según su mejor dificultad
    /// ganada (0.8.5): Normal verde, Hard rojo, Caos dorado.
    func bossGlowColor(segment seg: Int) -> UIColor {
        let boss = AdventureLoop.bossNode(inSegment: seg) ?? 11
        switch MapBorder085.bestDifficulty(
            normalDone: progress.isNodeLiberated(boss),
            hardDone: progress.isNodeHardLiberated(boss),
            chaosDone: progress.isNodeChaosLiberated(boss)) {
        case "chaos": return gold.withAlphaComponent(0.34)
        case "hard":
            return UIColor(red: 0.92, green: 0.30, blue: 0.24,
                           alpha: 0.30)
        case "normal":
            return UIColor(red: 0.38, green: 0.85, blue: 0.36,
                           alpha: 0.28)
        default: return gold.withAlphaComponent(0.28)
        }
    }

    func showMap() {
        state = .map
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-menu-noche")
        let node = makeContainedMenu(
            panelHeight: CGFloat(MapLayout085.panelContentHeight), dim: 0.0)
        node.zRotation = 0
        if expandedSegment == nil {
            expandedSegment = AdventureLoop.segmentOf(node: progress.firstIncompleteNode())
        }

        let title = makeLabel(
            tx(.adventureTitle),
            size: CGFloat(MapLayout085.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(
            x: CGFloat(MapLayout085.titleCenterX),
            y: CGFloat(MapLayout085.titleY))
        node.addChild(title)
        // 0.8.4: sin ningún contador de sombras en el mapa.

        // 5 filas dentro del marco: la expandida (180) enseña sus
        // 10 tabletas y las cerradas miden 38; total
        // 180 + 4*38 + 4*2 de huecos = 340, de 168 a -172.
        var y: CGFloat = CGFloat(MapLayout085.rowsTopY)
        for seg in 0..<5 {
            let st = progress.segmentState(seg)
            let level = seg + 1
            let expandido = expandedSegment == seg
            let h: CGFloat = expandido
                ? CGFloat(MapLayout085.expandedRowHeight)
                : CGFloat(MapLayout085.closedRowHeight)
            let cy = y - h / 2
            let fila = SKNode()
            fila.name = "btnBigSeg\(seg)"
            registerHit(fila, width: CGFloat(MapLayout085.rowWidth),
                        height: h)
            fila.position = CGPoint(x: 0, y: cy)
            node.addChild(fila)
            if expandido {
                // Medallón con marco elemental (D=36 -> marco
                // 61x54) en x=-81, y=58, grupo de cabecera
                // centrado -111,5..111,5 sin montar la tableta 1.
                // Sin checks bajo el nombre (0.8.5): el nombre se
                // centra verticalmente con el medallón.
                // Bloqueado: alfa 0,55 y
                // candado de 16 sobre el medallón, nunca sobre el
                // nombre. Sin badge de check sobre el marco.
                // 0.8.3, boss despierta a 10/10 (sugerencia
                // aprobada): con bossReady y sin liberar, un
                // resplandor violeta suave detrás del medallón
                // (blend aditivo, late despacio) y el pulso de
                // siempre al retar. Sin puntitos de ojos: su sitio
                // varía en los 5 retratos y no se puede ubicar con
                // fiabilidad sin tapar el arte; el resplandor solo
                // ya dice «despierto». Sin texto nuevo.
                if st.bossReady && !st.bossDone {
                    let resplandor = SKShapeNode(circleOfRadius: 42)
                    resplandor.fillColor = HUDPalette.cristal
                        .withAlphaComponent(0.30)
                    resplandor.strokeColor = .clear
                    resplandor.blendMode = .add
                    resplandor.position = CGPoint(
                        x: CGFloat(MapLayout085.expandedMedallionX),
                        y: CGFloat(MapLayout085.expandedMedallionY))
                    resplandor.zPosition = -1
                    fila.addChild(resplandor)
                    let late = SKAction.sequence([
                        SKAction.group([
                            SKAction.scale(to: 1.10, duration: 0.8),
                            SKAction.fadeAlpha(to: 0.75, duration: 0.8),
                        ]),
                        SKAction.group([
                            SKAction.scale(to: 1.0, duration: 0.8),
                            SKAction.fadeAlpha(to: 1.0, duration: 0.8),
                        ]),
                    ])
                    late.timingMode = .easeInEaseOut
                    resplandor.run(SKAction.repeatForever(late))
                }
                // 0.8.5: boss liberado se nota — marco elemental
                // encendido con resplandor dorado detrás (sin
                // bolitas), distinto del boss en sombra.
                if st.bossDone {
                    let brillo = SKShapeNode(circleOfRadius: 42)
                    brillo.fillColor = bossGlowColor(segment: seg)
                    brillo.strokeColor = .clear
                    brillo.blendMode = .add
                    brillo.position = CGPoint(
                        x: CGFloat(MapLayout085.expandedMedallionX),
                        y: CGFloat(MapLayout085.expandedMedallionY))
                    brillo.zPosition = -1
                    fila.addChild(brillo)
                }
                let med = framedPortrait(
                    image: bigNodeImageName(level: level),
                    level: level,
                    portraitD: CGFloat(MapLayout085.expandedMedallionD),
                    alpha: st.locked
                        ? CGFloat(MapLayout085.expandedLockedAlpha) : 1)
                med.position = CGPoint(
                    x: CGFloat(MapLayout085.expandedMedallionX),
                    y: CGFloat(MapLayout085.expandedMedallionY))
                fila.addChild(med)
                if st.locked {
                    let lock = makeLockIcon(
                        size: CGFloat(MapLayout085.expandedLockSize))
                    lock.position = med.position
                    lock.zPosition = 3
                    fila.addChild(lock)
                }
                let nombre = makeLabel(
                    bossName(level: level),
                    size: CGFloat(MapLayout085.expandedNameFontSize),
                    color: st.bossDone
                        ? UIColor(red: 1.0, green: 0.90, blue: 0.45, alpha: 1)
                        : gold, display: true)
                let anchoNombre = CGFloat(MapLayout085.expandedNameMaxWidth)
                if nombre.frame.width > anchoNombre {
                    nombre.xScale = anchoNombre / nombre.frame.width
                }
                nombre.position = CGPoint(
                    x: CGFloat(MapLayout085.expandedNameCenterX),
                    y: CGFloat(MapLayout085.expandedNameY))
                fila.addChild(nombre)
                // 0.8.5: sin bolitas junto al nombre del boss.
                // 10 tabletas 46x40: columnas -98/-49/0/49/98,
                // filas y=6 e y=-36, rejilla centrada, número o
                // candado centrado y sin bolitas.
                for (i, n) in AdventureLoop.spawnNodes(inSegment: seg).enumerated() {
                    let row = i / 5, col = i % 5
                    let sn = mapShadowNode(n, available: st.availableNode == n)
                    sn.position = CGPoint(
                        x: CGFloat(MapLayout085.tabletColumnXs[col]),
                        y: CGFloat(MapLayout085.tabletRowYs[row]))
                    fila.addChild(sn)
                }
                if st.bossDone {
                    let done = makeLabel(tx(.bossFreed), size: 15, color: gold)
                    done.position = CGPoint(
                        x: 0, y: CGFloat(MapLayout085.expandedBottomY))
                    fila.addChild(done)
                } else if st.bossReady {
                    let retar = makeButton(
                        name: "btnBoss\(seg)", text: tx(.challengeBoss),
                        width: CGFloat(MapLayout085.challengeWidth),
                        height: CGFloat(MapLayout085.challengeHeight),
                        fontSize: CGFloat(MapLayout085.challengeFontSize),
                        accent: HUDPalette.cristal,
                        textColor: HUDPalette.cristal)
                    retar.position = CGPoint(
                        x: 0, y: CGFloat(MapLayout085.challengeY))
                    fila.addChild(retar)
                    pulseNode(med)
                }
                // 0.8.4: sin texto «boss opens at 10/10»: el boss
                // despierta a 10/10 con resplandor y RETAR, y ya.
            } else {
                // Cerrado (38 de alto): medallón D=24 (marco
                // 41x36) en x=-91, grupo medallón+nombre centrado
                // como grupo sin checks, candado de 16 sobre el
                // medallón si bloqueado.
                if st.bossDone {
                    let brillo = SKShapeNode(circleOfRadius: 30)
                    brillo.fillColor = bossGlowColor(segment: seg)
                    brillo.strokeColor = .clear
                    brillo.blendMode = .add
                    brillo.position = CGPoint(
                        x: CGFloat(MapLayout085.closedMedallionX),
                        y: CGFloat(MapLayout085.closedMedallionY))
                    brillo.zPosition = -1
                    fila.addChild(brillo)
                }
                let med = framedPortrait(
                    image: bigNodeImageName(level: level),
                    level: level,
                    portraitD: CGFloat(MapLayout085.closedMedallionD),
                    alpha: st.locked
                        ? CGFloat(MapLayout085.expandedLockedAlpha) : 1)
                med.position = CGPoint(
                    x: CGFloat(MapLayout085.closedMedallionX),
                    y: CGFloat(MapLayout085.closedMedallionY))
                fila.addChild(med)
                if st.locked {
                    let lock = makeLockIcon(
                        size: CGFloat(MapLayout085.closedLockSize))
                    lock.position = med.position
                    lock.zPosition = 3
                    fila.addChild(lock)
                }
                // 0.8.5: nombre CENTRADO en su columna (x=26,5,
                // ancho máximo 170: encoge en horizontal solo si
                // se pasa, para no tocar el medallón). Sin checks,
                // el grupo medallón+nombre queda centrado como
                // grupo (-111,5..111,5).
                let nombre = makeLabel(
                    bossName(level: level),
                    size: CGFloat(MapLayout085.closedNameFontSize),
                    color: st.bossDone
                        ? UIColor(red: 1.0, green: 0.90, blue: 0.45, alpha: 1)
                        : gold, display: true)
                let anchoMax = CGFloat(MapLayout085.closedNameMaxWidth)
                if nombre.frame.width > anchoMax {
                    nombre.xScale = anchoMax / nombre.frame.width
                }
                nombre.position = CGPoint(
                    x: CGFloat(MapLayout085.closedNameCenterX),
                    y: CGFloat(MapLayout085.closedNameY))
                fila.addChild(nombre)
                // 0.8.5: sin bolitas junto al nombre del boss;
                // checks solo al escoger el nivel.
            }
            y -= h + CGFloat(MapLayout085.rowGap)
        }

        // Back/Atrás 160x40 a 17 pt en y=-202 (fondo -222, dentro
        // del marco con aire), textura boton-piedra. Nombre
        // interno btnHome y handler, sin cambios.
        let home = makeButton(
            name: "btnHome", text: tx(.back),
            width: CGFloat(MapLayout085.backWidth),
            height: CGFloat(MapLayout085.backHeight),
            fontSize: CGFloat(MapLayout085.backFontSize))
        home.position = CGPoint(
            x: CGFloat(MapLayout085.backCenterX),
            y: CGFloat(MapLayout085.backY))
        node.addChild(home)
    }

    // MARK: - Intro de nivel (tutorial de dos líneas, sin novela)

    func showLevelIntro(_ spec: LevelSpec, hard: Bool = false) {
        setBoardVisible(true)
        setCaonaHUDVisible(false)
        // 0.8.8: bloque centralizado dentro del marco interior
        // (LevelIntroLayout088, panel 510, interior ±231); tablero
        // visible alrededor.
        let node = makeContainedMenu(
            panelHeight: CGFloat(LevelIntroLayout088.panelContentHeight),
            dim: 0.45)
        let isSpawn = spec.number > 100
        let nodo = currentNode()
        let seg = AdventureLoop.segmentOf(node: nodo)
        let caos = combatDifficulty == .chaos

        // 0.8.8: nombre y portrait como conjunto centrado en
        // x=0; «Sombras» a secas, al tamaño de boss. Sin
        // encabezado de tramo («Aventura» / nombre del sitio)
        // y sin info de velocidad (HP/ataca cada/línea cada).
        let name = makeLabel(spec.enemyName(in: language),
                             size: CGFloat(LevelIntroLayout088.nameFontSize),
                             color: gold,
                             wrapWidth: MenuStyle.contentWidth, display: true)
        // Retrato con marco elemental del animal del tramo (D=92 ->
        // marco 156x139), sin retrato de Caona en la esquina (menú A).
        let portrait = framedPortrait(
            image: isSpawn ? "sombra-spawn" : spec.enemyImage,
            level: seg + 1,
            portraitD: CGFloat(LevelIntroLayout088.portraitD))
        let misterio = makeLabel(spec.mysteryLine(in: language), size: 17,
                                 heavy: false, wrapWidth: MenuStyle.contentWidth)
        let start = makeButton(
            name: "btnStartLevel", text: tx(.startLevel),
            width: CGFloat(LevelIntroLayout088.startWidth),
            height: CGFloat(LevelIntroLayout088.startHeight),
            fontSize: 20, active: true)
        // Back/Atrás 150x48 con textura (0.8.3, tx(.back); el
        // nombre interno btnMap y su handler no cambian).
        let map = makeButton(
            name: "btnMap", text: tx(.back),
            width: CGFloat(LevelIntroLayout088.mapWidth),
            height: CGFloat(LevelIntroLayout088.mapHeight), fontSize: 17)
        name.position = CGPoint(
            x: CGFloat(LevelIntroLayout088.nameCenterX),
            y: CGFloat(LevelIntroLayout088.nameY))
        node.addChild(name)
        portrait.position = CGPoint(
            x: CGFloat(LevelIntroLayout088.portraitCenterX),
            y: CGFloat(LevelIntroLayout088.portraitY))
        node.addChild(portrait)
        // 0.8.8 (sugerencia 3 aprobada): filo de la dificultad
        // escogida alrededor del portrait de la previa, mismo
        // idioma de colores del mapa: verde Normal, rojo Hard,
        // dorado con filo violeta por dentro en Caos (el
        // solo-dorado llega en la 0.9.0).
        let filoColor: UIColor
        switch combatDifficulty {
        case .normal:
            filoColor = UIColor(red: 0.38, green: 0.85,
                                blue: 0.36, alpha: 1)
        case .hard:
            filoColor = UIColor(red: 0.92, green: 0.30,
                                blue: 0.24, alpha: 1)
        case .chaos:
            filoColor = gold
        }
        let filoR = CGFloat(LevelIntroLayout088.portraitD) / 2 + 7
        let filo = SKShapeNode(circleOfRadius: filoR)
        filo.fillColor = .clear
        filo.strokeColor = filoColor
        filo.lineWidth = 3.2
        filo.position = portrait.position
        filo.zPosition = 3
        node.addChild(filo)
        if combatDifficulty == .chaos {
            let filoVioleta = SKShapeNode(circleOfRadius: filoR - 5)
            filoVioleta.fillColor = .clear
            filoVioleta.strokeColor = HUDPalette.cristal
            filoVioleta.lineWidth = 1.8
            filoVioleta.position = portrait.position
            filoVioleta.zPosition = 3
            node.addChild(filoVioleta)
        }
        if hard {
            let marco = safeSprite("hard-marco", fallback: UIColor(red: 0.5, green: 0.2, blue: 0.8, alpha: 1))
            marco.size = CGSize(width: 150, height: 150)
            marco.position = portrait.position
            marco.zPosition = 3
            node.addChild(marco)
        }
        if caos {
            let marca = safeSprite("caos-marca", fallback: HUDPalette.cristal)
            marca.size = CGSize(width: 50, height: 50)
            marca.position = CGPoint(x: 62, y: 158)
            marca.zPosition = 3
            node.addChild(marca)
        }
        let sello = makeLabel(caos ? LevelSpec.difficultyName(.chaos, in: language)
                              : (hard ? LevelSpec.difficultyName(.hard, in: language) : ""),
                              size: 19, color: HUDPalette.cristal, display: true)
        sello.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.sealY))
        node.addChild(sello)
        misterio.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.mysteryY))
        node.addChild(misterio)
        if nodo == 1 {
            // Tutorial del primer nodo: la Piedra del Sol, una línea.
            let sol = safeSprite("gema-sol", fallback: gemColor(3))
            sol.size = CGSize(width: 36, height: 36)
            sol.position = CGPoint(
                x: -104, y: CGFloat(LevelIntroLayout088.sunRowY))
            node.addChild(sol)
            let solLinea = makeLabel(BestiaryEntry.sunLine(in: language), size: 13.5,
                                     color: gold, heavy: false, wrapWidth: 192)
            solLinea.position = CGPoint(
                x: 22, y: CGFloat(LevelIntroLayout088.sunRowY))
            node.addChild(solLinea)
        }
        start.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.startY))
        node.addChild(start)
        map.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.mapY))
        node.addChild(map)
    }

    // MARK: - Pausa

    func showPause() {
        state = .paused
        // 0.8.2, PAUSA CENTRALIZADA con la legibilidad de la 0.8.1
        // intacta (feedback de William: «Turn: Normal / Sound: Yes /
        // Vibration: Yes / Sensor centered» apenas se leían en
        // parejas de 118 pt): primarios y secundarios TODOS a ancho
        // completo, fuente 19/17 sin encoger, y ahora el título
        // DENTRO del marco interior con el bloque centrado en y=0
        // (PauseLayout082, panel 510, interior ±231; tablero
        // visible alrededor — cambiar no es agrandar). Sin
        // fragmentos/piedritas abajo.
        let node = makeContainedMenu(
            panelHeight: CGFloat(PauseLayout082.panelContentHeight), dim: 0.45)
        let title = makeLabel(
            tx(.pauseTitle),
            size: CGFloat(PauseLayout082.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(PauseLayout082.titleY))
        node.addChild(title)

        let primarios: [(String, String)] = [
            ("btnResume", tx(.resume)),
            ("btnRestart", tx(inCombat ? .restartLevel : .restart)),
            ("btnExit", tx(inCombat ? .exitToMap : .exitToTitle)),
        ]
        let siNo = { (v: Bool) in self.tx(v ? .yes : .no) }
        let secundarios: [(String, String)] = [
            ("btnSens", tx(.turnSetting,
                           [tx(sensibilidadAlta ? .sensitivityHigh : .sensitivityNormal)])),
            ("btnSound", tx(.soundSetting, [siNo(SoundEngine.shared.enabled)])),
            ("btnHaptics", tx(.vibrationSetting, [siNo(vibracion)])),
            ("btnCenter", tx(.centerSensor)),
        ]
        for (i, item) in primarios.enumerated() {
            let b = makeButton(name: item.0, text: item.1,
                               width: CGFloat(PauseLayout082.primaryWidth),
                               height: CGFloat(PauseLayout082.primaryHeight),
                               fontSize: MenuStyle.pausePrimarySize,
                               active: i == 0)
            b.position = CGPoint(x: 0, y: CGFloat(PauseLayout082.primaryY(index: i)))
            node.addChild(b)
        }
        for (i, item) in secundarios.enumerated() {
            let b = makeButton(name: item.0, text: item.1,
                               width: CGFloat(PauseLayout082.secondaryWidth),
                               height: CGFloat(PauseLayout082.secondaryHeight),
                               fontSize: MenuStyle.pauseSecondarySize)
            b.position = CGPoint(x: 0, y: CGFloat(PauseLayout082.secondaryY(index: i)))
            node.addChild(b)
        }
    }

    // MARK: - Fin de la Mina

    func showGameOver(newRecord: Bool) {
        // 0.8.2: bloque centralizado dentro del marco interior
        // (GameOverLayout082, panel 340, interior ±146).
        let node = makeContainedMenu(
            panelHeight: CGFloat(GameOverLayout082.panelContentHeight),
            dim: 0.45)
        let title = makeLabel(
            tx(.minaFell),
            size: CGFloat(GameOverLayout082.titleFontSize), color: gold,
                              wrapWidth: MenuStyle.contentWidth, display: true)
        let pts = scoreFormatter.string(from: NSNumber(value: score)) ?? "\(score)"
        let big = makeLabel(tx(.points, [pts]), size: 38, color: gold, display: true)
        // 0.8.7: sin cadena no hay línea de relleno; la cadena
        // solo se enseña si la hubo (dato esencial del resultado).
        let chain = maxChain > 1
            ? makeLabel(tx(.maxChain, ["\(maxChain)"]),
                        size: 17, heavy: false)
            : nil
        let record = UserDefaults.standard.integer(forKey: "record")
        let r = makeLabel(newRecord ? tx(.newRecord)
            : tx(.recordLine, [scoreFormatter.string(from: NSNumber(value: record)) ?? "\(record)"]),
            size: 17, color: gold)
        let again = makeButton(
            name: "btnAgain", text: tx(.playAgain),
            width: CGFloat(GameOverLayout082.againWidth),
            height: CGFloat(GameOverLayout082.againHeight),
            fontSize: 19, active: true)
        // Back/Atrás 248x48 (0.8.3, tx(.back); btnHome no cambia).
        let home = makeButton(
            name: "btnHome", text: tx(.back),
            width: CGFloat(GameOverLayout082.homeWidth),
            height: CGFloat(GameOverLayout082.homeHeight), fontSize: 17)
        title.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.titleY))
        node.addChild(title)
        big.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.pointsY))
        node.addChild(big)
        if let chain = chain {
            chain.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.chainY))
            node.addChild(chain)
        }
        r.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.recordY))
        node.addChild(r)
        again.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.againY))
        node.addChild(again)
        home.position = CGPoint(x: 0, y: CGFloat(GameOverLayout082.homeY))
        node.addChild(home)
    }

    // MARK: - Liberado / derrota (0.7.0: "¡Completado!", checks, reintento rápido)

    func showCombatVictory(_ spec: LevelSpec, newFragment: Bool) {
        // 0.8.7, VICTORIA LIMPIA (feedback de William): solo lo
        // esencial, centrado dentro del recuadro
        // (VictoryLayout087, panel 510, interior ±231 x ±124):
        // título «¡Completado!»/«Completed!», check verde grande
        // (Caos: verde con filo violeta, como siempre), retrato
        // con marco elemental + corazón como conjunto centrado,
        // en boss la línea esencial del fragmento y los botones.
        // FUERA la línea de liberación, el contador
        // «Nodo X liberado · Sombras liberadas: X/50» y la amenaza
        // violeta del Quebrantador. El dato del animal y la línea
        // de misterio se quedan en el Bestiario/intro, no aquí;
        // el boss sigue yendo a su entrada del Bestiario. Sin
        // brillo nuevo en el check, sin retrato deshaciéndose y
        // sin pulso en «Siguiente nodo».
        let nodo = currentNode()
        let isBoss = AdventureLoop.isBossNode(nodo)
        let seg = AdventureLoop.segmentOf(node: nodo)
        let dest = progress.victoryDestination(node: nodo)
        victoryNextNode = nil
        victoryBestiaryLevel = nil
        let caos = combatDifficulty == .chaos
        let node = makeContainedMenu(
            panelHeight: CGFloat(VictoryLayout087.panelContentHeight),
            dim: 0.45)

        let verde = UIColor(red: 0.38, green: 0.85, blue: 0.36, alpha: 1)
        let title = makeLabel(
            VictoryText.title(in: language),
            size: CGFloat(VictoryLayout087.titleFontSize),
            color: verde, display: true)
        let check = checkSprite(
            done: true, chaos: caos,
            size: CGFloat(VictoryLayout087.checkSize))
        let portraitImage: String
        if isBoss {
            let level = AdventureLoop.bossLevel(forNode: nodo)
            portraitImage = level == 1 ? "liberacion"
                : BestiaryEntry.images(for: level).healthy
        } else {
            portraitImage = "sombra-spawn"
        }
        // Animal liberado con marco elemental (D=84 -> 142x127).
        let portrait = framedPortrait(
            image: portraitImage, level: seg + 1,
            portraitD: CGFloat(VictoryLayout087.portraitD))
        let heart = safeSprite("heart", fallback: gemColor(0))
        heart.size = CGSize(width: CGFloat(VictoryLayout087.heartSize),
                            height: CGFloat(VictoryLayout087.heartSize))
        heart.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.10, duration: 0.55),
            SKAction.scale(to: 1.0, duration: 0.55),
        ])))

        title.position = CGPoint(x: 0, y: CGFloat(VictoryLayout087.titleY))
        node.addChild(title)
        check.position = CGPoint(x: 0, y: CGFloat(VictoryLayout087.checkY))
        node.addChild(check)
        // Retrato + corazón como conjunto centrado exacto
        // (-116...116 dentro del marco ±124).
        portrait.position = CGPoint(
            x: CGFloat(VictoryLayout087.portraitCenterX),
            y: CGFloat(VictoryLayout087.portraitY))
        node.addChild(portrait)
        heart.position = CGPoint(
            x: CGFloat(VictoryLayout087.heartCenterX),
            y: CGFloat(VictoryLayout087.portraitY))
        node.addChild(heart)
        // Solo boss: el dato esencial del fragmento, sin novela.
        // En sombra ese hueco queda como aire y los botones no
        // se mueven entre pantallas.
        if isBoss {
            let frag = makeLabel(
                tx(.fragmentOf, ["\(progress.liberated.count)"]),
                size: CGFloat(VictoryLayout087.fragmentFontSize),
                color: gold, wrapWidth: MenuStyle.contentWidth)
            frag.position = CGPoint(
                x: 0, y: CGFloat(VictoryLayout087.fragmentY))
            node.addChild(frag)
        }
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
        var primary: SKNode?
        switch dest {
        case .bestiary(let level):
            victoryBestiaryLevel = level
            primary = makeButton(
                name: "btnVictoryBestiary", text: tx(.viewInBestiary),
                width: CGFloat(VictoryLayout087.primaryWidth),
                height: CGFloat(VictoryLayout087.primaryHeight),
                fontSize: CGFloat(VictoryLayout087.primaryFontSize),
                active: true)
        case .nextNode(let n):
            victoryNextNode = n
            primary = makeButton(
                name: "btnNext", text: tx(.nextNode),
                width: CGFloat(VictoryLayout087.primaryWidth),
                height: CGFloat(VictoryLayout087.primaryHeight),
                fontSize: CGFloat(VictoryLayout087.primaryFontSize),
                active: true)
        case .map:
            primary = nil
        }
        if let p = primary {
            p.position = CGPoint(x: 0, y: CGFloat(VictoryLayout087.primaryY))
            node.addChild(p)
        }
        // Pareja Mapa/Rejugar 120x52 en piedra monumental como
        // «Siguiente nodo» (0.8.7): textura `boton-piedra`
        // forzada, texto centrado, hit completo; se hunde, se
        // enciende en oro y suena a piedra como el principal.
        // FUERA los rectángulos oscuros con rombos de la losa
        // dibujada. Conjunto ±124 exacto dentro del marco.
        let mapBtn = makeButton(
            name: "btnMap", text: tx(.mapButton),
            width: CGFloat(VictoryLayout087.pairWidth),
            height: CGFloat(VictoryLayout087.pairHeight),
            fontSize: CGFloat(VictoryLayout087.pairFontSize),
            forceTexture: true)
        mapBtn.position = CGPoint(
            x: -CGFloat(VictoryLayout087.pairCenterX),
            y: CGFloat(VictoryLayout087.pairY))
        node.addChild(mapBtn)
        let again = makeButton(
            name: "btnRetry", text: tx(.replayNode),
            width: CGFloat(VictoryLayout087.pairWidth),
            height: CGFloat(VictoryLayout087.pairHeight),
            fontSize: CGFloat(VictoryLayout087.pairFontSize),
            forceTexture: true)
        again.position = CGPoint(
            x: CGFloat(VictoryLayout087.pairCenterX),
            y: CGFloat(VictoryLayout087.pairY))
        node.addChild(again)
    }

    func showCombatDefeat(_ spec: LevelSpec) {
        let isBoss = AdventureLoop.isBossNode(currentNode())
        let seg = AdventureLoop.segmentOf(node: currentNode())
        let caos = combatDifficulty == .chaos
        // 0.8.2: bloque centralizado dentro del marco interior
        // (DefeatLayout082, panel 510, interior ±231). Sin coquí
        // en menús (menú A).
        let node = makeContainedMenu(
            panelHeight: CGFloat(DefeatLayout082.panelContentHeight),
            dim: 0.45)
        let title = makeLabel(
            tx(isBoss ? .defeatBossTitle : .defeatShadowTitle),
            size: CGFloat(DefeatLayout082.titleFontSize),
            color: caos ? HUDPalette.cristal : gold,
            wrapWidth: MenuStyle.contentWidth, display: true)
        let portrait = framedPortrait(
            image: spec.number > 100 ? "sombra-spawn" : spec.enemyImage,
            level: seg + 1,
            portraitD: CGFloat(DefeatLayout082.portraitD))
        let line = makeLabel(isBoss
            ? tx(.defeatBossLine, [spec.placeName(in: language)])
            : tx(.defeatShadowLine, ["\(currentNode())"]),
            size: 16, heavy: false, wrapWidth: MenuStyle.contentWidth)
        let retry = makeButton(
            name: "btnRetry", text: tx(.retryNow),
            width: CGFloat(DefeatLayout082.retryWidth),
            height: CGFloat(DefeatLayout082.retryHeight),
            fontSize: 19, active: true)
        // Back/Atrás 160x48 con textura (0.8.3, tx(.back); el
        // nombre interno btnMap y su handler no cambian). La
        // pareja Mapa/Rejugar de victoria sí se queda con Mapa:
        // es acción, no volver.
        let map = makeButton(
            name: "btnMap", text: tx(.back),
            width: CGFloat(DefeatLayout082.mapWidth),
            height: CGFloat(DefeatLayout082.mapHeight), fontSize: 17)
        title.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.titleY))
        node.addChild(title)
        portrait.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.portraitY))
        node.addChild(portrait)
        if caos {
            let marca = safeSprite("caos-marca", fallback: HUDPalette.cristal)
            marca.size = CGSize(width: 50, height: 50)
            marca.position = CGPoint(x: 62, y: 160)
            marca.zPosition = 3
            node.addChild(marca)
        }
        line.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.lineY))
        node.addChild(line)
        retry.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.retryY))
        node.addChild(retry)
        map.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.mapY))
        node.addChild(map)
        let animo = makeLabel(tx(.caonaNoGiveUp), size: 15.5,
                              color: ink.withAlphaComponent(0.85), heavy: false)
        animo.position = CGPoint(
            x: 0, y: CGFloat(DefeatLayout082.encouragementY))
        node.addChild(animo)
    }

    // MARK: - Botones de menú

    /// Etiquetas vivas del HUD en el idioma nuevo (línea y +LÍNEA);
    /// el resto de pantallas se repinta al abrirse.
    func refreshLocalizedHUDLabels() {
        lineLabel.text = tx(.lineLabel)
        if let label = btnLine.childNode(withName: "//btnLabel") as? SKLabelNode {
            label.text = tx(.addLineButton)
        }
        updateHUD()
    }

    func handleMenuButton(_ name: String) {
        let defaults = UserDefaults.standard
        // 0.7.0, botones por prefijo: nodos del mapa (sombras y jefes),
        // nodos grandes (tramos), botón de retar al jefe y teclado de
        // Desarrollador (el switch de abajo no los cubre).
        if name.hasPrefix("btnNode"), let n = Int(name.dropFirst(7)) {
            if progress.canPlayNode(n) {
                playStone()
                showDifficulty(level: n)
            } else {
                // 0.8.3: golpe sordo de piedra al tocar un nodo
                // bloqueado del mapa (respeta sonido apagado:
                // SoundEngine.play ya guarda enabled).
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(AdventureLoop.isBossNode(n)
                    ? .completeShadowsFirst : .freePreviousNode),
                    at: boardCenter, size: 17, color: ink)
            }
            return
        }
        if name.hasPrefix("btnBigSeg"), let seg = Int(name.dropFirst(9)) {
            if !progress.isSegmentOpen(seg, difficulty: .normal) {
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.lockedSegmentMessage),
                             at: boardCenter, size: 17, color: ink)
            } else {
                playStone()
                expandedSegment = expandedSegment == seg ? nil : seg
                showMap()
            }
            return
        }
        if name.hasPrefix("btnBoss"), let seg = Int(name.dropFirst(7)) {
            guard let boss = AdventureLoop.bossNode(inSegment: seg) else { return }
            if progress.canChallengeBoss(level: seg + 1, difficulty: .normal) {
                playStone()
                showDifficulty(level: boss)
            } else {
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.completeShadowsFirst),
                             at: boardCenter, size: 17, color: ink)
            }
            return
        }
        if name.hasPrefix("btnDevDigit"), let d = name.last, d.isNumber {
            let ok = devLock.enterDigit(d)
            if ok {
                UserDefaults.standard.set(true, forKey: GameKeys.developerUnlocked)
                devCodeMode = false
                playStone()
            } else {
                SoundEngine.shared.play("denied")
            }
            showSettings()
            return
        }
        switch name {
        case "btnLangES", "btnLangEN":
            // Primera apertura: guardar y al título en ese idioma.
            language = name == "btnLangES" ? .es : .en
            LanguageStore.save(language)
            playStone()
            refreshLocalizedHUDLabels()
            showTitle()
        case "btnLanguage":
            // Ajustes: alternar, guardar y repintar Ajustes entero.
            language = language.other
            LanguageStore.save(language)
            playStone()
            refreshLocalizedHUDLabels()
            showSettings()
        case "btnPressStart":
            playStone()
            SoundEngine.shared.play("coqui", volume: 0.5)
            showMenu()
        case "btnMenu":
            playStone()
            devWipeArmed = false
            devCodeMode = false
            showMenu()
        case "btnSettings":
            playStone()
            showSettings()
        case "btnFree":
            // Modo Libre es solo la Mina Libre de siempre (sin Caos).
            playStone()
            setBoardVisible(true)
            startGame()
        case "btnBestiary":
            playStone()
            showBestiary()
        case "btnDaily":
            let reto = dailyChallengeToday()
            // 0.7.0: el reto de hoy es un SPAWN (nodo), no un jefe. Si
            // el nodo está bloqueado no se juega a escondidas ni se salta
            // la progresión; se dice y ya.
            if progress.canPlayNode(reto.node) {
                playStone()
                startCombat(level: reto.node, difficulty: .normal, daily: reto)
            } else {
                // 0.8.4: golpe sordo de piedra, como nodo bloqueado.
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.dailyLockedMessage, ["\(reto.node)"]),
                             at: boardCenter, size: 16, color: ink)
            }
        case "btnDiffNormal":
            playStone()
            startCombat(level: pendingLevel, difficulty: .normal)
        case "btnDiffHard":
            if progress.canPlayNode(pendingLevel, difficulty: .hard) {
                playStone()
                startCombat(level: pendingLevel, difficulty: .hard)
            } else {
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.completeNormalFirst),
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnDiffChaos":
            if progress.canPlayNode(pendingLevel, difficulty: .chaos) {
                playStone()
                startCombat(level: pendingLevel, difficulty: .chaos)
            } else {
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.completeHardFirst),
                             at: boardCenter, size: 17, color: ink)
            }
        case "btnDiffBack":
            playStone()
            showMap()
        case "btnDevClear":
            devLock.lock()
            playStone()
            showSettings()
        case "btnDevClose":
            devCodeMode = false
            playStone()
            showSettings()
        case "btnDevLock":
            devCodeMode = true
            playStone()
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
                SoundEngine.shared.enabled = true
                vibracion = true
                sensibilidadAlta = false
                playStone()
                showTitle()
            } else {
                devWipeArmed = true
                SoundEngine.shared.play("warning", volume: 0.6)
                showSettings()
            }
        case "btnBestPrev":
            bestiaryPage = bestiaryPage <= 1 ? 5 : bestiaryPage - 1
            playStone()
            showBestiary()
        case "btnBestNext":
            bestiaryPage = bestiaryPage >= 5 ? 1 : bestiaryPage + 1
            playStone()
            showBestiary()
        case "btnPlay":
            playStone()
            // El mapa abre en el tramo del primer nodo sin liberar.
            expandedSegment = AdventureLoop.segmentOf(node: progress.firstIncompleteNode())
            showMap()
        case "btnMina", "btnAgain":
            playStone()
            setBoardVisible(true)
            startGame()
        case "btnStartLevel":
            playStone()
            beginCombat()
        case "btnNext":
            // 0.7.0: "Siguiente nodo ›" abre el SELECTOR de ese nodo
            // (el jugador elige Normal/Hard/Caos), no una pelea directa.
            playStone()
            if let n = victoryNextNode {
                victoryNextNode = nil
                showDifficulty(level: n)
            }
        case "btnVictoryBestiary":
            // 0.7.0, LIBERACIÓN AUTOMÁTICA: directo a su entrada del
            // Bestiario (sin pantalla de selección: no existe).
            playStone()
            if let level = victoryBestiaryLevel {
                bestiaryPage = level
            }
            showBestiary()
        case "btnRetry":
            // 0.7.0, REINTENTO RÁPIDO: sin pasar otra vez por la intro
            // ni por el mapa, con la misma dificultad y el mismo reto
            // diario si los había (lo guardó `startCombat`).
            playStone()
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
            playStone()
            showMap()   // resetea offsets y relojes: nada zombi
        case "btnHome":
            playStone()
            showTitle()
        case "btnExit":
            playStone()
            if inCombat { showMap() } else { showTitle() }
        case "btnResume":
            playStone()
            clearOverlay()
            setCaonaHUDVisible(true)
            state = .playing
            candidate = nil
            // 0.8.5: sin offset manual; al volver, la gravedad es
            // la del sensor. Si viraste el celular en pausa (o
            // pediste centrar), el mundo vira como giro del sensor.
            centerRequestedInPause = false
            syncGravityWithSensor(atStart: false)
        case "btnRestart":
            playStone()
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
            playStone()
            if state == .settings { showSettings() } else { showPause() }
        case "btnSound":
            SoundEngine.shared.enabled.toggle()
            defaults.set(SoundEngine.shared.enabled, forKey: "sonido")
            if SoundEngine.shared.enabled {
                SoundEngine.shared.startAmbience()
                playStone()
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
            if let sensed = sensedGravity() { physicalGravity = sensed }
            centerRequestedInPause = true
            playStone()
            showPause()
        default:
            break
        }
    }
}
