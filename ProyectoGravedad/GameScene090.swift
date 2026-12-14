import SpriteKit
import UIKit

// Borikén «Caona despierta» 0.9.2: Parte 2 (supers desde el
// portrait y amuletos) y Parte 3 (Diario/Journal, pantalla del
// cemí, tutorial en los primeros 3 nodos Normal y trucos de
// Sombras) VIVAS; ver Parte090 en CombatLogic.swift. La lógica
// pura vive en CombatLogic.swift.

extension GameScene {

    // MARK: - Anillos de carga y supers (0.9.5)

    /// Arco de un anillo de carga: empieza arriba y gira en el
    /// sentido del reloj. Fracción 0 = sin arco; 1 = círculo.
    func ringPath(radius: CGFloat, fraction: CGFloat) -> CGPath? {
        let f = max(0, min(1, fraction))
        if f <= 0.002 { return nil }
        if f >= 0.998 {
            return CGPath(ellipseIn: CGRect(x: -radius, y: -radius,
                                            width: radius * 2,
                                            height: radius * 2),
                          transform: nil)
        }
        let arco = CGMutablePath()
        arco.addArc(center: .zero, radius: radius,
                    startAngle: .pi / 2,
                    endAngle: .pi / 2 - f * 2 * .pi,
                    clockwise: true)
        return arco
    }

    func buildSuperBar() {
        // 0.9.5: la barra ancha se jubila; el anillo redondo
        // alrededor del retrato de Caona ES la barra. La píldora
        // queda oculta y fuera del árbol visible.
        superBar.isHidden = true
        superGlow.fillColor = gemColor(1).withAlphaComponent(0.30)
        superGlow.strokeColor = .clear
        superGlow.blendMode = .add
        superGlow.alpha = 0
        superGlow.zPosition = -3
        caonaWrap.addChild(superGlow)
        for nodo in [caonaRingTrack, caonaRingArc, caonaRingHalf] {
            nodo.fillColor = .clear
            nodo.lineCap = .round
            caonaWrap.addChild(nodo)
        }
        caonaRingTrack.strokeColor = UIColor.black.withAlphaComponent(0.65)
        caonaRingTrack.lineWidth = 5
        caonaRingTrack.zPosition = 3
        caonaRingArc.strokeColor = gemColor(1)
        caonaRingArc.lineWidth = 4
        caonaRingArc.zPosition = 4
        // Marca de mitad abajo: ahí se abre El Tiempo Quieto.
        caonaRingHalf.strokeColor = UIColor.white.withAlphaComponent(0.85)
        caonaRingHalf.lineWidth = 2.5
        caonaRingHalf.zPosition = 5
        layoutCaonaRing(portraitSide: 31)
    }

    /// 0.9.6: anillo redondo de progreso FUERA del frame Ceiba,
    /// visible y centrado en Caona, sin tapar el frame ni los
    /// corazones/pausa (vive dentro de su hueco).
    func layoutCaonaRing(portraitSide lado: CGFloat) {
        // 0.9.6 giro: mismo lado = mismos paths, no se rehacen.
        if lado == lastCaonaRingSide { refreshSuperBar(); return }
        lastCaonaRingSide = lado
        caonaRingRadius = CGFloat(CeibaFrame096.ringRadius(
            portraitSide: Double(lado)))
        let r = caonaRingRadius
        caonaRingTrack.path = CGPath(
            ellipseIn: CGRect(x: -r, y: -r, width: r * 2, height: r * 2),
            transform: nil)
        let marca = CGMutablePath()
        marca.move(to: CGPoint(x: 0, y: -r - 3))
        marca.addLine(to: CGPoint(x: 0, y: -r + 3))
        caonaRingHalf.path = marca
        superGlow.path = CGPath(
            ellipseIn: CGRect(x: -(r + 7), y: -(r + 7),
                              width: (r + 7) * 2, height: (r + 7) * 2),
            transform: nil)
        refreshSuperBar()
    }

    // MARK: - Kukú (0.9.5: vuela solo)

    func buildKuku() {
        kukuWrap.zPosition = 3
        kukuWrap.isHidden = true
        kukuGlow.fillColor = gemColor(2).withAlphaComponent(0.30)
        kukuGlow.strokeColor = .clear
        kukuGlow.blendMode = .add
        kukuGlow.alpha = 0
        kukuGlow.zPosition = -3
        kukuWrap.addChild(kukuGlow)
        // 0.9.6: Kukú dentro de su frame Ceiba (el de la
        // izquierda, con coquí), centro transparente sobre el
        // portrait y bajo el anillo de progreso.
        setSpriteImage(kukuMarcoNode, "marco-ceiba-kuku",
                       fallback: piedra)
        kukuMarcoNode.zPosition = 2
        kukuWrap.addChild(kukuMarcoNode)
        setSpriteImage(kukuSprite, "diario-kuku", fallback: gemColor(2))
        kukuCrop.addChild(kukuSprite)
        kukuWrap.addChild(kukuCrop)
        kukuBar.isHidden = true   // 0.9.5: manda el anillo
        for nodo in [kukuRingTrack, kukuRingArc] {
            nodo.fillColor = .clear
            nodo.lineCap = .round
            kukuWrap.addChild(nodo)
        }
        kukuRingTrack.strokeColor = UIColor.black.withAlphaComponent(0.65)
        kukuRingTrack.lineWidth = 4.5
        kukuRingTrack.zPosition = 3
        kukuRingArc.strokeColor = gemColor(2)
        kukuRingArc.lineWidth = 3.6
        kukuRingArc.zPosition = 4
        setKukuPortraitSize(25)
        combatNode.addChild(kukuWrap)
    }

    /// 0.9.6: Kukú dentro de su frame Ceiba, como Caona: el
    /// portrait mide `lado` (la abertura), el frame
    /// `lado / 0,61` centrado en el mismo punto y el anillo
    /// redondo de progreso fuera del frame, visible.
    func setKukuPortraitSize(_ lado: CGFloat) {
        // 0.9.6 giro: mismo lado = no se crea otra máscara ni
        // se rehacen los paths del anillo en cada virada.
        if lado == lastKukuPortraitSide { refreshKuku(); return }
        lastKukuPortraitSide = lado
        kukuSprite.size = CGSize(width: lado * 1.45,
                                 height: lado * 1.45)
        let mascara = SKShapeNode(circleOfRadius: lado / 2)
        mascara.fillColor = .white
        mascara.strokeColor = .clear
        kukuCrop.maskNode = mascara
        let frame = CGFloat(CeibaFrame096.frameSide(
            portraitSide: Double(lado)))
        kukuMarcoNode.size = CGSize(width: frame, height: frame)
        kukuMarcoNode.position = .zero
        kukuRingRadius = CGFloat(CeibaFrame096.ringRadius(
            portraitSide: Double(lado)))
        let r = kukuRingRadius
        kukuRingTrack.path = CGPath(
            ellipseIn: CGRect(x: -r, y: -r, width: r * 2, height: r * 2),
            transform: nil)
        kukuGlow.path = CGPath(
            ellipseIn: CGRect(x: -(r + 6), y: -(r + 6),
                              width: (r + 6) * 2, height: (r + 6) * 2),
            transform: nil)
        refreshKuku()
    }

    func refreshKuku() {
        guard let c = combat, !caonaWrap.isHidden else {
            kukuWrap.isHidden = true
            return
        }
        kukuWrap.isHidden = false
        // 0.9.6: arco solo si cambió carga o radio.
        if c.kukuCharge != shownKukuCharge
            || kukuRingRadius != shownKukuRingRadius {
            shownKukuCharge = c.kukuCharge
            shownKukuRingRadius = kukuRingRadius
            let f = CGFloat(c.kukuCharge)
                / CGFloat(KukuBalance.maxCharge)
            kukuRingArc.path = ringPath(radius: kukuRingRadius,
                                        fraction: f)
        }
        kukuRingArc.strokeColor = c.kukuReady ? gold : gemColor(2)
        if c.kukuReady {
            if kukuGlow.action(forKey: "kukuPulsa") == nil {
                kukuGlow.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.fadeAlpha(to: 0.55, duration: 0.3),
                    SKAction.fadeAlpha(to: 0.20, duration: 0.3),
                ])), withKey: "kukuPulsa")
            }
        } else {
            kukuGlow.removeAction(forKey: "kukuPulsa")
            kukuGlow.alpha = 0
        }
    }

    /// 0.9.5: Kukú vuela SOLO al llenarse su anillo. Recorre en
    /// línea recta la fila completa más llena cantando «co-quí»;
    /// las gemas de la fila rompen como match (daño por color y
    /// cargas de Corazón/multiplicador/anillo de Caona, y las
    /// verdes/azules vuelven a cargar a Kukú). Después asienta,
    /// resuelve la cascada que deje y sigue el bucle de
    /// automáticos (Corazón/Kukú) hasta que ninguno dé.
    func volarKuku(completion: @escaping () -> Void) {
        guard state == .playing, var c = combat, c.spendKuku() else {
            completion()
            return
        }
        combat = c
        tutorialEvent("kuku")
        let partida = partidaID
        let vuelo = board.kukuRowStep(gravity: gravity)
        let step = vuelo.step
        let fx = MatchEffects.compute(
            step: step, chain: 1, gravityHit: false,
            abilityGainPercent: combat?.abilityGainPercent ?? 100)
        guard let done = combat?.apply(fx) else {
            completion()
            return
        }
        refreshKuku()
        SoundEngine.shared.play("coqui", volume: 0.9)
        haptic(.medium)
        let y = cellCenter(Pos(x: 0, y: vuelo.row)).y
        let desde = CGPoint(x: boardCenter.x - cell * 3.6, y: y)
        let hasta = CGPoint(x: boardCenter.x + cell * 3.6, y: y)
        floatingText(tx(.kukuSong),
                     at: CGPoint(x: boardCenter.x, y: y + cell * 0.75),
                     size: 20, color: gold)
        // Estela suave tras Kukú: 6 orbes con tope, sin tapar.
        for i in 0..<6 {
            let orbe = SKShapeNode(circleOfRadius: 7 - CGFloat(i))
            orbe.fillColor = gemColor(i % 2 == 0 ? 2 : 1)
                .withAlphaComponent(0.35)
            orbe.strokeColor = .clear
            orbe.blendMode = .add
            orbe.position = desde
            orbe.zPosition = 15
            effectsLayer.addChild(orbe)
            orbe.run(SKAction.sequence([
                SKAction.wait(forDuration: Double(i) * 0.045),
                SKAction.group([
                    SKAction.move(to: hasta,
                                  duration: KukuBalance.flightSeconds),
                    SKAction.fadeOut(withDuration: KukuBalance.flightSeconds),
                ]),
                SKAction.removeFromParent(),
            ]))
        }
        let kuku = safeSprite("kuku-salta", fallback: gemColor(2))
        kuku.size = CGSize(width: 58, height: 48)
        kuku.position = desde
        kuku.zPosition = 16
        effectsLayer.addChild(kuku)
        let cruza = SKAction.move(to: hasta,
                                  duration: KukuBalance.flightSeconds)
        cruza.timingMode = .easeInEaseOut
        kuku.run(SKAction.sequence([
            SKAction.group([cruza,
                            SKAction.sequence([
                                SKAction.scale(to: 1.12, duration: 0.18),
                                SKAction.scale(to: 1.0, duration: 0.37),
                            ])]),
            SKAction.removeFromParent(),
        ]))
        // Las gemas de la fila estallan a su paso, de izquierda
        // a derecha, y la luz cobra como en un match.
        for cobrada in step.cleared {
            let cc = cellCenter(cobrada.pos)
            sparks(at: cc, count: 6, color: gemColor(cobrada.gem.type))
            if let node = nodesByID[cobrada.gem.id] {
                node.removeAllActions()
                node.zPosition = 4
                node.color = .white
                node.colorBlendFactor = 0.75
                node.run(SKAction.group([
                    SKAction.scale(to: 1.4, duration: 0.2),
                    SKAction.fadeOut(withDuration: 0.2),
                ]))
            }
        }
        if step.cemiCleared > 0 {
            SoundEngine.shared.play("special")
            floatingText(tx(.cemiHit), at: boardCenter, size: 26, color: gold)
        }
        if step.sunCleared > 0 {
            SoundEngine.shared.play("special")
            floatingText(tx(.sunHit), at: boardCenter, size: 26, color: gold)
            trickTimer = 0
            darknessNode?.removeAction(forKey: "oscuridad")
            darknessNode?.isHidden = true
            darknessNode?.alpha = 0
        }
        let vueloLuz = lanzarLuz(step: step, done: done, chain: 1,
                                 golpe: false)
        programar(max(KukuBalance.flightSeconds, vueloLuz) + 0.05) {
            [weak self] in
            guard let self = self, self.partidaID == partida else {
                completion()
                return
            }
            self.syncShownCombat()
            self.updateCombatHUD()
            for cobrada in step.cleared {
                self.nodesByID[cobrada.gem.id]?.removeFromParent()
                self.nodesByID[cobrada.gem.id] = nil
            }
            for roca in step.rocksBroken {
                self.nodesByID[roca.gem.id]?.removeFromParent()
                self.nodesByID[roca.gem.id] = nil
            }
            if !step.rocksBroken.isEmpty {
                SoundEngine.shared.play("rock")
            }
            self.board.applyMatchStep(step)
            _ = self.board.releaseMudAdjacent(to: step.clearedPositions)
            self.refreshRootOverlays()
            self.refreshMudOverlays()
            let moved = self.board.settle(self.gravity)
            self.glow(moved)
            self.syncGemNodes(duration: 0.20, stagger: true,
                              landing: true) { [weak self] in
                guard let self = self else { return }
                self.resolveMatches(chain: 1, cause: .power) {
                    [weak self] _ in
                    guard let self = self else { return }
                    self.syncShownCombat()
                    self.updateCombatHUD()
                    self.dispararAutomaticos(completion: completion)
                }
            }
        }
    }

    /// Bucle de automáticos al cerrar una cascada: Kukú primero
    /// (su fila puede cargar el Corazón), luego Corazones; cada
    /// uno vuelve aquí, así que una recarga durante el vuelo o
    /// la cascada se gasta sola. Termina porque cada gasto
    /// consume carga y las gemas del tablero son finitas.
    func dispararAutomaticos(completion: @escaping () -> Void) {
        if state == .playing, combat?.kukuReady == true {
            volarKuku(completion: completion)
        } else {
            dispararCorazones(completion: completion)
        }
    }

    func refreshSuperBar() {
        guard Parte090.supersEnabled, let c = combat else {
            superBar.isHidden = true
            superGlow.isHidden = true
            caonaRingTrack.isHidden = true
            caonaRingArc.isHidden = true
            caonaRingHalf.isHidden = true
            return
        }
        superBar.isHidden = true
        superGlow.isHidden = false
        caonaRingTrack.isHidden = false
        caonaRingArc.isHidden = false
        caonaRingHalf.isHidden = false
        // 0.9.6: arco solo si cambió carga o radio.
        if c.abilityCharge != shownSuperCharge
            || caonaRingRadius != shownSuperRingRadius {
            shownSuperCharge = c.abilityCharge
            shownSuperRingRadius = caonaRingRadius
            let f = CGFloat(c.abilityCharge)
                / CGFloat(SuperBalance.maxCharge)
            caonaRingArc.path = ringPath(radius: caonaRingRadius,
                                         fraction: f)
        }
        // 0.9.5: azul = Tiempo Quieto (mitad), violeta =
        // Cuatro Cielos (lleno); antes de la mitad, azul tenue.
        let color = c.canFourSkies
            ? UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1)
            : gemColor(1)
        caonaRingArc.strokeColor = color
        superGlow.fillColor = color.withAlphaComponent(0.32)
        if c.superReady {
            if superGlow.action(forKey: "superPulsa") == nil {
                superGlow.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.fadeAlpha(to: 0.50, duration: 0.45),
                    SKAction.fadeAlpha(to: 0.18, duration: 0.45),
                ])), withKey: "superPulsa")
            }
        } else {
            superGlow.removeAction(forKey: "superPulsa")
            superGlow.alpha = 0
        }
        if c.canFourSkies, tutorialCurrent == "superHalf" {
            completeTutorialStep()
        }
    }

    /// Hit cómodo del portrait de Caona en coordenadas de escena.
    func caonaPortraitHit(_ point: CGPoint) -> Bool {
        guard Parte090.supersEnabled,
              state == .playing, !caonaWrap.isHidden else {
            return false
        }
        let centro = scenePosition(of: caonaWrap)
        // 0.9.7: hit sobre TODO el frame Ceiba + anillo, no solo
        // el portrait interior (31 pt): mantener no fallaba por
        // puntería. Mínimo 88, sin robar el tablero.
        let lado = max(CGFloat(SuperBarLayout090.portraitHitMin),
                       caonaMarcoNode.size.width + 36)
        return abs(point.x - centro.x) <= lado / 2
            && abs(point.y - centro.y) <= lado / 2
    }

    func portraitTouchBegan() {
        guard Parte090.supersEnabled else { return }
        portraitTouchActive = true
        portraitHoldFired = false
        portraitTouchStart = ProcessInfo.processInfo.systemUptime
    }

    func portraitTouchEnded() {
        guard Parte090.supersEnabled, portraitTouchActive else { return }
        // 0.9.7: respaldo al soltar — si el dedo aguantó el
        // tiempo del hold aunque update no lo hubiera cobrado
        // (foto de William: no dejaba usar Cuatro Cielos), se
        // cobra aquí antes de tratarlo como toque corto.
        checkPortraitHold()
        portraitTouchActive = false
        if portraitHoldFired { return }
        guard var c = combat else { return }
        switch SuperBalance.spendKind(charge: c.abilityCharge, held: false) {
        case "freeze":
            if c.spendFreeze() {
                // 0.9.6 dev barras llenas: tras Tiempo Quieto la
                // barra vuelve a llena (probar Cuatro Cielos).
                if let carga = DeveloperFullBars096.chargeAfterSpend(
                    spent: "freeze", enabled: devFullBars) {
                    c.abilityCharge = carga
                }
                combat = c
                activateFreeze()
            }
        default:
            if c.canFourSkies {
                // 0.9.7: texto corto CENTRADO en la pantalla, sobre
                // la tarjeta de Caona, legible y sin cortarse en
                // ningún borde (antes centrado en el portrait, a
                // la izquierda, se salía por la izquierda).
                var punto = offsetPoint(scenePosition(of: caonaWrap), up: 48)
                if gravity.isVertical { punto.x = boardCenter.x }
                else { punto.y = boardCenter.y }
                floatingText(tx(.superHoldHint), at: punto,
                             size: 17, color: gold)
            }
        }
        refreshSuperBar()
    }

    func checkPortraitHold() {
        guard Parte090.supersEnabled,
              portraitTouchActive, !portraitHoldFired,
              ProcessInfo.processInfo.systemUptime - portraitTouchStart
                >= SuperBalance.holdSeconds,
              var c = combat, c.canFourSkies else { return }
        portraitHoldFired = true
        guard c.spendFourSkies() else { return }
        // 0.9.6 dev barras llenas: tras Cuatro Cielos la barra
        // queda a mitad (probar El Tiempo Quieto con un toque).
        if let carga = DeveloperFullBars096.chargeAfterSpend(
            spent: "fourSkies", enabled: devFullBars) {
            c.abilityCharge = carga
        }
        combat = c
        refreshSuperBar()
        if busy {
            pendingFourSkies = true
        } else {
            startFourSkies()
        }
    }

    /// 0.9.5, EFECTOS MAJESTUOSOS sin tapar el tablero: marcos
    /// de luz alrededor del panel (solo el filo), partículas con
    /// tope fijo y blend aditivo. Nada por frame: todo SKAction.
    func boardFramePath(inset: CGFloat) -> CGPath {
        let w = cell * CGFloat(Board.cols) + 28 + inset * 2
        let h = cell * CGFloat(Board.rows) + 28 + inset * 2
        return CGPath(roundedRect: CGRect(x: -w / 2, y: -h / 2,
                                          width: w, height: h),
                      cornerWidth: 22, cornerHeight: 22, transform: nil)
    }

    func activateFreeze() {
        guard Parte090.supersEnabled else { return }
        freezeTimer = SuperBalance.freezeSeconds(difficulty: combatDifficulty)
        // Sonido existente en capas: campana de especial + giro
        // suave, como hielo que se asienta.
        SoundEngine.shared.play("special", volume: 0.85)
        SoundEngine.shared.play("shield", volume: 0.5)
        haptic(.heavy)
        setCaonaMood(.celebra)
        let hielo = UIColor(red: 0.45, green: 0.80, blue: 1.0, alpha: 1)
        floatingText(tx(.superFreeze), at: boardCenter, size: 27, color: hielo)
        // Grupo del Tiempo Quieto: velo azul hielo muy tenue,
        // anillo de luz detenida alrededor del panel y 24 motas
        // suspendidas en el borde que apenas respiran (la luz se
        // paró). Se va entero al acabar el freeze.
        childNode(withName: "tiempoQuieto")?.removeFromParent()
        let grupo = SKNode()
        grupo.name = "tiempoQuieto"
        grupo.position = boardCenter
        grupo.zPosition = 14
        addChild(grupo)
        let velo = SKShapeNode(rectOf: CGSize(width: 1600, height: 1600))
        velo.fillColor = hielo.withAlphaComponent(0.07)
        velo.strokeColor = .clear
        velo.blendMode = .add
        grupo.addChild(velo)
        for (inset, alfa, grosor) in [(CGFloat(6), CGFloat(0.85), CGFloat(3)),
                                      (CGFloat(14), CGFloat(0.35), CGFloat(7))] {
            let anillo = SKShapeNode(path: boardFramePath(inset: inset))
            anillo.fillColor = .clear
            anillo.strokeColor = hielo.withAlphaComponent(alfa)
            anillo.lineWidth = grosor
            anillo.blendMode = .add
            grupo.addChild(anillo)
            anillo.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.fadeAlpha(to: 0.55, duration: 1.1),
                SKAction.fadeAlpha(to: 1.0, duration: 1.1),
            ])))
        }
        let semiW = cell * CGFloat(Board.cols) / 2 + 20
        let semiH = cell * CGFloat(Board.rows) / 2 + 20
        for i in 0..<24 {
            let t = CGFloat(i) / 24 * 2 * .pi
            let mota = SKShapeNode(circleOfRadius: i % 3 == 0 ? 3.2 : 2.0)
            mota.fillColor = (i % 4 == 0 ? UIColor.white : hielo)
                .withAlphaComponent(0.8)
            mota.strokeColor = .clear
            mota.blendMode = .add
            mota.position = CGPoint(x: cos(t) * semiW, y: sin(t) * semiH)
            grupo.addChild(mota)
            // Suspendida: sube y baja 3 pt muy despacio.
            mota.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.moveBy(x: 0, y: 3, duration: 1.6),
                SKAction.moveBy(x: 0, y: -3, duration: 1.6),
            ])))
        }
        grupo.alpha = 0
        grupo.run(SKAction.sequence([
            SKAction.fadeIn(withDuration: 0.35),
            SKAction.wait(forDuration: max(0.5, freezeTimer - 0.95)),
            SKAction.fadeOut(withDuration: 0.6),
            SKAction.removeFromParent(),
        ]))
        tutorialEvent("superHalf")
    }

    func startFourSkies() {
        guard Parte090.supersEnabled,
              state == .playing else { return }
        fourSkiesActive = true
        fourSkiesTurnsLeft = SuperBalance.fourSkiesTurns
        SoundEngine.shared.play("special")
        SoundEngine.shared.play("rotate", volume: 0.8)
        haptic(.heavy)
        setCaonaMood(.celebra)
        let violeta = UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1)
        floatingText(tx(.superFourSkies), at: boardCenter, size: 27,
                     color: violeta)
        // Remolino violeta: anillo de viento alrededor del panel
        // con 16 ráfagas tangenciales que giran (una por cada
        // dirección y sus intermedias) y 4 flechas de viento en
        // los 4 lados. Solo el filo: el tablero se sigue viendo.
        childNode(withName: "cuatroCielos")?.removeFromParent()
        let grupo = SKNode()
        grupo.name = "cuatroCielos"
        grupo.position = boardCenter
        grupo.zPosition = 14
        addChild(grupo)
        let anillo = SKShapeNode(path: boardFramePath(inset: 8))
        anillo.fillColor = .clear
        anillo.strokeColor = violeta.withAlphaComponent(0.55)
        anillo.lineWidth = 5
        anillo.blendMode = .add
        grupo.addChild(anillo)
        let remolino = SKNode()
        grupo.addChild(remolino)
        let semiW = cell * CGFloat(Board.cols) / 2 + 26
        let semiH = cell * CGFloat(Board.rows) / 2 + 26
        for i in 0..<16 {
            let t = CGFloat(i) / 16 * 2 * .pi
            let rafaga = SKShapeNode(
                rectOf: CGSize(width: 34, height: 4), cornerRadius: 2)
            rafaga.fillColor = (i % 4 == 0 ? UIColor.white : violeta)
                .withAlphaComponent(0.75)
            rafaga.strokeColor = .clear
            rafaga.blendMode = .add
            rafaga.position = CGPoint(x: cos(t) * semiW, y: sin(t) * semiH)
            rafaga.zRotation = t + .pi / 2   // tangencial: viento
            remolino.addChild(rafaga)
        }
        remolino.run(SKAction.repeatForever(
            SKAction.rotate(byAngle: .pi / 2, duration: 0.95)))
        grupo.alpha = 0
        grupo.run(SKAction.sequence([
            SKAction.fadeIn(withDuration: 0.3),
            SKAction.wait(forDuration: 3.4),
            SKAction.fadeOut(withDuration: 0.6),
            SKAction.removeFromParent(),
        ]))
        tutorialEvent("superFull")
        fourSkiesNextTurn()
    }

    func fourSkiesNextTurn() {
        guard fourSkiesActive, state == .playing else {
            fourSkiesActive = false
            return
        }
        if fourSkiesTurnsLeft <= 0 {
            fourSkiesActive = false
            // La gravedad final es la de partida: el sensor manda otra vez.
            syncGravityWithSensor(atStart: false)
            return
        }
        fourSkiesTurnsLeft -= 1
        // 1.0.0 ULTIMATE: match automático + daño extra por giro.
        if inCombat, var c = combat {
            _ = c.hurtEnemy(15, kind: .heart); combat = c; syncShownCombat()
        }
        outer: for y in 0..<Board.rows {
            for x in 0..<Board.cols {
                let a = Pos(x: x, y: y)
                for b in [Pos(x: x + 1, y: y), Pos(x: x, y: y + 1)] {
                    guard board.canSwap(a, b, gravity: gravity) else { continue }
                    var copia = board; copia.swap(a, b)
                    if !copia.findMatches().isEmpty {
                        attemptSwap(from: a, to: b); break outer
                    }
                }
            }
        }
        let siguiente = gravity.rotated(by: 1)
        run(SKAction.sequence([
            SKAction.wait(forDuration: 0.25),
            SKAction.run { [weak self] in
                guard let self = self, self.fourSkiesActive else { return }
                self.applyGravity(siguiente)
            },
        ]))
    }

    /// Al cerrar cada acción: Cuatro Cielos sigue virando sola y el
    /// gasto encolado durante una cascada se cobra ahora.
    func afterFinishAction090() {
        guard Parte090.supersEnabled else { return }
        if pendingFourSkies, !busy, state == .playing {
            pendingFourSkies = false
            startFourSkies()
            return
        }
        if fourSkiesActive, !busy, state == .playing {
            run(SKAction.sequence([
                SKAction.wait(forDuration: SuperBalance.fourSkiesIntervalSeconds - 0.25),
                SKAction.run { [weak self] in self?.fourSkiesNextTurn() },
            ]))
        }
    }

    // MARK: - Amuletos

    func loadAmulet() {
        // Nueva previa, nueva selección única; el sello de la
        // pelea anterior no se arrastra.
        fightAmulet = nil
        guard Parte090.amuletsEnabled else {
            selectedAmulet = nil
            return
        }
        let raw = UserDefaults.standard.string(forKey: GameKeys.amulet)
        // 0.9.3: el amuleto guardado "shield" pasa a corazón.
        selectedAmulet = raw == "shield" ? .heart
            : raw.flatMap { Amulet(rawValue: $0) }
        if let a = selectedAmulet,
           !a.unlocked(animalsFreed: visibleProgress.liberated.count) {
            selectedAmulet = nil
        }
    }

    func amuletName(_ amulet: Amulet) -> String {
        switch amulet {
        case .heart: return tx(.amuletHeart)
        case .ability: return tx(.amuletAbility)
        case .slowLines: return tx(.amuletSlow)
        case .kuku: return t100("Kukú listo","Kukú ready")
        case .corazon: return t100("Corazón +5","Heart +5")
        }
    }

    /// Fila de amuletos en la previa: piedra centrada, bloqueado
    /// oscuro sin candado, escogido con filo dorado vivo. El
    /// título centrado dice claro el límite: solo 1 por pelea.
    func addAmuletRow(to node: SKNode) {
        guard Parte090.amuletsEnabled else { return }
        let titulo = makeLabel(selectedAmulet == nil ? tx(.amuletNone) : tx(.amuletTitle), size: 15,
                               color: gold, heavy: false)
        titulo.position = CGPoint(x: 0, y: CGFloat(AmuletLayout090.titleY))
        node.addChild(titulo)
        for (i, amulet) in Amulet.allCases.enumerated() {
            let abierto = amulet.unlocked(
                animalsFreed: visibleProgress.liberated.count)
            let escogido = selectedAmulet == amulet
            let chip = makeButton(
                name: "btnAmulet\(amulet.rawValue)",
                text: amuletName(amulet),
                width: CGFloat(AmuletLayout090.chipWidth),
                height: CGFloat(AmuletLayout090.chipHeight),
                fontSize: 13, active: escogido, forceDrawnSlab: true,
                smallText: true)
            if amulet == .heart,
               let inner = chip.childNode(withName: "btnInner") {
                // Icono corazón centrado sobre el texto centrado.
                if let label = inner.childNode(withName: "btnLabel") {
                    label.position = CGPoint(x: 0, y: -10)
                }
                let icono = safeSprite("corazon-rojo", fallback: gemColor(0))
                icono.size = CGSize(width: 15, height: 15)
                icono.position = CGPoint(x: 0, y: 10)
                icono.zPosition = 2
                inner.addChild(icono)
            }
            let pos = AmuletLayout090.chipPosition(index: i)
            chip.position = CGPoint(x: CGFloat(pos.x), y: CGFloat(pos.y))
            // Solo 1 amuleto y solo alumbra el seleccionado;
            // el resto legible pero apagado, bloqueado oscuro.
            chip.alpha = escogido ? 1
                : CGFloat(abierto ? AmuletLayout090.unselectedAlpha
                                  : AmuletLayout090.lockedAlpha)
            node.addChild(chip)
        }
        // 0.9.4: sin texto inferior de amuletos bloqueados.
    }

    func handleAmuletButton(_ name: String) -> Bool {
        guard Parte090.amuletsEnabled,
              name.hasPrefix("btnAmulet") else { return false }
        // 0.9.6: selección única SOLO en la previa. A mitad de
        // pelea no se cambia el amuleto sellado.
        guard state == .intro else { return true }
        let raw = String(name.dropFirst(9))
        guard let amulet = Amulet(rawValue: raw) else { return true }
        if amulet.unlocked(animalsFreed: visibleProgress.liberated.count) {
            playStone()
            // Solo 1: escoger otro sustituye al anterior; tocar
            // el escogido lo quita (ninguno también vale).
            selectedAmulet = selectedAmulet == amulet ? nil : amulet
            if let a = selectedAmulet {
                UserDefaults.standard.set(a.rawValue, forKey: GameKeys.amulet)
            } else {
                UserDefaults.standard.removeObject(forKey: GameKeys.amulet)
            }
            tutorialEvent("amulet")
            if let spec = levelSpec {
                showLevelIntro(spec, hard: combatHard || combatChaos)
            }
        } else {
            SoundEngine.shared.play("locked-stone",
                                    volume: Float(LockedStoneSound.volume))
            haptic(.rigid)
        }
        return true
    }

    func applyAmuletAtFightStart() {
        // 0.9.6: se sella el único amuleto de esta pelea.
        fightAmulet = Parte090.amuletsEnabled ? selectedAmulet : nil
        guard Parte090.amuletsEnabled, var c = combat else {
            selectedAmulet = nil
            fightAmulet = nil
            return
        }
        c.abilityGainPercent = fightAmulet == .ability
            ? Amulet.abilityGainPercent : 100
        if fightAmulet == .heart {
            c.playerMaxHP = CombatBalance.playerMaxHP + Amulet.startHeart
            c.playerHP = c.playerMaxHP
        }
        if fightAmulet == .kuku { c.kukuCharge = KukuBalance.maxCharge }
        if fightAmulet == .corazon { c.heartCharge += 5 }
        combat = c
        syncShownCombat()
    }

    // MARK: - Truco de Sombras

    func updateShadowTrick(_ dt: TimeInterval) {
        // 0.9.5: en Caos el ataque violeta de la fusión ES el
        // truco; el truco genérico no se suma. En Hard lo
        // prepara la violeta (pulsa el portrait dúo).
        guard Parte090.shadowTricksEnabled, !chaosFusionActive,
              let spec = levelSpec, spec.number > 100,
              let trick = ShadowTrick090.forNode(currentNode()),
              freezeTimer <= 0 else { return }
        shadowTrickTimer += dt
        let intervalo = ShadowTrick090.interval(difficulty: combatDifficulty)
        if !shadowTrickWarned,
           intervalo - shadowTrickTimer <= ShadowTrick090.warningSeconds {
            shadowTrickWarned = true
            SoundEngine.shared.play("warning", volume: 0.55)
            pulsePortrait()   // 0.9.6: un solo portrait dúo
            avisoDelJefe(tx(.shadowTrickWarning), size: 15)
        }
        guard shadowTrickTimer >= intervalo, !busy else { return }
        shadowTrickTimer = 0
        shadowTrickWarned = false
        switch trick {
        case .stealAbility:
            if var c = combat, c.abilityCharge > 0 {
                c.abilityCharge = max(0, c.abilityCharge
                    - ShadowTrick090.stealAbilityAmount)
                combat = c
                syncShownCombat()
                updateCombatHUD()
                floatingText(tx(.shadowSteal), at: boardCenter,
                             size: 18, color: HUDPalette.cristal)
                SoundEngine.shared.play("warning", volume: 0.6)
            }
        case .darkenRow:
            darkenOneRow()
            floatingText(tx(.shadowDarken), at: boardCenter,
                         size: 18, color: HUDPalette.cristal)
        case .dropRock:
            busy = true
            floatingText(tx(.shadowRock), at: boardCenter,
                         size: 18, color: HUDPalette.cristal)
            throwRocks(1)
        }
    }

    func darkenOneRow() {
        darkenRowNode?.removeFromParent()
        let lanes = board.lanes(gravity)
        guard !lanes.isEmpty else { return }
        let lane = lanes[Int.random(in: 0..<lanes.count)]
        guard let first = lane.first, let last = lane.last else { return }
        let a = cellCenter(first), b = cellCenter(last)
        let centro = CGPoint(x: (a.x + b.x) / 2, y: (a.y + b.y) / 2)
        let ancho = gravity.isVertical ? cell : cell * CGFloat(Board.cols)
        let alto = gravity.isVertical ? cell * CGFloat(Board.rows) : cell
        let velo = SKShapeNode(rectOf: CGSize(width: ancho, height: alto),
                               cornerRadius: 8)
        velo.fillColor = UIColor.black.withAlphaComponent(0.62)
        velo.strokeColor = HUDPalette.cristal.withAlphaComponent(0.7)
        velo.lineWidth = 1.5
        velo.position = centro
        velo.zPosition = 9
        addChild(velo)
        darkenRowNode = velo
        velo.run(SKAction.sequence([
            SKAction.wait(forDuration: ShadowTrick090.darkenSeconds),
            SKAction.fadeOut(withDuration: 0.4),
            SKAction.removeFromParent(),
        ]))
    }

    // MARK: - Diario / Journal

    func showJournal() {
        guard Parte090.journalEnabled else { return }
        state = .journal
        journalPage = max(0, min(Journal090.pageCount - 1, journalPage))
        let seccion = Journal090.section(ofPage: journalPage)
        let node = makeContainedMenu(
            panelHeight: CGFloat(JournalLayout090.panelContentHeight))
        let title = makeLabel(tx(.journalTitle),
                              size: CGFloat(JournalLayout090.titleFontSize),
                              color: gold, display: true)
        title.position = CGPoint(x: 0, y: CGFloat(JournalLayout090.titleY))
        node.addChild(title)
        // 0.9.4: categorías como botones de piedra monumental
        // (textura forzada, activa = seleccionada evidente; las
        // demás legibles a 0.88), texto centrado ES/EN, hit box
        // completo. SIN contador #/# (William: innecesario).
        let secciones: [L10nKey] = [.journalHeroes, .journalAnimals,
                                    .journalGems]
        for (i, clave) in secciones.enumerated() {
            let tab = makeButton(
                name: "btnJournalSection\(i)", text: tx(clave),
                width: CGFloat(JournalLayout090.tabWidth),
                height: CGFloat(JournalLayout090.tabHeight),
                fontSize: 12, active: i == seccion,
                forceTexture: true, smallText: true)
            tab.position = CGPoint(
                x: CGFloat(Double(i - 1) * 72),
                y: CGFloat(JournalLayout090.tabY))
            // 0.9.4: seleccionada con brillo dorado claro; las
            // demás piedra oscura legible.
            tab.alpha = i == seccion ? 1 : 0.62
            if i == seccion {
                let brillo = SKShapeNode(
                    rectOf: CGSize(
                        width: CGFloat(JournalLayout090.tabWidth) + 10,
                        height: CGFloat(JournalLayout090.tabHeight) + 10),
                    cornerRadius: 12)
                brillo.fillColor = gold.withAlphaComponent(0.28)
                brillo.strokeColor = gold
                brillo.lineWidth = 2
                brillo.blendMode = .add
                brillo.position = tab.position
                brillo.zPosition = -1
                node.addChild(brillo)
            }
            node.addChild(tab)
        }

        func centrado(_ texto: String, _ y: Double, size: CGFloat = 15,
                      color: UIColor? = nil, display: Bool = false) {
            let l = makeLabel(texto, size: size, color: color,
                              heavy: display, wrapWidth: MenuStyle.contentWidth,
                              display: display)
            l.position = CGPoint(x: 0, y: CGFloat(y))
            node.addChild(l)
        }

        switch seccion {
        case 0:
            let nombre: String
            let info: String
            let imagen: String
            switch journalPage {
            case 0:
                nombre = tx(.journalCaona); info = tx(.journalCaonaInfo)
                imagen = "diario-caona"   // 0.9.7 recorte foto historia
            case 1:
                nombre = tx(.journalKuku); info = tx(.journalKukuInfo)
                imagen = "diario-kuku"
            case 2:
                nombre = tx(.journalQuebrantador)
                info = tx(.journalQuebrantadorInfo)
                imagen = "diario-quebrantador"
            default:
                nombre = tx(.journalSombras); info = tx(.journalSombrasInfo)
                imagen = "diario-sombras"
            }
            if journalPage == 3 {
                // 0.9.7: Sombras recortadas de la foto de la
                // historia (negra + violeta), físicamente
                // iguales a la historia, centradas sin tapar
                // el nombre.
                // 1.0.0: 3 Sombras con frame, centradas.
                for (i, img) in ["sombra-negra","sombra-duo-hard","sombra-fusion-caos"].enumerated() {
                    let x = CGFloat(i - 1) * 82
                    let arte = safeSprite(img, fallback: gemColor(4))
                    arte.size = CGSize(width: 72, height: 72)
                    arte.position = CGPoint(x: x, y: 84)
                    node.addChild(arte)
                    let marco = SKShapeNode(circleOfRadius: 38)
                    marco.fillColor = .clear
                    marco.strokeColor = gold
                    marco.lineWidth = 2.5
                    marco.position = arte.position
                    node.addChild(marco)
                    let lab = makeLabel(["Normal","Hard","Caos"][i], size: 12, color: gold)
                    lab.position = CGPoint(x: x, y: 38)
                    node.addChild(lab)
                }
            } else if journalPage == 0 || journalPage == 1 {
                // 0.9.6: Caona/Kukú majestuosos dentro de su
                // frame Ceiba, centrados y sin cubrir el nombre
                // (frame 85 en y=78: fondo 35, nombre en y=14).
                let lado = CGFloat(
                    CeibaFrame096.journalPortraitSide)
                let grupo = SKNode()
                grupo.position = CGPoint(
                    x: 0, y: CGFloat(JournalLayout090.portraitY))
                if journalPage == 0 || journalPage == 1 {
                    let crop = SKCropNode()
                    let mascara = SKShapeNode(
                        circleOfRadius: lado / 2)
                    mascara.fillColor = .white
                    mascara.strokeColor = .clear
                    crop.maskNode = mascara
                    let arte = safeSprite(imagen,
                                          fallback: gemColor(2))
                    arte.size = CGSize(width: lado * 1.45,
                                       height: lado * 1.45)
                    crop.addChild(arte)
                    grupo.addChild(crop)
                } else {
                    let arte = safeSprite(imagen,
                                          fallback: gemColor(3))
                    arte.size = CGSize(width: lado, height: lado)
                    grupo.addChild(arte)
                }
                let frame = safeSprite(
                    journalPage == 0 ? "marco-ceiba-caona"
                                     : "marco-ceiba-kuku",
                    fallback: piedra)
                let frameSide = CGFloat(CeibaFrame096.frameSide(
                    portraitSide: Double(lado)))
                frame.size = CGSize(width: frameSide,
                                    height: frameSide)
                frame.zPosition = 2
                grupo.addChild(frame)
                node.addChild(grupo)
            } else {
                let retrato = framedPortrait(
                    image: imagen, level: 1,
                    portraitD: CGFloat(JournalLayout090.portraitD))
                retrato.position = CGPoint(
                    x: 0, y: CGFloat(JournalLayout090.portraitY))
                node.addChild(retrato)
            }
            centrado(nombre, JournalLayout090.nameY, size: 23,
                     color: gold, display: true)
            centrado(info, JournalLayout090.infoY - 12)
        case 1:
            // Animales (antes Bestiario): corrupta y sana, dato real
            // al liberar y línea de misterio siempre.
            let nivel = journalPage - Journal090.sectionStarts[1] + 1
            let entry = visibleProgress.bestiaryEntry(nivel, in: language)
            let abierto = entry != nil
            let imgs = BestiaryEntry.images(for: nivel)
            let corrupta = framedPortrait(
                image: imgs.corrupt, level: nivel,
                portraitD: CGFloat(JournalLayout090.animalPortraitD),
                powerBadge: true)
            corrupta.position = CGPoint(
                x: -CGFloat(JournalLayout090.animalPortraitCenterX),
                y: CGFloat(JournalLayout090.portraitY))
            node.addChild(corrupta)
            let sana = framedPortrait(
                image: imgs.healthy, level: nivel,
                portraitD: CGFloat(JournalLayout090.animalPortraitD),
                alpha: abierto ? 1 : 0.25, powerBadge: true)
            sana.position = CGPoint(
                x: CGFloat(JournalLayout090.animalPortraitCenterX),
                y: CGFloat(JournalLayout090.portraitY))
            node.addChild(sana)
            if !abierto {
                let candado = makeLockIcon(size: 30)
                candado.position = sana.position
                candado.zPosition = 3
                node.addChild(candado)
            }
            centrado(abierto ? (entry?.name ?? "???") : "???",
                     JournalLayout090.nameY, size: 22, color: gold,
                     display: true)
            if abierto {
                centrado(entry?.fragmentLine ?? "",
                         JournalLayout090.fragmentY, size: 14, color: gold)
            }
            centrado(abierto ? (entry?.infoLine ?? "")
                         : tx(.animalLockedInfo),
                     JournalLayout090.infoY, size: 14.5)
            let misterio = LevelSpec.spec(nivel)?.mysteryLine(in: language)
                ?? ""
            let truco = abierto ? (entry?.trickLine ?? "") : ""
            // 0.9.6: marco según poder con emblema + vida
            // Hard x2 / Caos x3, centrado ES/EN.
            let marco = tx(.journalAnimalFrame)
            centrado(truco.isEmpty ? misterio + " " + marco
                         : truco + " " + misterio + " " + marco,
                     JournalLayout090.extraY, size: 13.5,
                     color: HUDPalette.cristal)
            centrado(tx(.fragmentsCount, ["\(visibleProgress.liberated.count)"]),
                     JournalLayout090.fragmentsY, size: 14,
                     color: ink.withAlphaComponent(0.85))
        case 2:
            // Gemas: arte + qué hace, ES/EN, centrado. Incluye
            // Cemí y Piedra del Sol.
            let idx = journalPage - Journal090.sectionStarts[2]
            let nombres: [L10nKey] = [.gemRedName, .gemBlueName,
                .gemGreenName, .gemGoldName, .gemVioletName,
                .gemCemiName, .gemSunName]
            let infos: [L10nKey] = [.gemRedInfo, .gemBlueInfo,
                .gemGreenInfo, .gemGoldInfo, .gemVioletInfo,
                .gemCemiInfo, .gemSunInfo]
            let artes = ["gem0", "gem1", "gem2", "gem3", "gem4",
                         "gema-cemi-grande", "gema-sol-grande"]
            let arte = safeSprite(artes[idx], fallback: gemColor(min(idx, 4)))
            arte.size = CGSize(width: CGFloat(JournalLayout090.gemArtSize),
                               height: CGFloat(JournalLayout090.gemArtSize))
            arte.position = CGPoint(
                x: 0, y: CGFloat(JournalLayout090.portraitY))
            node.addChild(arte)
            centrado(tx(nombres[idx]), JournalLayout090.nameY, size: 23,
                     color: gold, display: true)
            centrado(tx(infos[idx]), JournalLayout090.infoY - 12)
            if idx >= 5 {
                centrado(BestiaryEntry.sunLine(in: language),
                         JournalLayout090.extraY - 12,
                         size: 13.5, color: gold)
            }
        default:
            // 0.9.7 HISTORIA de William: 4 fotos finales, solo
            // el título, sin capítulos ni números. Foto arriba,
            // título y texto centrados abajo.
            let idx = journalPage - Journal090.sectionStarts[2]
            let titulos: [L10nKey] = [.story1Title, .story2Title,
                                      .story3Title, .story4Title]
            let textos: [L10nKey] = [.story1Text, .story2Text,
                                     .story3Text, .story4Text]
            let foto = safeSprite("historia-\(idx + 1)",
                                  fallback: gemColor(2))
            foto.size = CGSize(width: 140, height: 200)
            foto.position = CGPoint(x: 0, y: 28)
            node.addChild(foto)
            centrado(tx(titulos[idx]), -88, size: 20,
                     color: gold, display: true)
            centrado(tx(textos[idx]), -122, size: 14)
            // Ver otra vez: botón piedra centrado, sin tapar
            // texto ni navegación.
            let replay = makeButton(
                name: "btnStoryReplay", text: tx(.storyReplay),
                width: 160, height: 38, fontSize: 15,
                forceTexture: true)
            replay.position = CGPoint(x: 0, y: -160)
            node.addChild(replay)
        }
        let prev = makeArrowButton(name: "btnJournalPrev", left: true)
        prev.position = CGPoint(x: -CGFloat(JournalLayout090.arrowCenterX),
                                y: CGFloat(JournalLayout090.navRowY))
        node.addChild(prev)
        let back = makeButton(name: "btnMenu", text: tx(.back),
                              width: CGFloat(JournalLayout090.menuWidth),
                              height: CGFloat(JournalLayout090.menuHeight),
                              fontSize: CGFloat(JournalLayout090.menuFontSize))
        back.position = CGPoint(x: 0, y: CGFloat(JournalLayout090.navRowY))
        node.addChild(back)
        let next = makeArrowButton(name: "btnJournalNext", left: false)
        next.position = CGPoint(x: CGFloat(JournalLayout090.arrowCenterX),
                                y: CGFloat(JournalLayout090.navRowY))
        node.addChild(next)
    }

    // MARK: - Tutorial en los primeros 3 nodos Normal

    func tutorialText(_ step: String) -> String {
        switch step {
        case "swap": return tx(.tutSwap)
        case "rotate": return tx(.tutRotate)
        case "matchDamage": return tx(.tutMatchDamage)
        case "lineWarning": return tx(.tutLineWarning)
        case "pause": return tx(.tutPause)
        case "gemRed": return tx(.gemRedInfo)
        case "gemBlue": return tx(.gemBlueInfo)
        case "gemGreen": return tx(.gemGreenInfo)
        case "gemGold": return tx(.gemGoldInfo)
        case "gemViolet": return tx(.gemVioletInfo)
        case "heartAuto": return tx(.tutHeartAuto)
        case "multiplier": return tx(.tutMultiplier)
        case "cemiSun": return tx(.tutCemiSun)
        case "amulet": return tx(.tutAmulet)
        case "lives": return tx(.tutLives)
        case "kuku": return tx(.tutKuku)
        case "superHalf": return tx(.tutSuperHalf)
        case "superFull": return tx(.tutSuperFull)
        default: return ""
        }
    }

    func startTutorialIfEligible(node: Int) {
        // 1.0.1: tutorial viejo fuera; manda el de fotos.
        tutorialQueue = []; tutorialCurrent = nil; return
        guard Parte090.tutorialEnabled else {
            tutorialQueue = []
            tutorialCurrent = nil
            return
        }
        let defaults = UserDefaults.standard
        let replay = defaults.bool(forKey: GameKeys.tutorialReplay)
        guard Tutorial090.eligible(
            node: node, difficulty: combatDifficulty,
            isDaily: dailyChallenge != nil,
            animalsFreed: progress.liberated.count,
            nodesLiberated: progress.nodesLiberated, replay: replay)
        else {
            tutorialQueue = []
            tutorialCurrent = nil
            return
        }
        var seen = Set(defaults.stringArray(forKey: GameKeys.tutorialSeen) ?? [])
        if seen.contains("livesShield") { seen.insert("lives") }
        tutorialQueue = Tutorial090.steps(node: node).filter {
            replay || !seen.contains($0)
        }
        tutorialCurrent = nil
        advanceTutorial()
    }

    func advanceTutorial() {
        guard Parte090.tutorialEnabled else { endTutorial(); return }
        tutorialNode?.removeFromParent()
        tutorialNode = nil
        tutorialCurrent = tutorialQueue.first
        guard let step = tutorialCurrent else {
            // Repetición completada en el nodo 3: la bandera se
            // apaga para no repetir el tutorial en cada visita.
            if currentNode() == 3 {
                UserDefaults.standard.removeObject(
                    forKey: GameKeys.tutorialReplay)
            }
            return
        }
        tutorialShownAt = ProcessInfo.processInfo.systemUptime
        let chip = SKNode()
        chip.name = "btnTutorialSkip"
        chip.zPosition = 40
        let losa = drawnSlab(width: CGFloat(TutorialLayout090.chipWidth),
                             height: CGFloat(TutorialLayout090.chipHeight),
                             accent: gold)
        chip.addChild(losa)
        let texto = makeLabel(tutorialText(step),
                              size: CGFloat(TutorialLayout090.fontSize),
                              color: ink, heavy: false,
                              wrapWidth: CGFloat(TutorialLayout090.chipWidth) - 104)
        texto.position = CGPoint(x: -28, y: 0)
        chip.addChild(texto)
        let omitir = makeLabel(tx(.tutorialSkip), size: 13, color: gold,
                               heavy: false)
        omitir.position = CGPoint(
            x: CGFloat(TutorialLayout090.chipWidth) / 2 - 34, y: 0)
        chip.addChild(omitir)
        registerHit(chip, width: CGFloat(TutorialLayout090.chipWidth),
                    height: CGFloat(TutorialLayout090.chipHeight))
        chip.position = CGPoint(x: 0, y: -size.height / 2 + 118)
        hudNode.addChild(chip)
        tutorialNode = chip
    }

    func tutorialEvent(_ step: String) {
        guard Parte090.tutorialEnabled,
              tutorialCurrent == step else { return }
        completeTutorialStep()
    }

    func completeTutorialStep() {
        guard let step = tutorialCurrent else { return }
        let defaults = UserDefaults.standard
        var seen = Set(defaults.stringArray(forKey: GameKeys.tutorialSeen) ?? [])
        seen.insert(step)
        defaults.set(Array(seen).sorted(), forKey: GameKeys.tutorialSeen)
        if !tutorialQueue.isEmpty { tutorialQueue.removeFirst() }
        advanceTutorial()
    }

    func updateTutorial() {
        guard tutorialCurrent != nil else { return }
        if ProcessInfo.processInfo.systemUptime - tutorialShownAt
            >= TutorialLayout090.autoAdvanceSeconds {
            completeTutorialStep()
        }
    }

    func endTutorial() {
        tutorialQueue = []
        tutorialCurrent = nil
        tutorialNode?.removeFromParent()
        tutorialNode = nil
    }
}
