import SwiftUI
import SpriteKit
import UIKit

// Borikén: El Corazón Roto — beta 0.4.0 (Vankonig Studios)
// Match-3 original donde virar el teléfono cambia la gravedad del tablero.
// (El proyecto y el bundle conservan el nombre del prototipo, Proyecto
// Gravedad: cambiar el bundle le borraría la app instalada a William.)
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

    private var didPresentScene = false

    override func loadView() {
        // OJO (lección del crash de Cluck or Die Alpha 2): un SKView sin
        // frame nace con bounds CERO, y con .resizeFill SpriteKit encoge
        // la escena a 0x0 al presentarla. Aquí eso dejaba el tablero en
        // (0,0) y la pantalla inutilizable. La vista nace con tamaño real
        // y la escena solo se presenta cuando hay bounds de verdad.
        view = SKView(frame: UIScreen.main.bounds)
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
        skView.isMultipleTouchEnabled = true   // 2P misma pantalla: dos dedos
        skView.shouldCullNonVisibleNodes = true
        // 0.3.0: sin cap tonto. En un iPhone ProMotion esto pide 120 fps;
        // en uno de 60, 60. El default de SKView puede quedarse en 60
        // aunque la pantalla dé más, y William nota el lag al instante.
        skView.preferredFramesPerSecond = UIScreen.main.maximumFramesPerSecond

        presentGameIfNeeded()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        presentGameIfNeeded()
    }

    private func presentGameIfNeeded() {
        if didPresentScene { return }
        guard let skView = view as? SKView else { return }
        let bounds = skView.bounds.size
        if bounds.width < 100 || bounds.height < 100 { return }
        didPresentScene = true
        let scene = GameScene(size: bounds)
        scene.scaleMode = .resizeFill
        skView.presentScene(scene)
    }
}
