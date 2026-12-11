import SwiftUI
import SpriteKit
import UIKit

// Proyecto Gravedad — prototipo de mecánica 0.1.0 (Vankonig Studios)
// Match-3 original donde virar el teléfono cambia la gravedad del tablero.
//
// CLAVE DEL DISEÑO: la app está BLOQUEADA en portrait a nivel iOS y nunca
// rota la interfaz. El tablero está fijo al aparato y el juego lee
// CoreMotion directo para decidir hacia dónde cae todo. Por eso el giro
// responde al instante, funciona con el bloqueo de rotación puesto y no
// hay animación lenta de iOS de por medio.
//
// Montaje igual que los otros juegos de William: SwiftUI por fuera, pero la
// vista del juego se crea una sola vez con UIViewControllerRepresentable +
// SKView clásico, en puntos reales de la pantalla con .resizeFill.

@main
struct ProyectoGravedadApp: App {
    var body: some Scene {
        WindowGroup {
            GameContainerView()
                .ignoresSafeArea()
                .statusBarHidden(true)
        }
    }
}

struct GameContainerView: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> GameViewController {
        return GameViewController()
    }

    func updateUIViewController(_ uiViewController: GameViewController, context: Context) {
        // Nada que actualizar: el juego se maneja solo dentro de SpriteKit.
    }
}

final class GameViewController: UIViewController {

    override func loadView() {
        view = SKView()
    }

    override var prefersStatusBarHidden: Bool { true }

    override var prefersHomeIndicatorAutoHidden: Bool { true }

    // Portrait siempre: la rotación la hace el juego con el sensor.
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask {
        return .portrait
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 0.04, green: 0.03, blue: 0.08, alpha: 1.0)
        guard let skView = view as? SKView else { return }
        skView.ignoresSiblingOrder = false
        skView.isMultipleTouchEnabled = false   // un dedo: deslizar gemas
        skView.shouldCullNonVisibleNodes = true

        let scene = GameScene(size: UIScreen.main.bounds.size)
        scene.scaleMode = .resizeFill
        skView.presentScene(scene)
    }
}
