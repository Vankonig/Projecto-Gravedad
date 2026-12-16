import SpriteKit
import UIKit

// Borikén 1.0.0 — capa final: Retos, Guerra/Cooperativo, Galería,
// logros, FIN/créditos, splash liberado. Reusa motor de combate.
var v100Mode = ""            // reloj / los100 / bossrush / guerra / coop
var v100Queue: [Int] = []    // nodos pendientes (Los100/BossRush/Coop)
var v100Diff: Difficulty = .normal
var v100TimeLeft = 0.0
var v100TimerLabel: SKLabelNode? = nil
var v100GalleryPage = 0
var v100WeakHit = false
var v100GuerraHP = [300, 300]
var v100GuerraTurn = 0
/// 1.0.0 b30 (William): en Los 100 y Boss Rush el próximo
/// enemigo va CORRIDO — no se resetean corazones ni barras
/// de Kukú/Caona; todo queda como estaba al ganar.
var v100Carry: (hp: Int, maxHP: Int, ability: Int, abilityGain: Int,
                kuku: Int, heart: Int, gravity: Int,
                usedFreeze: Bool, usedFourSkies: Bool)? = nil

enum V100 {
    static let animals = ["Juey","Culebrón","Múcaro","Sapo Concho","Cotorra del Yunque","Murciélago","Manatí","Carey","Iguana de Mona","Guaraguao"]
    static let liberatedArt = ["liberado-juey","liberado-culebron","liberado-mucaro","liberado-sapo-concho","liberado-cotorra","liberado-murcielago","liberado-manati","liberado-carey","liberado-iguana","liberado-guaraguao"]
    static let gallery: [(String,String,String)] = [
        ("historia-1","La Isla del Encanto","1.0.0"),("historia-2","La llegada del Quebrantador","1.0.0"),
        ("historia-3","La última esperanza","1.0.0"),("historia-4","El gran corazón","1.0.0"),
        ("intro-1.0.0","Intro","1.0.0"),("quebrantador-derrotado","La luz volvió a Borikén","1.0.0"),
        ("fin","FIN","1.0.0"),("liberado-juey","Juey","1.0.0"),("liberado-culebron","Culebrón","1.0.0"),
        ("liberado-mucaro","Múcaro","1.0.0"),("liberado-sapo-concho","Sapo Concho","1.0.0"),("liberado-cotorra","Cotorra","1.0.0"),
        ("liberado-murcielago","Murciélago","1.0.0"),("liberado-manati","Manatí","1.0.0"),("liberado-carey","Carey","1.0.0"),
        ("liberado-iguana","Iguana de Mona","1.0.0"),("liberado-guaraguao","Guaraguao","1.0.0"),
        ("intro-0.7.2","Intro mina","0.7.2"),("diario-caona","Caona","0.9.7"),("diario-kuku","Kukú","0.9.7"),
        ("diario-quebrantador","El Quebrantador","0.9.7"),("diario-sombras","Sombras","0.9.7"),
        ]  // 1.0.7: los 3 portraits de sombras salen de Galería; quedan en el Diario
    // 1.0.7: 24 logros (9 nuevos challenging, ninguno de
    // multijugador). Nombres cortos: caben DENTRO del botón.
    static let achievementsES = ["Libera al Juey","Libera 5 animales","Libera los 10 animales","Termina en Normal","Termina en Hard","Termina en Caos","Gana Boss Rush","Reloj: 1,000 puntos","Los 100: llega a 50","Los 100: llega a 100","Cadena x5","Boss sin perder corazón","20 sombras finales","Derrota las 3 fases","Galería completa","Reloj: 2,500 puntos","Reloj: 5,000 puntos","Cadena x7","Cadena x10","Boss Rush en Hard","Boss Rush en Caos","Los 100 Caos: 50","10 animales en Caos","Caos: 133 nodos"]
    static let achievementsEN = ["Free the Juey","Free 5 animals","Free all 10 animals","Finish on Normal","Finish on Hard","Finish on Chaos","Win Boss Rush","Clock: 1,000 points","The 100: reach 50","The 100: reach 100","Chain x5","Boss, no heart lost","20 final shadows","Defeat the 3 phases","Full Gallery","Clock: 2,500 points","Clock: 5,000 points","Chain x7","Chain x10","Boss Rush on Hard","Boss Rush on Chaos","The 100 Chaos: 50","10 animals on Chaos","Chaos: 133 nodes"]
    static func weakGem(level: Int) -> Int { level >= 11 ? Board.sunType : (max(1,level)-1) % 5 }  // 1.0.7: Quebrantador débil al Sol
    static func finished(_ d: Difficulty, _ p: GameProgress) -> Bool {
        switch d { case .normal: return p.nodesLiberated.contains(133)
        case .hard: return p.nodesHardLiberated.contains(133)
        case .chaos: return p.nodesChaosLiberated.contains(133) }
    }
    static func finishedAny(_ p: GameProgress) -> Bool { finished(.normal,p)||finished(.hard,p)||finished(.chaos,p) }
}

extension GameScene {
    func t100(_ es: String, _ en: String) -> String { language == .es ? es : en }
    /// 1.0.9 (William): salir de Contra el Reloj limpia TODO su
    /// estado. Sin esto v100Mode seguía en "reloj" en Free Mode/
    /// Adventure (relojes spawneando) y el label del tiempo se
    /// quedaba visible encima de Los 100/Boss Rush.
    func v100HideTimer() {
        v100TimerLabel?.removeAllActions()
        v100TimerLabel?.removeFromParent()
        v100TimerLabel = nil
    }
    func v100ClearModeState() {
        v100Mode = ""; v100Queue = []; v100Carry = nil
        v100TimeLeft = 0; v100HideTimer()
    }
    func v100Screen(title: String, items: [(String,String,Bool)]) {
        state = .menu; hudNode.isHidden = true; setCaonaHUDVisible(false)
        clearGems(); setBoardVisible(false); setBackground("fondo-mapa-ceiba")
        let node = makeContainedMenu(panelHeight: 510, dim: 0.0)
        // 1.0.3: TODOS los títulos (Retos/Los 100/Boss Rush/Logros/
        // Multijugador/Galería/Créditos) bajan dentro del recuadro,
        // centrados y sin tocar el marco ni el primer botón.
        // 1.1.0: MULTIJUGADOR tiene 12 letras; con >12 caía en 26 pt y
        // partía la R. Título largo = 20 pt, una sola línea, centrado.
        let longTitle = title.count >= 12
        let ttl = makeLabel(title, size: longTitle ? 20 : 26, color: gold,
                            display: true, singleLine: true)
        ttl.position = CGPoint(x: 0, y: longTitle ? 174 : 182); node.addChild(ttl)
        let many = items.count > 6
        let step: CGFloat = many ? 40 : 58
        let y0 = CGFloat(items.count - 1) * step / 2 - 45
        for (i, it) in items.enumerated() {
            let b = makeButton(name: it.0, text: it.1, width: 224,
                               height: many ? 36 : 46,
                               fontSize: many ? 15 : 17, active: it.2)
            b.position = CGPoint(x: 0, y: y0 - CGFloat(i) * step)
            if !it.2 { b.alpha = 0.45 }
            node.addChild(b)
        }
    }
    /// Contra el Reloj: tiempo restante GRANDE y centrado en
    /// la franja de arriba (de lado, centrado en su franja).
    /// Fuera del modo se esconde.
    func v100PlaceTimer(x: CGFloat, y: CGFloat, size: CGFloat) {
        guard v100Mode == "reloj" else { v100TimerLabel?.isHidden = true; return }
        if v100TimerLabel == nil {
            let l = makeLabel("1:30", size: 40, color: gold, display: true)
            l.zPosition = 5
            hudNode.addChild(l)
            v100TimerLabel = l
        }
        guard let l = v100TimerLabel else { return }
        if l.parent !== hudNode { l.removeFromParent(); hudNode.addChild(l) }
        l.isHidden = false
        l.fontSize = size
        moveHUD(l, to: CGPoint(x: x, y: y), animated: false)
        v100RefreshTimer()
    }
    func v100RefreshTimer() {
        guard let l = v100TimerLabel else { return }
        let t = max(0, Int(v100TimeLeft.rounded(.up)))
        l.text = String(format: "%d:%02d", t / 60, t % 60)
        l.fontColor = v100TimeLeft <= 10
            ? UIColor(red: 1, green: 0.35, blue: 0.3, alpha: 1) : gold
    }
    func showChallenges() {
        v100ClearModeState()  // 1.0.9: ningún modo anterior viaja
        if !UserDefaults.standard.bool(forKey: "v101MiniRetosSeen") {
            UserDefaults.standard.set(true, forKey: "v101MiniRetosSeen")
            v101TutPage = 6; showTutorial101(returnTo: "menu"); return
        }
        let br = V100.finished(.normal, visibleProgress) || V100.finished(.hard, visibleProgress) || V100.finished(.chaos, visibleProgress)
        v100Screen(title: t100("RETOS","CHALLENGES"), items: [
            ("btnVReloj", t100("Contra el Reloj","Against the Clock"), true),
            ("btnV100", t100("Los 100","The 100"), true),
            ("btnVBossRush", "Boss Rush", br),
            ("btnVLogros", t100("Logros","Achievements"), true),
            ("btnMenu", tx(.back), true)])
    }
    func showGuerraMenu() {
        v100ClearModeState()  // 1.0.9: ningún modo anterior viaja
        if !UserDefaults.standard.bool(forKey: "v101MiniMultiSeen") {
            UserDefaults.standard.set(true, forKey: "v101MiniMultiSeen")
            v101TutPage = 6; showTutorial101(returnTo: "menu"); return
        }
        v100Screen(title: t100("MULTIJUGADOR","MULTIPLAYER"), items: [
            ("btnVGuerra", "Sombra VS", true),
            ("btnVCoop", "Co-op", true),
            ("btnMenu", tx(.back), true)])
    }
    func showGallery() {
        v100ClearModeState()  // 1.0.9: ningún modo anterior viaja
        let unlocked = V100.finishedAny(visibleProgress) || devUnlockAll
        if !unlocked {
            v100Screen(title: t100("GALERÍA","GALLERY"), items: [
                ("btnVLocked", t100("Termina el juego para abrirla","Finish the game to open it"), false),
                ("btnMenu", tx(.back), true)]); return
        }
        SoundEngine.shared.play("galeria", volume: 0.6)
        let idx = ((v100GalleryPage % V100.gallery.count) + V100.gallery.count) % V100.gallery.count
        let g = V100.gallery[idx]
        state = .menu; hudNode.isHidden = true; setCaonaHUDVisible(false)
        clearGems(); setBoardVisible(false); setBackground("fondo-menu-noche")
        let node = makeContainedMenu(panelHeight: 510, dim: 0.0)
        let ttl = makeLabel(t100("GALERÍA","GALLERY"), size: 28, color: gold, display: true)
        ttl.position = CGPoint(x: 0, y: 182); node.addChild(ttl)
        let foto = safeSprite(g.0); foto.size = CGSize(width: 190, height: 250)
        foto.position = CGPoint(x: 0, y: 32); foto.name = "btnVFoto"; registerHit(foto, width: 190, height: 250)
        node.addChild(foto)
        let cap = makeLabel("\(g.1) · \(g.2)", size: 16, color: gold, wrapWidth: 240)
        cap.position = CGPoint(x: 0, y: -112); node.addChild(cap)
        for (name, text, x) in [("btnVGalPrev","‹",-90.0),("btnMenu",tx(.back),0.0),("btnVGalNext","›",90.0)] {
            let b = makeButton(name: name, text: text, width: name=="btnMenu" ? 120 : 64, height: 46, fontSize: 17)
            b.position = CGPoint(x: x, y: -168); node.addChild(b)
        }
        let log = makeButton(name: "btnVLogros", text: t100("Logros","Achievements"), width: 180, height: 42, fontSize: 16)
        log.position = CGPoint(x: 0, y: -220); node.addChild(log)
    }
    func showAchievements() {
        v100ClearModeState()  // 1.0.9: ningún modo anterior viaja
        // 1.0.7: todo centrado DENTRO del cuadro: título, cuenta
        // X/24, 8 logros por página (3 páginas) y Siguiente/Atrás
        // en fila, simétrico dentro del marco del panel.
        let done = v100AchievementStates()
        let names = language == .es ? V100.achievementsES : V100.achievementsEN
        let page = ((v100GalleryPage % 3) + 3) % 3
        state = .menu; hudNode.isHidden = true; setCaonaHUDVisible(false)
        clearGems(); setBoardVisible(false); setBackground("fondo-mapa-ceiba")
        let node = makeContainedMenu(panelHeight: 510, dim: 0.0)
        let ttl = makeLabel(t100("LOGROS","ACHIEVEMENTS"), size: 26, color: gold, display: true)
        ttl.position = CGPoint(x: 0, y: 196); node.addChild(ttl)
        let cuenta = makeLabel("\(done.filter { $0 }.count) / \(names.count) · \(page + 1)/3",
                               size: 15, color: ink)
        cuenta.position = CGPoint(x: 0, y: 166); node.addChild(cuenta)
        for i in (page*8)..<min(names.count, page*8+8) {
            let b = makeButton(name: "btnVLogroItem",
                text: (done[i] ? "✓ " : "· ") + names[i],
                width: 224, height: 38, fontSize: 14,
                active: done[i], smallText: true)
            b.position = CGPoint(x: 0, y: 126 - CGFloat(i - page*8) * 42)
            if !done[i] { b.alpha = 0.55 }
            node.addChild(b)
        }
        let next = makeButton(name: "btnVLogrosPage", text: t100("Siguiente","Next"),
                              width: 108, height: 44, fontSize: 15, active: true)
        next.position = CGPoint(x: -58, y: -214); node.addChild(next)
        let back = makeButton(name: "btnMenu", text: tx(.back),
                              width: 108, height: 44, fontSize: 15)
        back.position = CGPoint(x: 58, y: -214); node.addChild(back)
    }
    func v100AchievementStates() -> [Bool] {
        let p = visibleProgress; let d = UserDefaults.standard
        let reloj = d.integer(forKey:"v100RelojRecord")
        let cadena = max(d.integer(forKey:"recordCadena"),
                         d.bool(forKey:"v100Chain5") ? 5 : 0)
        return [p.isLiberated(1), (1...10).filter{p.isLiberated($0)}.count >= 5,
            (1...10).allSatisfy{p.isLiberated($0)}, V100.finished(.normal,p),
            V100.finished(.hard,p), V100.finished(.chaos,p),
            d.bool(forKey:"v100BossRush"), reloj >= 1000,
            d.integer(forKey:"v100Los100") >= 50, d.integer(forKey:"v100Los100") >= 100,
            cadena >= 5, d.bool(forKey:"v100NoHeart"),
            (111...130).allSatisfy{p.nodesLiberated.contains($0)},
            V100.finishedAny(p), V100.finishedAny(p),
            reloj >= 2500, reloj >= 5000, cadena >= 7, cadena >= 10,
            d.bool(forKey:"v107BossRushHard"), d.bool(forKey:"v107BossRushCaos"),
            d.integer(forKey:"v107Los100Caos") >= 50,
            [11,22,33,44,55,66,77,88,99,110].allSatisfy{p.nodesChaosLiberated.contains($0)},
            p.nodesChaosLiberated.count >= 133]
    }
    func showDiffPicker(mode: String) {
        v100HideTimer(); v100TimeLeft = 0  // 1.0.9
        v100Mode = mode
        let brN = V100.finished(.normal, visibleProgress), brH = V100.finished(.hard, visibleProgress), brC = V100.finished(.chaos, visibleProgress)
        let gate = mode == "bossrush"
        v100Screen(title: mode == "los100" ? t100("LOS 100","THE 100") : "BOSS RUSH", items: [
            ("btnVDiffNormal", tx(.difficultyNormal), !gate || brN || devUnlockAll),
            ("btnVDiffHard", tx(.difficultyHard), !gate || brH || devUnlockAll),
            ("btnVDiffChaos", tx(.difficultyChaos), !gate || brC || devUnlockAll),
            ("btnVChallenges", tx(.back), true)])
    }
    func startV100Queue() {
        guard let node = v100Queue.first else { v100Mode = ""; showMenu(); return }
        startCombat(level: node, difficulty: v100Diff)
        beginCombat()
        if (v100Mode == "los100" || v100Mode == "bossrush"),
           let carry = v100Carry, var c = combat {
            // Corrido: corazones y barras tal como quedaron
            // (después de beginCombat, para que el amuleto no
            // resetee la vida ni rellene barras cada enemigo).
            c.playerHP = carry.hp; c.playerMaxHP = carry.maxHP
            c.abilityCharge = carry.ability
            c.abilityGainPercent = carry.abilityGain
            c.kukuCharge = carry.kuku
            c.heartCharge = carry.heart
            c.gravityCharge = carry.gravity
            c.usedFreeze = carry.usedFreeze
            c.usedFourSkies = carry.usedFourSkies
            combat = c; syncShownCombat(); updateHUD()
        }
        if v100Mode == "coop" {
            // Vida x3 contra las 3 etapas.
            if var c = combat { c.enemyHP *= 3; combat = c }
        }
    }
    func showSplashArt(_ art: String, title: String, text: String, button: String) {
        // 1.0.8 (William): animal liberado GRANDE, pantalla completa.
        state = .menu; hudNode.isHidden = true; setCaonaHUDVisible(false)
        clearGems(); setBoardVisible(false)
        SoundEngine.shared.startMusic("musica-ceiba")
        let node = makeOverlay(dim: 0)
        node.position = CGPoint(x: size.width / 2, y: size.height / 2)
        node.zRotation = 0
        let foto = safeSprite(art)
        if let tex = foto.texture, tex.size().width > 0 {
            let s = max(size.width / tex.size().width,
                        size.height / tex.size().height)
            foto.size = CGSize(width: tex.size().width * s,
                               height: tex.size().height * s)
        } else {
            foto.size = size
        }
        foto.position = .zero; foto.zPosition = -2
        node.addChild(foto)
        let shade = SKSpriteNode(color: UIColor.black.withAlphaComponent(0.45),
                                 size: CGSize(width: size.width, height: 240))
        shade.position = CGPoint(x: 0, y: -size.height / 2 + 120)
        shade.zPosition = -1
        node.addChild(shade)
        let ttl = makeLabel(title, size: 30, color: gold,
                            wrapWidth: size.width - 48, display: true)
        ttl.position = CGPoint(x: 0, y: -size.height / 2 + 176); node.addChild(ttl)
        let txt = makeLabel(text, size: 16, color: ink, wrapWidth: size.width - 64)
        txt.position = CGPoint(x: 0, y: -size.height / 2 + 128); node.addChild(txt)
        let b = makeButton(name: button, text: tx(.back), width: 180, height: 50, fontSize: 18, active: true)
        b.position = CGPoint(x: 0, y: -size.height / 2 + 62); node.addChild(b)
    }
    func showFin() {
        SoundEngine.shared.play("fin", volume: 0.8)
        showSplashArt("fin", title: "FIN",
            text: t100("Los animales quedaron libres y el gran corazón de la isla volvió a latir.",
                       "The animals were free and the island's great heart beat again."),
            button: "btnVFinTap")
        SoundEngine.shared.startMusic("musica-fin")
    }
    func showCredits() {
        v100Screen(title: t100("CRÉDITOS","CREDITS"), items: [
            ("btnVLocked","Vankonig Studios",true),
            ("btnVLocked", t100("Historia y diseño: William","Story and design: William"), true),
            ("btnVLocked","Borikén: El Corazón Roto",true),
            ("btnMenu", tx(.back), true)])
    }
    func handleV100(_ name: String) -> Bool {
        switch name {
        case "btnVChallenges": playStone(); showChallenges(); return true
        case "btnVGuerraMenu": playStone(); showGuerraMenu(); return true
        case "btnVGallery": playStone(); v100GalleryPage = 0; showGallery(); return true
        case "btnVLogros": playStone(); v100GalleryPage = 0; showAchievements(); return true
        case "btnVLogrosPage": playStone(); v100GalleryPage += 1; showAchievements(); return true
        case "btnVGalPrev": playStone(); v100GalleryPage -= 1; showGallery(); return true
        case "btnVGalNext": playStone(); v100GalleryPage += 1; showGallery(); return true
        case "btnVFoto":
            let idx = ((v100GalleryPage % V100.gallery.count) + V100.gallery.count) % V100.gallery.count
            showSplashArt(V100.gallery[idx].0, title: V100.gallery[idx].1, text: V100.gallery[idx].2, button: "btnVGallery")
            return true
        case "btnVReloj":
            playStone(); v100Mode = "reloj"; v100TimeLeft = 90
            setBoardVisible(true); startGame(); placeHUD(animated: false)
            floatingText(t100("¡Rompe el reloj de piedra!","Break the stone clock!"), at: boardCenter, size: 18, color: gold)
            return true
        case "btnV100": playStone(); showDiffPicker(mode: "los100"); return true
        case "btnVBossRush": playStone(); showDiffPicker(mode: "bossrush"); return true
        case "btnVDiffNormal","btnVDiffHard","btnVDiffChaos":
            v100Diff = name == "btnVDiffNormal" ? .normal : name == "btnVDiffHard" ? .hard : .chaos
            v100Carry = nil   // corrida nueva: se arranca fresco
            playStone()
            if v100Mode == "los100" {
                v100Queue = (0..<100).map { _ in [11,22,33,44,55,66,77,88,99,110,1,12,23,34,45,56,67,78,89,100].randomElement() ?? 1 }
            } else {
                v100Queue = [11,22,33,44,55,66,77,88,99,110,131,132,133]
            }
            startV100Queue(); return true
        case "btnVGuerra":
            // 2P REAL misma pantalla dividida, sin gravedad:
            // negra abajo vs violeta arriba, matches atacan
            // a la contraria (GameSceneMulti.swift).
            startMulti("guerra"); return true
        case "btnVCoop":
            // 2P REAL: dos tableros vs Quebrantador 3 fases
            // vida x3 compartida.
            startMulti("coop"); return true
        case "btnVHistoria":
            if V100.finishedAny(visibleProgress) || devUnlockAll {
                playStone(); storyIntroPage = 0; showStoryIntro()
            } else {
                SoundEngine.shared.play("locked-stone", volume: 0.6); haptic(.rigid)
                floatingText(t100("Termina Adventure para verla","Finish Adventure to watch it"), at: boardCenter, size: 16, color: ink)
            }
            return true
        case "btnVCreditos": playStone(); showCredits(); return true
        case "btnVFinTap":
            // FIN -> intro con popup Boss Rush + Galería (solo 1ª vez).
            let d = UserDefaults.standard
            showTitle()
            if !d.bool(forKey: "v100PopupVisto") {
                d.set(true, forKey: "v100PopupVisto")
                run(SKAction.sequence([SKAction.wait(forDuration: 0.4), SKAction.run { [weak self] in
                    guard let self = self else { return }
                    self.floatingText(self.t100("¡Boss Rush y Galería desbloqueados!","Boss Rush and Gallery unlocked!"),
                                      at: self.boardCenter, size: 20, color: self.gold)
                    SoundEngine.shared.play("logro", volume: 0.8)
                }]))
            }
            return true
        case "btnVFinGo": playStone(); showFin(); return true
        case "btnVSplashNext": playStone(); showMap(); return true
        case "btnVLogroItem": playStone(); return true
        case "btnVLocked": SoundEngine.shared.play("locked-stone", volume: 0.5); return true
        default: return false
        }
    }
    /// Victoria de combate 1.0.0: colas de modos, splash liberado, FIN.
    func v100CombatVictory(spec: LevelSpec) -> Bool {
        let node = currentNode()
        // Logro: boss derrotado con los corazones llenos.
        if AdventureLoop.isBossNode(node), let c = combat,
           c.playerHP >= c.playerMaxHP {
            UserDefaults.standard.set(true, forKey:"v100NoHeart")
        }
        if v100Mode == "los100" || v100Mode == "bossrush" || v100Mode == "coop" {
            if !v100Queue.isEmpty { v100Queue.removeFirst() }
            let doneCount = v100Mode == "los100" ? 100 - v100Queue.count : 0
            let d = UserDefaults.standard
            if v100Mode == "los100" {
                d.set(max(d.integer(forKey:"v100Los100"), doneCount), forKey:"v100Los100")
                if v100Diff == .chaos {
                    d.set(max(d.integer(forKey:"v107Los100Caos"), doneCount), forKey:"v107Los100Caos")
                }
                if var c = combat { c.playerHP = min(c.playerMaxHP + 1, c.playerHP + 1); combat = c }
            }
            if (v100Mode == "los100" || v100Mode == "bossrush"),
               let c = combat {
                // Guardar estado para el próximo enemigo corrido.
                v100Carry = (c.playerHP, c.playerMaxHP, c.abilityCharge,
                             c.abilityGainPercent, c.kukuCharge,
                             c.heartCharge, c.gravityCharge,
                             c.usedFreeze, c.usedFourSkies)
            }
            state = .combatEnd
            run(SKAction.sequence([SKAction.wait(forDuration: 0.8), SKAction.run { [weak self] in
                guard let self = self else { return }
                if v100Queue.isEmpty {
                    if v100Mode == "bossrush" {
                        d.set(true, forKey:"v100BossRush")
                        if v100Diff == .hard { d.set(true, forKey:"v107BossRushHard") }
                        if v100Diff == .chaos { d.set(true, forKey:"v107BossRushCaos") }
                    }
                    v100Mode = ""; v100Carry = nil; self.showMenu()
                } else { self.startV100Queue() }
            }]))
            return true
        }
        if AdventureLoop.isBossNode(node), node <= 110 {
            let lvl = AdventureLoop.bossLevel(forNode: node)
            state = .combatEnd
            run(SKAction.sequence([SKAction.wait(forDuration: 0.8), SKAction.run { [weak self] in
                guard let self = self else { return }
                self.showSplashArt(V100.liberatedArt[max(0,min(9,lvl-1))],
                    title: V100.animals[max(0,min(9,lvl-1))],
                    text: self.t100("¡Liberado!","Freed!"), button: "btnVSplashNext")
            }]))
            return true
        }
        if node == 133 {
            state = .combatEnd
            run(SKAction.sequence([SKAction.wait(forDuration: 0.8), SKAction.run { [weak self] in
                guard let self = self else { return }
                self.showSplashArt("quebrantador-derrotado",
                    title: self.t100("La luz volvió a Borikén","The light returned to Borikén"),
                    text: self.t100("Después de una dura batalla entre el bien y el mal, Caona y Kukú derrotaron a El Quebrantador.",
                                    "After a hard battle between good and evil, Caona and Kukú defeated El Quebrantador."),
                    button: "btnVFinGo")
            }]))
            return true
        }
        return false
    }
    func v100Tick(_ dt: TimeInterval) {
        if v100WeakHit {
            v100WeakHit = false
            floatingText(t100("¡Débil!","Weak!"), at: boardCenter, size: 22, color: gold)
        }
        if v100Mode == "reloj", state == .playing {
            v100TimeLeft -= dt
            v100RefreshTimer()
            if v100TimeLeft <= 0 {
                v100ClearModeState()  // 1.0.9
                let d = UserDefaults.standard
                let record = max(d.integer(forKey:"v100RelojRecord"), score)
                d.set(record, forKey:"v100RelojRecord")
                SoundEngine.shared.play("reloj", volume: 0.8)
                // 1.0.2: menú de fin centrado con puntuación,
                // récord y reintentar (no vuelta directa al menú).
                v100Screen(title: t100("¡SE ACABÓ EL TIEMPO!","TIME'S UP!"), items: [
                    ("btnVLocked", t100("Puntuación: \(score)","Score: \(score)"), true),
                    ("btnVLocked", t100("Récord: \(record)","Record: \(record)"), true),
                    ("btnVReloj", t100("Reintentar","Retry"), true),
                    ("btnMenu", tx(.back), true)])
            }
        }
    }
}
