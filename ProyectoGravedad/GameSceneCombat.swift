import SpriteKit
import UIKit

// Borikén — el combate: HUD que se muda según la gravedad, ataques del
// animal poseído, poderes y el viraje forzado del culebrón.
//
// EL LAYOUT, que es el problema central de este juego. El tablero está
// fijo al aparato y el teléfono gira de verdad, así que "arriba" para el
// jugador puede ser cualquier borde. En coordenadas del jugador (las de
// hudNode) hay dos mundos, medidos en un iPhone de 390x844 con celda de
// combate de 47.7 pt (tablero 286x381, panel 314x409):
//
//  · Gravedad vertical (abajo/arriba): pantalla 390x844, franjas de 217 pt
//    arriba y abajo, 38 a los lados. Clásico: animal arriba, tú abajo.
//  · Gravedad lateral: pantalla 844x390, el tablero se ve de 381 de ancho
//    por 286 de fondo, y quedan 217 pt a CADA LADO y solo 38 arriba/abajo.
//    Ahí el HUD se muda: animal a la izquierda del jugador, vida, poderes
//    y botones a la derecha. Meter un retrato en la franja de 38 era la
//    alternativa, y era injugable.
//
// En un iPhone corto (375x667, celda 45.2, panel 299x389) las franjas
// largas son de 139 pt: la tarjeta del animal y el retrato se encogen con
// la franja, pero los botones de poder y giro conservan su tamaño de dedo.
// Los insets seguros (Dynamic Island, indicador de inicio) se traducen a
// coordenadas del jugador en cada gravedad, porque la isla no gira con el
// juego: está clavada al aparato, igual que el tablero.
//
// Compromiso honesto: la celda de combate es ~3 pt menor que la de la Mina
// (47.7 contra 50.3 en 390x844) y en lateral el retrato es más pequeño
// cuando la isla se come parte de la franja. A cambio, nada tapa el
// tablero en ninguna de las 4 gravedades. Jugabilidad > concepto.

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

        enemyCard.fillColor = UIColor(red: 0.07, green: 0.06, blue: 0.14, alpha: 0.88)
        enemyCard.strokeColor = gold.withAlphaComponent(0.65)
        enemyCard.lineWidth = 1.5
        enemyCard.zPosition = 0
        combatNode.addChild(enemyCard)

        enemyPortraitWrap.zPosition = 2
        enemyPortraitWrap.addChild(enemyReactNode)
        enemyReactNode.addChild(enemyPortrait)
        combatNode.addChild(enemyPortraitWrap)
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

        configCombatLabel(enemyNameLabel, size: 18, color: gold)
        enemyNameLabel.numberOfLines = 0
        configCombatLabel(enemyHPLabel, size: 13)
        configCombatLabel(attackLabel, size: 13, color: ink.withAlphaComponent(0.85))
        configCombatLabel(bossLabel, size: 13, color: gemColor(4))
        bossLabel.numberOfLines = 0
        configCombatLabel(playerHPLabel, size: 14)
        configCombatLabel(shieldLabel, size: 17, color: gemColor(1))
        for l in [enemyNameLabel, enemyHPLabel, attackLabel, bossLabel,
                  playerHPLabel, shieldLabel] {
            combatNode.addChild(l)
        }

        for (bg, fill) in [(enemyHPBG, enemyHPFill), (attackBG, attackFill),
                           (playerHPBG, playerHPFill)] {
            bg.zPosition = 2
            bg.color = UIColor(red: 0.07, green: 0.06, blue: 0.10, alpha: 0.95)
            fill.zPosition = 3
            fill.anchorPoint = CGPoint(x: 0, y: 0.5)
            combatNode.addChild(bg)
            combatNode.addChild(fill)
        }
        for ghost in [enemyHPGhost, playerHPGhost] {
            ghost.zPosition = 2.5   // entre el fondo y la vida de verdad
            ghost.anchorPoint = CGPoint(x: 0, y: 0.5)
            combatNode.addChild(ghost)
        }

        heartPowerBtn = makePowerButton(name: "btnHeartPower", icon: "heart",
                                        fallback: gemColor(0), bg: heartPowerBG,
                                        label: heartPowerLabel,
                                        barBG: heartChargeBG, barFill: heartChargeFill)
        gravityPowerBtn = makePowerButton(name: "btnGravityPower", icon: "gem4",
                                          fallback: gemColor(4), bg: gravityPowerBG,
                                          label: gravityPowerLabel,
                                          barBG: gravityChargeBG, barFill: gravityChargeFill)
        combatNode.addChild(heartPowerBtn)
        combatNode.addChild(gravityPowerBtn)
        combatNode.isHidden = true
    }

    /// Botón de poder de 88x82: icono, nombre con carga y barra. Dos
    /// poderes en total, nada de lluvia de botones.
    func makePowerButton(name: String, icon: String, fallback: UIColor,
                         bg: SKShapeNode, label: SKLabelNode,
                         barBG: SKSpriteNode, barFill: SKSpriteNode) -> SKNode {
        let node = SKNode()
        node.name = name
        node.zPosition = 4
        bg.path = CGPath(roundedRect: CGRect(x: -44, y: -41, width: 88, height: 82),
                         cornerWidth: 16, cornerHeight: 16, transform: nil)
        bg.fillColor = piedra
        bg.strokeColor = ink.withAlphaComponent(0.35)
        bg.lineWidth = 1.5
        let sombra = SKShapeNode(rectOf: CGSize(width: 88, height: 82), cornerRadius: 16)
        sombra.fillColor = piedraSombra
        sombra.strokeColor = .clear
        sombra.position = CGPoint(x: 0, y: -3)
        node.addChild(sombra)
        node.addChild(bg)
        let filo = SKShapeNode(rectOf: CGSize(width: 81, height: 75), cornerRadius: 13)
        filo.fillColor = .clear
        filo.strokeColor = UIColor.white.withAlphaComponent(0.12)
        filo.lineWidth = 1
        node.addChild(filo)
        let sprite = safeSprite(icon, fallback: fallback)
        sprite.size = CGSize(width: 40, height: 40)
        sprite.position = CGPoint(x: 0, y: 15)
        node.addChild(sprite)
        configCombatLabel(label, size: 11)
        label.position = CGPoint(x: 0, y: -15)
        node.addChild(label)
        barBG.size = CGSize(width: 64, height: 6)
        barBG.position = CGPoint(x: 0, y: -31)
        barFill.size = CGSize(width: 64, height: 6)
        barFill.anchorPoint = CGPoint(x: 0, y: 0.5)
        barFill.position = CGPoint(x: -32, y: -31)
        barFill.xScale = 0
        node.addChild(barBG)
        node.addChild(barFill)
        return node
    }

    func setSpriteImage(_ node: SKSpriteNode, _ name: String, fallback: UIColor) {
        if UIImage(named: name) != nil {
            node.texture = SKTexture(imageNamed: name)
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
    func playerInsets() -> (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat) {
        let i = view?.safeAreaInsets ?? .zero
        switch gravity {
        case .down:  return (i.top, i.bottom, i.left, i.right)
        case .up:    return (i.bottom, i.top, i.right, i.left)
        case .left:  return (i.right, i.left, i.top, i.bottom)
        case .right: return (i.left, i.right, i.bottom, i.top)
        }
    }

    func moveHUD(_ node: SKNode, to point: CGPoint, animated: Bool) {
        node.removeAction(forKey: "layout")
        if animated {
            node.run(SKAction.move(to: point, duration: 0.30), withKey: "layout")
        } else {
            node.position = point
        }
    }

    func layoutBar(_ bg: SKSpriteNode, _ fill: SKSpriteNode, center: CGPoint,
                   width: CGFloat, height: CGFloat, animated: Bool,
                   ghost: SKSpriteNode? = nil) {
        let w = max(30, width)
        bg.size = CGSize(width: w, height: height)
        fill.size = CGSize(width: w, height: height)
        moveHUD(bg, to: center, animated: animated)
        moveHUD(fill, to: CGPoint(x: center.x - w / 2, y: center.y), animated: animated)
        if let ghost = ghost {
            ghost.size = CGSize(width: w, height: height)
            moveHUD(ghost, to: CGPoint(x: center.x - w / 2, y: center.y), animated: animated)
        }
    }

    /// Una barra que se mueve como barra de juego: el relleno llega en
    /// 0.22 s y el fantasma de daño se queda 0.35 s enseñando lo que
    /// acabas de quitar antes de encogerse. Curar no deja fantasma.
    /// Llaves fijas: dos golpes seguidos no dejan acciones peleando, y el
    /// estado final es siempre la fracción lógica.
    func setBar(_ fill: SKSpriteNode, ghost: SKSpriteNode? = nil, to fraction: CGFloat) {
        let f = min(1, max(0, fraction.isFinite ? fraction : 0))
        let llega = SKAction.scaleX(to: f, duration: 0.22)
        llega.timingMode = .easeOut
        fill.run(llega, withKey: "barra")
        guard let ghost = ghost else { return }
        if f >= ghost.xScale - 0.001 {
            ghost.removeAction(forKey: "fantasma")
            ghost.xScale = f
        } else {
            let encoge = SKAction.scaleX(to: f, duration: 0.40)
            encoge.timingMode = .easeInEaseOut
            ghost.run(SKAction.sequence([SKAction.wait(forDuration: 0.35), encoge]),
                      withKey: "fantasma")
        }
    }

    /// SKLabelNode regenera su textura al tocar `text`: en el camino de
    /// cada frame solo se escribe si cambió de verdad.
    func setText(_ label: SKLabelNode, _ text: String) {
        if label.text != text { label.text = text }
    }

    func placeCombatHUD(animated: Bool) {
        let vertical = gravity.isVertical
        let playerW = vertical ? size.width : size.height
        let playerH = vertical ? size.height : size.width
        let panelW = CGFloat(vertical ? Board.cols : Board.rows) * cell + 28
        let panelD = CGFloat(vertical ? Board.rows : Board.cols) * cell + 28
        let ins = playerInsets()

        // La barra de la próxima línea vive pegada al tablero, en contra de
        // la gravedad: es lo único que cabe en la franja corta y ahí se lee.
        let lineW = min(240, panelW - 36)
        progressBG.size = CGSize(width: lineW, height: 5)
        progressBar.size = CGSize(width: lineW, height: 5)
        moveHUD(progressBG, to: CGPoint(x: 0, y: panelD / 2 + 11), animated: animated)
        moveHUD(progressBar, to: CGPoint(x: -lineW / 2, y: panelD / 2 + 11), animated: animated)

        if vertical {
            placeCombatVertical(playerW: playerW, playerH: playerH, panelD: panelD,
                                ins: ins, animated: animated)
        } else {
            placeCombatLateral(playerW: playerW, playerH: playerH, panelW: panelW,
                               ins: ins, animated: animated)
        }
        updateCombatHUD()
    }

    func placeCombatVertical(playerW: CGFloat, playerH: CGFloat, panelD: CGFloat,
                             ins: (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat),
                             animated: Bool) {
        let zoneH = max(80, (playerH - panelD) / 2)
        let mTop = max(10, ins.top + 6)
        let cardH = max(84, min(176, zoneH - 14 - mTop))
        let cardW = min(playerW - 24, 360)
        let cardY = panelD / 2 + 14 + cardH / 2

        enemyCard.path = CGPath(roundedRect: CGRect(x: -cardW / 2, y: -cardH / 2,
                                                    width: cardW, height: cardH),
                                cornerWidth: 18, cornerHeight: 18, transform: nil)
        moveHUD(enemyCard, to: CGPoint(x: 0, y: cardY), animated: animated)

        // Retrato a la izquierda, datos a la derecha.
        let portrait = max(56, min(158, cardH - 12))   // 0.3.0: más animal, misma tarjeta
        enemyPortrait.size = CGSize(width: portrait, height: portrait)
        let portraitX = -cardW / 2 + 12 + portrait / 2
        moveHUD(enemyPortraitWrap, to: CGPoint(x: portraitX, y: cardY), animated: animated)
        let rightX0 = portraitX + portrait / 2 + 14
        let rightW = max(90, cardW / 2 - 12 - rightX0)
        let rightX = rightX0 + rightW / 2
        enemyNameLabel.preferredMaxLayoutWidth = rightW
        bossLabel.preferredMaxLayoutWidth = rightW
        enemyNameLabel.fontSize = cardH < 110 ? 16 : 19
        moveHUD(enemyNameLabel, to: CGPoint(x: rightX, y: cardY + cardH * 0.33), animated: animated)
        layoutBar(enemyHPBG, enemyHPFill, center: CGPoint(x: rightX, y: cardY + cardH * 0.12),
                  width: rightW, height: 15, animated: animated, ghost: enemyHPGhost)
        moveHUD(enemyHPLabel, to: CGPoint(x: rightX, y: cardY + cardH * 0.12), animated: animated)
        layoutBar(attackBG, attackFill, center: CGPoint(x: rightX, y: cardY - cardH * 0.04),
                  width: rightW, height: 7, animated: animated)
        moveHUD(attackLabel, to: CGPoint(x: rightX, y: cardY - cardH * 0.19), animated: animated)
        moveHUD(bossLabel, to: CGPoint(x: rightX, y: cardY - cardH * 0.37), animated: animated)

        // Tú abajo: vida y escudo pegados al tablero, y una sola fila de
        // manos — ↺, Corazón, Gravedad, ↻ — con la pausa en la esquina.
        let hpY = -panelD / 2 - 27
        layoutBar(playerHPBG, playerHPFill, center: CGPoint(x: -52, y: hpY),
                  width: 182, height: 16, animated: animated, ghost: playerHPGhost)
        moveHUD(playerHPLabel, to: CGPoint(x: -52, y: hpY), animated: animated)
        moveHUD(shieldLabel, to: CGPoint(x: 86, y: hpY), animated: animated)
        moveHUD(btnPause, to: CGPoint(x: playerW / 2 - 30, y: hpY), animated: animated)

        let mBottom = max(10, ins.bottom + 6)
        let controlsY = max(-playerH / 2 + mBottom + 45, -panelD / 2 - zoneH * 0.64)
        moveHUD(btnCCW, to: CGPoint(x: -152, y: controlsY), animated: animated)
        moveHUD(heartPowerBtn, to: CGPoint(x: -53, y: controlsY), animated: animated)
        moveHUD(gravityPowerBtn, to: CGPoint(x: 53, y: controlsY), animated: animated)
        moveHUD(btnCW, to: CGPoint(x: 152, y: controlsY), animated: animated)
    }

    func placeCombatLateral(playerW: CGFloat, playerH: CGFloat, panelW: CGFloat,
                            ins: (top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat),
                            animated: Bool) {
        let zoneW = max(80, (playerW - panelW) / 2)
        // Animal a la izquierda del jugador. Si la Dynamic Island cae en
        // esta franja, la tarjeta se estrecha en vez de meterse debajo.
        let mLeft = max(8, ins.left + 6)
        let cardW = max(104, min(196, zoneW - 12 - mLeft))
        let cardH = min(playerH - 28, 336)
        let cardX = -panelW / 2 - 12 - cardW / 2
        enemyCard.path = CGPath(roundedRect: CGRect(x: -cardW / 2, y: -cardH / 2,
                                                    width: cardW, height: cardH),
                                cornerWidth: 18, cornerHeight: 18, transform: nil)
        moveHUD(enemyCard, to: CGPoint(x: cardX, y: 0), animated: animated)

        let portrait = max(70, min(168, cardW - 10))
        enemyPortrait.size = CGSize(width: portrait, height: portrait)
        var y = cardH / 2 - 12 - portrait / 2
        moveHUD(enemyPortraitWrap, to: CGPoint(x: cardX, y: y), animated: animated)
        enemyNameLabel.preferredMaxLayoutWidth = cardW - 12
        bossLabel.preferredMaxLayoutWidth = cardW - 12
        enemyNameLabel.fontSize = 17
        y -= portrait / 2 + 24
        moveHUD(enemyNameLabel, to: CGPoint(x: cardX, y: y), animated: animated)
        y -= 30
        layoutBar(enemyHPBG, enemyHPFill, center: CGPoint(x: cardX, y: y),
                  width: cardW - 20, height: 15, animated: animated, ghost: enemyHPGhost)
        moveHUD(enemyHPLabel, to: CGPoint(x: cardX, y: y), animated: animated)
        y -= 24
        layoutBar(attackBG, attackFill, center: CGPoint(x: cardX, y: y),
                  width: cardW - 20, height: 7, animated: animated)
        y -= 22
        moveHUD(attackLabel, to: CGPoint(x: cardX, y: y), animated: animated)
        y -= 34
        moveHUD(bossLabel, to: CGPoint(x: cardX, y: y), animated: animated)

        // Tú a la derecha: vida arriba, poderes apilados, giro y pausa abajo.
        let mRight = max(8, ins.right + 6)
        let contentW = max(104, min(190, zoneW - 12 - mRight))
        let x = panelW / 2 + 12 + contentW / 2
        let topY = playerH / 2 - 34
        layoutBar(playerHPBG, playerHPFill, center: CGPoint(x: x, y: topY),
                  width: contentW - 6, height: 16, animated: animated, ghost: playerHPGhost)
        moveHUD(playerHPLabel, to: CGPoint(x: x, y: topY), animated: animated)
        moveHUD(shieldLabel, to: CGPoint(x: x, y: topY - 27), animated: animated)
        moveHUD(heartPowerBtn, to: CGPoint(x: x, y: 62), animated: animated)
        moveHUD(gravityPowerBtn, to: CGPoint(x: x, y: -30), animated: animated)
        let controlsY = -playerH / 2 + 40
        let spread: CGFloat = contentW < 140 ? 43 : 50
        moveHUD(btnCCW, to: CGPoint(x: x - spread, y: controlsY), animated: animated)
        moveHUD(btnPause, to: CGPoint(x: x, y: controlsY), animated: animated)
        moveHUD(btnCW, to: CGPoint(x: x + spread, y: controlsY), animated: animated)
    }

    // MARK: - Refresco del HUD

    func updateCombatHUD() {
        guard let c = combat, let spec = levelSpec else { return }
        enemyNameLabel.text = spec.enemy
        setBar(enemyHPFill, ghost: enemyHPGhost,
               to: CGFloat(max(0, c.enemyHP)) / CGFloat(max(1, c.enemyMaxHP)))
        enemyHPLabel.text = "\(max(0, c.enemyHP)) / \(c.enemyMaxHP)"
        setBar(playerHPFill, ghost: playerHPGhost,
               to: CGFloat(max(0, c.playerHP)) / CGFloat(CombatBalance.playerMaxHP))
        playerHPFill.color = c.playerHP <= 30
            ? UIColor(red: 0.88, green: 0.30, blue: 0.22, alpha: 1)
            : UIColor(red: 0.25, green: 0.78, blue: 0.38, alpha: 1)
        playerHPLabel.text = "♥ \(max(0, c.playerHP))"
        shieldLabel.text = "🛡 \(c.shield)"
        shieldLabel.alpha = c.shield > 0 ? 1 : 0.45

        setBar(heartChargeFill, to: CGFloat(c.heartCharge) / CGFloat(CombatBalance.heartCost))
        heartPowerLabel.text = c.heartReady
            ? "¡CORAZÓN!" : "CORAZÓN \(c.heartCharge)/\(CombatBalance.heartCost)"
        setBar(gravityChargeFill, to: c.gravityCharged
            ? 1 : CGFloat(c.gravityCharge) / CGFloat(CombatBalance.gravityPowerCost))
        gravityPowerLabel.text = c.gravityCharged
            ? "¡CARGADA x2!"
            : (c.gravityPowerReady ? "¡GRAVEDAD!"
               : "GRAVEDAD \(c.gravityCharge)/\(CombatBalance.gravityPowerCost)")
        stylePowerButton(heartPowerBtn, bg: heartPowerBG, ready: c.heartReady, color: gold)
        stylePowerButton(gravityPowerBtn, bg: gravityPowerBG,
                         ready: c.gravityPowerReady || c.gravityCharged, color: gemColor(4))
        bossLabel.isHidden = spec.bossTurnInterval <= 0
        refreshCombatTimerBars()
    }

    func stylePowerButton(_ node: SKNode, bg: SKShapeNode, ready: Bool, color: UIColor) {
        bg.strokeColor = ready ? color : ink.withAlphaComponent(0.35)
        bg.lineWidth = ready ? 2.5 : 1.5
        if ready {
            if node.action(forKey: "listo") == nil {
                node.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.scale(to: 1.07, duration: 0.42),
                    SKAction.scale(to: 1.0, duration: 0.42),
                ])), withKey: "listo")
            }
        } else {
            node.removeAction(forKey: "listo")
            node.setScale(1)
        }
    }

    /// Barras de reloj y avisos, cada frame: el ataque siempre se ve venir.
    func refreshCombatTimerBars() {
        guard let spec = levelSpec, inCombat else { return }
        let fraction = min(1.0, attackTimer / max(0.1, spec.attackInterval))
        attackFill.xScale = CGFloat(fraction)
        let left = max(0, spec.attackInterval - attackTimer)
        if bossWindow > 0 {
            setText(attackLabel, "El culebrón manda…")
            attackFill.color = gemColor(4)
        } else if left <= CombatBalance.telegraphSeconds {
            setText(attackLabel, "¡AHÍ VIENE!")
            attackFill.color = UIColor(red: 0.92, green: 0.22, blue: 0.18, alpha: 1)
        } else {
            let extra = spec.rocksPerAttack > 0 ? " · rocas"
                : (spec.rootsPerAttack > 0 ? " · raíces" : "")
            setText(attackLabel, "Ataca: \(Int(ceil(left))) s\(extra)")
            attackFill.color = UIColor(red: 1.0, green: 0.62, blue: 0.20, alpha: 1)
        }
        if spec.bossTurnInterval > 0 {
            if bossWindow > 0 {
                setText(bossLabel, "¡Viraje! La gravedad vuelve en \(Int(ceil(bossWindow))) s")
            } else {
                let turnLeft = max(0, spec.bossTurnInterval - bossTimer)
                setText(bossLabel, turnLeft <= CombatBalance.bossTurnWarningSeconds
                    ? "⚠ Se enrosca… ¡va a virar la gravedad!"
                    : "Cristal: vira para pegar · viraje en \(Int(ceil(turnLeft))) s")
            }
        }
    }

    // MARK: - Empezar un nivel

    func startCombat(level: Int) {
        guard let spec = LevelSpec.spec(level), progress.canPlay(level) else { return }
        clearOverlay()
        mode = .combat(level)
        levelSpec = spec
        combat = CombatState(spec: spec)
        bossDirection = 1
        setCombatLayout(true)
        setBackground(spec.backgroundImage)
        resetOrientation()
        seedBoard()
        setSpriteImage(enemyPortrait, spec.enemyImage,
                       fallback: UIColor(red: 0.25, green: 0.18, blue: 0.35, alpha: 1))
        enemyReactNode.removeAllActions()
        enemyReactNode.setScale(1)
        enemyReactNode.position = .zero
        enemyPortrait.alpha = 1
        enemyPortrait.colorBlendFactor = 0
        hudNode.isHidden = false
        refreshHUDMode()
        placeHUD(animated: false)
        updateHUD()
        state = .intro
        showLevelIntro(spec)
    }

    func beginCombat() {
        clearOverlay()
        state = .playing
        attackTimer = 0
        bossTimer = 0
        bossWindow = 0
        // Como al volver de pausa: se arranca con el tablero que se ve,
        // tengas el teléfono como lo tengas, sin giro sorpresa.
        recalibrateSensorKeepingBoard()
        SoundEngine.shared.startAmbience()
        dropInBoard()
    }

    // MARK: - Relojes del animal

    func updateCombatTimers(_ dt: TimeInterval) {
        guard let spec = levelSpec else { return }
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
            floatingText("El culebrón se enrosca…", at: boardCenter, size: 19,
                         color: gemColor(4))
        }

        if spec.bossTurnInterval > 0 && bossTimer >= spec.bossTurnInterval {
            startBossTurn()   // el viraje manda si todo vence a la vez
        } else if attackTimer >= spec.attackInterval {
            enemyAttack()
        }
    }

    func pulsePortrait() {
        // Aviso pulsante que se acelera: se ve venir sin leer la barra.
        enemyReactNode.removeAction(forKey: "aviso")
        enemyReactNode.setScale(1)
        enemyReactNode.position = .zero
        var pasos: [SKAction] = []
        for i in 0..<5 {
            let t = 0.24 - Double(i) * 0.025
            pasos.append(SKAction.scale(to: 1.07 + CGFloat(i) * 0.012, duration: t))
            pasos.append(SKAction.scale(to: 1.0, duration: t))
        }
        enemyReactNode.run(SKAction.sequence(pasos), withKey: "aviso")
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
    /// cascadas (la del viraje y la de la vuelta) son Golpes de Gravedad:
    /// el culebrón se puede pegar a sí mismo, que es lo divertido.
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
        floatingText(direction > 0 ? "¡VIRA LA GRAVEDAD ↻!" : "¡VIRA LA GRAVEDAD ↺!",
                     at: boardCenter, size: 26, color: gemColor(4))
        applyGravity(effectiveGravity)
    }

    func endBossTurn() {
        bossWindow = 0
        bossOffset = 0
        SoundEngine.shared.play("boss_turn", volume: 0.7)
        haptic(.medium)
        floatingText("La gravedad vuelve a su sitio", at: boardCenter, size: 18,
                     color: gemColor(4))
        applyGravity(effectiveGravity)
    }

    func enemyAttack() {
        guard let spec = levelSpec, state == .playing, !busy else { return }
        busy = true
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
            self.showPlayerDamage(hit, at: self.scenePosition(of: self.playerHPBG))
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
            floatingText("¡Raíces! Vira el teléfono para soltarlas",
                         at: boardCenter, size: 19, color: gemColor(2))
        } else {
            floatingText("¡Raíces!", at: boardCenter, size: 19, color: gemColor(2))
        }
    }

    // MARK: - Poderes (dos, simples)

    /// Dorado: el Corazón. 42 que atraviesan el cristal, rompe todas las
    /// rocas y suelta todas las raíces. Lo que la limpieza deje en match se
    /// cobra normal: no es Golpe de Gravedad, que nadie viró nada.
    func useHeartPower() {
        guard state == .playing, !busy, inCombat,
              let dealt = combat?.useHeart() else {
            if inCombat { SoundEngine.shared.play("denied", volume: 0.6) }
            return
        }
        busy = true
        SoundEngine.shared.play("special")
        SoundEngine.shared.play("hit")
        haptic(.heavy)
        let enemyPoint = scenePosition(of: enemyPortrait)
        sparks(at: enemyPoint, count: 18)
        floatingText("-\(dealt)", at: enemyPoint, size: 36, color: gold)
        reactToHit(strength: 1.6)
        shakeBoard(strength: 0.7)
        for entry in board.breakAllRocks() {
            sparks(at: cellCenter(entry.pos), count: 9)
            nodesByID[entry.gem.id]?.removeFromParent()
            nodesByID[entry.gem.id] = nil
        }
        board.releaseAllRoots()
        refreshRootOverlays()
        updateHUD()
        let moved = board.settle(gravity)
        glow(moved)
        syncGemNodes(duration: 0.24, stagger: true, landing: true) { [weak self] in
            guard let self = self else { return }
            self.resolveMatches(chain: 1, cause: .power) { [weak self] _ in
                self?.finishAction()
            }
        }
    }

    /// Violeta: Gravedad Cargada. +10 de escudo ya, y el próximo Golpe de
    /// Gravedad que cobre algo pega doble. Girar sin cobrar no la gasta.
    func useGravityPower() {
        guard state == .playing, !busy, inCombat else { return }
        guard combat?.useGravityPower() == true else {
            SoundEngine.shared.play("denied", volume: 0.6)
            return
        }
        SoundEngine.shared.play("special")
        haptic(.medium)
        floatingText("¡Gravedad cargada! Vira y pega x2", at: boardCenter,
                     size: 19, color: gemColor(4))
        updateHUD()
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

    func showPlayerDamage(_ hit: (absorbed: Int, hpLost: Int)?, at point: CGPoint) {
        guard let hit = hit else { return }
        if hit.hpLost > 0 {
            floatingText("-\(hit.hpLost) vida", at: point, size: 24,
                         color: UIColor(red: 0.95, green: 0.35, blue: 0.30, alpha: 1))
        }
        if hit.absorbed > 0 {
            floatingText("🛡 -\(hit.absorbed)",
                         at: offsetPoint(point, up: hit.hpLost > 0 ? 30 : 0),
                         size: 19, color: gemColor(1))
        }
    }

    func showCombatEffects(_ done: AppliedEffects, chain: Int,
                           cause: ResolveCause, at center: CGPoint) {
        let golpe = cause == .gravityTurn
        if golpe {
            gravityHitImpact(chain: chain)   // flash del suelo + sacudida + háptico
        }
        if golpe && chain == 1 {
            SoundEngine.shared.play("special")
            floatingText("¡GOLPE DE GRAVEDAD!", at: offsetPoint(boardCenter, up: 34),
                         size: 25, color: gemColor(4))
        }
        if chain >= 2 {
            floatingText("¡CADENA x\(chain)!", at: center,
                         size: min(40, 26 + CGFloat(chain) * 3),
                         color: chain >= 3 ? gemColor(4) : gold)
        }
        if done.damageDealt > 0 {
            SoundEngine.shared.play("hit", volume: golpe ? 1.0 : 0.8)
            reactToHit(strength: golpe ? 1.4 : 0.8 + CGFloat(chain - 1) * 0.25)
            let p = scenePosition(of: enemyPortrait)
            sparks(at: p, count: golpe ? 14 : 8)
            floatingText("-\(done.damageDealt)", at: p, size: golpe ? 36 : 25,
                         color: golpe ? gemColor(4)
                             : UIColor(red: 0.97, green: 0.45, blue: 0.30, alpha: 1))
        }
        var lift: CGFloat = 26
        let me = scenePosition(of: playerHPBG)
        if done.shieldGained > 0 {
            SoundEngine.shared.play("shield", volume: 0.7)
            floatingText("🛡 +\(done.shieldGained)", at: offsetPoint(me, up: lift),
                         size: 19, color: gemColor(1))
            lift += 26
        }
        if done.healed > 0 {
            SoundEngine.shared.play("heal", volume: 0.7)
            floatingText("♥ +\(done.healed)", at: offsetPoint(me, up: lift),
                         size: 19, color: gemColor(2))
        }
        var small: [String] = []
        if done.heartChargeGained > 0 { small.append("corazón +\(done.heartChargeGained)") }
        if done.gravityChargeGained > 0 { small.append("gravedad +\(done.gravityChargeGained)") }
        if !small.isEmpty && chain < 2 {
            floatingText(small.joined(separator: " · "), at: offsetPoint(center, up: -6),
                         size: 15, color: ink)
        }
    }

    // MARK: - Fin del combate

    /// Victoria manda si todo cae a la vez: si la cascada que te dejó a
    /// cero también liberó al animal, lo liberaste. Amable a propósito.
    @discardableResult
    func checkCombatEnd() -> Bool {
        guard inCombat, state == .playing, let c = combat, let spec = levelSpec
        else { return false }
        if c.enemyLiberated {
            state = .combatEnd
            busy = false
            pendingGravity = nil
            let isNew = progress.liberate(spec.number)
            UserDefaults.standard.set(Array(progress.liberated).sorted(),
                                      forKey: "borikenLiberados")
            SoundEngine.shared.play("victory")
            SoundEngine.shared.play("coqui", volume: 0.7)
            haptic(.heavy)
            sparks(at: scenePosition(of: enemyPortrait), count: 22)
            sparks(at: boardCenter, count: 16)
            run(SKAction.sequence([SKAction.wait(forDuration: 0.80), SKAction.run { [weak self] in
                guard let self = self, self.state == .combatEnd else { return }
                self.showCombatVictory(spec, newFragment: isNew)
            }]))
            return true
        }
        if c.playerDown {
            state = .combatEnd
            busy = false
            pendingGravity = nil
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
