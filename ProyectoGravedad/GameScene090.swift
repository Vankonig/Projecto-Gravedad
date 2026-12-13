import SpriteKit
import UIKit

// Borikén «Caona despierta» 0.9.2: Parte 2 (supers desde el
// portrait y amuletos) y Parte 3 (Diario/Journal, pantalla del
// cemí, tutorial en los primeros 3 nodos Normal y trucos de
// Sombras) VIVAS; ver Parte090 en CombatLogic.swift. La lógica
// pura vive en CombatLogic.swift.

extension GameScene {

    // MARK: - Barra de habilidades y supers

    func buildSuperBar() {
        guard Parte090.supersEnabled else {
            superBar.isHidden = true
            superGlow.isHidden = true
            return
        }
        superBar.zPosition = 4
        superBar.label.isHidden = true
        superBar.setHalfMark(true)
        superBar.setClockFraction(0)
        combatNode.addChild(superBar)
        superGlow.fillColor = gold.withAlphaComponent(0.30)
        superGlow.strokeColor = .clear
        superGlow.blendMode = .add
        superGlow.alpha = 0
        superGlow.zPosition = -2
        caonaWrap.addChild(superGlow)
    }

    // MARK: - Kukú (0.9.3)

    func buildKuku() {
        kukuWrap.zPosition = 3
        kukuWrap.isHidden = true
        kukuGlow.fillColor = gold.withAlphaComponent(0.32)
        kukuGlow.strokeColor = .clear
        kukuGlow.blendMode = .add
        kukuGlow.alpha = 0
        kukuGlow.zPosition = -1
        kukuWrap.addChild(kukuGlow)
        // 0.9.4: portrait de Kukú como el de Caona — circular,
        // recortado en marco de piedra (marrón moteado, barriga
        // crema, ojos ámbar, sin collar; arte «kuku» ampliado al
        // centro para que la hoja no se vea).
        kukuMarcoNode.zPosition = -1
        kukuWrap.addChild(kukuMarcoNode)
        setSpriteImage(kukuSprite, "kuku", fallback: gemColor(2))
        kukuCrop.addChild(kukuSprite)
        kukuWrap.addChild(kukuCrop)
        setKukuPortraitSize(32)
        kukuBar.zPosition = 1
        kukuBar.label.isHidden = true
        kukuBar.setClockFraction(0)
        kukuWrap.addChild(kukuBar)
        combatNode.addChild(kukuWrap)
    }

    /// Marco de piedra de Kukú (0.9.4): tableta arqueada como la
    /// de Caona, sin borde dorado, arte recortado en círculo.
    func setKukuPortraitSize(_ lado: CGFloat) {
        kukuSprite.size = CGSize(width: lado * 1.45, height: lado * 1.45)
        let mascara = SKShapeNode(circleOfRadius: lado / 2)
        mascara.fillColor = .white
        mascara.strokeColor = .clear
        kukuCrop.maskNode = mascara
        kukuMarcoNode.removeAllChildren()
        let hw = lado * 0.61
        let hh = lado * 0.62
        let p = CGMutablePath()
        let arranque = hh - hw
        p.move(to: CGPoint(x: -hw, y: -hh))
        p.addLine(to: CGPoint(x: -hw, y: arranque))
        p.addArc(center: CGPoint(x: 0, y: arranque), radius: hw,
                 startAngle: .pi, endAngle: 0, clockwise: true)
        p.addLine(to: CGPoint(x: hw, y: -hh))
        p.closeSubpath()
        let tableta = SKShapeNode(path: p)
        tableta.fillColor = piedra
        tableta.strokeColor = HUDPalette.piedraHondo
        tableta.lineWidth = max(1.2, lado * 0.03)
        kukuMarcoNode.addChild(tableta)
        let anillo = SKShapeNode(circleOfRadius: lado * 0.54)
        anillo.fillColor = .clear
        anillo.strokeColor = gold.withAlphaComponent(0.45)
        anillo.lineWidth = max(1, lado * 0.025)
        kukuMarcoNode.addChild(anillo)
        kukuBar.position = CGPoint(x: 0, y: -hh - 7)
    }

    func refreshKuku() {
        guard inCombat, let c = combat, !caonaWrap.isHidden else {
            kukuWrap.isHidden = true
            return
        }
        kukuWrap.isHidden = false
        kukuBar.setClockFraction(
            CGFloat(c.kukuCharge) / CGFloat(KukuBalance.maxCharge))
        kukuBar.fillColor = c.kukuReady ? gold : gemColor(2)
        if c.kukuReady {
            if kukuGlow.action(forKey: "kukuPulsa") == nil {
                kukuGlow.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.fadeAlpha(to: 0.9, duration: 0.35),
                    SKAction.fadeAlpha(to: 0.35, duration: 0.35),
                ])), withKey: "kukuPulsa")
                kukuSprite.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.moveBy(x: 0, y: 3, duration: 0.3),
                    SKAction.moveBy(x: 0, y: -3, duration: 0.3),
                ])), withKey: "kukuSalta")
            }
        } else {
            kukuGlow.removeAction(forKey: "kukuPulsa")
            kukuGlow.alpha = 0
            kukuSprite.removeAction(forKey: "kukuSalta")
            kukuSprite.position = .zero
        }
    }

    /// Hit generoso de Kukú (mínimo 64), distinto del portrait de
    /// Caona y de la pausa: centros separados en el layout.
    func kukuHit(_ point: CGPoint) -> Bool {
        guard inCombat, state == .playing, !kukuWrap.isHidden,
              combat?.kukuReady == true else { return false }
        let centro = scenePosition(of: kukuWrap)
        let lado = max(CGFloat(KukuBalance.hitMin), 56)
        return abs(point.x - centro.x) <= lado / 2
            && abs(point.y - centro.y) <= lado / 2
    }

    /// Canto «co-quí»: retrasa 4 s el próximo ataque
    /// enemigo y la próxima línea. Solo se gasta lleno y brillando.
    func activateKuku() {
        guard var c = combat, c.spendKuku() else { return }
        combat = c
        attackTimer = max(0, attackTimer - KukuBalance.delaySeconds)
        lineTimer = max(0, lineTimer - KukuBalance.delaySeconds)
        attackTelegraphed = false
        SoundEngine.shared.play("coqui", volume: 0.85)
        haptic(.medium)
        floatingText(tx(.kukuSong), at: boardCenter, size: 19, color: gold)
        tutorialEvent("kuku")
        refreshKuku()
        refreshCombatTimerBars()
    }

    func refreshSuperBar() {
        guard Parte090.supersEnabled, inCombat, let c = combat else {
            superBar.isHidden = true
            superGlow.isHidden = true
            return
        }
        superBar.isHidden = false
        superGlow.isHidden = false
        superBar.setClockFraction(
            CGFloat(c.abilityCharge) / CGFloat(SuperBalance.maxCharge))
        superBar.fillColor = c.canFourSkies ? gold : gemColor(1)
        let ready = c.superReady
        if ready {
            if superGlow.action(forKey: "superPulsa") == nil {
                superGlow.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.fadeAlpha(to: 0.85, duration: 0.35),
                    SKAction.fadeAlpha(to: 0.30, duration: 0.35),
                ])), withKey: "superPulsa")
            }
        } else {
            superGlow.removeAction(forKey: "superPulsa")
            superGlow.alpha = 0
        }
        // Tutorial: la ayudita del super desaparece al GASTARLO
        // (activateFreeze/startFourSkies), no al llenarse la barra.
        // Si la barra se llenó sin tocar a mitad, esa ventana pasó:
        // se avanza a la ayudita de Cuatro Cielos.
        if c.canFourSkies, tutorialCurrent == "superHalf" {
            completeTutorialStep()
        }
    }

    /// Hit cómodo del portrait de Caona en coordenadas de escena.
    func caonaPortraitHit(_ point: CGPoint) -> Bool {
        guard Parte090.supersEnabled,
              inCombat, state == .playing, !caonaWrap.isHidden else {
            return false
        }
        let centro = scenePosition(of: caonaWrap)
        let lado = max(CGFloat(SuperBarLayout090.portraitHitMin),
                       caonaSprite.size.width + 28)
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
        portraitTouchActive = false
        if portraitHoldFired { return }
        guard var c = combat else { return }
        switch SuperBalance.spendKind(charge: c.abilityCharge, held: false) {
        case "freeze":
            if c.spendFreeze() {
                combat = c
                activateFreeze()
            }
        default:
            if c.canFourSkies {
                floatingText(tx(.superHoldHint),
                             at: offsetPoint(scenePosition(of: caonaWrap), up: 44),
                             size: 16, color: gold)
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
        combat = c
        refreshSuperBar()
        if busy {
            pendingFourSkies = true
        } else {
            startFourSkies()
        }
    }

    func activateFreeze() {
        guard Parte090.supersEnabled else { return }
        freezeTimer = SuperBalance.freezeSeconds(difficulty: combatDifficulty)
        SoundEngine.shared.play("special", volume: 0.8)
        haptic(.heavy)
        setCaonaMood(.celebra)
        floatingText(tx(.superFreeze), at: boardCenter, size: 27, color: gold)
        // Luz dorada y raíces quietas: velo dorado suave, sin hielo.
        let velo = SKShapeNode(rectOf: CGSize(width: 1600, height: 1600))
        velo.fillColor = gold.withAlphaComponent(0.14)
        velo.strokeColor = .clear
        velo.blendMode = .add
        velo.position = boardCenter
        velo.zPosition = 14
        velo.name = "tiempoQuieto"
        addChild(velo)
        velo.run(SKAction.sequence([
            SKAction.wait(forDuration: max(0.5, freezeTimer - 0.6)),
            SKAction.fadeOut(withDuration: 0.6),
            SKAction.removeFromParent(),
        ]))
        tutorialEvent("superHalf")
    }

    func startFourSkies() {
        guard Parte090.supersEnabled,
              state == .playing, inCombat else { return }
        fourSkiesActive = true
        fourSkiesTurnsLeft = SuperBalance.fourSkiesTurns
        SoundEngine.shared.play("special")
        haptic(.heavy)
        setCaonaMood(.celebra)
        floatingText(tx(.superFourSkies), at: boardCenter, size: 27, color: gold)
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
        guard Parte090.amuletsEnabled else {
            selectedAmulet = nil
            return
        }
        let raw = UserDefaults.standard.string(forKey: GameKeys.amulet)
        // 0.9.3: el amuleto guardado "shield" pasa a corazón.
        selectedAmulet = raw == "shield" ? .heart
            : raw.flatMap { Amulet(rawValue: $0) }
        if let a = selectedAmulet,
           !a.unlocked(animalsFreed: progress.liberated.count) {
            selectedAmulet = nil
        }
    }

    func amuletName(_ amulet: Amulet) -> String {
        switch amulet {
        case .heart: return tx(.amuletHeart)
        case .ability: return tx(.amuletAbility)
        case .slowLines: return tx(.amuletSlow)
        }
    }

    /// Fila de amuletos en la previa: piedra centrada, bloqueado
    /// oscuro sin candado, escogido con filo dorado vivo.
    func addAmuletRow(to node: SKNode) {
        guard Parte090.amuletsEnabled else { return }
        let titulo = makeLabel(selectedAmulet == nil ? tx(.amuletNone) : tx(.amuletTitle), size: 15,
                               color: gold, heavy: false)
        titulo.position = CGPoint(x: 0, y: CGFloat(AmuletLayout090.titleY))
        node.addChild(titulo)
        for (i, amulet) in Amulet.allCases.enumerated() {
            let abierto = amulet.unlocked(
                animalsFreed: progress.liberated.count)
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
                    label.position = CGPoint(x: 0, y: -11)
                }
                let icono = safeSprite("corazon-rojo", fallback: gemColor(0))
                icono.size = CGSize(width: 17, height: 17)
                icono.position = CGPoint(x: 0, y: 11)
                icono.zPosition = 2
                inner.addChild(icono)
            }
            chip.position = CGPoint(
                x: CGFloat(AmuletLayout090.chipX(index: i)),
                y: CGFloat(AmuletLayout090.chipY))
            chip.alpha = abierto ? 1 : CGFloat(AmuletLayout090.lockedAlpha)
            node.addChild(chip)
        }
        // 0.9.4: sin texto inferior de amuletos bloqueados.
    }

    func handleAmuletButton(_ name: String) -> Bool {
        guard Parte090.amuletsEnabled,
              name.hasPrefix("btnAmulet") else { return false }
        let raw = String(name.dropFirst(9))
        guard let amulet = Amulet(rawValue: raw) else { return true }
        if amulet.unlocked(animalsFreed: progress.liberated.count) {
            playStone()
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
        guard Parte090.amuletsEnabled, var c = combat else {
            selectedAmulet = nil
            return
        }
        c.abilityGainPercent = selectedAmulet == .ability
            ? Amulet.abilityGainPercent : 100
        if selectedAmulet == .heart {
            c.playerMaxHP = CombatBalance.playerMaxHP + Amulet.startHeart
            c.playerHP = c.playerMaxHP
        }
        combat = c
        syncShownCombat()
    }

    // MARK: - Truco de Sombras

    func updateShadowTrick(_ dt: TimeInterval) {
        guard Parte090.shadowTricksEnabled,
              let spec = levelSpec, spec.number > 100,
              let trick = ShadowTrick090.forNode(currentNode()),
              freezeTimer <= 0 else { return }
        shadowTrickTimer += dt
        let intervalo = ShadowTrick090.interval(difficulty: combatDifficulty)
        if !shadowTrickWarned,
           intervalo - shadowTrickTimer <= ShadowTrick090.warningSeconds {
            shadowTrickWarned = true
            SoundEngine.shared.play("warning", volume: 0.55)
            pulsePortrait()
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

    // MARK: - Pantalla del cemí

    func showCemiScreen(spec: LevelSpec, newFragment: Bool) {
        // Parte 3: pantalla del cemí al liberar un animal nuevo;
        // con la bandera apagada, victoria directa.
        guard Parte090.cemiScreenEnabled else {
            state = .combatEnd
            showCombatVictory(spec, newFragment: newFragment)
            return
        }
        state = .cemi
        cemiNextSpec = spec
        cemiNewFragment = newFragment
        SoundEngine.shared.stopMusic()
        clearOverlay()
        let node = makeOverlay(dim: 0.0)
        node.zRotation = 0
        let fondo = safeSprite(CemiScreen090.image,
                               fallback: UIColor(red: 0.05, green: 0.04,
                                                 blue: 0.10, alpha: 1))
        let escala = max(size.width / max(1, fondo.size.width),
                         size.height / max(1, fondo.size.height))
        fondo.size = CGSize(width: fondo.size.width * escala,
                            height: fondo.size.height * escala)
        fondo.alpha = 0
        node.addChild(fondo)
        fondo.run(SKAction.fadeAlpha(to: 1, duration: 0.5))
        // Una línea dorada más por animal liberado; 5 = brilla completo.
        let lit = CemiScreen090.litLines(animalsFreed: progress.liberated.count)
        for i in 0..<5 {
            let linea = SKShapeNode(
                rectOf: CGSize(width: size.width * 0.52, height: 3),
                cornerRadius: 1.5)
            let encendida = i < lit
            linea.fillColor = encendida
                ? gold : UIColor.white.withAlphaComponent(0.14)
            linea.strokeColor = .clear
            linea.blendMode = .add
            linea.position = CGPoint(x: 0, y: 40 - CGFloat(i) * 26)
            linea.alpha = 0
            node.addChild(linea)
            linea.run(SKAction.sequence([
                SKAction.wait(forDuration: 0.35 + Double(i) * 0.22),
                SKAction.fadeAlpha(to: encendida ? 0.95 : 0.5, duration: 0.4),
            ]))
            if lit == 5 {
                linea.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.fadeAlpha(to: 0.55, duration: 0.7),
                    SKAction.fadeAlpha(to: 1.0, duration: 0.7),
                ])))
            }
        }
        let fragmento = safeSprite("fragmento-corazon", fallback: gold)
        fragmento.size = CGSize(width: 46, height: 52)
        fragmento.position = CGPoint(x: 0, y: -size.height * 0.30)
        fragmento.alpha = 0
        node.addChild(fragmento)
        fragmento.run(SKAction.sequence([
            SKAction.fadeIn(withDuration: 0.4),
            SKAction.group([
                SKAction.move(to: CGPoint(x: 0, y: -30), duration: 1.1),
                SKAction.rotate(byAngle: 1.4, duration: 1.1),
                SKAction.scale(to: 0.75, duration: 1.1),
            ]),
            SKAction.fadeOut(withDuration: 0.4),
        ]))
        let texto = makeLabel(
            tx(lit >= 5 ? .cemiScreenLineFull : .cemiScreenLine),
            size: 19, color: gold, wrapWidth: size.width - 64, display: true)
        texto.position = CGPoint(x: 0, y: -size.height * 0.38)
        texto.alpha = 0
        node.addChild(texto)
        texto.run(SKAction.sequence([
            SKAction.wait(forDuration: 0.8),
            SKAction.fadeIn(withDuration: 0.5),
        ]))
        SoundEngine.shared.play("victory", volume: 0.7)
        run(SKAction.sequence([
            SKAction.wait(forDuration: CemiScreen090.seconds),
            SKAction.run { [weak self] in self?.finishCemiScreen() },
        ]), withKey: "cemiScreen")
    }

    func finishCemiScreen() {
        guard state == .cemi else { return }
        removeAction(forKey: "cemiScreen")
        state = .combatEnd
        if let spec = cemiNextSpec {
            showCombatVictory(spec, newFragment: cemiNewFragment)
        } else {
            showMap()
        }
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
                                    .journalGems, .journalStory]
        for (i, clave) in secciones.enumerated() {
            let tab = makeButton(
                name: "btnJournalSection\(i)", text: tx(clave),
                width: CGFloat(JournalLayout090.tabWidth),
                height: CGFloat(JournalLayout090.tabHeight),
                fontSize: 12, active: i == seccion,
                forceTexture: true, smallText: true)
            tab.position = CGPoint(
                x: CGFloat(JournalLayout090.tabX(index: i)),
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
                imagen = "caona-normal"
            case 1:
                nombre = tx(.journalKuku); info = tx(.journalKukuInfo)
                imagen = "kuku"
            case 2:
                nombre = tx(.journalQuebrantador)
                info = tx(.journalQuebrantadorInfo)
                imagen = "quebrantador-sombra"
            default:
                nombre = tx(.journalSombras); info = tx(.journalSombrasInfo)
                imagen = "sombra-spawn"
            }
            let retrato = framedPortrait(
                image: imagen, level: 1,
                portraitD: CGFloat(JournalLayout090.portraitD))
            retrato.position = CGPoint(
                x: 0, y: CGFloat(JournalLayout090.portraitY))
            node.addChild(retrato)
            centrado(nombre, JournalLayout090.nameY, size: 23,
                     color: gold, display: true)
            centrado(info, JournalLayout090.infoY - 18)
        case 1:
            // Animales (antes Bestiario): corrupta y sana, dato real
            // al liberar y línea de misterio siempre.
            let nivel = journalPage - Journal090.sectionStarts[1] + 1
            let entry = progress.bestiaryEntry(nivel, in: language)
            let abierto = entry != nil
            let imgs = BestiaryEntry.images(for: nivel)
            let corrupta = framedPortrait(
                image: imgs.corrupt, level: nivel,
                portraitD: CGFloat(JournalLayout090.animalPortraitD))
            corrupta.position = CGPoint(
                x: -CGFloat(JournalLayout090.animalPortraitCenterX),
                y: CGFloat(JournalLayout090.portraitY))
            node.addChild(corrupta)
            let sana = framedPortrait(
                image: imgs.healthy, level: nivel,
                portraitD: CGFloat(JournalLayout090.animalPortraitD),
                alpha: abierto ? 1 : 0.25)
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
            centrado(truco.isEmpty ? misterio : truco + " " + misterio,
                     JournalLayout090.extraY, size: 13.5,
                     color: HUDPalette.cristal)
            centrado(tx(.fragmentsCount, ["\(progress.liberated.count)"]),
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
            centrado(tx(infos[idx]), JournalLayout090.infoY - 18)
            if idx >= 5 {
                centrado(BestiaryEntry.sunLine(in: language),
                         JournalLayout090.extraY, size: 13.5, color: gold)
            }
        default:
            let idx = journalPage - Journal090.sectionStarts[3]
            let nivel = idx + 1
            let abierto = Journal090.storyUnlocked(
                storyIndex: idx, animalsFreed: progress.liberated.count)
            let imagen = abierto
                ? BestiaryEntry.images(for: nivel).healthy
                : BestiaryEntry.images(for: nivel).corrupt
            let retrato = framedPortrait(
                image: imagen, level: nivel,
                portraitD: CGFloat(JournalLayout090.portraitD),
                alpha: abierto ? 1 : 0.30)
            retrato.position = CGPoint(
                x: 0, y: CGFloat(JournalLayout090.portraitY))
            node.addChild(retrato)
            centrado(tx(.storyTitle) + " \(nivel)",
                     JournalLayout090.nameY, size: 23, color: gold,
                     display: true)
            let info: String
            if abierto, let spec = LevelSpec.spec(nivel) {
                info = spec.mysteryLine(in: language) + " "
                    + BestiaryEntry.nextHint(after: nivel, in: language)
            } else {
                info = tx(.storyLocked)
            }
            centrado(info, JournalLayout090.infoY - 18)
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
