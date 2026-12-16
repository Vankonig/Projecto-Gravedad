import SpriteKit
import UIKit

// Botones y texto (movido de GameScene.swift en 0.9.7).
extension GameScene {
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
                           wrapWidth: CGFloat = 0, display: Bool = false, singleLine: Bool = false) -> SKLabelNode {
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
            if singleLine {
                l.numberOfLines = 1
                l.preferredMaxLayoutWidth = 0
            } else if wrapWidth > 0 {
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
    var piedra: UIColor { UIColor(red: 53 / 255, green: 47 / 255,
                         blue: 38 / 255, alpha: 0.98) }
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

}
