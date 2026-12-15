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
        let checks = visibleProgress.checksFor(n)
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
        if visibleProgress.isLiberated(level) {
            return ["juey-sano","culebron-sano","mucaro-sano","sapo-sano","liberado-cotorra","liberado-murcielago","liberado-manati","liberado-carey","liberado-iguana","liberado-guaraguao","diario-sombras","diario-quebrantador"][max(0, min(11, level - 1))]
        }
        return ["boss-mira-juey","boss-mira-culebron","boss-mira-mucaro","boss-mira-sapo","liberado-cotorra","liberado-murcielago","liberado-manati","liberado-carey","liberado-iguana","liberado-guaraguao","diario-sombras","diario-quebrantador"][max(0, min(11, level - 1))]
    }

    /// 0.9.6 sugerencia 1: frame según poder del animal —
    /// Juey rocas, Guabá raíces, Culebrón cristal, Múcaro
    /// oscuridad, Sapo lodo.
    func frameImageName(level: Int) -> String {
        AnimalPowerFrame096.frameImage(level: level)
    }

    /// Emblema circular del poder, cresta centrada arriba
    /// del frame: piedra con filo de oro e icono recortado en
    /// círculo. No tapa la cara ni el nombre de abajo.
    func powerBadgeNode(level: Int, portraitD d: CGFloat) -> SKNode {
        let badge = d * CGFloat(AnimalPowerFrame096.badgeSideRatio)
        let node = SKNode()
        let fondo = SKShapeNode(circleOfRadius: badge / 2)
        fondo.fillColor = HUDPalette.piedraHondo
        fondo.strokeColor = gold.withAlphaComponent(0.90)
        fondo.lineWidth = max(1.2, badge * 0.06)
        node.addChild(fondo)
        let crop = SKCropNode()
        let mascara = SKShapeNode(
            circleOfRadius: max(3, badge / 2 - 1.5))
        mascara.fillColor = .white
        mascara.strokeColor = .clear
        crop.maskNode = mascara
        if level == 4 {
            // Oscuridad del múcaro: luna creciente de oro pálido
            // sobre el fondo de piedra, sin marca violeta.
            let luna = SKShapeNode(
                circleOfRadius: badge * 0.30)
            luna.fillColor = UIColor(red: 0.92, green: 0.85,
                                     blue: 0.62, alpha: 1)
            luna.strokeColor = .clear
            luna.position = CGPoint(x: -badge * 0.06, y: 0)
            crop.addChild(luna)
            let sombra = SKShapeNode(
                circleOfRadius: badge * 0.26)
            sombra.fillColor = HUDPalette.piedraHondo
            sombra.strokeColor = .clear
            sombra.position = CGPoint(x: badge * 0.10,
                                      y: badge * 0.08)
            crop.addChild(sombra)
        } else {
            let icono = safeSprite(
                AnimalPowerFrame096.badgeImage(level: level),
                fallback: gold)
            icono.size = CGSize(width: badge * 0.86,
                                height: badge * 0.86)
            if level == 5 {
                // Lodo: roca teñida de marrón oscuro y húmedo.
                icono.color = UIColor(red: 0.36, green: 0.24,
                                      blue: 0.13, alpha: 1)
                icono.colorBlendFactor = 0.55
            }
            crop.addChild(icono)
        }
        crop.zPosition = 1
        node.addChild(crop)
        node.position = CGPoint(
            x: 0,
            y: d * CGFloat(AnimalPowerFrame096.badgeCenterYRatio))
        node.zPosition = 3
        return node
    }

    /// Retrato con marco elemental, composición de concepts/0.8.0:
    /// retrato circular de diámetro D debajo y marco de
    /// 1,694D x 1,506D encima (apertura Ø0,882D: el borde del
    /// retrato queda bajo el filo de oro interior, el animal no se
    /// tapa). El nodo mide lo que el marco: quien coloca reserva
    /// ese sitio (nodo grande del mapa D=52 -> marco 88x78; cerrado
    /// D=30 -> 51x45 en fila de 50; Bestiario D=80 -> 135x121).
    func framedPortrait(image name: String, level: Int,
                        portraitD d: CGFloat, alpha: CGFloat = 1,
                        powerBadge: Bool = false) -> SKNode {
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
        if powerBadge {
            node.addChild(powerBadgeNode(level: level, portraitD: d))
        }
        node.alpha = alpha
        return node
    }

    /// 0.9.6: portrait de Sombras según dificultad, UN solo
    /// círculo con su marco pintado en el arte aprobado y alfa
    /// fuera del círculo. Sin marco elemental, sin marco Hard
    /// cuadrado y sin marca/halo violeta encima.
    func shadowPortrait(difficulty: Difficulty,
                        side: CGFloat) -> SKSpriteNode {
        let img = safeSprite(
            ShadowPortrait096.imageName(difficulty: difficulty),
            fallback: UIColor(red: 0.25, green: 0.18,
                              blue: 0.35, alpha: 1))
        img.size = CGSize(width: side, height: side)
        return img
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
        setBackground("intro-1.0.0")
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
            forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "0.9.7"
        let version = makeLabel(versionText, size: 12,
                                color: MenuStyle.titleColor, heavy: false)
        version.alpha = 0.8
        version.position = CGPoint(x: playerW / 2 - 32, y: -playerH / 2 + 24)
        node.addChild(version)
    }

    // MARK: - Menú principal: 6 botones limpios, sin iconos (Parte 3)

    /// Reto de hoy (el botón del menú no lleva descripción, 0.8.1).
    func dailyChallengeToday() -> DailyChallenge {
        let cal = Calendar.current
        let now = Date()
        return DailyChallenge.forDate(
            dayOfYear: cal.ordinality(of: .day, in: .year, for: now) ?? 1,
            dayOfMonth: cal.component(.day, from: now))
    }

    func showMenu() {
        // 0.9.6: volver al menú principal cierra Desarrollador;
        // en Ajustes se pide el código otra vez. Los
        // interruptores dev guardados siguen mandando.
        relockDeveloper()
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
        // no le gustaron en pantalla. Seis botones de piedra
        // limpios, texto centrado (145/87/29/-29/-87/-145, Parte 3), sin
        // descripción y sin fragmentos/piedritas. Si el Desafío
        // Diario aún no se desbloqueó, su botón se ve MÁS OSCURO
        // (alfa MainMenuLayout084.dailyLockedAlpha) en vez de
        // candado; al tocarlo, golpe sordo de piedra sin entrar.
        SoundEngine.shared.stopMusic()
        let node = makeContainedMenu(
            panelHeight: CGFloat(MainMenuLayout090.panelContentHeight),
            dim: 0.0)
        node.zRotation = 0
        let reto = dailyChallengeToday()
        // 6 botones con Diario/Journal (Parte 3), sin iconos:
        // piedra limpia, texto centrado, bloque re-centrado
        // (145/87/29/-29/-87/-145, MainMenuLayout090).
        let items: [(String, L10nKey, Bool)] = [
            ("btnPlay", .adventure, true),
            ("btnFree", .freeMode, false),
            ("btnVChallenges", .dailyChallenge, false),
            ("btnVGuerraMenu", .dailyChallenge, false),
            ("btnJournal", .journal, false),
            ("btnVGallery", .dailyChallenge, false),
            ("btnSettings", .settings, false),
        ]
        for (i, item) in items.enumerated() {
            let b = makeButton(
                name: item.0, text: item.0 == "btnVGuerraMenu" ? t100("Multijugador","Multiplayer") : item.0 == "btnVGallery" ? t100("Galería","Gallery") : tx(item.1),
                width: CGFloat(MainMenuLayout090.buttonWidth),
                height: CGFloat(MainMenuLayout090.buttonHeight),
                fontSize: CGFloat(MainMenuLayout090.buttonFontSize),
                active: item.2)
            b.position = CGPoint(
                x: 0, y: CGFloat(MainMenuLayout090.buttonY(index: i)))
            if item.0 == "btnDailyX", !visibleProgress.canPlayNode(reto.node) {
                b.alpha = CGFloat(MainMenuLayout084.dailyLockedAlpha)
            }
            node.addChild(b)
        }
        // 1.0.0 b30: SIN récord en el menú principal (tapaba
        // Ajustes); el récord vive dentro de Free Mode.
    }

    // MARK: - Ajustes / Bestiario / Dificultad (0.7.1, panel contenido)

    func showSettings() {
        state = .settings
        // 0.8.2 (fotos de William): título DENTRO del marco interior,
        // bloque centralizado, SIN nota inferior y UN solo borrado
        // (el de Desarrollador). Parte 3: 7 botones con «Tutorial:
        // repetir», bloque re-centrado (SettingsLayout090, panel
        // contenido 510, visual 590, marco interior ±231).
        let node = makeContainedMenu(
            panelHeight: CGFloat(SettingsLayout090.panelContentHeight))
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
            // 0.9.5: los puntos se guardan y solo se repintan al
            // teclear (refreshDevDots): la pantalla NO se recrea.
            devDotNodes = []
            for i in 0..<4 {
                let punto = SKShapeNode(circleOfRadius: 9)
                punto.fillColor = i < devLock.buffer.count
                    ? gold : UIColor.black.withAlphaComponent(0.6)
                punto.strokeColor = gold.withAlphaComponent(0.7)
                punto.lineWidth = 1.5
                punto.position = CGPoint(x: CGFloat(i) * 30 - 45, y: 118)
                node.addChild(punto)
                devDotNodes.append(punto)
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
            size: CGFloat(SettingsLayout090.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(SettingsLayout090.titleY))
        node.addChild(title)
        let desbloqueado = devLock.unlocked
        let siNo = { (v: Bool) in self.tx(v ? .yes : .no) }
        // 7 botones: Sonido, Vibración, Sensibilidad, Idioma,
        // Desarrollador (candado / Borrar todo / confirmación corta
        // armada a 16 pt DENTRO del botón), Tutorial: repetir
        // (Parte 3) y Back/Atrás (0.8.3, tx(.back); el nombre
        // interno btnMenu no cambia). Nada abajo.
        let fuente = CGFloat(SettingsLayout090.buttonFontSize)
        var items: [(String, String, CGFloat)] = [
            ("btnMusic", t100("Música: ", "Music: ") + siNo(SoundEngine.shared.musicEnabled), fuente),
            ("btnSound", t100("Efectos: ", "Effects: ") + siNo(SoundEngine.shared.enabled), fuente),
            ("btnHaptics", t100("Vibración: ", "Vibration: ") + v101VibrationText, fuente),
            ("btnSens", tx(.sensitivitySetting,
                           [tx(sensibilidadAlta ? .sensitivityHigh : .sensitivityNormal)]), fuente),
            ("btnLanguage", tx(.languageSetting, [language.nativeName]), fuente),
        ]
        if desbloqueado {
            // 0.9.5: toggle NO destructivo de desbloqueo total;
            // al apagarlo vuelve el progreso real guardado.
            items.append(("btnDevUnlockAll",
                          tx(.developerUnlockAll,
                             [devUnlockAll ? "ON" : "OFF"]), fuente))
            // 0.9.6 sugerencia 2: barras llenas para probar
            // supers y Kukú en cada pelea.
            items.append(("btnDevFullBars",
                          tx(.developerFullBars,
                             [devFullBars ? "ON" : "OFF"]), fuente))
            items.append(("btnDevWipe",
                          devWipeArmed ? tx(.developerWipeConfirm)
                                       : tx(.developerWipe),
                          devWipeArmed
                            ? CGFloat(SettingsLayout090.wipeConfirmFontSize)
                            : fuente))
        } else {
            // 0.9.5: SIN candado visual junto a Desarrollador.
            items.append(("btnDevLock", tx(.developerLocked), fuente))
        }
        items.append(("btnTutorialReplay", t100("Tutorial", "Tutorial"), fuente))
        items.append(("btnVHistoria", t100("Historia","Story"), fuente))
        items.append(("btnVCreditos", t100("Créditos","Credits"), fuente))
        items.append(("btnMenu", tx(.back), fuente))
        // 7 botones (128/-52) o 9 con dev abierto (140/-196,
        // 0.9.6), centrados en x=0 dentro del marco.
        // Fit dinámico centrado: ningún botón se sale ni tapa otro.
        let paso = min(42.0, 356.0 / Double(max(1, items.count - 1)))
        for (i, item) in items.enumerated() {
            let b = makeButton(
                name: item.0, text: item.1,
                width: CGFloat(SettingsLayout090.buttonWidth),
                height: CGFloat(paso - 5),
                fontSize: min(item.2, CGFloat(paso - 13)))
            b.position = CGPoint(
                x: 0, y: CGFloat(148 - Double(i) * paso))
            node.addChild(b)
        }
    }

    /// 0.9.5: repinta SOLO los puntos del keypad dev. La
    /// pantalla no se recrea al teclear: sin flash ni parpadeo.
    func refreshDevDots() {
        for (i, punto) in devDotNodes.enumerated() {
            punto.fillColor = i < devLock.buffer.count
                ? gold : UIColor.black.withAlphaComponent(0.6)
        }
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
            ? LevelSpec.bossName(level: seg >= 11 ? 12 : seg + 1, in: language)
            : tx(.shadowsTitle)
        // 0.8.2: bloque centralizado dentro del marco interior
        // (DifficultyLayout082, panel 500, interior ±226).
        let node = makeContainedMenu(
            panelHeight: CGFloat(DifficultyLayout082.panelContentHeight))

        // Retrato con marco elemental del tramo, sobre el título:
        // la selección se lee como el mismo animal del mapa.
        // 0.9.6: Sombras con la negra sola (aún no se escogió
        // dificultad), centrada y sin marco/halo añadido.
        let retrato: SKNode = isBoss
            ? framedPortrait(
                image: bigNodeImageName(level: seg + 1),
                level: seg + 1,
                portraitD: CGFloat(DifficultyLayout082.portraitD))
            : shadowPortrait(
                difficulty: .normal,
                side: CGFloat(ShadowPortrait096.difficultySide))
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
            ("btnDiffNormal", .normal, visibleProgress.canPlayNode(level, difficulty: .normal),
             visibleProgress.checkMark(node: level, difficulty: .normal).done),
            ("btnDiffHard", .hard, visibleProgress.canPlayNode(level, difficulty: .hard),
             visibleProgress.checkMark(node: level, difficulty: .hard).done),
            ("btnDiffChaos", .chaos, visibleProgress.canPlayNode(level, difficulty: .chaos),
             visibleProgress.checkMark(node: level, difficulty: .chaos).done),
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
                               textColor: d.1 == .chaos ? gold : nil,
                               active: d.1 == .normal,
                               forceDrawnSlab: true)
            b.position = CGPoint(x: 0, y: y)
            // 0.8.6: sin candado en opciones no disponibles; se ven
            // más oscuras hasta ser accesibles (como el Daily).
            b.alpha = CGFloat(d.2
                ? DifficultyLayout086.unlockedOptionAlpha
                : DifficultyLayout086.lockedOptionAlpha)
            node.addChild(b)
        }
        // 0.9.3: sin explicación de Caos; solo la nota de desbloqueo
        // cuando una dificultad aún está cerrada, centrada.
        let notaText: String? = !dificultades[2].2 ? tx(.chaosUnlockNote)
            : (!dificultades[1].2 ? tx(.hardUnlockNote) : nil)
        if let notaText = notaText {
            let nota = makeLabel(notaText, size: 14.5,
                                 color: ink.withAlphaComponent(0.85),
                                 heavy: false,
                                 wrapWidth: MenuStyle.contentWidth)
            nota.position = CGPoint(x: 0,
                                    y: CGFloat(DifficultyLayout082.noteY))
            node.addChild(nota)
        }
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
        let open = visibleProgress.canPlayNode(n)
        let done = visibleProgress.isNodeLiberated(n)
        // Mejor dificultad ganada manda en el borde (0.8.5).
        let mejor = MapBorder085.bestDifficulty(
            normalDone: done,
            hardDone: visibleProgress.isNodeHardLiberated(n),
            chaosDone: visibleProgress.isNodeChaosLiberated(n))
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
        // 1.0.2: nivel pasado = círculo del color de su mejor
        // dificultad (Normal verde, Hard rojo, Caos dorado),
        // centrado tras el número.
        if mejor != nil {
            let circulo = SKShapeNode(circleOfRadius: 15)
            circulo.fillColor = borde.withAlphaComponent(0.28)
            circulo.strokeColor = borde
            circulo.lineWidth = 2.5
            circulo.zPosition = 0
            inner.addChild(circulo)
        }
        // 1.0.4: Kukú ya no va pegado a la tableta; camina por
        // el camino serpiente hasta este nodo (showMap).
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
    /// 0.9.7 HISTORIA primera vez Adventure: foto a pantalla
    /// completa, solo título + texto centrado abajo, tocar en
    /// cualquier parte sigue y Saltar va directo al mapa.
    func showStoryIntro() {
        state = .menu
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        let node = makeContainedMenu(panelHeight: 510, dim: 0.0)
        node.zRotation = 0
        let idx = max(0, min(3, storyIntroPage))
        let foto = safeSprite("historia-\(idx + 1)",
                              fallback: gemColor(2))
        foto.size = CGSize(width: size.width, height: size.height)
        foto.position = .zero
        foto.zPosition = 1   // sobre el panel contenido
        node.addChild(foto)
        let velo = SKShapeNode(rectOf: CGSize(width: size.width,
                                              height: 190))
        velo.fillColor = UIColor.black.withAlphaComponent(0.62)
        velo.strokeColor = .clear
        velo.position = CGPoint(x: 0, y: -size.height / 2 + 95)
        velo.zPosition = 2
        node.addChild(velo)
        let titulos: [L10nKey] = [.story1Title, .story2Title,
                                  .story3Title, .story4Title]
        let textos: [L10nKey] = [.story1Text, .story2Text,
                                 .story3Text, .story4Text]
        let titulo = makeLabel(tx(titulos[idx]), size: 26,
                               color: gold, wrapWidth: size.width - 40,
                               display: true)
        titulo.zPosition = 3
        titulo.position = CGPoint(x: 0, y: -size.height / 2 + 150)
        node.addChild(titulo)
        let texto = makeLabel(tx(textos[idx]), size: 16,
                              color: ink, heavy: false,
                              wrapWidth: size.width - 48)
        texto.zPosition = 3
        texto.position = CGPoint(x: 0, y: -size.height / 2 + 98)
        node.addChild(texto)
        let toca = makeLabel(tx(.storyTap), size: 14, color: gold,
                             heavy: false)
        toca.zPosition = 3
        toca.position = CGPoint(x: 0, y: -size.height / 2 + 36)
        node.addChild(toca)
        // Toque en cualquier parte = seguir (hit completo).
        let todo = SKNode()
        todo.name = "btnStoryNext"
        registerHit(todo, width: size.width, height: size.height)
        node.addChild(todo)
        let saltar = makeButton(name: "btnStorySkip",
                                text: tx(.storySkip),
                                width: 110, height: 44,
                                fontSize: 16, forceTexture: true)
        saltar.zPosition = 4
        saltar.position = CGPoint(x: size.width / 2 - 70,
                                  y: size.height / 2 - 60)
        node.addChild(saltar)
    }

    func showMap() {
        SoundEngine.shared.stopMusic()
        state = .map
        mode = .mina
        combat = nil
        levelSpec = nil
        hudNode.isHidden = true
        setCaonaHUDVisible(false)
        clearGems()
        resetOrientation()
        setBoardVisible(false)
        setBackground("fondo-mapa-ceiba")  // 1.0.2 pasadizo Ceiba aprobado
        let node = makeContainedMenu(
            panelHeight: CGFloat(MapLayout085.panelContentHeight), dim: 0.0)
        node.zRotation = 0
        if expandedSegment == nil {
            expandedSegment = AdventureLoop.segmentOf(node: visibleProgress.firstIncompleteNode())
        }

        let title = makeLabel(
            tx(.adventureTitle),
            size: CGFloat(MapLayout085.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(
            x: 0, y: CGFloat(AdventureLayout104.titleY))
        node.addChild(title)
        // 1.0.1: mapa por PÁGINAS de 5 animales; última página
        // Sombras finales + El Quebrantador. Flechas junto a Atrás.
        let pagina = expandedSegment.map { min(2, max(0, $0) / 5) }
            ?? (v101MapPage >= 0 ? min(2, v101MapPage) : 0)
        v101MapPage = pagina
        // 1.0.4: progreso de zona centrado arriba (sugerencia
        // aprobada) con barra piedra/oro del pasadizo.
        let zonaActual = max(0, min(11, expandedSegment ?? 0))
        let pageLabel = makeLabel(
            t100("Zona \(zonaActual + 1) de 12 · página \(pagina + 1) de 3",
                 "Zone \(zonaActual + 1) of 12 · page \(pagina + 1) of 3"),
            size: 14, color: gold)
        pageLabel.position = CGPoint(
            x: 0, y: CGFloat(AdventureLayout104.zoneY))
        node.addChild(pageLabel)
        let barraFondo = SKShapeNode(
            rectOf: CGSize(width: 184, height: 8), cornerRadius: 4)
        barraFondo.fillColor = UIColor(red: 0.16, green: 0.12,
                                       blue: 0.08, alpha: 0.95)
        barraFondo.strokeColor = gold.withAlphaComponent(0.55)
        barraFondo.lineWidth = 1.2
        barraFondo.position = CGPoint(
            x: 0, y: CGFloat(AdventureLayout104.progressBarY))
        node.addChild(barraFondo)
        let avance = CGFloat(zonaActual + 1) / 12
        let barra = SKShapeNode(
            rectOf: CGSize(width: max(8, 180 * avance), height: 5),
            cornerRadius: 2.5)
        barra.fillColor = gold
        barra.strokeColor = .clear
        barra.position = CGPoint(
            x: -90 + max(8, 180 * avance) / 2,
            y: CGFloat(AdventureLayout104.progressBarY))
        node.addChild(barra)
        // 0.8.4: sin ningún contador de sombras en el mapa.

        // 5 filas dentro del marco: la expandida (180) enseña sus
        // 10 tabletas y las cerradas miden 38; total
        // 180 + 4*38 + 4*2 de huecos = 340, de 168 a -172.
        let segsPagina = pagina == 0 ? Array(0..<5)
            : pagina == 1 ? Array(5..<10) : [10, 11]
        func alturaFila(_ seg: Int) -> CGFloat {
            expandedSegment == seg
                ? (seg == 10
                    ? CGFloat(AdventureLayout104.finalShadowsHeight)
                    : CGFloat(AdventureLayout104.expandedHeight))
                : CGFloat(AdventureLayout104.closedHeight)
        }
        let totalFilas = segsPagina.reduce(CGFloat(0)) { $0 + alturaFila($1) + 2 } - 2
        var y: CGFloat = CGFloat(AdventureLayout104.rowsTopY)
            - max(0, (CGFloat(AdventureLayout104.rowsAreaHeight) - totalFilas) / 2)
        for seg in segsPagina {
            let st = visibleProgress.segmentState(seg)
            let level = seg + 1
            let expandido = expandedSegment == seg
            let h: CGFloat = alturaFila(seg)
            // Dificultad ganada por tramo (portrait+nombre+dificultad)
            let difTexto: String = {
                func marca(_ ok: Bool) -> String { ok ? " ✓" : "" }
                if seg == 10 {
                    return "Normal" + marca(visibleProgress.segmentSpawnCount(10, difficulty: .normal) >= 20)
                        + " · Hard" + marca(visibleProgress.segmentSpawnCount(10, difficulty: .hard) >= 20)
                        + " · Caos" + marca(visibleProgress.segmentSpawnCount(10, difficulty: .chaos) >= 20)
                }
                if seg == 11 {
                    return "Normal" + marca(visibleProgress.nodesLiberated.contains(133))
                        + " · Hard" + marca(visibleProgress.nodesHardLiberated.contains(133))
                        + " · Caos" + marca(visibleProgress.nodesChaosLiberated.contains(133))
                }
                return "Normal" + marca(visibleProgress.isLiberated(level))
                    + " · Hard" + marca(visibleProgress.isHardLiberated(level))
                    + " · Caos" + marca(visibleProgress.isChaosLiberated(level))
            }()
            let cy = y - h / 2
            let fila = SKNode()
            fila.name = "btnBigSeg\(seg)"
            registerHit(fila, width: CGFloat(MapLayout085.rowWidth),
                        height: h)
            fila.position = CGPoint(x: 0, y: cy)
            node.addChild(fila)
            if expandido {
                // 1.0.4 ZONA ILUMINADA del pasadizo: losa de piedra
                // con resplandor dorado y cristales violetas/negros
                // en las esquinas, centrada tras todo el tramo.
                let zona = SKShapeNode(
                    rectOf: CGSize(width: 248, height: h), cornerRadius: 18)
                zona.fillColor = UIColor(red: 0.23, green: 0.17,
                                         blue: 0.10, alpha: 0.88)
                zona.strokeColor = gold.withAlphaComponent(0.85)
                zona.lineWidth = 2.4
                zona.zPosition = -3
                fila.addChild(zona)
                let resplandor = SKShapeNode(
                    rectOf: CGSize(width: 254, height: h + 6),
                    cornerRadius: 20)
                resplandor.fillColor = gold.withAlphaComponent(0.14)
                resplandor.strokeColor = .clear
                resplandor.blendMode = .add
                resplandor.zPosition = -4
                fila.addChild(resplandor)
                for (cx, cy) in [(-116.0, h / 2 - 12), (116.0, h / 2 - 12),
                                 (-116.0, -h / 2 + 12), (116.0, -h / 2 + 12)] {
                    let cristal = SKShapeNode(
                        rectOf: CGSize(width: 9, height: 9))
                    cristal.fillColor = UIColor(
                        red: 0.55, green: 0.30, blue: 0.95, alpha: 0.9)
                    cristal.strokeColor = UIColor.black.withAlphaComponent(0.7)
                    cristal.lineWidth = 1
                    cristal.zRotation = .pi / 4
                    cristal.position = CGPoint(x: CGFloat(cx), y: cy)
                    cristal.zPosition = -2
                    fila.addChild(cristal)
                }
                // Animal GRANDE con marco elemental (D=48)
                // 61x54) en x=-81, y=58, grupo de cabecera
                // centrado -111,5..111,5 sin montar la tableta 1.
                // Sin checks bajo el nombre (0.8.5): el nombre se
                // centra verticalmente con el medallón.
                // Bloqueado: alfa 0,55 y
                // candado de 16 sobre el medallón, nunca sobre el
                // nombre. Sin badge de check sobre el marco.
                // 0.9.6: sin resplandor/halo violeta tras el
                // medallón del boss; despierto lo dicen el pulso
                // del medallón y el botón de retar.
                // 0.8.5: boss liberado se nota — marco elemental
                // encendido con resplandor dorado detrás (sin
                // bolitas), distinto del boss en sombra.
                let med = framedPortrait(
                    image: bigNodeImageName(level: level),
                    level: level,
                    portraitD: CGFloat(AdventureLayout104.bigAnimalD),
                    alpha: st.locked
                        ? CGFloat(MapLayout085.expandedLockedAlpha) : 1)
                let headerY: CGFloat = seg == 10 ? 92
                    : CGFloat(AdventureLayout104.bigAnimalY)
                med.position = CGPoint(
                    x: CGFloat(AdventureLayout104.bigAnimalX),
                    y: headerY)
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
                    size: 18,
                    color: st.bossDone
                        ? UIColor(red: 1.0, green: 0.90, blue: 0.45, alpha: 1)
                        : gold, display: true)
                let anchoNombre: CGFloat = 150
                if nombre.frame.width > anchoNombre {
                    nombre.xScale = anchoNombre / nombre.frame.width
                }
                nombre.position = CGPoint(x: 32, y: headerY + 13)
                fila.addChild(nombre)
                let dif = makeLabel(difTexto, size: 12.5,
                                    color: ink.withAlphaComponent(0.9), heavy: false)
                if dif.frame.width > 165 { dif.xScale = 165 / dif.frame.width }
                dif.position = CGPoint(x: 32, y: headerY - 12)
                fila.addChild(dif)
                // 0.8.5: sin bolitas junto al nombre del boss.
                // 10 tabletas 46x40: columnas -98/-49/0/49/98,
                // filas y=6 e y=-36, rejilla centrada, número o
                // candado centrado y sin bolitas.
                let nodosGrid = seg == 11 ? [131, 132, 133]
                    : AdventureLoop.spawnNodes(inSegment: seg)
                // 1.0.4 CAMINO SERPIENTE: las tabletas se recorren
                // en S por el pasadizo (fila ida, fila vuelta),
                // unidas por un sendero de piedra; lo ya caminado
                // va en oro y lo que falta en violeta tenue.
                func posSerpiente(_ i: Int) -> CGPoint {
                    if seg == 11 {
                        return CGPoint(x: CGFloat(i - 1) * 56, y: -2)
                    }
                    let filaIdx = i / 5
                    let col = filaIdx % 2 == 0 ? i % 5 : 4 - (i % 5)
                    let yPos: CGFloat = seg == 10
                        ? CGFloat(46 - filaIdx * 37)
                        : CGFloat(AdventureLayout104.tabletRowYs[min(1, filaIdx)])
                    return CGPoint(
                        x: CGFloat(MapLayout085.tabletColumnXs[col]),
                        y: yPos)
                }
                let posiciones = nodosGrid.indices.map(posSerpiente)
                let indiceActual = st.availableNode.flatMap {
                    nodosGrid.firstIndex(of: $0)
                } ?? (nodosGrid.count - 1)
                func sendero(_ puntos: [CGPoint], color: UIColor,
                             ancho: CGFloat, z: CGFloat) {
                    guard puntos.count > 1 else { return }
                    let camino = CGMutablePath()
                    camino.move(to: puntos[0])
                    for punto in puntos.dropFirst() {
                        camino.addLine(to: punto)
                    }
                    let linea = SKShapeNode(path: camino)
                    linea.strokeColor = color
                    linea.lineWidth = ancho
                    linea.lineCap = .round
                    linea.lineJoin = .round
                    linea.fillColor = .clear
                    linea.zPosition = z
                    fila.addChild(linea)
                }
                sendero(posiciones,
                        color: UIColor(red: 0.30, green: 0.23,
                                       blue: 0.15, alpha: 0.9),
                        ancho: 11, z: -2)
                sendero(Array(posiciones.dropFirst(indiceActual)),
                        color: UIColor(red: 0.55, green: 0.30,
                                       blue: 0.95, alpha: 0.45),
                        ancho: 3.5, z: -1)
                sendero(Array(posiciones.prefix(indiceActual + 1)),
                        color: gold.withAlphaComponent(0.95),
                        ancho: 3.5, z: -1)
                for (i, n) in nodosGrid.enumerated() {
                    let sn = mapShadowNode(n, available: st.availableNode == n)
                    if seg == 10 { sn.setScale(0.85) }
                    sn.position = posiciones[i]
                    fila.addChild(sn)
                }
                // 1.0.4: Kukú CAMINA brincando por el sendero
                // desde la primera tableta hasta el nodo actual
                // (o hasta el final si el boss ya espera) y ahí
                // se queda respirando. Co-quí, nunca croa.
                let destinoKuku = st.availableNode == nil
                    ? CGPoint(x: 0, y: (seg == 10 ? -102
                        : CGFloat(AdventureLayout104.bottomY)) + 26)
                    : CGPoint(x: posiciones[indiceActual].x + 18,
                              y: posiciones[indiceActual].y + 16)
                let kuku = safeSprite("diario-kuku", fallback: gemColor(2))
                kuku.size = CGSize(width: 27, height: 27)
                kuku.zPosition = 6
                kuku.position = CGPoint(x: posiciones[0].x + 18,
                                        y: posiciones[0].y + 16)
                fila.addChild(kuku)
                var brincos: [SKAction] = []
                for i in stride(from: 1, through: indiceActual, by: 1) {
                    let punto = CGPoint(x: posiciones[i].x + 18,
                                        y: posiciones[i].y + 16)
                    brincos.append(SKAction.group([
                        SKAction.move(to: punto, duration: 0.20),
                        SKAction.sequence([
                            SKAction.scale(to: 1.18, duration: 0.10),
                            SKAction.scale(to: 1.0, duration: 0.10),
                        ]),
                    ]))
                }
                if st.availableNode == nil {
                    brincos.append(SKAction.move(to: destinoKuku,
                                                 duration: 0.35))
                }
                brincos.append(SKAction.repeatForever(SKAction.sequence([
                    SKAction.moveBy(x: 0, y: 3, duration: 0.55),
                    SKAction.moveBy(x: 0, y: -3, duration: 0.55),
                ])))
                kuku.run(SKAction.sequence(brincos))
                if st.bossDone {
                    let done = makeLabel(tx(.bossFreed), size: 15, color: gold)
                    done.position = CGPoint(
                        x: 0, y: seg == 10 ? -102 : CGFloat(AdventureLayout104.bottomY))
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
                        x: 0, y: seg == 10 ? -102 : CGFloat(AdventureLayout104.bottomY))
                    fila.addChild(retar)
                    pulseNode(med)
                }
                // 0.8.4: sin texto «boss opens at 10/10»: el boss
                // despierta a 10/10 con pulso y RETAR, y ya.
            } else {
                // 1.0.4 cerrado premium: losa de piedra centrada,
                // oscura si bloqueada, filo dorado si liberada.
                let losa = drawnSlab(
                    width: 248, height: CGFloat(AdventureLayout104.closedHeight),
                    accent: st.bossDone ? gold
                        : UIColor(red: 0.45, green: 0.36,
                                  blue: 0.16, alpha: 1),
                    sinRombos: true)
                losa.name = nil
                losa.zPosition = -2
                if st.locked { losa.alpha = 0.65 }
                fila.addChild(losa)
                // Cerrado (34 de alto): medallón D=24 (marco
                // 41x36) en x=-91, grupo medallón+nombre centrado
                // como grupo sin checks, candado de 16 sobre el
                // medallón si bloqueado.
                let med = framedPortrait(
                    image: bigNodeImageName(level: level),
                    level: level,
                    portraitD: 19,
                    alpha: st.locked
                        ? CGFloat(MapLayout085.expandedLockedAlpha) : 1)
                med.position = CGPoint(x: -98, y: 0)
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
                    size: 14.5,
                    color: st.bossDone
                        ? UIColor(red: 1.0, green: 0.90, blue: 0.45, alpha: 1)
                        : gold, display: true)
                let anchoMax: CGFloat = 165
                if nombre.frame.width > anchoMax {
                    nombre.xScale = anchoMax / nombre.frame.width
                }
                nombre.position = CGPoint(x: 18, y: 8)
                fila.addChild(nombre)
                let dif = makeLabel(difTexto, size: 10,
                                    color: ink.withAlphaComponent(0.85), heavy: false)
                if dif.frame.width > 170 { dif.xScale = 170 / dif.frame.width }
                dif.position = CGPoint(x: 18, y: -9)
                fila.addChild(dif)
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
        for (name, text, x) in [("btnMapPrev", "‹", -104.0), ("btnMapNext", "›", 104.0)] {
            let b = makeButton(name: name, text: text, width: 52, height: 40, fontSize: 20)
            b.position = CGPoint(x: CGFloat(x), y: CGFloat(MapLayout085.backY))
            b.alpha = (name == "btnMapPrev" && pagina == 0)
                || (name == "btnMapNext" && pagina == 2) ? 0.4 : 1
            node.addChild(b)
        }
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
        // 0.9.6: Sombras con UN portrait según dificultad
        // (Normal negra sola, Hard dúo, Caos fusión), centrado y
        // sin marco elemental/hard ni halo violeta. Jefe con su
        // marco elemental de siempre (D=92 -> marco 156x139).
        let portrait: SKNode = isSpawn
            ? shadowPortrait(
                difficulty: combatDifficulty,
                side: CGFloat(ShadowPortrait096.previewSide))
            : framedPortrait(
                image: spec.enemyImage,
                level: seg + 1,
                portraitD: CGFloat(LevelIntroLayout088.portraitD),
                powerBadge: true)
        // 0.9.5: en Sombras Hard/Caos la línea bajo el sello
        // explica el dúo/la fusión y sus ataques (ES/EN, centrada).
        let textoMisterio: String
        if isSpawn, hardDuoActive {
            textoMisterio = tx(.hardDuoInfo)
        } else if isSpawn, chaosFusionActive, let fight = shadowFight {
            textoMisterio = tx(.chaosFusionInfo,
                               [chaosAttackName(fight.chaosAttacks.black),
                                chaosAttackName(fight.chaosAttacks.violet)])
        } else {
            textoMisterio = spec.mysteryLine(in: language)
        }
        let misterio = makeLabel(textoMisterio, size: 15.5,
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
        // 0.9.6: sin marco Hard cuadrado ni marca Caos violeta
        // sobre el portrait, en Sombras ni en jefes. La
        // dificultad la dice el sello centrado bajo la imagen.
        let sello = makeLabel(caos ? LevelSpec.difficultyName(.chaos, in: language)
                              : (hard ? LevelSpec.difficultyName(.hard, in: language) : ""),
                              size: 19, color: caos ? gold : HUDPalette.cristal, display: true)
        sello.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.sealY))
        node.addChild(sello)
        misterio.position = CGPoint(x: 0, y: CGFloat(LevelIntroLayout088.mysteryY))
        node.addChild(misterio)
        // Parte 2: fila de amuletos en la previa (piedra centrada,
        // bloqueado oscuro sin candado); Empezar/Atrás bajan para
        // hacerle sitio dentro del marco interior (±231).
        loadAmulet()
        addAmuletRow(to: node)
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
        // 1.0.4: pausa multijugador corta y centrada (sin Música,
        // Giro, Ayuda/Tutorial ni Vibración); la normal no cambia.
        let node = makeContainedMenu(
            panelHeight: CGFloat(mpActive
                ? MultiPauseLayout104.panelContentHeight
                : PauseLayout082.panelContentHeight), dim: 0.45)
        let title = makeLabel(
            tx(.pauseTitle),
            size: CGFloat(mpActive
                ? MultiPauseLayout104.titleFontSize
                : PauseLayout082.titleFontSize),
            color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(mpActive
            ? MultiPauseLayout104.titleY : PauseLayout082.titleY))
        node.addChild(title)

        let primarios: [(String, String)] = [
            ("btnResume", tx(.resume)),
            ("btnRestart", tx(inCombat ? .restartLevel : .restart)),
            ("btnExit", tx(inCombat ? .exitToMap : .exitToTitle)),
        ]
        let siNo = { (v: Bool) in self.tx(v ? .yes : .no) }
        let secundarios: [(String, String)] = mpActive ? [
            ("btnSound", t100("Efectos: ", "Effects: ") + siNo(SoundEngine.shared.enabled)),
            ("btnCenter", tx(.centerSensor)),
        ] : [
            ("btnHelpTutorial", t100("Ayuda / Tutorial", "Help / Tutorial")),
            ("btnSens", tx(.turnSetting,
                           [tx(sensibilidadAlta ? .sensitivityHigh : .sensitivityNormal)])),
            ("btnMusic", t100("Música: ", "Music: ") + siNo(SoundEngine.shared.musicEnabled)),
            ("btnSound", t100("Efectos: ", "Effects: ") + siNo(SoundEngine.shared.enabled)),
            ("btnHaptics", t100("Vibración: ", "Vibration: ") + v101VibrationText),
            ("btnCenter", tx(.centerSensor)),
        ]
        for (i, item) in primarios.enumerated() {
            let b = makeButton(name: item.0, text: item.1,
                               width: CGFloat(mpActive
                                   ? MultiPauseLayout104.primaryWidth
                                   : PauseLayout082.primaryWidth),
                               height: CGFloat(mpActive
                                   ? MultiPauseLayout104.primaryHeight
                                   : PauseLayout082.primaryHeight),
                               fontSize: 17,
                               active: i == 0)
            b.position = CGPoint(x: 0, y: CGFloat(mpActive
                ? MultiPauseLayout104.primaryY(index: i)
                : PauseLayout082.primaryY(index: i)))
            node.addChild(b)
        }
        for (i, item) in secundarios.enumerated() {
            let b = makeButton(name: item.0, text: item.1,
                               width: CGFloat(mpActive
                                   ? MultiPauseLayout104.secondaryWidth
                                   : PauseLayout082.secondaryWidth),
                               height: CGFloat(mpActive
                                   ? MultiPauseLayout104.secondaryHeight
                                   : PauseLayout082.secondaryHeight),
                               fontSize: 15)
            b.position = CGPoint(x: 0, y: CGFloat(mpActive
                ? MultiPauseLayout104.secondaryY(index: i)
                : PauseLayout082.secondaryY(index: i)))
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

    /// 0.9.7: nombre de la criatura centrado en victoria y
    /// derrota, todas: jefes por su nombre, Sombras según
    /// dificultad (Sombras / Dúo / Fusión).
    func creatureEndName(_ spec: LevelSpec) -> String {
        if spec.number <= 100 { return spec.enemyName(in: language) }
        switch combatDifficulty {
        case .normal: return tx(.shadowsTitle)
        case .hard: return tx(.shadowDuoName)
        case .chaos: return tx(.shadowFusionName)
        }
    }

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
        let dest = visibleProgress.victoryDestination(node: nodo)
        victoryNextNode = nil
        victoryJournalLevel = nil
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
        // Animal liberado con marco elemental (D=84 -> 142x127);
        // 0.9.6 Sombras con UN portrait según dificultad, sin
        // marco/halo añadido, en el mismo centro del conjunto.
        let portrait: SKNode
        if isBoss {
            let level = AdventureLoop.bossLevel(forNode: nodo)
            portrait = framedPortrait(
                image: BestiaryEntry.images(for: level).healthy,
                level: seg + 1,
                portraitD: CGFloat(VictoryLayout087.portraitD))
        } else {
            portrait = shadowPortrait(
                difficulty: combatDifficulty,
                side: CGFloat(ShadowPortrait096.victorySide))
        }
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
        let creatureName = makeLabel(
            creatureEndName(spec),
            size: CGFloat(VictoryLayout087.nameFontSize),
            color: gold, wrapWidth: MenuStyle.contentWidth)
        creatureName.position = CGPoint(
            x: 0, y: CGFloat(VictoryLayout087.nameY))
        node.addChild(creatureName)
        // Solo boss: el dato esencial del fragmento, sin novela.
        // En sombra ese hueco queda como aire y los botones no
        // se mueven entre pantallas.
        if isBoss {
            let frag = makeLabel(
                tx(.fragmentOf, ["\(visibleProgress.liberated.count)"]),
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
        case .journalAnimal(let level):
            victoryJournalLevel = level
            primary = makeButton(
                name: "btnVictoryJournal", text: tx(.viewInJournal),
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
        // 0.9.6: Sombras con UN portrait según dificultad,
        // centrado y sin marco/halo violeta.
        let portrait: SKNode = spec.number > 100
            ? shadowPortrait(
                difficulty: combatDifficulty,
                side: CGFloat(ShadowPortrait096.defeatSide))
            : framedPortrait(
                image: spec.enemyImage,
                level: seg + 1,
                portraitD: CGFloat(DefeatLayout082.portraitD))
        // 0.9.7: fuera texto del medio «sigue/respira» y fuera
        // «Caona no se rinde» (foto de William); solo título,
        // portrait, nombre centrado y opciones centradas.
        let creatureName = makeLabel(
            creatureEndName(spec),
            size: CGFloat(DefeatLayout082.nameFontSize),
            color: gold, wrapWidth: MenuStyle.contentWidth)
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
        creatureName.position = CGPoint(
            x: 0, y: CGFloat(DefeatLayout082.nameY))
        node.addChild(creatureName)
        retry.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.retryY))
        node.addChild(retry)
        map.position = CGPoint(x: 0, y: CGFloat(DefeatLayout082.mapY))
        node.addChild(map)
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
        if handleV101(name) { return }
        if handleV100(name) { return }
        let defaults = UserDefaults.standard
        if name.hasPrefix("btnJournalSection"),
           let i = Int(name.dropFirst(17)),
           Journal090.sectionStarts.indices.contains(i) {
            playStone()
            journalPage = Journal090.sectionStarts[i]
            showJournal()
            return
        }
        // Parte 2: chips de amuleto de la previa.
        if handleAmuletButton(name) { return }
        // 0.7.0, botones por prefijo: nodos del mapa (sombras y jefes),
        // nodos grandes (tramos), botón de retar al jefe y teclado de
        // Desarrollador (el switch de abajo no los cubre).
        if name.hasPrefix("btnNode"), let n = Int(name.dropFirst(7)) {
            if visibleProgress.canPlayNode(n) {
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
            if !visibleProgress.isSegmentOpen(seg, difficulty: .normal) {
                SoundEngine.shared.play("locked-stone",
                                        volume: Float(LockedStoneSound.volume))
                haptic(.rigid)
                floatingText(tx(.lockedSegmentMessage),
                             at: boardCenter, size: 17, color: ink)
            } else {
                playStone()
                // 1.0.0: tocar el animal abre dificultad si el boss
                // está disponible; si no, expande sus sombras.
                if seg < 10, visibleProgress.canChallengeBoss(level: seg + 1, difficulty: .normal),
                   let boss = AdventureLoop.bossNode(inSegment: seg) {
                    showDifficulty(level: boss)
                } else {
                    expandedSegment = expandedSegment == seg ? nil : seg
                    showMap()
                }
            }
            return
        }
        if name.hasPrefix("btnBoss"), let seg = Int(name.dropFirst(7)) {
            guard let boss = AdventureLoop.bossNode(inSegment: seg) else { return }
            if visibleProgress.canChallengeBoss(level: seg + 1, difficulty: .normal) {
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
            // 0.9.5 keypad estático: solo cambian los puntos.
            // Solo al acertar se cambia de pantalla.
            let antes = devLock.buffer.count
            if devLock.enterDigit(d) {
                // 0.9.6: desbloqueo de sesión, no se persiste;
                // al volver al menú principal se pide otra vez.
                devCodeMode = false
                playStone()
                showSettings()
            } else {
                if devLock.buffer.count < antes {
                    SoundEngine.shared.play("denied")   // intento falló
                } else {
                    playStone()
                }
                refreshDevDots()
            }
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
        case "btnJournal":
            playStone()
            journalPage = 0
            showJournal()
        case "btnJournalPrev":
            journalPage = journalPage <= 0
                ? Journal090.pageCount - 1 : journalPage - 1
            playStone()
            showJournal()
        case "btnJournalNext":
            journalPage = journalPage >= Journal090.pageCount - 1
                ? 0 : journalPage + 1
            playStone()
            showJournal()
        case "btnTutorialReplay":
            playStone(); v101TutPage = 0
            showTutorial101(returnTo: "settings")
        case "btnDaily":
            let reto = dailyChallengeToday()
            // 0.7.0: el reto de hoy es un SPAWN (nodo), no un jefe. Si
            // el nodo está bloqueado no se juega a escondidas ni se salta
            // la progresión; se dice y ya.
            if visibleProgress.canPlayNode(reto.node) {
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
            if visibleProgress.canPlayNode(pendingLevel, difficulty: .hard) {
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
            if visibleProgress.canPlayNode(pendingLevel, difficulty: .chaos) {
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
            refreshDevDots()   // 0.9.5: sin recrear la pantalla
        case "btnDevUnlockAll":
            devUnlockAll.toggle()
            defaults.set(devUnlockAll,
                         forKey: GameKeys.developerUnlockAll)
            playStone()
            showSettings()
        case "btnDevFullBars":
            devFullBars.toggle()
            defaults.set(devFullBars,
                         forKey: GameKeys.developerFullBars)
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
                // 1.0.1: idioma y ajustes NUNCA se resetean.
                let conservar: Set<String> = [GameKeys.language, GameKeys.sound,
                    GameKeys.haptics, GameKeys.sensitivity]
                for key in GameKeys.allKeys where !conservar.contains(key) {
                    defaults.removeObject(forKey: key)
                }
                progress = GameProgress()
                devUnlockAll = false
                devFullBars = false
                devLock.lock()
                devCodeMode = false
                devWipeArmed = false
                playStone()
                showTitle()
            } else {
                devWipeArmed = true
                SoundEngine.shared.play("warning", volume: 0.6)
                showSettings()
            }
        case "btnPlay":
            playStone()
            // 0.9.7: primera vez en Adventure, la historia de
            // William (4 fotos, solo título) saltable tocando;
            // luego el mapa como siempre.
            if !UserDefaults.standard.bool(forKey: GameKeys.storySeen) {
                storyIntroPage = 0
                showStoryIntro()
            } else {
                expandedSegment = AdventureLoop.segmentOf(node: visibleProgress.firstIncompleteNode())
                showMap()
            }
        case "btnStoryNext":
            storyIntroPage += 1
            if storyIntroPage >= 4 {
                UserDefaults.standard.set(true, forKey: GameKeys.storySeen)
                expandedSegment = AdventureLoop.segmentOf(node: visibleProgress.firstIncompleteNode())
                showMap()
            } else {
                showStoryIntro()
            }
        case "btnStoryReplay":
            playStone()
            storyIntroPage = 0
            showStoryIntro()
        case "btnStorySkip":
            playStone()
            UserDefaults.standard.set(true, forKey: GameKeys.storySeen)
            expandedSegment = AdventureLoop.segmentOf(node: visibleProgress.firstIncompleteNode())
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
        case "btnVictoryJournal":
            // 0.9.3: directo a su entrada en Diario/Animales.
            playStone()
            if let level = victoryJournalLevel {
                journalPage = Journal090.animalPage(level: level)
            }
            showJournal()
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
            if mpActive { mpExit() }
            else if inCombat { showExitConfirm101() } else { showTitle() }
        case "btnResume":
            playStone()
            clearOverlay()
            if mpActive {
                // 1.0.4: volver a los dos tableros, sin HUD de Caona
                // ni sincronizar sensor (multijugador no gira).
                hudNode.isHidden = true
                setCaonaHUDVisible(false)
                state = .playing
                candidate = nil
                centerRequestedInPause = false
                break
            }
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
            if mpActive {
                startMulti(mpMode)
            } else if inCombat {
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
                if inCombat {
                    SoundEngine.shared.startMusic(Music090.track(
                        segment: AdventureLoop.segmentOf(
                            node: currentNode())))
                }
                playStone()
            } else {
                SoundEngine.shared.stopAmbience()
                SoundEngine.shared.stopMusic()
            }
            if state == .settings { showSettings() } else { showPause() }
        case "btnHaptics":
            v101VibrationLevel = (v101VibrationLevel + 1) % 3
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
