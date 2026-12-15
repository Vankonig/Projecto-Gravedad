import SpriteKit
import UIKit

// Borikén 1.0.1 QoL — tutorial con fotos, mapa por páginas y
// ajustes de accesibilidad. Todo piedra/oro, centrado, ES/EN.
var v101MapPage = -1          // 0: animales 1-5, 1: 6-10, 2: sombras/Quebrantador
var v101TutPage = 0
var v101TutReturn = "settings" // settings / pause / level1 / menu

extension GameScene {
    // MARK: - Tutorial con fotos
    var v101TutorialPages: [(String, String, String)] {
        // (foto, título ES/EN, texto ES/EN) — 2-3 líneas centradas
        [
            ("historia-3", t100("Gravedad", "Gravity"),
             t100("Vira el celular y la gravedad cambia. Intercambia gemas solo de lado a lado, nunca contra la gravedad.",
                  "Tilt the phone and gravity changes. Swap gems only sideways, never against gravity.")),
            ("gema-cemi-grande", t100("Gemas", "Gems"),
             t100("Roja pega fuerte, azul carga supers y a Kukú, verde 4+ da corazón, dorada carga el Corazón y violeta multiplica la gravedad.",
                  "Red hits hard, blue charges supers and Kukú, green 4+ gives a heart, gold charges the Heart and violet multiplies gravity.")),
            ("diario-kuku", "Kukú",
             t100("Kukú carga con gemas verdes y azules. Al llenarse vuela solo, rompe una fila y canta co-quí.",
                  "Kukú charges with green and blue gems. When full he flies on his own, breaks a row and sings co-quí.")),
            ("diario-caona", t100("Poderes de Caona", "Caona's powers"),
             t100("Toque con media barra: Tiempo Quieto. Mantén con barra llena: Cuatro Cielos hace matches solo. Cada super, una vez por pelea.",
                  "Tap at half bar: Still Time. Hold at full bar: Four Skies matches on its own. Each super, once per fight.")),
            ("gema-sol-grande", t100("Amuletos y especiales", "Amulets and specials"),
             t100("Solo 1 amuleto por pelea. La Cemí y el Sol son comodines raros: rómpelos en un match para su golpe especial.",
                  "Only 1 amulet per fight. The Cemí and the Sun are rare wildcards: break them in a match for their special hit.")),
            ("diario-quebrantador", t100("Enemigos y debilidades", "Enemies and weaknesses"),
             t100("Cada animal y sombra tiene una gema débil: ese color pega doble. El Quebrantador no tiene debilidad. Libera, no mates.",
                  "Every animal and shadow has a weak gem: that color hits double. El Quebrantador has no weakness. Free them, don't kill them.")),
            ("reloj-piedra-gema", t100("Retos y 2 jugadores", "Challenges and 2 players"),
             t100("En Contra el Reloj rompe el reloj de piedra para ganar tiempo. En Sombra VS y Co-op juegan dos en la misma pantalla, sin girar.",
                  "In Against the Clock break the stone clock to gain time. In War and Cooperative two play on one screen, no tilting.")),
        ]
    }

    func showTutorial101(returnTo: String) {
        v101TutReturn = returnTo
        state = .paused
        let pages = v101TutorialPages
        v101TutPage = max(0, min(pages.count - 1, v101TutPage))
        let page = pages[v101TutPage]
        let node = makeContainedMenu(panelHeight: 510, dim: 0.55)
        let ttl = makeLabel(page.1, size: 26, color: gold, wrapWidth: 240, display: true)
        ttl.position = CGPoint(x: 0, y: 205); node.addChild(ttl)
        let foto = safeSprite(page.0)
        foto.size = CGSize(width: 200, height: 200)
        foto.position = CGPoint(x: 0, y: 80); node.addChild(foto)
        let txt = makeLabel(page.2, size: 16, color: ink, wrapWidth: 240)
        txt.position = CGPoint(x: 0, y: -65); node.addChild(txt)
        let count = makeLabel("\(v101TutPage + 1) / \(pages.count)", size: 15, color: gold)
        count.position = CGPoint(x: 0, y: -135); node.addChild(count)
        for (name, text, x, w) in [("btnTutPrev", "‹", -92.0, 64.0),
                                   ("btnTutClose", t100("Cerrar", "Close"), 0.0, 116.0),
                                   ("btnTutNext", "›", 92.0, 64.0)] {
            let b = makeButton(name: name, text: text, width: CGFloat(w), height: 46, fontSize: 17, active: name == "btnTutClose")
            b.position = CGPoint(x: CGFloat(x), y: -185); node.addChild(b)
        }
        let x = makeButton(name: "btnTutClose", text: "✕", width: 48, height: 42, fontSize: 17)
        x.position = CGPoint(x: 100, y: 205); node.addChild(x)
    }

    func closeTutorial101() {
        UserDefaults.standard.set(true, forKey: "v101TutorialSeen")
        playStone()
        switch v101TutReturn {
        case "settings": showSettings()
        case "pause": showPause()
        case "menu": showMenu()
        default: // level1: sigue la pelea donde estaba
            clearOverlay(); setCaonaHUDVisible(true); state = .playing
            syncGravityWithSensor(atStart: false)
        }
    }

    func handleV101(_ name: String) -> Bool {
        switch name {
        case "btnTutPrev":
            playStone(); v101TutPage = max(0, v101TutPage - 1)
            showTutorial101(returnTo: v101TutReturn); return true
        case "btnTutNext":
            playStone()
            if v101TutPage >= v101TutorialPages.count - 1 { closeTutorial101() }
            else { v101TutPage += 1; showTutorial101(returnTo: v101TutReturn) }
            return true
        case "btnTutClose": closeTutorial101(); return true
        case "btnHelpTutorial":
            playStone(); v101TutPage = 0; showTutorial101(returnTo: "pause"); return true
        case "btnMapPrev", "btnMapNext":
            // 1.0.5: flechas piedra entre ZONAS del pasadizo.
            playStone()
            let cur = max(0, min(11, expandedSegment ?? 0))
            expandedSegment = max(0, min(11, cur + (name == "btnMapNext" ? 1 : -1)))
            showMap(); return true
        case "btnContinue105":
            // 1.0.5: Continuar donde quedaste (primer nodo sin liberar).
            playStone()
            showDifficulty(level: visibleProgress.firstIncompleteNode())
            return true
        case "btnExitConfirm":
            playStone(); v100Mode = ""; v100Carry = nil; showMap(); return true
        case "btnExitCancel":
            playStone(); showPause(); return true
        case "btnMusic":
            SoundEngine.shared.musicEnabled.toggle()
            UserDefaults.standard.set(SoundEngine.shared.musicEnabled, forKey: "musica")
            if SoundEngine.shared.musicEnabled {
                SoundEngine.shared.startAmbience()
                if inCombat { SoundEngine.shared.startMusic(Music090.track(segment: AdventureLoop.segmentOf(node: currentNode()))) }
                playStone()
            } else { SoundEngine.shared.stopAmbience(); SoundEngine.shared.stopMusic() }
            if state == .settings { showSettings() } else { showPause() }
            return true
        default: return false
        }
    }

    /// Confirmar salir de pelea (QoL): popup piedra centrado.
    func showExitConfirm101() {
        state = .paused
        let node = makeContainedMenu(panelHeight: 510, dim: 0.55)
        let ttl = makeLabel(t100("¿Salir de la pelea?", "Leave the fight?"),
                            size: 26, color: gold, wrapWidth: 240, display: true)
        ttl.position = CGPoint(x: 0, y: 90); node.addChild(ttl)
        let txt = makeLabel(t100("Perderás el progreso de esta pelea.",
                                 "You will lose this fight's progress."),
                            size: 16, color: ink, wrapWidth: 240)
        txt.position = CGPoint(x: 0, y: 35); node.addChild(txt)
        let si = makeButton(name: "btnExitConfirm", text: t100("Sí, salir", "Yes, leave"),
                            width: 220, height: 50, fontSize: 18, active: true)
        si.position = CGPoint(x: 0, y: -35); node.addChild(si)
        let no = makeButton(name: "btnExitCancel", text: t100("Cancelar", "Cancel"),
                            width: 220, height: 50, fontSize: 18)
        no.position = CGPoint(x: 0, y: -100); node.addChild(no)
    }

    // MARK: - Vibración ajustable
    var v101VibrationLevel: Int {
        get {
            let d = UserDefaults.standard
            if d.object(forKey: "vibracionNivel") == nil {
                return d.bool(forKey: "vibracion") ? 2 : 0
            }
            return max(0, min(2, d.integer(forKey: "vibracionNivel")))
        }
        set {
            UserDefaults.standard.set(max(0, min(2, newValue)), forKey: "vibracionNivel")
            vibracion = newValue > 0
            UserDefaults.standard.set(vibracion, forKey: "vibracion")
        }
    }
    var v101VibrationText: String {
        [t100("Apagada", "Off"), t100("Suave", "Soft"), t100("Fuerte", "Strong")][v101VibrationLevel]
    }
}
