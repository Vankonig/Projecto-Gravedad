import SpriteKit
import UIKit

// Borikén — el combate: dos tarjetas que se mudan según la gravedad, los
// relojes del animal poseído y el viraje forzado del culebrón. Las piezas
// del HUD viven en GameSceneHUD.swift y la luz que pega en
// GameSceneEffects.swift.
//
// EL LAYOUT 0.4.0. William jugó la 0.3.0 y dijo dos cosas: el tablero era
// muy pequeño y las barras se salían de su espacio. Las dos tenían la
// misma raíz — el HUD pedía sitio primero (retrato de 158 pt, dos botones
// de poder de 88x82, barras sueltas) y el tablero se quedaba con lo que
// sobraba. Ahora es al revés: el tablero crece hasta el límite del
// aparato (celda 59.0 en 390x844, ver updateBoardMetrics y
// tools/layout_040.py), no hay botones de poder que acomodar, y el HUD
// son DOS tarjetas de piedra y oro que se miden desde el hueco seguro que
// queda de verdad en cada gravedad:
//
//  · Vertical (390x844): panel 382x500, franjas de 172 pt arriba y abajo
//    y 4 a los lados. Animal arriba en una tarjeta de 374x103 (medallón
//    con el anillo de ataque alrededor, nombre, vida, estado y próxima
//    línea) y tú abajo en otra de 374x104 (vida, escudo, pausa y una fila
//    ↺ · Corazón · multiplicador · ↻). Con la gravedad hacia arriba la
//    isla se muda a tu franja y las tarjetas intercambian la apretada:
//    374x108 y 374x103. Nadie se mete bajo la isla porque la tarjeta se
//    mide DESDE el inset, no a pesar de él.
//  · Lateral (844x390): el panel se ve de 500x382 y quedan 172 pt a cada
//    lado, 4 arriba y abajo. Las tarjetas se ponen de pie a izquierda y
//    derecha, 340 de alto; la del lado de la Dynamic Island sale de 103
//    de ancho y la otra de 128. Por eso el interior tiene dos acomodos de
//    verdad (chips apilados, nombre en dos líneas) y no uno estirado.
//  · Corto (375x667, celda 51.9): franjas de 112, tarjetas de 331x97 en
//    vertical y de 97x340 de lado. Grande (430x932, celda 65.7): 414x108
//    y 120-145 de lado. El retrato nunca pasa de 108 pt, muy por debajo
//    de los ~170 donde el arte de 512 px empezaría a suavizarse.
//
// Nada tapa el tablero y nada se sale por construcción, no por cuidado:
// la tarjeta nace del hueco entre el inset seguro y el panel, lo de dentro
// se coloca con las cuentas de esa tarjeta, y cada barra es una píldora
// con máscara redondeada (GameSceneHUD.swift). Lo que se perdió, dicho
// claro: el retrato es más pequeño que en la 0.3.0 (83 pt en vertical
// contra 158) porque esos puntos ahora son tablero. El anillo de ataque
// alrededor y las grietas del cristal le devuelven presencia sin sitio.

extension GameScene {

    // MARK: - Construcción del HUD de combate

    func configCombatLabel(_ l: SKLabelNode, size: CGFloat, color: UIColor? = nil) {
        l.fontSize = size
        l.fontColor = color ?? ink
        l.verticalAlignmentMode = .center
        l.horizontalAlignmentMode = .center
        l.zPosition = 4
    }

    func buildCombatHUD() {
        combatNode.zPosition = 1
        hudNode.addChild(combatNode)
        combatNode.addChild(enemyCard)
        combatNode.addChild(playerCard)

        // El medallón: brillo poseído detrás, retrato que respira con sus
        // grietas encima, y el reloj de ataque como anillo alrededor. El
        // anillo sustituye a la barra de ataque de la 0.3.0: un reloj
        // alrededor de quien te va a pegar se lee de reojo y no pide una
        // fila propia en una tarjeta que ya no tiene filas que regalar.
        enemyPortraitWrap.zPosition = 2
        possessedGlow.fillColor = HUDPalette.cristal.withAlphaComponent(0.20)
        possessedGlow.strokeColor = .clear
        possessedGlow.zPosition = -2
        enemyPortraitWrap.addChild(possessedGlow)
        // 0.8.8 (sugerencia 1 aprobada): aviso visual antes del
        // ataque — brillo sobre el portrait (los ojos se
        // encienden) y temblor leve, sin texto de segundos.
        telegraphGlow.fillColor = HUDPalette.cristal
            .withAlphaComponent(0.35)
        telegraphGlow.strokeColor = .clear
        telegraphGlow.blendMode = .add
        telegraphGlow.zPosition = 2
        telegraphGlow.alpha = 0
        enemyPortraitWrap.addChild(telegraphGlow)
        attackRingTrack.fillColor = .clear
        attackRingTrack.strokeColor = UIColor.black.withAlphaComponent(0.75)
        attackRingTrack.lineWidth = 6
        attackRingTrack.zPosition = -1
        enemyPortraitWrap.addChild(attackRingTrack)
        enemyPortraitWrap.addChild(enemyReactNode)
        enemyReactNode.addChild(enemyPortrait)
        // Grietas hijas del retrato, mismo tamaño y centro: respiran con
        // él (el arte ya viene recortado al círculo del medallón) y alfa
        // normal, que el surco oscuro es lo que las hace leerse.
        cracksNode.zPosition = 2
        cracksNode.isHidden = true
        enemyPortrait.addChild(cracksNode)
        attackRing.fillColor = .clear
        attackRing.lineWidth = 5
        attackRing.lineCap = .round
        attackRing.zPosition = 3
        enemyPortraitWrap.addChild(attackRing)
        // 0.8.8: fuera la cuenta atrás en segundos (info de
        // velocidad que William no quiere): el anillo visual
        // alrededor del portrait es el aviso, sin número.
        attackChip.isHidden = true
        attackCountLabel.isHidden = true
        enemyPortraitWrap.addChild(attackChip)
        enemyPortraitWrap.addChild(attackCountLabel)
        combatNode.addChild(enemyPortraitWrap)
        // 0.5.0, HARD: marco violeta + cristal grande sobre el retrato
        // enemigo cuando la pelea es Hard (hard-marco / hard-cristal).
        setSpriteImage(hardMarcoNode, "hard-marco", fallback: UIColor(red: 0.5, green: 0.2, blue: 0.8, alpha: 1))
        setSpriteImage(hardCristalNode, "hard-cristal", fallback: UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1))
        hardMarcoNode.isHidden = true
        hardMarcoNode.zPosition = 6
        enemyPortraitWrap.addChild(hardMarcoNode)
        hardCristalNode.isHidden = true
        hardCristalNode.zPosition = 6
        enemyPortraitWrap.addChild(hardCristalNode)
        // 0.7.0, CAOS: remolino violeta (caos-marca) en la esquina del
        // retrato, solo en peleas Caos. No tapa la cara: asoma arriba a
        // la derecha del medallón, como un sello.
        setSpriteImage(chaosMarkNode, "caos-marca", fallback: UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1))
        chaosMarkNode.isHidden = true
        chaosMarkNode.zPosition = 7
        enemyPortraitWrap.addChild(chaosMarkNode)
        // 0.8.0: marco elemental sobre el retrato (bajo el anillo de
        // ataque, que sigue leyéndose como reloj alrededor).
        enemyFrameNode.zPosition = 1
        enemyFrameNode.isHidden = true
        enemyPortraitWrap.addChild(enemyFrameNode)
        // 0.9.5 dúo Hard / fusión Caos: retrato violeta con su
        // anillo de ataque y su barra (solo Hard; en Caos la
        // barra es una, la de la fusión).
        violetWrap.zPosition = 2
        violetWrap.isHidden = true
        violetRingTrack.fillColor = .clear
        violetRingTrack.strokeColor = UIColor.black.withAlphaComponent(0.75)
        violetRingTrack.lineWidth = 5
        violetRingTrack.zPosition = -1
        violetWrap.addChild(violetRingTrack)
        violetWrap.addChild(violetReactNode)
        violetReactNode.addChild(violetPortrait)
        violetRing.fillColor = .clear
        violetRing.strokeColor = HUDPalette.cristal
        violetRing.lineWidth = 4
        violetRing.lineCap = .round
        violetRing.zPosition = 3
        violetWrap.addChild(violetRing)
        combatNode.addChild(violetWrap)
        violetHPPill.zPosition = 3
        violetHPPill.isHidden = true
        violetHPPill.label.fontSize = 12
        combatNode.addChild(violetHPPill)

        // Idle: respira. Solo escala Y un 2.5% y X un 1%, lento; vive en
        // el retrato para no pelear con el layout ni con los golpes.
        let inhala = SKAction.group([
            SKAction.scaleY(to: 1.025, duration: 1.5),
            SKAction.scaleX(to: 1.01, duration: 1.5),
        ])
        let exhala = SKAction.group([
            SKAction.scaleY(to: 1.0, duration: 1.7),
            SKAction.scaleX(to: 1.0, duration: 1.7),
        ])
        enemyPortrait.run(SKAction.repeatForever(SKAction.sequence([inhala, exhala])),
                          withKey: "respira")

        configCombatLabel(enemyNameLabel, size: 18, color: HUDPalette.oroLuz)
        configCombatLabel(enemyStatusLabel, size: 13, color: ink.withAlphaComponent(0.85))
        configCombatLabel(crystalStageLabel, size: 11, color: HUDPalette.cristal)
        for l in [enemyNameLabel, enemyStatusLabel, crystalStageLabel] {
            combatNode.addChild(l)
        }
        for pill in [enemyHPPill, playerHPPill] {
            pill.zPosition = 3
            combatNode.addChild(pill)
        }
        let corazon = HeartChip(icon: safeSprite("heart", fallback: gemColor(3)),
                                cost: CombatBalance.heartCost)
        let gravedad = GravityChip(icon: safeSprite("gem4", fallback: gemColor(4)))
        corazon.zPosition = 3
        gravedad.zPosition = 3
        heartChip = corazon
        gravityChip = gravedad
        combatNode.addChild(corazon)
        combatNode.addChild(gravedad)
        // 0.6.0, 10 CORAZONES ROJOS: la vida ya no es una barra verde con
        // número, es una fila de corazones (lleno/vacío). La píldora verde
        // se queda en el árbol pero oculta: showPlayerDamage sigue usando
        // su posición para los números flotantes.
        heartFullTexture = safeTexture("corazon-rojo")
        heartEmptyTexture = safeTexture("corazon-rojo-vacio")
        for _ in 0..<MenuStyle.maxHeartsShown {
            let h = safeSprite("corazon-rojo",
                               fallback: UIColor(red: 0.85, green: 0.15, blue: 0.20, alpha: 1))
            h.zPosition = 3
            combatNode.addChild(h)
            heartsRow.append(h)
        }
        playerHPPill.isHidden = true
        buildSuperBar()   // Parte 2: barra de habilidades en el HUD
        buildKuku()       // 0.9.3: Kukú junto a Caona
        combatNode.isHidden = true
    }

    /// Fila de 10 corazones: una fila en vertical, dos de 5 de lado.
    /// `porFila` manda el salto de fila; el centro es el de la zona de vida.
    func layoutHeartsRow(centerX: CGFloat, y: CGFloat, ancho: CGFloat,
                         size: CGFloat, porFila: Int, animated: Bool) {
        let visibles = max(1, min(heartsRow.count,
                                  combat?.playerMaxHP
                                      ?? CombatBalance.playerMaxHP))
        let enFila = min(porFila, visibles)
        let paso = min(size + 2, ancho / CGFloat(max(1, enFila)))
        let total = paso * CGFloat(enFila - 1)
        for (i, h) in heartsRow.enumerated() {
            h.isHidden = i >= visibles
            let fila = i / porFila
            let col = i % porFila
            h.size = CGSize(width: size, height: size)
            moveHUD(h, to: CGPoint(x: centerX - total / 2 + CGFloat(col) * paso,
                                   y: y - CGFloat(fila) * (size + 2)),
                    animated: animated)
        }
    }

    /// Corazón lleno por punto de vida, vacío por punto perdido.
    func refreshHeartsRow(vida: Int) {
        for (i, h) in heartsRow.enumerated() {
            let lleno = i < vida
            if let tex = lleno ? heartFullTexture : heartEmptyTexture {
                h.texture = tex
                h.color = .white
                h.colorBlendFactor = 0
            } else {
                h.texture = nil
                h.color = lleno
                    ? UIColor(red: 0.85, green: 0.15, blue: 0.20, alpha: 1)
                    : UIColor(red: 0.25, green: 0.20, blue: 0.25, alpha: 1)
                h.colorBlendFactor = 1
            }
            h.alpha = lleno ? 1 : 0.9
        }
    }

    func setSpriteImage(_ node: SKSpriteNode, _ name: String, fallback: UIColor) {
        if let tex = safeTexture(name) {
            node.texture = tex
            node.color = .white
            node.colorBlendFactor = 0
        } else {
            node.texture = nil
            node.color = fallback
            node.colorBlendFactor = 1
        }
    }

    // MARK: - Colocación en las 4 gravedades

    /// Insets seguros del aparato traducidos a coordenadas del jugador.
    /// La isla no gira con el juego: está clavada al aparato, igual que el
    /// tablero, y por eso le toca una franja distinta en cada gravedad.
    func playerInsets() -> (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat) {
        let i = view?.safeAreaInsets ?? .zero
        switch gravity {
        case .down:  return (i.top, i.bottom, i.left, i.right)
        case .up:    return (i.bottom, i.top, i.right, i.left)
        case .left:  return (i.right, i.left, i.top, i.bottom)
        case .right: return (i.left, i.right, i.bottom, i.top)
        }
    }

    /// Margen desde el borde de pantalla: el inset seguro y un pelo, o 8
    /// pt si no hay inset (un SE sin notch). Espejo en tools/layout_040.py.
    func margenSeguro(_ inset: CGFloat) -> CGFloat { max(8, inset + 3) }

    func moveHUD(_ node: SKNode, to point: CGPoint, animated: Bool) {
        node.removeAction(forKey: "layout")
        if animated {
            let mueve = SKAction.move(to: point, duration: CombatBalance.turnTransitionSeconds)
            mueve.timingMode = .easeInEaseOut
            node.run(mueve, withKey: "layout")
        } else {
            node.position = point
        }
    }

    /// SKLabelNode regenera su textura al tocar `text`: en el camino de
    /// cada frame solo se escribe si cambió de verdad.
    func setText(_ label: SKLabelNode, _ text: String) {
        if label.text != text { label.text = text }
    }

    /// El medallón a un tamaño: retrato, grietas del mismo tamaño, anillo
    /// y pastilla de cuenta atrás. Un solo sitio, para que el anillo no
    /// pueda quedarse con el radio de la gravedad anterior.
    func layoutPortrait(_ lado: CGFloat) {
        // Marco elemental: retrato D = 0,72*lado y marco
        // 1,694D x 1,506D = 1,22*lado x 1,08*lado, para que el marco
        // quepa en la tarjeta sin tapar al animal ni la columna.
        let d = lado * 0.72
        enemyPortrait.size = CGSize(width: d, height: d)
        cracksNode.size = CGSize(width: d, height: d)
        enemyFrameNode.size = CGSize(width: d * 1.694, height: d * 1.506)
        attackRingRadius = lado / 2 + 4
        attackRingTrack.path = CGPath(ellipseIn: CGRect(
            x: -attackRingRadius, y: -attackRingRadius,
            width: attackRingRadius * 2, height: attackRingRadius * 2), transform: nil)
        let glowR = attackRingRadius + 5
        possessedGlow.path = CGPath(ellipseIn: CGRect(x: -glowR, y: -glowR,
                                                      width: glowR * 2, height: glowR * 2),
                                    transform: nil)
        let teleR = d / 2
        telegraphGlow.path = CGPath(ellipseIn: CGRect(
            x: -teleR, y: -teleR, width: teleR * 2,
            height: teleR * 2), transform: nil)
        // Sobre el anillo pero hacia adentro: una pastilla centrada en el
        // anillo se saldría de la tarjeta vertical por abajo, y en esta
        // versión nada se sale de su tarjeta, ni la cuenta atrás.
        attackChip.position = CGPoint(x: 0, y: -(attackRingRadius - 5))
        attackCountLabel.position = attackChip.position
        attackRingShown = -1   // redibujar el arco con el radio nuevo
        // Hard: el marco cubre el medallón y el cristal grande asoma
        // detrás del retrato, violeta y legible.
        hardMarcoNode.size = CGSize(width: lado + 18, height: lado + 18)
        hardCristalNode.size = CGSize(width: lado * 0.55, height: lado * 0.55)
        hardCristalNode.position = CGPoint(x: lado * 0.55, y: -lado * 0.45)
        // Caos: la marca es un sello pequeño en la esquina superior del
        // medallón, que no tapa la cara ni el anillo de ataque.
        chaosMarkNode.size = CGSize(width: lado * 0.46, height: lado * 0.46)
        chaosMarkNode.position = CGPoint(x: lado * 0.55, y: lado * 0.48)
    }

    func placeCombatHUD(animated: Bool) {
        let vertical = gravity.isVertical
        let playerW = vertical ? size.width : size.height
        let playerH = vertical ? size.height : size.width
        let panelW = CGFloat(vertical ? Board.cols : Board.rows) * cell + 28
        let panelD = CGFloat(vertical ? Board.rows : Board.cols) * cell + 28
        let ins = playerInsets()
        if vertical {
            placeCombatVertical(playerW: playerW, playerH: playerH,
                                panelW: panelW, panelD: panelD,
                                ins: ins, animated: animated)
        } else {
            placeCombatLateral(playerW: playerW, playerH: playerH, panelW: panelW,
                               ins: ins, animated: animated)
        }
        updateCombatHUD()
    }

    func placeCombatVertical(playerW: CGFloat, playerH: CGFloat,
                             panelW: CGFloat, panelD: CGFloat,
                             ins: (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat),
                             animated: Bool) {
        let cardW = min(playerW - 16, panelW - 8)
        // Cada tarjeta nace de SU hueco: del borde seguro al panel, con 7
        // pt de aire. Si la isla está en esta franja, la tarjeta sale más
        // baja y ya; el interior se coloca desde su alto real.
        let eArriba = playerH / 2 - margenSeguro(ins.top)
        let eAbajo = panelD / 2 + 7
        let cardH = min(108, eArriba - eAbajo)
        let cardY = (eArriba + eAbajo) / 2
        enemyCard.resize(width: cardW, height: cardH)
        moveHUD(enemyCard, to: CGPoint(x: 0, y: cardY), animated: animated)

        let retrato = min(cardH - 20, 92)
        layoutPortrait(retrato)
        let ringR = retrato / 2 + 4
        let portraitX = -cardW / 2 + 12 + ringR
        moveHUD(enemyPortraitWrap, to: CGPoint(x: portraitX, y: cardY), animated: animated)
        let colX0 = portraitX + ringR + 12
        let colW = cardW / 2 - 12 - colX0
        let colX = colX0 + colW / 2
        enemyNameLabel.numberOfLines = 1
        enemyNameLabel.preferredMaxLayoutWidth = colW
        enemyNameLabel.fontSize = colW < 215 ? 17 : 18
        moveHUD(enemyNameLabel, to: CGPoint(x: colX, y: cardY + cardH / 2 - 16),
                animated: animated)
        enemyHPPill.resize(width: colW, height: 24)
        enemyHPPill.label.fontSize = 13
        moveHUD(enemyHPPill, to: CGPoint(x: colX, y: cardY + cardH / 2 - 42),
                animated: animated)
        enemyStatusLabel.numberOfLines = 1
        enemyStatusLabel.preferredMaxLayoutWidth = colW
        enemyStatusLabel.fontSize = 13
        moveHUD(enemyStatusLabel, to: CGPoint(x: colX, y: cardY + cardH / 2 - 65),
                animated: animated)
        crystalStageLabel.isHidden = true   // en vertical lo dicen las grietas
        // Próxima línea: etiqueta y píldora en la última fila de la
        // columna, dentro de la tarjeta. En la 0.3.0 era un rectángulo
        // suelto entre la tarjeta y el tablero.
        // 0.9.5 dúo Hard / fusión Caos (vertical): dos retratos
        // centrados como grupo a la izquierda (Hard separados sin
        // tocarse; Caos solapados = fundidos), barras propias en
        // Hard y una sola de fusión en Caos, todo centrado en la
        // columna. Sin marco Hard encima: el color lo dice todo.
        if hardDuoActive || chaosFusionActive {
            let duo = hardDuoActive
            enemyFrameNode.isHidden = true
            hardMarcoNode.isHidden = true
            hardCristalNode.isHidden = true
            chaosMarkNode.isHidden = true
            // Fusión: mitad negra / mitad violeta, seam al centro.
            let sep: CGFloat = duo ? 30 : 12
            let centroX = -cardW / 2 + 12 + 62
            let lado: CGFloat = 48
            enemyPortrait.size = CGSize(width: lado, height: lado)
            violetPortrait.size = CGSize(width: lado, height: lado)
            attackRingRadius = 28
            violetRingRadius = 28
            attackRingTrack.path = ringPath(radius: 28, fraction: 1)
            violetRingTrack.path = ringPath(radius: 28, fraction: 1)
            moveHUD(enemyPortraitWrap,
                    to: CGPoint(x: centroX - sep, y: cardY),
                    animated: animated)
            violetWrap.isHidden = false
            moveHUD(violetWrap,
                    to: CGPoint(x: centroX + sep, y: cardY),
                    animated: animated)
            if duo {
                enemyHPPill.resize(width: colW, height: 20)
                enemyHPPill.label.fontSize = 12
                moveHUD(enemyHPPill,
                        to: CGPoint(x: colX, y: cardY + cardH / 2 - 40),
                        animated: animated)
                violetHPPill.resize(width: colW, height: 20)
                moveHUD(violetHPPill,
                        to: CGPoint(x: colX, y: cardY + cardH / 2 - 63),
                        animated: animated)
                violetHPPill.isHidden = false
                enemyStatusLabel.isHidden = true
            } else {
                violetHPPill.isHidden = true
                enemyStatusLabel.isHidden = false
            }
        } else {
            violetWrap.isHidden = true
            violetHPPill.isHidden = true
            enemyStatusLabel.isHidden = false
        }
        let lineaY = cardY - cardH / 2 + 14
        let lineaW = colW - 50
        moveHUD(lineLabel, to: CGPoint(x: colX0 + 22, y: lineaY), animated: animated)
        linePill.resize(width: lineaW, height: 12)
        moveHUD(linePill, to: CGPoint(x: colX0 + 50 + lineaW / 2, y: lineaY),
                animated: animated)

        // Tú abajo (0.9.3, sin escudos): Caona + Kukú a la izquierda,
        // corazones GRANDES centrados en su zona, pausa a la derecha;
        // barra de supers ancha a todo el ancho entre filas y los
        // dos automáticos abajo. Nada se solapa.
        let pArriba = -panelD / 2 - 7
        let pAbajo = -playerH / 2 + margenSeguro(ins.bottom)
        let propiaH = min(104, pArriba - pAbajo)
        let propiaY = (pArriba + pAbajo) / 2
        playerCard.resize(width: cardW, height: propiaH)
        moveHUD(playerCard, to: CGPoint(x: 0, y: propiaY), animated: animated)
        let fila1 = propiaY + propiaH / 2 - 28
        let fila2 = propiaY - propiaH / 2 + 24
        let x0 = -cardW / 2 + 12
        // 0.9.5: anillos redondos alrededor de Caona (r=24) y
        // Kukú (r=20), Kukú separado a la derecha de Caona; los
        // corazones empiezan tras el anillo de Kukú y la pausa
        // queda libre a la derecha. Sin barra ancha intermedia.
        setCaonaPortraitSize(40)
        layoutCaonaRing(portraitSide: 40)
        moveHUD(caonaWrap, to: CGPoint(x: x0 + 25, y: fila1), animated: animated)
        setKukuPortraitSize(32)
        moveHUD(kukuWrap, to: CGPoint(x: x0 + 74, y: fila1),
                animated: animated)
        superBar.isHidden = true
        kukuBar.isHidden = true
        // Zona de corazones entre Kukú y la pausa, centrada en ella.
        let zonaX0 = x0 + 100
        let zonaX1 = cardW / 2 - 12 - 52 - 6
        let zonaW = max(90, zonaX1 - zonaX0)
        layoutHeartsRow(centerX: zonaX0 + zonaW / 2, y: fila1,
                        ancho: zonaW, size: 29, porFila: 6,
                        animated: animated)
        // 0.9.4: pausa centrada en la fila de corazones y barra
        // de supers centrada bajo ella, sin chocar ni taparse.
        moveHUD(btnPause, to: CGPoint(x: cardW / 2 - 12 - 26, y: fila1),
                animated: animated)
        let chipW = (cardW - 24 - 6) / 2
        heartChip?.layout(width: chipW, height: 40, stacked: false)
        if let chip = heartChip {
            moveHUD(chip, to: CGPoint(x: x0 + chipW / 2, y: fila2), animated: animated)
        }
        gravityChip?.layout(width: chipW, height: 40, stacked: false)
        if let chip = gravityChip {
            moveHUD(chip, to: CGPoint(x: x0 + chipW + 6 + chipW / 2, y: fila2),
                    animated: animated)
        }
    }

    func placeCombatLateral(playerW: CGFloat, playerH: CGFloat, panelW: CGFloat,
                            ins: (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat),
                            animated: Bool) {
        // De lado las franjas largas son los costados y la isla se come 59
        // pt de uno de ellos: en 390x844 una tarjeta sale de 103 de ancho
        // y la otra de 128. Las dos se miden de su hueco y el interior se
        // apila, que es lo que hace que 103 pt se vean diseñados y no
        // apretados.
        let cardH = min(340, playerH - margenSeguro(ins.top) - margenSeguro(ins.bottom))
        let izq = -playerW / 2 + margenSeguro(ins.left)
        let izqPanel = -panelW / 2 - 7
        let derPanel = panelW / 2 + 7
        let der = playerW / 2 - margenSeguro(ins.right)
        let enemyW = izqPanel - izq
        let enemyX = (izq + izqPanel) / 2
        let propiaW = der - derPanel
        let propiaX = (derPanel + der) / 2

        enemyCard.resize(width: enemyW, height: cardH)
        moveHUD(enemyCard, to: CGPoint(x: enemyX, y: 0), animated: animated)
        let retrato = min(enemyW - 24, 96)   // el marco mide 1,22x el retrato
        layoutPortrait(retrato)
        let ringR = retrato / 2 + 4
        let retratoY = cardH / 2 - 16 - ringR
        moveHUD(enemyPortraitWrap, to: CGPoint(x: enemyX, y: retratoY), animated: animated)
        enemyNameLabel.numberOfLines = 2
        enemyNameLabel.preferredMaxLayoutWidth = enemyW - 14
        enemyNameLabel.fontSize = 16
        let nombreY = retratoY - ringR - 28
        moveHUD(enemyNameLabel, to: CGPoint(x: enemyX, y: nombreY), animated: animated)
        enemyHPPill.resize(width: enemyW - 18, height: 24)
        enemyHPPill.label.fontSize = enemyW < 112 ? 11.5 : 13
        moveHUD(enemyHPPill, to: CGPoint(x: enemyX, y: nombreY - 36), animated: animated)
        crystalStageLabel.isHidden = false
        moveHUD(crystalStageLabel, to: CGPoint(x: enemyX, y: nombreY - 62), animated: animated)
        enemyStatusLabel.numberOfLines = 3
        enemyStatusLabel.preferredMaxLayoutWidth = enemyW - 16
        enemyStatusLabel.fontSize = 12.5
        moveHUD(enemyStatusLabel, to: CGPoint(x: enemyX, y: nombreY - 96), animated: animated)
        // 0.9.5 dúo/fusión lateral: retratos centrados como grupo
        // arriba (Hard separados; Caos fundidos), barras apiladas
        // centradas bajo el nombre.
        if hardDuoActive || chaosFusionActive {
            let duo = hardDuoActive
            enemyFrameNode.isHidden = true
            hardMarcoNode.isHidden = true
            hardCristalNode.isHidden = true
            chaosMarkNode.isHidden = true
            let sep: CGFloat = duo ? min(30, enemyW / 4) : min(48, enemyW - 62) / 4
            let lado: CGFloat = min(48, enemyW - 62)
            enemyPortrait.size = CGSize(width: lado, height: lado)
            violetPortrait.size = CGSize(width: lado, height: lado)
            attackRingRadius = lado / 2 + 4
            violetRingRadius = lado / 2 + 4
            attackRingTrack.path = ringPath(
                radius: attackRingRadius, fraction: 1)
            violetRingTrack.path = ringPath(
                radius: violetRingRadius, fraction: 1)
            moveHUD(enemyPortraitWrap,
                    to: CGPoint(x: enemyX - sep, y: retratoY),
                    animated: animated)
            violetWrap.isHidden = false
            moveHUD(violetWrap,
                    to: CGPoint(x: enemyX + sep, y: retratoY),
                    animated: animated)
            if duo {
                enemyHPPill.resize(width: enemyW - 18, height: 20)
                moveHUD(enemyHPPill,
                        to: CGPoint(x: enemyX, y: nombreY - 34),
                        animated: animated)
                violetHPPill.resize(width: enemyW - 18, height: 20)
                moveHUD(violetHPPill,
                        to: CGPoint(x: enemyX, y: nombreY - 58),
                        animated: animated)
                violetHPPill.isHidden = false
                crystalStageLabel.isHidden = true
                moveHUD(enemyStatusLabel,
                        to: CGPoint(x: enemyX, y: nombreY - 86),
                        animated: animated)
            } else {
                violetHPPill.isHidden = true
            }
        } else {
            violetWrap.isHidden = true
            violetHPPill.isHidden = true
        }
        moveHUD(lineLabel, to: CGPoint(x: enemyX, y: -cardH / 2 + 52), animated: animated)
        linePill.resize(width: enemyW - 20, height: 12)
        moveHUD(linePill, to: CGPoint(x: enemyX, y: -cardH / 2 + 30), animated: animated)

        playerCard.resize(width: propiaW, height: cardH)
        moveHUD(playerCard, to: CGPoint(x: propiaX, y: 0), animated: animated)
        moveHUD(btnPause, to: CGPoint(x: propiaX, y: cardH / 2 - 34), animated: animated)
        // De lado (0.9.3, sin escudos): corazones grandes centrados
        // en dos filas, Caona y Kukú lado a lado, barra de supers
        // ancha y chips apilados, sin pisarse.
        layoutHeartsRow(centerX: propiaX, y: cardH / 2 - 72,
                        ancho: propiaW - 14, size: 24, porFila: 3,
                        animated: animated)
        setCaonaPortraitSize(42)
        layoutCaonaRing(portraitSide: 42)
        moveHUD(caonaWrap, to: CGPoint(x: propiaX - propiaW / 4,
                                       y: cardH / 2 - 148),
                animated: animated)
        setKukuPortraitSize(36)
        moveHUD(kukuWrap, to: CGPoint(x: propiaX + propiaW / 4,
                                      y: cardH / 2 - 148),
                animated: animated)
        superBar.isHidden = true
        kukuBar.isHidden = true
        heartChip?.layout(width: propiaW - 16, height: 48, stacked: true)
        if let chip = heartChip {
            moveHUD(chip, to: CGPoint(x: propiaX, y: cardH / 2 - 222), animated: animated)
        }
        gravityChip?.layout(width: propiaW - 16, height: 48, stacked: true)
        if let chip = gravityChip {
            moveHUD(chip, to: CGPoint(x: propiaX, y: cardH / 2 - 274), animated: animated)
        }
    }

    // MARK: - Refresco del HUD

    /// Igualar lo que se ve a lo que la lógica ya cobró. Se llama al cerrar
    /// cada escalón y cada cascada, en los golpes directos (ataque,
    /// expulsada) y al empezar: la luz en vuelo es lo ÚNICO que puede tener
    /// el HUD un instante por detrás, y solo hasta que impacta.
    func syncShownCombat() {
        guard let c = combat else { return }
        shownEnemyHP = c.enemyHP
        shownPlayerHP = c.playerHP
        shownHeartCharge = c.heartCharge
        shownGravityCharge = c.gravityCharge
    }

    func updateCombatHUD() {
        guard let c = combat, let spec = levelSpec else { return }
        // 0.6.0: en grupo, el nombre lleva cuántas sombras quedan vivas.
        let vivas = c.shadowGroup?.aliveCount ?? 0
        enemyNameLabel.text = spec.enemyName(in: language)
            + (vivas > 1 && !hardDuoActive ? " ×\(vivas)" : "")
        let enemigo = max(0, shownEnemyHP ?? c.enemyHP)
        // 0.7.2: marcas en 75/50/25% de la barra del enemigo, los
        // mismos umbrales en que el cristal se agrieta (cracks1/2/3
        // vía `crystalStageFor`, sin tocar reglas ni números de HP:
        // la fracción sale del HP mostrado / máximo, como siempre).
        enemyHPPill.setQuarterMarks(true)
        enemyHPPill.setFraction(CGFloat(enemigo) / CGFloat(max(1, c.enemyMaxHP)))
        // 0.6.0, GRUPO DE SOMBRAS: una cifra por sombra viva, mismo
        // temporizador para todo el grupo ("34+33 / 67").
        if hardDuoActive, let g = c.shadowGroup, g.hp.count == 2 {
            // 0.9.5 dúo Hard: barra propia por sombra, con nombre.
            // El HP mostrado sigue al total mostrado (luz en vuelo):
            // el daño entra primero a la negra.
            let total = enemigo
            let negraMax = g.maxHP[0], violetaMax = g.maxHP[1]
            let negra = max(0, min(negraMax, total - violetaMax))
            let violeta = max(0, min(violetaMax, total - negra))
            enemyHPPill.setFraction(
                CGFloat(negra) / CGFloat(max(1, negraMax)))
            enemyHPPill.setText(
                "\(tx(.shadowBlack)) \(negra) / \(negraMax)")
            violetHPPill.setQuarterMarks(true)
            violetHPPill.setFraction(
                CGFloat(violeta) / CGFloat(max(1, violetaMax)))
            violetHPPill.setText(
                "\(tx(.shadowViolet)) \(violeta) / \(violetaMax)")
            enemyPortrait.alpha = negra > 0 ? 1 : 0.30
            violetPortrait.alpha = violeta > 0 ? 1 : 0.30
        } else if chaosFusionActive {
            // 0.9.5 fusión Caos: UNA barra, la de la fusión.
            enemyHPPill.setText(
                "\(tx(.shadowFusion)) \(enemigo) / \(c.enemyMaxHP)")
        } else if let g = c.shadowGroup, g.hp.count > 1 {
            enemyHPPill.setText("\(g.hp.map { "\($0)" }.joined(separator: "+")) / \(c.enemyMaxHP)")
        } else {
            enemyHPPill.setText("\(enemigo) / \(c.enemyMaxHP)")
        }
        let vida = max(0, shownPlayerHP ?? c.playerHP)
        playerHPPill.setFraction(CGFloat(vida) / CGFloat(max(1, c.playerMaxHP)))
        playerHPPill.fillColor = vida <= 3
            ? UIColor(red: 0.88, green: 0.30, blue: 0.22, alpha: 1)
            : UIColor(red: 0.25, green: 0.78, blue: 0.38, alpha: 1)
        playerHPPill.setText("♥ \(vida) / \(c.playerMaxHP)")
        refreshHeartsRow(vida: vida)
        // Los automáticos: cuentas acotadas (la carga puede pasar de 6 en
        // una cascada y el excedente dispara el siguiente Corazón) y el
        // multiplicador que va a llevar el próximo Golpe que cobre.
        heartChip?.setCharge(shownHeartCharge ?? c.heartCharge)
        let violeta = shownGravityCharge ?? c.gravityCharge
        gravityChip?.setCharge(violeta, tenths: gravityMultiplierTenths(charge: violeta))
        refreshCrystal(celebrate: false)
        refreshSuperBar()   // Parte 2
        refreshKuku()       // 0.9.3
        // Parte 3: la música aprieta con el boss bajo 1/4 de vida.
        SoundEngine.shared.setMusicIntense(Music090.isIntense(
            enemyHP: c.enemyHP, maxHP: c.enemyMaxHP,
            isBoss: spec.number <= 100))
        refreshCombatTimerBars()
    }

    /// El arco del anillo de ataque. Se redibuja solo cuando la fracción se
    /// movió de verdad o cambió el color: a 120 fps y ataques de 11 s eso
    /// es unas 40 veces por segundo de un path, y cero nodos nuevos. En 0
    /// no hay arco y en 1 es el círculo entero (un arco de 360° degenera).
    func drawAttackRing(_ raw: CGFloat, color: UIColor, key: String) {
        let f = HUDPill.clamp(raw)
        if abs(f - attackRingShown) < 0.002 && key == attackRingColorKey { return }
        attackRingShown = f
        attackRingColorKey = key
        attackRing.strokeColor = color
        if f <= 0.002 {
            attackRing.path = nil
        } else if f >= 0.998 {
            attackRing.path = attackRingTrack.path
        } else {
            let arco = CGMutablePath()
            arco.addArc(center: .zero, radius: attackRingRadius,
                        startAngle: .pi / 2,
                        endAngle: .pi / 2 - f * 2 * .pi,
                        clockwise: true)
            attackRing.path = arco
        }
    }

    /// Relojes y avisos, cada frame: el ataque siempre se ve venir. El
    /// anillo se llena alrededor del animal y pulsa en los últimos 2.5 s;
    /// la pastilla lleva la cuenta atrás y la fila de estado dice lo demás
    /// (rocas, raíces, o el viraje del culebrón, que es lo que importa en
    /// el nivel 3 ahora que el ataque ya tiene anillo propio).
    func refreshCombatTimerBars() {
        guard let spec = levelSpec, inCombat else { return }
        if hardDuoActive || chaosFusionActive {
            refreshShadowDuoTimerBars()
            return
        }
        let left = max(0, spec.attackInterval - attackTimer)
        let aviso = bossWindow <= 0 && left <= CombatBalance.telegraphSeconds
        if bossWindow > 0 {
            drawAttackRing(CGFloat(1 - bossWindow / CombatBalance.bossTurnWindowSeconds),
                           color: HUDPalette.cristal, key: "jefe")
        } else {
            // 0.9.4: sin anillo rojo tapando el portrait; el
            // aviso es temblor + ojos brillando + ¡AHÍ VIENE!
            drawAttackRing(CGFloat(attackTimer / max(0.1, spec.attackInterval)),
                           color: UIColor(red: 1.0, green: 0.62, blue: 0.20, alpha: 1),
                           key: "reloj")
        }
        // 0.8.8: telegrafiado sin segundos — en los últimos
        // telegraphSeconds el portrait tiembla un poquito y
        // brilla (ojos encendidos); al atacar o salir del aviso
        // vuelve a su sitio. Sombras y los 5 bosses, 4
        // gravedades (vive en el wrap del HUD).
        if aviso {
            if telegraphGlow.action(forKey: "brilla") == nil {
                telegraphGlow.run(SKAction.repeatForever(
                    SKAction.sequence([
                        SKAction.fadeAlpha(to: 0.55, duration: 0.16),
                        SKAction.fadeAlpha(to: 0.25, duration: 0.16),
                    ])), withKey: "brilla")
                enemyPortrait.run(SKAction.repeatForever(
                    SKAction.sequence([
                        SKAction.moveBy(x: 1.6, y: 0, duration: 0.05),
                        SKAction.moveBy(x: -3.2, y: 0, duration: 0.10),
                        SKAction.moveBy(x: 1.6, y: 0, duration: 0.05),
                    ])), withKey: "tiembla088")
            }
        } else if telegraphGlow.action(forKey: "brilla") != nil {
            telegraphGlow.removeAction(forKey: "brilla")
            telegraphGlow.alpha = 0
            enemyPortrait.removeAction(forKey: "tiembla088")
            enemyPortrait.position = .zero
        }

        // 0.8.8: sin texto de segundos ni de velocidad de
        // ataque; la fila de estado solo avisa (viene, se
        // enrosca, viraje) y si no, queda limpia.
        if bossWindow > 0 {
            setText(enemyStatusLabel, tx(.turnWindow))
            enemyStatusLabel.fontColor = HUDPalette.cristal
        } else if spec.bossTurnInterval > 0 {
            let viraje = max(0, spec.bossTurnInterval - bossTimer)
            if viraje <= CombatBalance.bossTurnWarningSeconds {
                setText(enemyStatusLabel, tx(.coilingWarning))
                enemyStatusLabel.fontColor = HUDPalette.cristal
            } else if aviso {
                setText(enemyStatusLabel, tx(.incoming))
                enemyStatusLabel.fontColor = UIColor(red: 1.0, green: 0.55, blue: 0.45, alpha: 1)
            } else {
                setText(enemyStatusLabel, tx(.crystalTurnIn))
                enemyStatusLabel.fontColor = ink.withAlphaComponent(0.85)
            }
        } else if aviso {
            setText(enemyStatusLabel, tx(spec.rocksPerAttack > 0 ? .incomingRocks
                                     : (spec.rootsPerAttack > 0 ? .incomingRoots : .incoming)))
            enemyStatusLabel.fontColor = UIColor(red: 1.0, green: 0.55, blue: 0.45, alpha: 1)
        } else {
            setText(enemyStatusLabel, "")
        }
    }

    // MARK: - Empezar un nivel

    /// 0.7.0, UN SOLO CAMINO: los nodos 1...55 SON la progresión y los
    /// jefes SON los nodos 11/22/33/44/55. No hay rama vieja de jefe
    /// (`level <= 5`): un nodo boss construye su spec de jefe EN ESA
    /// DIFICULTAD (`spec`/`hardSpec`/`chaosSpec`) y un spawn construye
    /// su `ShadowFight` en esa dificultad. La puerta es siempre
    /// `canPlayNode(level, difficulty:)`.
    func startCombat(level: Int, difficulty: Difficulty = .normal, daily: DailyChallenge? = nil) {
        guard (1...GameProgress.nodeCount).contains(level) else { return }
        let isBoss = AdventureLoop.isBossNode(level)
        let spec: LevelSpec?
        var sombra: ShadowFight?
        if let daily = daily {
            // 0.7.0: el diario es un SPAWN (nodo) en Normal: su
            // desbloqueo se mira por nodo, no por nivel.
            guard visibleProgress.canPlayNode(level, difficulty: .normal) else { return }
            sombra = daily.spawnFight()
            spec = daily.modifiedSpec()
        } else if isBoss {
            // Nodo boss: spec de jefe en la dificultad pedida.
            let lvl = AdventureLoop.bossLevel(forNode: level)
            guard visibleProgress.canPlayNode(level, difficulty: difficulty) else { return }
            switch difficulty {
            case .normal: spec = LevelSpec.spec(lvl)
            case .hard: spec = LevelSpec.hardSpec(lvl)
            case .chaos: spec = LevelSpec.chaosSpec(lvl)
            }
        } else {
            // Spawn: pelea de sombras en grupo. El tamaño del grupo es
            // azar de la escena (Normal: pareja el 35%; Hard: trío el
            // 30% / pareja el 35%; Caos: SIEMPRE 3 o 4).
            guard visibleProgress.canPlayNode(level, difficulty: difficulty) else { return }
            let tamano = ShadowFight.groupSizeFor(node: level, difficulty: difficulty,
                                                  roll: Double.random(in: 0...1))
            sombra = ShadowFight.forNode(level, difficulty: difficulty, groupSize: tamano)
            spec = sombra?.asLevelSpec()
        }
        guard let spec = spec else { return }
        shadowFight = sombra
        hardDuoActive = sombra?.isHardDuo ?? false
        chaosFusionActive = sombra?.isChaosFusion ?? false
        shadowAttackTimers = [0, 0]
        shadowTelegraphed = [false, false]
        // El diario siempre es Normal; fuera de él, manda la dificultad.
        combatHard = daily == nil && difficulty == .hard
        combatChaos = daily == nil && difficulty == .chaos
        dailyChallenge = daily
        // 0.7.0, REINTENTO RÁPIDO: se guarda al empezar CADA pelea.
        retryContext = GameProgress.retryContext(node: level,
                                                 difficulty: combatDifficulty,
                                                 isDaily: daily != nil)
        if let daily = daily {
            let cal = Calendar.current
            let now = Date()
            dailyDateKey = String(format: "%04d-%02d-%02d",
                                 cal.component(.year, from: now),
                                 cal.component(.month, from: now),
                                 cal.component(.day, from: now))
            _ = daily
        }
        partidaID += 1   // ninguna luz de la pelea anterior toca este HUD
        trickTimer = 0
        fightLines = 0
        freezeTimer = 0
        fourSkiesActive = false
        pendingFourSkies = false
        portraitTouchActive = false
        portraitHoldFired = false
        shadowTrickTimer = 0
        shadowTrickWarned = false
        darkenRowNode?.removeFromParent()
        darkenRowNode = nil
        endTutorial()
        loadAmulet()   // Parte 2: amuleto guardado (default ninguno)
        clearHint()
        clearOverlay()
        mode = .combat(level)
        levelSpec = spec
        combat = spec.number > 100
            ? CombatState(shadow: sombra
                ?? ShadowFight.forNode(level, difficulty: difficulty, groupSize: 1))
            : CombatState(spec: spec)
        bossDirection = 1
        shownCrystalStage = .intact
        cracksNode.isHidden = true
        syncShownCombat()
        setCombatLayout(true)
        setBackground(spec.backgroundImage)
        resetOrientation()
        seedBoard()
        // 0.6.0: la cemí sabe si esta pelea es de jefe (cupo 2) o de
        // spawn (cupo 1); el tablero se siembra aquí, en cada pelea.
        // 0.7.0: el sol usa el mismo cupo (2 en jefes, 1 en spawns).
        board.beginFight(isBoss: isBoss)
        // 0.6.0: las sombras usan su arte nuevo (sombra-spawn), no el
        // medallón viejo del Quebrantador.
        setSpriteImage(enemyPortrait,
                       spec.number > 100 ? "sombra-spawn" : spec.enemyImage,
                       fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        // Marco elemental del animal del tramo (jefe o sus sombras).
        setSpriteImage(enemyFrameNode,
                       frameImageName(level: AdventureLoop.segmentOf(node: level) + 1),
                       fallback: gold)
        enemyFrameNode.isHidden = safeTexture(
            frameImageName(level: AdventureLoop.segmentOf(node: level) + 1)) == nil
        setCaonaHUDVisible(false)   // la intro es menú A: sin Caona
        // Hard visible desde la intro: marco violeta + cristal grande.
        // Caos: lo mismo, más la marca del remolino y el tinte violeta
        // sobre el tablero (la pelea entera se ve negra/violeta).
        hardMarcoNode.isHidden = !(combatHard || combatChaos)
        hardCristalNode.isHidden = !(combatHard || combatChaos)
        chaosMarkNode.isHidden = !combatChaos
        chaosTintNode?.isHidden = !combatChaos
        enemyReactNode.removeAllActions()
        enemyReactNode.setScale(1)
        enemyReactNode.position = .zero
        enemyPortrait.alpha = 1
        enemyPortrait.colorBlendFactor = 0
        if hardDuoActive || chaosFusionActive {
            setSpriteImage(violetPortrait, "sombra-spawn",
                           fallback: HUDPalette.cristal)
            violetPortrait.color = UIColor(red: 0.55, green: 0.30,
                                           blue: 0.95, alpha: 1)
            violetPortrait.colorBlendFactor = chaosFusionActive ? 0.70 : 0.55
            violetPortrait.alpha = 1
            violetReactNode.removeAllActions()
            violetReactNode.setScale(1)
            violetReactNode.position = .zero
            enemyPortrait.color = .black
            enemyPortrait.colorBlendFactor = chaosFusionActive ? 0.55 : 0.35
        }
        attackRingShown = -1
        // Barras clavadas sin animación: el fantasma de daño de la pelea
        // anterior no tiene por qué saludar en la intro de esta.
        enemyHPPill.setFraction(1, animated: false)
        playerHPPill.setFraction(1, animated: false)
        linePill.setClockFraction(0)
        hudNode.isHidden = false
        refreshHUDMode()
        placeHUD(animated: false)
        updateHUD()
        state = .intro
        showLevelIntro(spec, hard: combatHard || combatChaos)
    }

    /// Compatibilidad: las llamadas viejas con `hard:` (diario, reintento)
    /// siguen valiendo; la dificultad nueva se pide con `difficulty:`.
    func startCombat(level: Int, hard: Bool = false, daily: DailyChallenge? = nil) {
        startCombat(level: level, difficulty: hard ? .hard : .normal, daily: daily)
    }

    func beginCombat() {
        clearOverlay()
        setCaonaHUDVisible(true)
        state = .playing
        attackTimer = 0
        bossTimer = 0
        bossWindow = 0
        // 0.9.5: negra desde 0; violeta desfasada (Hard 4,5 s,
        // Caos 4,25 s) para que no peguen a la vez al arrancar.
        shadowAttackTimers = [0, hardDuoActive
            ? -ShadowFight.hardVioletAttackOffset
            : chaosFusionActive ? -ShadowFight.chaosVioletAttackOffset : 0]
        shadowTelegraphed = [false, false]
        applyAmuletAtFightStart()   // amuleto: +1 corazón / barra +25%
        // 0.8.5: se arranca con la gravedad que diga el sensor.
        syncGravityWithSensor(atStart: true)
        // Parte 3: tutorial en los primeros 3 nodos Normal (solo
        // jugador nuevo o repetición desde Ajustes); sin tutorial,
        // la ayudita de girar de siempre.
        startTutorialIfEligible(node: currentNode())
        if tutorialCurrent == nil { showTurnHintIfFirstFight() }
        SoundEngine.shared.startAmbience()
        // Parte 3: música por tramo (vereda/ceiba/cueva/múcaro/sapo).
        SoundEngine.shared.startMusic(Music090.track(
            segment: AdventureLoop.segmentOf(node: currentNode())))
        dropInBoard()
    }

    // MARK: - Relojes del animal

    func updateCombatTimers(_ dt: TimeInterval) {
        guard let spec = levelSpec else { return }
        // El Tiempo Quieto (Parte 2): timers enemigos detenidos.
        if freezeTimer > 0 { return }
        if hardDuoActive || chaosFusionActive {
            updateShadowDuoTimers(dt)
            return
        }
        // Parte 3: truco de la Sombra en nodos pares, con aviso.
        updateShadowTrick(dt)
        if bossWindow > 0 {
            // Durante el viraje el culebrón no ataca además: ya te viró el
            // mundo, con eso basta. Las líneas sí siguen (con su gracia).
            bossWindow -= dt
            if bossWindow <= 0 { endBossTurn() }
            return
        }
        attackTimer += dt
        if spec.bossTurnInterval > 0 { bossTimer += dt }

        if !attackTelegraphed,
           spec.attackInterval - attackTimer <= CombatBalance.telegraphSeconds {
            attackTelegraphed = true
            SoundEngine.shared.play("warning", volume: 0.65)
            pulsePortrait()
        }
        if spec.bossTurnInterval > 0, !bossTelegraphed,
           spec.bossTurnInterval - bossTimer <= CombatBalance.bossTurnWarningSeconds {
            bossTelegraphed = true
            SoundEngine.shared.play("boss_turn", volume: 0.6)
            haptic(.rigid)
            pulsePortrait()
            avisoDelJefe(tx(.culebronCoils))
        }

        if spec.bossTurnInterval > 0 && bossTimer >= spec.bossTurnInterval {
            startBossTurn()   // el viraje manda si todo vence a la vez
        } else if attackTimer >= spec.attackInterval {
            enemyAttack()
        }

        // 0.6.0, TRUCOS: el Múcaro apaga la luz y el Sapo embarra gemas.
        updateBossTrick(dt)
    }

    /// Truco del jefe en curso, si lo tiene. Solo corre con el tablero
    /// quieto (updateCombatTimers ya solo se llama ahí): nunca embarra ni
    /// apaga a mitad de una cascada.
    func updateBossTrick(_ dt: TimeInterval) {
        guard let spec = levelSpec, inCombat, state == .playing else { return }
        switch spec.trick {
        case .none:
            return
        case .darkness(let interval, let duration):
            trickTimer += dt
            guard trickTimer >= interval else { return }
            trickTimer = 0
            showDarkness(duration: duration)
        case .mud(let interval, let count):
            trickTimer += dt
            guard trickTimer >= interval else { return }
            trickTimer = 0
            throwMud(count: count)
        }
    }

    /// Oscuridad del Múcaro: el tablero se pone tenue `duration` s pero
    /// sigue siendo jugable. Solo visual: el HUD y la pausa están por
    /// encima del velo (z 20 contra 15) y el input no se bloquea.
    func showDarkness(duration: TimeInterval) {
        guard let velo = darknessNode else { return }
        velo.removeAction(forKey: "oscuridad")
        velo.isHidden = false
        velo.alpha = 0
        velo.run(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.55, duration: 0.4),
            SKAction.wait(forDuration: max(0.5, duration - 0.8)),
            SKAction.fadeOut(withDuration: 0.4),
            SKAction.run { [weak velo] in velo?.isHidden = true },
        ]), withKey: "oscuridad")
        SoundEngine.shared.play("warning", volume: 0.4)
        avisoDelJefe(tx(.mucaroDark), size: 17)
    }

    /// Lodo del Sapo Concho: embarra `count` gemas al azar. Los topes
    /// los pone la lógica (máx 8 embarradas, mín 8 libres).
    func throwMud(count: Int) {
        let candidatos = board.allGems
            .filter { !$0.gem.isRock && !board.isMuddy($0.gem.id) }
            .map { $0.gem.id }
            .shuffled()
        let embarradas = board.mudGems(ids: Array(candidatos.prefix(count)),
                                       maxMuddied: Board.maxMuddied,
                                       minFree: Board.minFreeGemsMud)
        guard !embarradas.isEmpty else { return }
        refreshMudOverlays()
        SoundEngine.shared.play("roots")
        haptic(.medium)
        floatingText(tx(.mudWarning),
                     at: boardCenter, size: 19, color: ink)
    }

    /// Los avisos del jefe salen de SU tarjeta, no del centro del tablero:
    /// con el tablero grande, un texto en el centro tapa justo las gemas
    /// que estás mirando para decidir el giro.
    func avisoDelJefe(_ texto: String, size fontSize: CGFloat = 18) {
        floatingText(texto, at: scenePosition(of: enemyCard), size: fontSize,
                     color: HUDPalette.cristal)
    }

    func pulsePortrait() { pulseReactNode(enemyReactNode) }

    func pulseReactNode(_ react: SKNode) {
        // Aviso pulsante que se acelera: se ve venir sin leer el anillo.
        react.removeAction(forKey: "aviso")
        react.setScale(1)
        react.position = .zero
        var pasos: [SKAction] = []
        for i in 0..<5 {
            let t = 0.24 - Double(i) * 0.025
            pasos.append(SKAction.scale(to: 1.07 + CGFloat(i) * 0.012, duration: t))
            pasos.append(SKAction.scale(to: 1.0, duration: t))
        }
        react.run(SKAction.sequence(pasos), withKey: "aviso")
    }

    func lungeNode(_ react: SKNode) {
        react.removeAction(forKey: "aviso")
        react.setScale(1)
        react.position = .zero
        let embiste = SKAction.scale(to: 1.22, duration: 0.13)
        embiste.timingMode = .easeIn
        react.run(SKAction.sequence([
            embiste,
            SKAction.scale(to: 0.95, duration: 0.11),
            easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.20)),
        ]), withKey: "aviso")
    }

    func lungePortrait() {
        enemyReactNode.removeAction(forKey: "aviso")
        enemyReactNode.setScale(1)
        enemyReactNode.position = .zero
        let embiste = SKAction.scale(to: 1.22, duration: 0.13)
        embiste.timingMode = .easeIn
        enemyReactNode.run(SKAction.sequence([
            embiste,
            SKAction.scale(to: 0.95, duration: 0.11),
            easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.20)),
        ]), withKey: "aviso")
    }

    /// Recibió el golpe: destello, retroceso y temblor corto. Vive en el
    /// nodo de reacción y acaba en (0,0) escala 1 exactos.
    func reactToHit(strength: CGFloat = 1) {
        flashPortrait()
        enemyReactNode.removeAction(forKey: "aviso")
        enemyReactNode.setScale(1)
        enemyReactNode.position = .zero
        let k = min(1.8, max(0.5, strength))
        enemyReactNode.run(SKAction.group([
            SKAction.sequence([
                SKAction.moveBy(x: 0, y: 7 * k, duration: 0.06),
                SKAction.moveBy(x: -5 * k, y: -9 * k, duration: 0.06),
                SKAction.moveBy(x: 8 * k, y: 3 * k, duration: 0.06),
                SKAction.move(to: .zero, duration: 0.09),
            ]),
            SKAction.sequence([
                SKAction.scale(to: 0.94, duration: 0.07),
                easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.22)),
            ]),
        ]), withKey: "aviso")
    }

    /// EL VIRAJE FORZADO, exacto: gravedad = física + manual + jefe, con
    /// el offset del jefe separado. Cada 20 s activos, con 3 s de aviso,
    /// el culebrón suma un cuarto de vuelta (alterna ↻ y ↺ para no dejarte
    /// siempre del mismo lado) y a los 6 s lo suelta solo.
    ///
    /// Por qué temporal y no permanente: con un offset permanente el HUD
    /// NUNCA volvería a leerse derecho por mucho que viraras el teléfono —
    /// eso es pelear con el sensor, no con el jefe. Así, el viraje es un
    /// susto con reloj visible: puedes jugar de lado unos segundos,
    /// contrarrestarlo con ↺ ↻ si quieres, o esperar la vuelta. Y las dos
    /// cascadas (la del viraje y la de la vuelta) son Golpes de Gravedad,
    /// multiplicador de amatista incluido si lo tenías cargado: el
    /// culebrón se puede pegar a sí mismo con tu propio x2.
    func startBossTurn() {
        bossTimer = 0
        bossTelegraphed = false
        let direction = bossDirection
        bossDirection = -bossDirection
        bossOffset = direction
        bossWindow = CombatBalance.bossTurnWindowSeconds
        SoundEngine.shared.play("boss_turn")
        haptic(.heavy)
        lungePortrait()
        avisoDelJefe(tx(direction > 0 ? .gravityTurnCW : .gravityTurnCCW),
                     size: 21)
        applyGravity(effectiveGravity)
    }

    func endBossTurn() {
        bossWindow = 0
        bossOffset = 0
        SoundEngine.shared.play("boss_turn", volume: 0.7)
        haptic(.medium)
        avisoDelJefe(tx(.gravityReturns), size: 16)
        applyGravity(effectiveGravity)
    }

    // MARK: - Dúo Hard / fusión Caos (0.9.5)

    /// ¿La sombra i sigue en pie? En fusión Caos las dos mitades
    /// viven y caen juntas (un solo HP).
    func shadowAlive(_ i: Int) -> Bool {
        guard let c = combat, !c.enemyLiberated else { return false }
        if chaosFusionActive { return true }
        guard let g = c.shadowGroup, g.hp.indices.contains(i) else {
            return i == 0
        }
        return g.hp[i] > 0
    }

    func chaosAttackName(_ a: ChaosFusionAttack) -> String {
        switch a {
        case .rocks: return tx(.atkRocks)
        case .roots: return tx(.atkRoots)
        case .darkness: return tx(.atkDarkness)
        case .mud: return tx(.atkMud)
        case .turnGravity: return tx(.atkTurn)
        case .stealCharge: return tx(.atkSteal)
        }
    }

    /// Relojes propios: cada sombra avisa (pulsa ella) y ataca
    /// con su intervalo. Si vencen a la vez, una espera a que la
    /// otra termine (busy) sin perder su turno.
    func updateShadowDuoTimers(_ dt: TimeInterval) {
        guard let fight = shadowFight, state == .playing else { return }
        updateShadowTrick(dt)   // solo Hard: la violeta prepara
        if bossWindow > 0 {
            bossWindow -= dt
            if bossWindow <= 0 { endBossTurn() }
            return
        }
        for i in 0...1 where shadowAlive(i) {
            shadowAttackTimers[i] += dt
            let intervalo = fight.attackInterval(shadowIndex: i)
            if !shadowTelegraphed[i],
               intervalo - shadowAttackTimers[i]
                   <= CombatBalance.telegraphSeconds {
                shadowTelegraphed[i] = true
                SoundEngine.shared.play("warning", volume: 0.65)
                pulseReactNode(i == 0 ? enemyReactNode : violetReactNode)
                avisoDelJefe(i == 0 ? tx(.shadowBlack) : tx(.shadowViolet),
                             size: 15)
            }
        }
        guard !busy else { return }
        for i in 0...1 where shadowAlive(i) {
            if shadowAttackTimers[i]
                >= fight.attackInterval(shadowIndex: i) {
                shadowAttack(i)
                return
            }
        }
    }

    /// Ataque propio de una sombra. Hard: 1 corazón cada una.
    /// Caos fusión: la negra pega 1 corazón con su efecto del
    /// tramo; la violeta hace su efecto sin corazón (tabla en
    /// ShadowFight.chaosAttacks).
    func shadowAttack(_ i: Int) {
        guard state == .playing, !busy, shadowAlive(i) else { return }
        busy = true
        clearHint()
        shadowAttackTimers[i] = 0
        shadowTelegraphed[i] = false
        lungeNode(i == 0 ? enemyReactNode : violetReactNode)
        run(SKAction.sequence([SKAction.wait(forDuration: 0.36),
                               SKAction.run { [weak self] in
            guard let self = self, self.state == .playing else { return }
            if self.chaosFusionActive, let fight = self.shadowFight {
                let ataques = fight.chaosAttacks
                self.chaosFusionEffect(i == 0 ? ataques.black
                                              : ataques.violet,
                                       heart: i == 0)
            } else {
                SoundEngine.shared.play("hit")
                self.haptic(.heavy)
                self.shakeBoard()
                let hit = self.combat?.hurtPlayer(1)
                self.syncShownCombat()
                self.showPlayerDamage(
                    hit, at: self.scenePosition(of: self.playerHPPill))
                self.updateHUD()
                self.finishAction()
            }
        }]))
    }

    func chaosFusionEffect(_ efecto: ChaosFusionAttack, heart: Bool) {
        if heart {
            SoundEngine.shared.play("hit")
            haptic(.heavy)
            shakeBoard()
            let hit = combat?.hurtPlayer(1)
            syncShownCombat()
            showPlayerDamage(hit,
                             at: scenePosition(of: playerHPPill))
            updateHUD()
        }
        avisoDelJefe(chaosAttackName(efecto), size: 16)
        switch efecto {
        case .rocks:
            throwRocks(2)   // cierra con finishAction
        case .roots:
            entangleRoots(4)
            finishAction()
        case .darkness:
            showDarkness(duration: 4.0)
            finishAction()
        case .mud:
            throwMud(count: 3)
            finishAction()
        case .stealCharge:
            if var c = combat, c.abilityCharge > 0 {
                c.abilityCharge = max(
                    0, c.abilityCharge
                        - ShadowTrick090.stealAbilityAmount)
                combat = c
                syncShownCombat()
                updateCombatHUD()
            }
            SoundEngine.shared.play("warning", volume: 0.6)
            finishAction()
        case .turnGravity:
            busy = false
            startBossTurn()   // viraje temporal como el Culebrón
        }
    }

    /// Anillos de ataque del dúo/fusión: negra naranja, violeta
    /// violeta; la fila de estado dice quién viene y, en Caos,
    /// con qué ataque. Centrado en su columna.
    func refreshShadowDuoTimerBars() {
        guard let fight = shadowFight else { return }
        let fraccion = { (i: Int) -> CGFloat in
            CGFloat(self.shadowAttackTimers[i]
                    / max(0.1, fight.attackInterval(shadowIndex: i)))
        }
        if shadowAlive(0) {
            drawAttackRing(fraccion(0),
                           color: UIColor(red: 1.0, green: 0.62,
                                          blue: 0.20, alpha: 1),
                           key: "negra")
        } else {
            drawAttackRing(0, color: .clear, key: "negra-caida")
        }
        violetRing.path = shadowAlive(1)
            ? ringPath(radius: violetRingRadius, fraction: fraccion(1))
            : nil
        violetRing.strokeColor = HUDPalette.cristal
        // Aviso claro: la que esté en telegrafiado manda; en Caos
        // sin aviso, la fila recuerda los dos ataques del tramo.
        var texto = ""
        if chaosFusionActive {
            let a = fight.chaosAttacks
            texto = tx(.chaosFusionInfo,
                       [chaosAttackName(a.black),
                        chaosAttackName(a.violet)])
        }
        for i in 0...1 where shadowTelegraphed[i] && shadowAlive(i) {
            texto = (i == 0 ? tx(.shadowBlack) : tx(.shadowViolet))
                + " " + tx(.incoming)
        }
        setText(enemyStatusLabel, texto)
        enemyStatusLabel.fontColor = HUDPalette.cristal
        // En vertical Hard la fila pisaría la barra violeta: el
        // aviso va flotante sobre la tarjeta; en lateral y en
        // Caos la fila centrada sí se enseña.
        enemyStatusLabel.isHidden = texto.isEmpty
            || (hardDuoActive && gravity.isVertical)
    }

    func enemyAttack() {
        guard let spec = levelSpec, state == .playing, !busy else { return }
        busy = true
        clearHint()
        attackTimer = 0
        attackTelegraphed = false
        lungePortrait()
        // Un instante de embestida antes del golpe: se ve de dónde viene.
        run(SKAction.sequence([SKAction.wait(forDuration: 0.36), SKAction.run { [weak self] in
            guard let self = self, self.state == .playing else { return }
            SoundEngine.shared.play("hit")
            self.haptic(.heavy)
            self.shakeBoard()
            let hit = self.combat?.hurtPlayer(spec.attackDamage)
            self.syncShownCombat()   // golpe directo: no hay luz que esperar
            self.showPlayerDamage(hit, at: self.scenePosition(of: self.playerHPPill))
            self.updateHUD()

            if spec.rocksPerAttack > 0 {
                self.throwRocks(spec.rocksPerAttack)
            } else if spec.rootsPerAttack > 0 {
                self.entangleRoots(spec.rootsPerAttack)
                self.finishAction()
            } else {
                self.finishAction()
            }
        }]))
    }

    func throwRocks(_ count: Int) {
        // Lanes con sitio, al azar: si una está llena la roca busca otra.
        let open = board.lanes(gravity).enumerated()
            .filter { $0.element.contains { board.gem(at: $0) == nil } }
            .map { $0.offset }
            .shuffled()
        let placed = board.addRocks(gravity: gravity,
                                    laneIndices: Array(open.prefix(count)),
                                    maxRocks: CombatBalance.maxRocks)
        guard !placed.isEmpty else {
            finishAction()
            return
        }
        SoundEngine.shared.play("rock")
        for entry in placed {
            _ = ensureNode(for: entry.gem, spawn: scenePosition(of: enemyPortrait))
        }
        syncGemNodes(duration: 0.34, stagger: true, landing: true) { [weak self] in
            guard let self = self else { return }
            SoundEngine.shared.play("thud")
            self.haptic(.medium)
            self.finishAction()
        }
    }

    func entangleRoots(_ count: Int) {
        let candidates = board.allGems
            .filter { !$0.gem.isRock && !board.isRooted($0.gem.id) }
            .map { $0.gem.id }
            .shuffled()
        let added = board.rootGems(ids: Array(candidates.prefix(count)),
                                   maxRooted: CombatBalance.maxRooted,
                                   minFree: CombatBalance.minFreeGems)
        guard !added.isEmpty else { return }
        refreshRootOverlays()
        SoundEngine.shared.play("roots")
        if !rootsExplained {
            rootsExplained = true
            floatingText(tx(.rootsWarning),
                         at: boardCenter, size: 19, color: gemColor(2))
        } else {
            floatingText(tx(.rootsShort), at: boardCenter, size: 19, color: gemColor(2))
        }
    }

    // MARK: - Números flotantes

    func scenePosition(of node: SKNode) -> CGPoint {
        node.parent?.convert(node.position, to: self) ?? boardCenter
    }

    /// Desplaza en coordenadas del jugador: `up` en contra de la gravedad.
    func offsetPoint(_ base: CGPoint, up: CGFloat) -> CGPoint {
        CGPoint(x: base.x - CGFloat(gravity.dx) * up,
                y: base.y - CGFloat(gravity.dy) * up)
    }

    func flashPortrait() {
        enemyPortrait.color = UIColor(red: 1, green: 0.35, blue: 0.30, alpha: 1)
        enemyPortrait.colorBlendFactor = 0.65
        enemyPortrait.run(SKAction.colorize(withColorBlendFactor: 0, duration: 0.40),
                          withKey: "golpe")
    }

    func showPlayerDamage(_ hpLost: Int?, at point: CGPoint) {
        guard let hpLost = hpLost, hpLost > 0 else { return }
        tutorialEvent("lives")
        setCaonaMood(.dolor)
        floatingText(hpLost == 1 ? tx(.heartsLostOne)
                     : tx(.heartsLostMany, ["\(hpLost)"]),
                     at: point, size: 24,
                     color: UIColor(red: 0.95, green: 0.35, blue: 0.30, alpha: 1))
    }

    // MARK: - Fin del combate

    /// 0.7.0: el nodo de la pelea en curso (1...55). El `LevelSpec` de
    /// un spawn es 100+nodo; el de un jefe es su nivel 1...5, que se
    /// traduce a su nodo jefe (11/22/33/44/55). Sin `levelSpec`, 1.
    func currentNode() -> Int {
        guard let spec = levelSpec else { return 1 }
        if spec.number > 100 { return spec.number - 100 }
        return AdventureLoop.bossNode(forLevel: spec.number) ?? spec.number
    }

    /// 0.7.0: guarda las 6 claves de progreso de nodos/jefes (Normal,
    /// Hard y Caos, nodos y espejos). Se llama tras CADA victoria; si
    /// falta una, su check se pierde al cerrar el juego.
    func saveNodeKeys() {
        let defaults = UserDefaults.standard
        defaults.set(Array(progress.nodesLiberated).sorted(), forKey: GameKeys.nodes)
        defaults.set(Array(progress.nodesHardLiberated).sorted(), forKey: GameKeys.nodesHard)
        defaults.set(Array(progress.nodesChaosLiberated).sorted(), forKey: GameKeys.nodesChaos)
        defaults.set(Array(progress.liberated).sorted(), forKey: GameKeys.liberated)
        defaults.set(Array(progress.hardLiberated).sorted(), forKey: GameKeys.hardLiberated)
        defaults.set(Array(progress.chaosLiberated).sorted(), forKey: GameKeys.chaosLiberated)
    }

    /// Victoria manda si todo cae a la vez: si la cascada que te dejó a
    /// cero también liberó al animal, lo liberaste. Amable a propósito.
    /// Se mira solo al cerrar cascadas y Corazones, con toda la luz ya
    /// impactada: nunca se libera a nadie con un proyectil a mitad de
    /// camino ni se pierde con la barra enseñando otra cosa.
    @discardableResult
    func checkCombatEnd() -> Bool {
        guard inCombat, state == .playing, let c = combat, let spec = levelSpec
        else { return false }
        if c.enemyLiberated {
            state = .combatEnd
            busy = false
            pendingGravity = nil
            clearHint()
            // 0.7.0, UN SOLO CAMINO (el arreglo del bug P1): TODA victoria
            // es victoria de NODO (1...55; los jefes son los nodos
            // 11/22/33/44/55) y escribe `nodesLiberated` EN ESA
            // DIFICULTAD con `liberateNode` — que además sincroniza el
            // espejo del jefe (fragmento + Bestiario) cuando el nodo es
            // boss. Cero estrellas: ni se calculan ni se guardan ni se
            // leen (`borikenEstrellas` no se toca aquí).
            let node = currentNode()
            let isBoss = AdventureLoop.isBossNode(node)
            let isNew = progress.liberateNode(node, difficulty: combatDifficulty)
            saveNodeKeys()
            if !isBoss {
                // Spawn: se suman las sombras individuales del grupo
                // (pareja = 2, trío = 3, grupo de 4 en Caos = 4).
                let freed = progress.addShadowsLiberated(c.shadowGroup?.hp.count ?? 1)
                UserDefaults.standard.set(freed, forKey: GameKeys.shadows)
            }
            if dailyChallenge != nil, !dailyDateKey.isEmpty {
                progress.dailyDone.insert(dailyDateKey)
                UserDefaults.standard.set(Array(progress.dailyDone).sorted(),
                                          forKey: GameKeys.daily)
            }
            endTutorial()
            setCaonaMood(.celebra)   // animal liberado
            SoundEngine.shared.play("victory")
            SoundEngine.shared.play("coqui", volume: 0.7)
            haptic(.heavy)
            // El cristal se suelta entero: fragmentos por todo el medallón
            // y el brillo poseído apagándose (refreshCrystal ya lo dejó a
            // cero al llegar la vida a cero).
            crystalShards(at: scenePosition(of: enemyPortrait), count: 20, fuerza: 1.7)
            sparks(at: scenePosition(of: enemyPortrait), count: 22)
            sparks(at: boardCenter, count: 16)
            // 0.9.5: SIN página de liberación con cemí (fuera por
            // completo): victoria directa, y de ahí al Diario.
            run(SKAction.sequence([SKAction.wait(forDuration: 0.85), SKAction.run { [weak self] in
                guard let self = self, self.state == .combatEnd else { return }
                SoundEngine.shared.stopMusic()
                self.showCombatVictory(spec, newFragment: isNew)
            }]))
            return true
        }
        if c.playerDown {
            state = .combatEnd
            busy = false
            pendingGravity = nil
            clearHint()
            endTutorial()
            SoundEngine.shared.stopMusic()
            SoundEngine.shared.play("gameover")
            haptic(.heavy)
            shakeBoard()
            run(SKAction.sequence([SKAction.wait(forDuration: 0.70), SKAction.run { [weak self] in
                guard let self = self, self.state == .combatEnd else { return }
                self.showCombatDefeat(spec)
            }]))
            return true
        }
        return false
    }
}
