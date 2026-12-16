import SpriteKit
import UIKit

// Borikén 0.4.0 — la luz que pega: la cascada de combate con formas
// reales, los proyectiles de cada color, el rayo de 4, el corazón de 5,
// el Corazón automático, el cristal que se raja por etapas y la pista.
//
// LA SINCRONÍA, DECIDIDA Y ESCRITA. La lógica cobra un escalón ENTERO en
// papel antes de animarlo (es su contrato: así no hay dobles cobros ni
// formas que se recalculen a mitad), pero la luz tarda un cuarto de
// segundo en llegar al cristal. Las dos salidas malas eran bajar la barra
// al cobrar — el daño se ve antes que el golpe y el número llega tarde a
// su propia barra — o cobrar al impactar, que parte la lógica en pedazos
// animados y hace posible todo lo que el diseño en papel evitaba.
//
// Lo que se hace: la lógica manda desde el primer instante y el HUD pinta
// unos números "vistos" (shownEnemyHP y compañía, en GameScene.swift) que
// bajan paquete a paquete CUANDO CADA LUZ IMPACTA, con su número y su
// sacudida en ese mismo frame. Al cerrar el escalón se igualan a la
// lógica, así que la diferencia entre lo visto y lo cobrado solo existe
// mientras hay luz en el aire, dura menos de medio segundo y es
// exactamente la luz que estás viendo viajar. Y como el escalón no limpia
// el tablero hasta que la última luz impactó, no hay cascada siguiente,
// ni victoria, ni derrota, ni pausa con un proyectil a mitad de camino:
// `busy` sigue en true, el giro se encola como siempre, la pausa solo abre
// sin animación y el fin se mira al cerrar cascadas y Corazones. Los
// impactos se programan aparte del sprite (si el pool de luz se llena, el
// golpe llega igual) y llevan el id de la partida, así que una luz de la
// pelea anterior no puede tocar el HUD de la siguiente ni en teoría.
//
// Coste en ritmo, honesto: un escalón de combate espera ~0.34 s antes de
// que caiga la pila, contra 0.20 de la 0.3.0. Es el precio de VER el daño
// viajar, que es lo que William pidió; las caídas siguen siendo las
// rápidas de la 0.3.0 y los relojes siguen parados durante la animación,
// así que nadie pierde tiempo de juego por mirar.

extension GameScene {

    // MARK: - La cascada de combate

    func resolveCombatCascade(chain: Int, cause: ResolveCause,
                              multiplierTenths: Int, matched: Bool,
                              completion: @escaping (Bool) -> Void) {
        let step = board.findMatchStep(gravity: gravity)
        if step.isEmpty {
            completion(matched)
            return
        }
        maxChain = max(maxChain, chain)
        let golpe = cause == .gravityTurn
        let fx = MatchEffects.compute(
            step: step, chain: chain, gravityHit: golpe,
            gravityMultiplierTenths: multiplierTenths,
            abilityGainPercent: combat?.abilityGainPercent ?? 100)
        guard let done = combat?.apply(fx) else {
            completion(matched)
            return
        }
        // Tutorial (Parte 3): cada ayudita se va al hacer su acción.
        tutorialEvent("matchDamage")
        for run in step.runs {
            switch run.type {
            case 0: tutorialEvent("gemRed")
            case 1: tutorialEvent("gemBlue")
            case 2: tutorialEvent("gemGreen")
            case 3: tutorialEvent("gemGold")
            case 4: tutorialEvent("gemViolet")
            default: break
            }
        }
        if fx.gravityCharge > 0 { tutorialEvent("multiplier") }
        if done.healed > 0 { tutorialEvent("lives") }
        if done.kukuChargeGained > 0, combat?.kukuReady == true {
            // la ayudita de Kukú se completa cuando vuela solo (0.9.5)
        }
        SoundEngine.shared.play("match\(min(chain, 5))")
        SoundEngine.shared.play("gem-pop", volume: 0.85)  // 1.0.8
        haptic(chain >= 2 ? .heavy : .medium)

        let centro = centroDe(step.matched)
        if golpe {
            gravityHitImpact(chain: chain)
            if chain == 1 {
                SoundEngine.shared.play("special")
                // El multiplicador se dice en el golpe que lo gasta: es el
                // momento en que la amatista guardada se entiende.
                let por = multiplierTenths > 10
                    ? " \(GravityChip.texto(tenths: multiplierTenths))" : ""
                floatingText(tx(.gravityHit, [por]),
                             at: offsetPoint(boardCenter, up: 34),
                             size: multiplierTenths > 10 ? 27 : 24, color: gemColor(4))
            }
        }
        if chain >= 2 {
            setCaonaMood(.celebra)
            floatingText(tx(.chainText, ["\(chain)"]), at: centro,
                         size: min(40, 26 + CGFloat(chain) * 3),
                         color: chain >= 3 ? gemColor(4) : gold)
        }

        if step.cemiCleared > 0 {
            SoundEngine.shared.play("special")
            setCaonaMood(.celebra)   // cemí rota
            floatingText(tx(.cemiHit), at: centro, size: 26, color: gold)
        }
        // 0.7.0, SOL: 25 perforante (fijo, sin cadena ni multiplicador),
        // +1 escudo (tope 5) y limpieza TOTAL: el lodo ya lo soltó
        // `applyMatchStep` y la oscuridad del Múcaro se quita al instante
        // (se resetea el truco y se esconde el velo). Destello dorado.
        if step.sunCleared > 0 {
            SoundEngine.shared.play("special")
            floatingText(tx(.sunHit), at: centro, size: 26, color: gold)
            if done.sunHealed > 0 {
                floatingText(tx(.heartPlus), at: offsetPoint(centro, up: 30),
                             size: 19, color: gemColor(2))
            }
            sparks(at: centro, count: 18, color: gold)
            trickTimer = 0
            darknessNode?.removeAction(forKey: "oscuridad")
            darknessNode?.isHidden = true
            darknessNode?.alpha = 0
            refreshMudOverlays()
        }
        if step.clockCleared > 0, v100Mode == "reloj" {
            // Reloj de piedra roto: +tiempo, dicho en grande.
            v100TimeLeft += Board.clockBonusSeconds * Double(step.clockCleared)
            SoundEngine.shared.play("reloj", volume: 0.8)
            floatingText("+\(Int(Board.clockBonusSeconds * Double(step.clockCleared)))s",
                         at: centro, size: 30, color: gold)
            sparks(at: centro, count: 16, color: gold)
        }
        mostrarEspeciales(step)
        // Las gemas cobradas: las del match estallan ya, las que barrió el
        // rayo o explotó el corazón un pelo después, para que se lea qué
        // causó qué sin frenar nada.
        for cobrada in step.cleared {
            let c = cellCenter(cobrada.pos)
            sparks(at: c, count: step.cleared.count > 9 ? 4 : (chain >= 2 ? 8 : 6),
                   color: gemColor(cobrada.gem.type))
            guard let node = nodesByID[cobrada.gem.id] else { continue }
            node.removeAllActions()
            node.zPosition = 4
            node.color = .white
            node.colorBlendFactor = 0.75
            let pop = SKAction.scale(to: min(1.55, 1.32 + CGFloat(chain - 1) * 0.08),
                                     duration: 0.17)
            pop.timingMode = .easeOut
            let espera: TimeInterval = cobrada.source == .matched ? 0 : 0.07
            node.run(SKAction.sequence([
                SKAction.wait(forDuration: espera),
                SKAction.group([pop, SKAction.fadeOut(withDuration: 0.17)]),
            ]))
        }
        if !step.rocksBroken.isEmpty {
            SoundEngine.shared.play("rock")
            for roca in step.rocksBroken {
                sparks(at: cellCenter(roca.pos), count: 9)
                if let node = nodesByID[roca.gem.id] {
                    node.removeAllActions()
                    node.run(SKAction.group([
                        SKAction.scale(to: 1.25, duration: 0.18),
                        SKAction.rotate(byAngle: 0.7, duration: 0.18),
                        SKAction.fadeOut(withDuration: 0.18),
                    ]))
                }
            }
        }

        // La luz sale y el escalón espera a que impacte: la pila no cae con
        // daño todavía en el aire (ver la nota de cabecera).
        let vuelo = lanzarLuz(step: step, done: done, chain: chain, golpe: golpe)
        run(SKAction.sequence([
            SKAction.wait(forDuration: max(0.20, vuelo + 0.04)),
            SKAction.run { [weak self] in
                guard let self = self else { return }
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
                self.board.applyMatchStep(step)
                // 0.6.0, LODO: el match suelta el lodo adyacente (la
                // cemí ya soltó el de su lane en applyMatchStep).
                let _ = self.board.releaseMudAdjacent(to: step.clearedPositions)
                self.refreshRootOverlays()
                self.refreshMudOverlays()
                let moved = self.board.settle(self.gravity)
                self.glow(moved)
                self.syncGemNodes(duration: 0.20, stagger: true, landing: true) { [weak self] in
                    guard let self = self else { return }
                    if !moved.isEmpty { SoundEngine.shared.play("thud", volume: 0.55) }
                    self.resolveCombatCascade(chain: chain + 1, cause: cause,
                                              multiplierTenths: multiplierTenths,
                                              matched: true, completion: completion)
                }
            },
        ]))
    }

    func centroDe(_ posiciones: Set<Pos>) -> CGPoint {
        guard !posiciones.isEmpty else { return boardCenter }
        var x: CGFloat = 0, y: CGFloat = 0
        for p in posiciones {
            let c = cellCenter(p)
            x += c.x
            y += c.y
        }
        return CGPoint(x: x / CGFloat(posiciones.count), y: y / CGFloat(posiciones.count))
    }

    /// Cierre de TODA cascada, el único sitio del que salen los Corazones:
    /// primero se devuelve o se gasta el multiplicador del giro, se iguala
    /// lo visto a la lógica, y solo entonces, con el tablero asentado y sin
    /// matches, se disparan los Corazones que dé la carga, en serie.
    func cerrarCascada(matched: Bool, gravityCascade: GravityCascade? = nil,
                       completion: @escaping () -> Void) {
        if let cascada = gravityCascade {
            combat?.endGravityCascade(cascada, matched: matched)
        }
        guard inCombat else {
            // 0.9.7 Free: Kukú vuela solo al llenarse.
            if combat?.kukuReady == true {
                volarKuku(completion: completion)
            } else {
                refreshSuperBar()
                refreshKuku()
                completion()
            }
            return
        }
        syncShownCombat()
        updateCombatHUD()
        dispararAutomaticos(completion: completion)
    }

    // MARK: - Rayo de 4 y corazón de 5

    func mostrarEspeciales(_ step: MatchStep) {
        for especial in step.specials {
            switch especial.kind {
            case .laneClear: mostrarRayo(especial)
            case .heartBlast: mostrarCorazonDeCinco(especial)
            }
        }
    }

    /// Cuatro en línea o una T/L: un rayo del color de la forma que recorre
    /// la lane entera EN DIRECCIÓN DE LA GRAVEDAD, de borde a borde del
    /// tablero, con núcleo blanco. La lane la decidió la lógica
    /// (`affected`); aquí solo se dibuja, sin recalcular nada.
    func mostrarRayo(_ especial: MatchSpecial) {
        SoundEngine.shared.play("special")
        haptic(.heavy)
        let ancla = cellCenter(especial.anchor)
        let color = gemColor(especial.type)
        let largo = CGFloat(board.depth(gravity)) * cell + 16
        let centro = gravity.isVertical
            ? CGPoint(x: ancla.x, y: boardCenter.y)
            : CGPoint(x: boardCenter.x, y: ancla.y)
        // 0.9.4: rayo más grueso y brillante, con halo del color
        // de la gema y núcleo blanco; breve, sin tapar el tablero.
        for (grosor, tinte, alfa) in [(CGFloat(34), color, CGFloat(0.35)),
                                      (CGFloat(22), color, CGFloat(0.95)),
                                      (CGFloat(9), UIColor.white, CGFloat(1.0))] {
            let rayo = SKSpriteNode(color: tinte, size: gravity.isVertical
                ? CGSize(width: grosor, height: largo)
                : CGSize(width: largo, height: grosor))
            rayo.position = centro
            rayo.blendMode = .add
            rayo.alpha = 0
            rayo.zPosition = 14
            effectsLayer.addChild(rayo)
            // Nace fino, se abre de golpe y se apaga: un rayo, no una barra.
            if gravity.isVertical { rayo.xScale = 0.2 } else { rayo.yScale = 0.2 }
            let abre = gravity.isVertical
                ? SKAction.scaleX(to: 1.0, duration: 0.07)
                : SKAction.scaleY(to: 1.0, duration: 0.07)
            rayo.run(SKAction.sequence([
                SKAction.group([SKAction.fadeAlpha(to: alfa, duration: 0.05), abre]),
                SKAction.wait(forDuration: 0.10),
                SKAction.fadeOut(withDuration: 0.20),
                SKAction.removeFromParent(),
            ]))
        }
        sparks(at: ancla, count: 20, color: color)
        shakeBoard(strength: 0.45)
        floatingText(tx(especial.isIntersection ? .crossLightning : .lightning),
                     at: offsetPoint(ancla, up: 26), size: 19, color: color)
    }

    /// Cinco o más: el corazón de cuarzo aparece donde nació la forma y
    /// suelta una onda dorada del tamaño exacto del 3x3 que cobró.
    func mostrarCorazonDeCinco(_ especial: MatchSpecial) {
        SoundEngine.shared.play("special")
        SoundEngine.shared.play("hit", volume: 0.8)
        haptic(.heavy)
        let ancla = cellCenter(especial.anchor)
        let onda = SKShapeNode(circleOfRadius: cell * 1.5)
        onda.fillColor = gold.withAlphaComponent(0.18)
        onda.strokeColor = HUDPalette.oroLuz
        onda.lineWidth = 3
        onda.position = ancla
        onda.zPosition = 13
        onda.setScale(0.12)
        effectsLayer.addChild(onda)
        let crece = SKAction.scale(to: 1.0, duration: 0.30)
        crece.timingMode = .easeOut
        onda.run(SKAction.sequence([
            SKAction.group([crece, SKAction.fadeOut(withDuration: 0.34)]),
            SKAction.removeFromParent(),
        ]))
        let corazon = safeSprite("heart", fallback: gold)
        corazon.size = CGSize(width: cell * 1.15, height: cell * 1.15)
        corazon.position = ancla
        corazon.zRotation = uprightAngle(gravity)
        corazon.zPosition = 15
        corazon.setScale(0.35)
        effectsLayer.addChild(corazon)
        corazon.run(SKAction.sequence([
            easeOutBackSuave(SKAction.scale(to: 1.2, duration: 0.20)),
            SKAction.group([SKAction.scale(to: 1.45, duration: 0.18),
                            SKAction.fadeOut(withDuration: 0.18)]),
            SKAction.removeFromParent(),
        ]))
        sparks(at: ancla, count: 22, color: gold)
        shakeBoard(strength: 0.8)
        floatingText(tx(.fiveInLine), at: offsetPoint(ancla, up: cell * 1.2),
                     size: 22, color: gold)
    }

    // MARK: - La luz que viaja

    /// Manda la luz de un escalón y devuelve cuándo impacta la última.
    /// Un paquete de daño por color y por especial, tal como los cobró la
    /// lógica: cada gema suelta una luz de su color hacia el cristal (con
    /// tope, que una cadena enorme no necesita treinta), la azul y la verde
    /// mandan además la suya a tu tarjeta, y el guanín y la amatista a sus
    /// indicadores — así se ve de dónde sale cada carga sin leer nada.
    func lanzarLuz(step: MatchStep, done: AppliedEffects,
                   chain: Int, golpe: Bool) -> TimeInterval {
        let partida = partidaID
        let cristal = scenePosition(of: enemyPortrait)
        var retraso: TimeInterval = 0
        var fin: TimeInterval = 0
        var indice = 0

        for aplicado in done.damage where aplicado.dealt > 0 {
            let paquete = aplicado.packet
            let origenes: [CGPoint]
            let color: UIColor
            let tamano: CGFloat
            switch paquete.source {
            case .gems:
                let tipo = paquete.gemType ?? 0
                origenes = step.cleared.filter { $0.gem.type == tipo }
                    .map { cellCenter($0.pos) }
                color = gemColor(tipo)
                tamano = golpe ? 38 : 34
            case .laneClear:
                let rayos = step.specials.filter { $0.kind == .laneClear }
                origenes = rayos.map { cellCenter($0.anchor) }
                color = rayos.count == 1 ? gemColor(rayos[0].type) : gold
                tamano = 40
            case .heartBlast:
                origenes = step.specials.filter { $0.kind == .heartBlast }
                    .map { cellCenter($0.anchor) }
                color = gold
                tamano = 52
            case .greenHeal:
                // Verde 4+ con vida llena pega 3: luz verde como gema.
                origenes = step.cleared.filter { $0.gem.type == 2 }
                    .map { cellCenter($0.pos) }
                color = gemColor(2)
                tamano = golpe ? 38 : 34
            }
            guard !origenes.isEmpty else { continue }
            let vuelo: TimeInterval = 0.25
            let luces = muestra(origenes, tope: 7)
            for (i, origen) in luces.enumerated() {
                lanzarOrbe(desde: origen, hasta: cristal, color: color,
                           retraso: retraso + Double(i) * 0.012, vuelo: vuelo,
                           tamano: tamano,
                           curva: (i + indice) % 2 == 0 ? 1 : -1)
            }
            let llegada = retraso + vuelo + Double(max(0, luces.count - 1)) * 0.012
            let numero = indice
            programar(llegada) { [weak self] in
                guard let self = self, self.partidaID == partida, self.inCombat
                else { return }
                self.impactoEnElCristal(aplicado, color: color, indice: numero,
                                        golpe: golpe, chain: chain)
            }
            fin = max(fin, llegada)
            retraso += 0.05   // los colores llegan en fila, no en montón
            indice += 1
        }

        // Lo tuyo viaja a tu tarjeta a la vez que el daño, sin alargar el
        // escalón: escudo, cura y las dos cargas.
        func aCasa(tipo: Int, destino: SKNode?, cuandoLlegue: @escaping () -> Void) {
            guard let destino = destino else { return }
            let origenes = step.cleared.filter { $0.gem.type == tipo }
                .map { cellCenter($0.pos) }
            guard !origenes.isEmpty else { return }
            let hasta = scenePosition(of: destino)
            for (i, origen) in muestra(origenes, tope: 4).enumerated() {
                lanzarOrbe(desde: origen, hasta: hasta, color: gemColor(tipo),
                           retraso: Double(i) * 0.015, vuelo: 0.27, tamano: 24,
                           curva: i % 2 == 0 ? -1 : 1)
            }
            fin = max(fin, 0.29)
            programar(0.29) { [weak self] in
                guard let self = self, self.partidaID == partida, self.inCombat
                else { return }
                cuandoLlegue()
            }
        }
        if done.kukuChargeGained > 0 {
            // Luz verde/azul a Kukú: se ve de dónde sale su carga.
            aCasa(tipo: 2, destino: kukuWrap) { [weak self] in
                self?.refreshKuku()
            }
            aCasa(tipo: 1, destino: kukuWrap) { [weak self] in
                self?.refreshKuku()
            }
        }
        if done.sunHealed > 0 || done.sunAbilityGained > 0 {
            aCasa(tipo: 6, destino: caonaWrap) { [weak self] in
                guard let self = self else { return }
                self.shownPlayerHP = self.combat?.playerHP
                SoundEngine.shared.play("heal", volume: 0.7)
                self.updateCombatHUD()
            }
        }
        if done.healed > done.sunHealed {
            aCasa(tipo: 2, destino: caonaWrap) { [weak self] in
                guard let self = self else { return }
                self.shownPlayerHP = self.combat?.playerHP
                SoundEngine.shared.play("heal", volume: 0.7)
                self.floatingText("♥ +\(done.healed - done.sunHealed)",
                                  at: self.offsetPoint(self.scenePosition(of: self.caonaWrap), up: 34),
                                  size: 18, color: self.gemColor(2))
                self.updateCombatHUD()
            }
        }
        if done.heartChargeGained > 0 {
            aCasa(tipo: 3, destino: heartChip) { [weak self] in
                guard let self = self else { return }
                self.shownHeartCharge = self.combat?.heartCharge
                self.updateCombatHUD()
            }
        }
        if done.gravityChargeGained > 0 {
            aCasa(tipo: 4, destino: gravityChip) { [weak self] in
                guard let self = self else { return }
                let antes = gravityMultiplierTenths(charge: self.shownGravityCharge ?? 0)
                self.shownGravityCharge = self.combat?.gravityCharge
                let ahora = gravityMultiplierTenths(charge: self.shownGravityCharge ?? 0)
                if ahora > antes {
                    // Subió de paso: se dice una vez, donde vive el número.
                    SoundEngine.shared.play("special", volume: 0.6)
                    if let chip = self.gravityChip {
                        self.floatingText(self.tx(.multiplierOnTurn, [GravityChip.texto(tenths: ahora)]),
                                          at: self.offsetPoint(self.scenePosition(of: chip), up: 30),
                                          size: 16, color: self.gemColor(4))
                    }
                }
                self.updateCombatHUD()
            }
        }
        return fin
    }

    /// Como mucho `tope` orígenes, repartidos por toda la forma y no los
    /// primeros: la luz tiene que salir de donde estalló el match entero.
    func muestra(_ puntos: [CGPoint], tope: Int) -> [CGPoint] {
        guard puntos.count > tope, tope > 0 else { return puntos }
        return (0..<tope).map { puntos[$0 * puntos.count / tope] }
    }

    func programar(_ t: TimeInterval, _ hacer: @escaping () -> Void) {
        run(SKAction.sequence([SKAction.wait(forDuration: max(0, t)),
                               SKAction.run(hacer)]))
    }

    /// Una luz en curva de Bézier cuadrática: sale de la gema, se abre un
    /// poco de la recta y entra al cristal acelerando. Pool con tope de 40
    /// vivas — si una cadena pide más, el golpe llega igual (los impactos
    /// van programados aparte) y solo se ven menos luces, nunca un tirón.
    func lanzarOrbe(desde: CGPoint, hasta: CGPoint, color: UIColor,
                    retraso: TimeInterval, vuelo: TimeInterval,
                    tamano: CGFloat, curva: CGFloat) {
        guard orbesVivas < 40 else { return }
        let orbe: SKSpriteNode
        if let reusada = orbPool.popLast() {
            orbe = reusada
        } else {
            orbe = safeSprite("spark", fallback: gold)
            orbe.blendMode = .add
        }
        orbesVivas += 1
        orbe.removeAllActions()
        orbe.size = CGSize(width: tamano, height: tamano)
        orbe.setScale(0.7)
        orbe.alpha = 0
        orbe.color = color
        orbe.colorBlendFactor = 1.0
        // 0.9.4: halo del color de la gema + núcleo blanco, para
        // que la luz se lea en vuelo sin tapar el tablero. Hijos
        // reusados del pool: cero nodos nuevos por frame.
        let halo: SKSpriteNode
        if let h = orbe.childNode(withName: "halo") as? SKSpriteNode {
            halo = h
        } else {
            halo = safeSprite("spark", fallback: gold)
            halo.name = "halo"
            halo.blendMode = .add
            halo.zPosition = -1
            orbe.addChild(halo)
        }
        halo.size = CGSize(width: tamano * 1.9, height: tamano * 1.9)
        halo.color = color
        halo.colorBlendFactor = 1.0
        halo.alpha = 0.38
        let nucleo: SKSpriteNode
        if let n = orbe.childNode(withName: "nucleo") as? SKSpriteNode {
            nucleo = n
        } else {
            nucleo = safeSprite("spark", fallback: gold)
            nucleo.name = "nucleo"
            nucleo.blendMode = .add
            nucleo.zPosition = 1
            orbe.addChild(nucleo)
        }
        nucleo.size = CGSize(width: tamano * 0.5, height: tamano * 0.5)
        nucleo.color = .white
        nucleo.colorBlendFactor = 1.0
        nucleo.alpha = 0.95
        orbe.position = desde
        orbe.zPosition = 16
        if orbe.parent == nil { effectsLayer.addChild(orbe) }

        let dx = hasta.x - desde.x, dy = hasta.y - desde.y
        let distancia = max(1, sqrt(dx * dx + dy * dy))
        // Control apartado de la recta y un pelo en contra de la gravedad:
        // la luz sube del tablero, no se arrastra por él.
        let desvio = min(72, distancia * 0.24) * curva
        let control = CGPoint(x: (desde.x + hasta.x) / 2 - dy / distancia * desvio
                                  - CGFloat(gravity.dx) * 22,
                              y: (desde.y + hasta.y) / 2 + dx / distancia * desvio
                                  - CGFloat(gravity.dy) * 22)
        let dur = max(0.05, vuelo)
        // Tipos explícitos y subexpresiones: sin esto, swiftc (Xcode 26.3)
        // no logra type-checkear la clausura en tiempo razonable (CI 0.4.0).
        let durF: CGFloat = CGFloat(dur)
        let viaja = SKAction.customAction(withDuration: dur) { nodo, t in
            let f: CGFloat = min(1, max(0, t / durF))
            let e: CGFloat = f * f * (3 - 2 * f)
            let u: CGFloat = 1 - e
            let a: CGFloat = u * u
            let b: CGFloat = 2 * u * e
            let c: CGFloat = e * e
            let x: CGFloat = a * desde.x + b * control.x + c * hasta.x
            let y: CGFloat = a * desde.y + b * control.y + c * hasta.y
            nodo.position = CGPoint(x: x, y: y)
        }
        orbe.run(SKAction.sequence([
            SKAction.wait(forDuration: max(0, retraso)),
            SKAction.fadeIn(withDuration: 0.03),
            SKAction.group([
                viaja,
                SKAction.sequence([
                    SKAction.scale(to: 1.35, duration: dur * 0.55),
                    SKAction.scale(to: 0.95, duration: dur * 0.45),
                ]),
            ]),
            SKAction.run { [weak self, weak orbe] in
                guard let self = self, let orbe = orbe else { return }
                orbe.removeFromParent()
                self.orbesVivas = max(0, self.orbesVivas - 1)
                if self.orbPool.count < 40 { self.orbPool.append(orbe) }
            },
        ]))
    }

    /// El instante que cuenta: la luz llegó, AHORA baja la barra, con su
    /// número, su destello y su sacudida. Si el cristal del culebrón se
    /// comió la mitad, se ve el escudo violeta comérsela — la regla se
    /// aprende mirando, no leyendo.
    func impactoEnElCristal(_ aplicado: AppliedDamage, color: UIColor,
                            indice: Int, golpe: Bool, chain: Int) {
        guard let c = combat else { return }
        shownEnemyHP = max(0, (shownEnemyHP ?? c.enemyHP + aplicado.dealt) - aplicado.dealt)
        let punto = scenePosition(of: enemyPortrait)
        SoundEngine.shared.play("hit", volume: golpe ? 0.95 : 0.7)
        reactToHit(strength: golpe ? 1.35 : 0.75 + CGFloat(min(3, chain - 1)) * 0.25
                   + CGFloat(min(40, aplicado.dealt)) / 90)
        sparks(at: punto, count: aplicado.packet.source == .gems ? 14 : 24, color: color)
        // 0.9.4: destello de impacto del color de la gema.
        let destello = SKShapeNode(circleOfRadius: 16)
        destello.fillColor = color.withAlphaComponent(0.45)
        destello.strokeColor = .white
        destello.lineWidth = 2
        destello.blendMode = .add
        destello.position = punto
        destello.zPosition = 17
        effectsLayer.addChild(destello)
        destello.run(SKAction.sequence([
            SKAction.group([SKAction.scale(to: 2.4, duration: 0.22),
                            SKAction.fadeOut(withDuration: 0.22)]),
            SKAction.removeFromParent(),
        ]))
        if c.bossShield && aplicado.packet.kind == .normal
            && aplicado.afterCrystal < aplicado.packet.raw {
            destelloDeCristal()
        }
        let grande = aplicado.dealt >= 34 || aplicado.packet.source != .gems
        floatingText("-\(aplicado.dealt)",
                     at: offsetPoint(punto, up: -6 + CGFloat(indice) * 13),
                     size: grande ? 31 : (golpe ? 26 : 22),
                     color: aplicado.packet.source == .gems ? color : gold)
        refreshCrystal(celebrate: true)
        updateCombatHUD()
    }

    func destelloDeCristal() {
        let escudo = SKShapeNode(circleOfRadius: attackRingRadius - 2)
        // 0.9.6: destello dorado, sin halo violeta circular.
        escudo.fillColor = gold.withAlphaComponent(0.18)
        escudo.strokeColor = gold
        escudo.lineWidth = 2.5
        escudo.zPosition = 6
        enemyPortraitWrap.addChild(escudo)
        escudo.run(SKAction.sequence([
            SKAction.group([SKAction.scale(to: 1.10, duration: 0.26),
                            SKAction.fadeOut(withDuration: 0.26)]),
            SKAction.removeFromParent(),
        ]))
    }

    // MARK: - El Corazón automático

    /// Diez cargas de guanín y se dispara solo, en serie si la cadena dio
    /// para dos: el corazón sale de su indicador, crece en el centro del
    /// tablero con su nombre, se estrella en el cristal, rompe las rocas,
    /// suelta las raíces y la cascada que deje puede cargar el siguiente.
    /// `busy` no se suelta en todo el bucle y la lógica garantiza que
    /// termina (cada disparo gasta 6 y las gemas son finitas) y que no se
    /// pega encima de un animal ya libre.
    func dispararCorazones(completion: @escaping () -> Void) {
        guard state == .playing, let evento = combat?.takeAutoHeart() else {
            syncShownCombat()
            updateCombatHUD()
            completion()
            return
        }
        tutorialEvent("heartAuto")
        let partida = partidaID
        shownHeartCharge = evento.chargeRemaining
        updateCombatHUD()
        SoundEngine.shared.play("special")
        haptic(.medium)

        let corazon = safeSprite("heart", fallback: gold)
        corazon.size = CGSize(width: 88, height: 88)
        corazon.position = heartChip.map { scenePosition(of: $0) } ?? boardCenter
        corazon.zRotation = uprightAngle(gravity)
        corazon.zPosition = 18
        corazon.setScale(0.35)
        effectsLayer.addChild(corazon)
        let sube = SKAction.move(to: boardCenter, duration: 0.24)
        sube.timingMode = .easeOut
        corazon.run(SKAction.group([sube, easeOutBackSuave(SKAction.scale(to: 1.0, duration: 0.24))]))
        setCaonaMood(.celebra)   // Corazón automático
        floatingText(tx(.heartBlast), at: offsetPoint(boardCenter, up: 78), size: 32, color: gold)

        programar(0.38) { [weak self] in
            guard let self = self, self.partidaID == partida else {
                corazon.removeFromParent()
                return
            }
            let cristal = self.scenePosition(of: self.enemyPortrait)
            let vuela = SKAction.move(to: cristal, duration: 0.20)
            vuela.timingMode = .easeIn
            corazon.run(SKAction.group([vuela, SKAction.scale(to: 0.62, duration: 0.20)]))
            self.programar(0.20) { [weak self] in
                guard let self = self, self.partidaID == partida else {
                    corazon.removeFromParent()
                    return
                }
                corazon.removeFromParent()
                SoundEngine.shared.play("hit")
                SoundEngine.shared.play("special", volume: 0.8)
                self.haptic(.heavy)
                self.shakeBoard(strength: 0.8)
                self.shownEnemyHP = max(0, (self.shownEnemyHP ?? evento.damageDealt)
                                            - evento.damageDealt)
                self.reactToHit(strength: 1.7)
                self.sparks(at: cristal, count: 24, color: self.gold)
                self.crystalShards(at: cristal, count: 8, fuerza: 1.1)
                self.floatingText("-\(evento.damageDealt)", at: cristal, size: 38,
                                  color: self.gold)
                // La limpieza es de la escena, como dice el contrato: todas
                // las rocas fuera y todas las raíces sueltas. 0.6.0: el
                // Corazón también suelta el lodo del sapo.
                let rocas = self.board.breakAllRocks()
                if !rocas.isEmpty { SoundEngine.shared.play("rock") }
                for roca in rocas {
                    self.sparks(at: self.cellCenter(roca.pos), count: 10, color: self.gold)
                    self.nodesByID[roca.gem.id]?.removeFromParent()
                    self.nodesByID[roca.gem.id] = nil
                }
                if !self.board.releaseAllRoots().isEmpty {
                    SoundEngine.shared.play("roots")
                }
                if !self.board.releaseAllMud().isEmpty {
                    SoundEngine.shared.play("roots")
                }
                self.refreshRootOverlays()
                self.refreshMudOverlays()
                self.refreshCrystal(celebrate: true)
                self.updateCombatHUD()
                let moved = self.board.settle(self.gravity)
                self.glow(moved)
                self.syncGemNodes(duration: 0.22, stagger: true, landing: true) { [weak self] in
                    guard let self = self else { return }
                    // Sin multiplicador y sin Golpe: nadie viró nada.
                    self.resolveMatches(chain: 1, cause: .power) { [weak self] _ in
                        guard let self = self else { return }
                        self.syncShownCombat()
                        self.updateCombatHUD()
                        // 0.9.5: vuelta al bucle (Kukú pudo
                        // cargarse con esta cascada).
                        self.dispararAutomaticos(completion: completion)
                    }
                }
            }
        }
    }

    // MARK: - El cristal por etapas

    /// Grietas a ≤75/50/25% del fragmento, en los tres animales: los tres
    /// están poseídos por un pedazo del corazón y verlo rajarse es la
    /// barra de vida que de verdad se mira (el escudo del culebrón es la
    /// regla mecánica; esto es el cuerpo). El brillo poseído baja con cada
    /// etapa y a un cuarto de vida las grietas laten. `celebrate` solo en
    /// el impacto que cruzó el umbral: fragmentos, sonido y una frase.
    func refreshCrystal(celebrate: Bool) {
        guard let c = combat else { return }
        let etapa = crystalStageFor(enemyHP: shownEnemyHP ?? c.enemyHP,
                                    maxHP: c.enemyMaxHP)
        let cambio = etapa != shownCrystalStage
        shownCrystalStage = etapa
        let arte: String?
        let nombre: String
        switch etapa {
        case .intact:     arte = nil;       nombre = tx(.crystalIntact)
        case .cracked:    arte = "cracks1"; nombre = tx(.crystalCracked)
        case .fractured:  arte = "cracks2"; nombre = tx(.crystalFractured)
        case .shattering: arte = "cracks3"; nombre = tx(.crystalShattering)
        case .liberated:  arte = nil;       nombre = tx(.crystalFree)
        }
        // 0.9.6: sin glow poseído violeta tras el portrait; la
        // etapa la dicen las grietas y la etiqueta.
        setText(crystalStageLabel, nombre)
        crystalStageLabel.fontColor = etapa == .liberated ? gold : HUDPalette.cristal
        if let arte = arte {
            if cambio || cracksNode.texture == nil {
                setSpriteImage(cracksNode, arte, fallback: .clear)
                cracksNode.size = enemyPortrait.size
            }
            cracksNode.isHidden = false
            if etapa == .shattering {
                if cracksNode.action(forKey: "cristalPulsa") == nil {
                    cracksNode.run(SKAction.repeatForever(SKAction.sequence([
                        SKAction.fadeAlpha(to: 0.82, duration: 0.5),
                        SKAction.fadeAlpha(to: 1.0, duration: 0.5),
                    ])), withKey: "cristalPulsa")
                }
            } else {
                cracksNode.removeAction(forKey: "cristalPulsa")
                cracksNode.alpha = 1
            }
        } else {
            cracksNode.removeAction(forKey: "cristalPulsa")
            cracksNode.isHidden = true
            cracksNode.alpha = 1
        }
        guard cambio, celebrate, etapa != .intact else { return }
        let punto = scenePosition(of: enemyPortrait)
        crystalShards(at: punto, count: etapa == .liberated ? 16 : 10,
                      fuerza: etapa == .shattering ? 1.3 : 1.0)
        SoundEngine.shared.play("rock", volume: 0.9)
        haptic(.heavy)
        let frase: String
        // El cristal cambia de etapa: Caona celebra.
        setCaonaMood(.celebra)
        switch etapa {
        case .cracked: frase = tx(.crystalCracksPhrase)
        case .fractured: frase = tx(.crystalBreakingPhrase)
        case .shattering: frase = tx(.crystalAlmostPhrase)
        default: frase = tx(.crystalFreePhrase)
        }
        floatingText(frase, at: offsetPoint(punto, up: attackRingRadius + 8),
                     size: 17, color: HUDPalette.cristal)
    }

    /// Fragmentos de cristal violeta que salen del medallón, giran y caen a
    /// favor de la gravedad del momento. Pool con tope, como todo lo demás.
    func crystalShards(at punto: CGPoint, count: Int, fuerza: CGFloat = 1) {
        for i in 0..<count {
            guard shardsVivas < 30 else { return }
            let pedazo: SKSpriteNode
            if let reusado = shardPool.popLast() {
                pedazo = reusado
            } else {
                pedazo = safeSprite(i % 2 == 0 ? "shard1" : "shard2",
                                    fallback: HUDPalette.cristal)
            }
            shardsVivas += 1
            pedazo.removeAllActions()
            let lado = CGFloat.random(in: 15...30) * min(1.4, fuerza)
            pedazo.size = CGSize(width: lado, height: lado)
            pedazo.setScale(1)
            pedazo.alpha = 1
            pedazo.zRotation = CGFloat.random(in: 0...(2 * .pi))
            pedazo.position = punto
            pedazo.zPosition = 17
            if pedazo.parent == nil { effectsLayer.addChild(pedazo) }
            let angulo = CGFloat.random(in: 0...(2 * .pi))
            let distancia = CGFloat.random(in: 44...118) * fuerza
            let t = Double.random(in: 0.5...0.8)
            let sale = SKAction.moveBy(x: cos(angulo) * distancia,
                                       y: sin(angulo) * distancia, duration: t)
            sale.timingMode = .easeOut
            let cae = SKAction.moveBy(x: CGFloat(gravity.dx) * 54,
                                      y: CGFloat(gravity.dy) * 54, duration: t)
            cae.timingFunction = { x in x * x }
            pedazo.run(SKAction.sequence([
                SKAction.group([
                    sale, cae,
                    SKAction.rotate(byAngle: CGFloat.random(in: -6...6), duration: t),
                    SKAction.sequence([SKAction.wait(forDuration: t * 0.55),
                                       SKAction.fadeOut(withDuration: t * 0.45)]),
                ]),
                SKAction.run { [weak self, weak pedazo] in
                    guard let self = self, let pedazo = pedazo else { return }
                    pedazo.removeFromParent()
                    self.shardsVivas = max(0, self.shardsVivas - 1)
                    if self.shardPool.count < 30 { self.shardPool.append(pedazo) }
                },
            ]))
        }
    }

    // MARK: - La pista

    /// Cinco segundos sin mover y una gema que sí cobra respira con un
    /// anillo dorado, con un punto suave en la celda de destino. La lógica
    /// prueba los swaps legales de verdad (rocas, raíces y caída incluidas)
    /// y prefiere el que suelta un especial; se llama una vez por quietud,
    /// nunca por frame, y se apaga al tocar, girar, mover o caer una línea.
    /// Si no hay swap que cobre, la pista honesta de este juego es virar.
    func mostrarPista() {
        guard state == .playing, !busy else { return }
        clearHint()
        guard let pista = board.findHint(gravity: gravity) else {
            floatingText(tx(.hintTurn),
                         at: boardCenter, size: 17, color: ink)
            return
        }
        // La que respira es la gema que hay que agarrar; si el swap es
        // contra un hueco, la gema es la otra.
        let desde = board.gem(at: pista.a) != nil ? pista.a : pista.b
        let hasta = desde == pista.a ? pista.b : pista.a
        guard let gema = board.gem(at: desde), let nodo = nodesByID[gema.id] else { return }
        hintGemID = gema.id
        let lado = max(14, cell * 1.04)
        let anillo = SKShapeNode(rectOf: CGSize(width: lado, height: lado), cornerRadius: 12)
        anillo.fillColor = gold.withAlphaComponent(0.10)
        anillo.strokeColor = gold
        anillo.lineWidth = 2.4
        anillo.position = cellCenter(desde)
        anillo.zRotation = uprightAngle(gravity)
        anillo.zPosition = 12
        effectsLayer.addChild(anillo)
        anillo.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.group([SKAction.fadeAlpha(to: 0.35, duration: 0.55),
                            SKAction.scale(to: 1.07, duration: 0.55)]),
            SKAction.group([SKAction.fadeAlpha(to: 1.0, duration: 0.55),
                            SKAction.scale(to: 1.0, duration: 0.55)]),
        ])))
        let punto = SKShapeNode(circleOfRadius: 6)
        punto.fillColor = HUDPalette.oroLuz
        punto.strokeColor = .clear
        punto.position = cellCenter(hasta)
        punto.zPosition = 12
        punto.alpha = 0.85
        effectsLayer.addChild(punto)
        punto.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.fadeAlpha(to: 0.25, duration: 0.55),
            SKAction.fadeAlpha(to: 0.9, duration: 0.55),
        ])))
        hintNodes = [anillo, punto]
        // Kukú guía silencioso (0.5.0): salta a la gema que conviene,
        // sin una palabra. Tutorial sin texto.
        let kuku = safeSprite("kuku-salta", fallback: gemColor(2))
        kuku.size = CGSize(width: 54, height: 45)
        kuku.position = CGPoint(x: cellCenter(desde).x, y: cellCenter(desde).y + cell * 0.9)
        kuku.zPosition = 13
        effectsLayer.addChild(kuku)
        hintNodes.append(kuku)
        kuku.run(SKAction.sequence([
            SKAction.group([
                SKAction.moveBy(x: 0, y: 16, duration: 0.22),
                SKAction.scale(to: 1.12, duration: 0.22),
            ]),
            SKAction.group([
                SKAction.moveBy(x: 0, y: -16, duration: 0.22),
                SKAction.scale(to: 1.0, duration: 0.22),
            ]),
        ]))
        kukuNode = kuku
        nodo.zPosition = 3
        nodo.run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.10, duration: 0.55),
            SKAction.scale(to: 1.0, duration: 0.55),
        ])), withKey: "pista")
    }

    func clearHint() {
        for nodo in hintNodes { nodo.removeFromParent() }
        hintNodes = []
        kukuNode = nil
        if let id = hintGemID, let nodo = nodesByID[id] {
            nodo.removeAction(forKey: "pista")
            if !busy {
                nodo.setScale(1)
                nodo.zPosition = 0
            }
        }
        hintGemID = nil
    }
}
