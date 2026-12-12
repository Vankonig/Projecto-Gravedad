import Foundation

// Borikén: El Corazón Roto — 0.8.1 (build 13): geometría y reglas
// puras de menús. SIN SpriteKit ni UIKit: números y rectángulos que
// la escena aplica y que `tools/test_081.py` prueba en el espejo
// `tools/menu_logic_mirror.py`. Si un número cambia aquí, cambia
// también allí y en `MenuStyle` (que lo expone en CGFloat).
//
// POR QUÉ EXISTE: feedback de William sobre la 0.8.0 —
//  1. Los botones solo respondían por la izquierda. Causa: el toque
//     se resolvía con `nodes(at:)`, o sea contra los HIJOS dibujados
//     (sprite 9-slice con rombos transparentes, losa con esquinas
//     redondas, etiqueta encogida con xScale, sombra desplazada):
//     el área que responde no era el rectángulo dibujado. Regla
//     0.8.1: cada botón registra su rectángulo COMPLETO
//     (`MenuHitRect`, centro + ancho/alto dibujados, bordes
//     incluidos) y el toque se resuelve contra esos rectángulos,
//     nunca contra píxeles ni contra la etiqueta.
//  2. Texto de pausa ilegible (secundarios 118x44 a 13,5 pt y
//     encogidos en horizontal). Regla: mínimos por rol
//     (`MenuTextMinimum`) y encogido horizontal con suelo: si el
//     texto no cabe sin bajar del suelo, se parte en dos líneas o
//     el botón crece; nunca se lee a 8 pt efectivos.
//  3. Menú principal limpio: 5 botones normales centrados, el
//     Desafío Diario como botón normal sin descripción, sin pista
//     de gravedad y sin fragmentos/piedritas (`MainMenuLayout081`).
//  4. Botones que se hunden un poquito al tocarlos, con sonidito
//     de piedra, en TODOS los menús (`MenuPressFeedback`).

/// Rectángulo táctil de un botón: EXACTAMENTE el rectángulo
/// dibujado, en coordenadas del jugador (origen en el centro del
/// panel/overlay, como el resto de menús). Bordes incluidos: tocar
/// la esquina del botón es tocar el botón.
struct MenuHitRect: Equatable {
    let centerX: Double
    let centerY: Double
    let width: Double
    let height: Double

    var minX: Double { centerX - width / 2 }
    var maxX: Double { centerX + width / 2 }
    var minY: Double { centerY - height / 2 }
    var maxY: Double { centerY + height / 2 }

    /// ¿El punto (coordenadas del jugador) cae en el botón entero?
    func contains(x: Double, y: Double) -> Bool {
        x >= minX && x <= maxX && y >= minY && y <= maxY
    }

    /// El mismo rectángulo girado `quarterTurns` cuartos de vuelta
    /// antihorarios alrededor del origen (gravedades laterales y
    /// hacia arriba: el botón gira con el overlay y su rectángulo
    /// también, sin encogerse ni desplazarse a un lado).
    func rotated(quarterTurns: Int) -> MenuHitRect {
        let (cx, cy) = MenuHitGeometry.rotatedPoint(
            x: centerX, y: centerY, quarterTurns: quarterTurns)
        let impar = ((quarterTurns % 2) + 2) % 2 == 1
        return MenuHitRect(centerX: cx, centerY: cy,
                           width: impar ? height : width,
                           height: impar ? width : height)
    }
}

enum MenuHitGeometry {
    /// Alto táctil mínimo de cualquier botón (el tacto manda).
    static let minTouchHeight = 44.0
    /// Ancho táctil mínimo de cualquier botón.
    static let minTouchWidth = 44.0

    /// Rectángulo táctil de un botón dibujado de `width`x`height`
    /// centrado en (`centerX`, `centerY`): el botón entero, sin
    /// recortes. Solo crece si el dibujo baja del mínimo táctil
    /// (botones circulares del HUD, nodos sombra del mapa), y crece
    /// simétrico alrededor del centro, nunca hacia un lado.
    static func hitRect(centerX: Double, centerY: Double,
                        width: Double, height: Double) -> MenuHitRect {
        MenuHitRect(centerX: centerX, centerY: centerY,
                    width: max(width, minTouchWidth),
                    height: max(height, minTouchHeight))
    }

    /// Punto girado `quarterTurns` cuartos antihorarios: la misma
    /// rotación que aplica el overlay al girar con la gravedad.
    static func rotatedPoint(x: Double, y: Double,
                             quarterTurns: Int) -> (x: Double, y: Double) {
        switch ((quarterTurns % 4) + 4) % 4 {
        case 1: return (-y, x)
        case 2: return (-x, -y)
        case 3: return (y, -x)
        default: return (x, y)
        }
    }

    /// Resuelve un toque contra los botones registrados: gana el
    /// de MENOR ÁREA entre los que contienen el punto (un nodo
    /// sombra dentro de su fila, el botón de retar dentro del
    /// tramo; en empate, el último registrado). `nil` si el toque
    /// cae fuera de todos: tocar el panel o la escena no dispara
    /// ningún botón. Es la misma regla que `buttonHit` en escena.
    static func firstHit(x: Double, y: Double,
                         buttons: [(name: String, rect: MenuHitRect)])
        -> String? {
        var mejor: (name: String, area: Double)?
        for button in buttons where button.rect.contains(x: x, y: y) {
            let area = button.rect.width * button.rect.height
            if mejor == nil || area <= mejor!.area {
                mejor = (button.name, area)
            }
        }
        return mejor?.name
    }
}

/// Tamaños mínimos de texto en TODOS los menús (pt). Ninguna
/// etiqueta de menú baja de su rol; la única excepción es la
/// versión en la esquina de la intro (11 pt, no es texto de menú).
/// El tamaño EFECTIVO tras encoger en horizontal tampoco baja del
/// suelo: `minEffectiveSize` con `minHorizontalScale`.
enum MenuTextMinimum {
    /// Título de pantalla (PAUSA, AJUSTES, BESTIARIO…).
    static let titleSize = 25.0
    /// Título grande (display) de pantalla.
    static let displayTitleSize = 32.0
    /// Botón normal de menú, incluido el Desafío Diario.
    static let buttonSize = 16.0
    /// Botones secundarios de pausa (Giro/Sonido/Vibración/Sensor
    /// y Turn/Sound/Vibration/Sensor): fila completa, más grandes
    /// que el mínimo de botón porque William los vio ilegibles.
    static let pauseSecondarySize = 17.0
    /// Botones primarios de pausa (seguir/reiniciar/salir).
    static let pausePrimarySize = 19.0
    /// Flechas ‹ › del Bestiario: glifo grande y dorado, nunca la
    /// flechita oscura de la 0.8.0.
    static let arrowGlyphSize = 36.0
    /// Cuerpo: info del Bestiario, trucos, líneas de victoria/derrota.
    static let bodySize = 14.5
    /// Nota: contadores, subtítulos, notas de Ajustes/dificultad.
    static let noteSize = 13.5
    /// Suelo del tamaño efectivo tras encoger en horizontal
    /// (`MenuStyle.buttonFontMin`, 15 pt reales).
    static let minEffectiveSize = 15.0
    /// Suelo del encogido horizontal (xScale) de una etiqueta de
    /// botón: por debajo, dos líneas o botón más ancho/alto.
    static let minHorizontalScale = 0.80

    /// ¿Cabe un texto de `textWidth` pt en un botón de
    /// `buttonWidth` pt sin bajar de los suelos? `textured` es la
    /// losa `boton-piedra` (los rombos laterales comen 70 pt); la
    /// losa dibujada come 30. Devuelve el xScale a aplicar (1 si
    /// cabe entero) o `nil` si hay que partir en dos líneas o
    /// acortar el texto.
    static func horizontalScale(textWidth: Double, buttonWidth: Double,
                                textured: Bool, fontSize: Double)
        -> Double? {
        let disponible = max(30.0, buttonWidth - (textured ? 70.0 : 30.0))
        if textWidth <= disponible { return 1.0 }
        let escala = disponible / textWidth
        guard escala >= minHorizontalScale,
              fontSize * escala >= minEffectiveSize else { return nil }
        return escala
    }
}

/// Menú principal 0.8.1, limpio: 5 botones normales centrados en
/// x=0, todos del mismo ancho/alto/fuente. El Desafío Diario es el
/// quinto botón, SIN descripción (ni regla, ni nodo, ni bloqueado);
/// fuera la pista «Vira el teléfono…», fuera «Fragmentos n de 5» y
/// fuera la fila de piedritas (los fragmentos quedan en mapa y
/// victoria). Título BORIKÉN a 34 pt en y=196 y, solo si hay
/// récord, una línea discreta de récord de la Mina en y=-182.
/// Panel contenido como siempre (máx. 85% x 70%): 460 de
/// contenido (540 visual en 390x844, dentro del techo de 590).
enum MainMenuLayout081 {
    static let buttonNames = ["btnPlay", "btnFree", "btnBestiary",
                              "btnDaily", "btnSettings"]
    static let buttonWidth = 248.0   // MenuStyle.contentWidth
    static let buttonHeight = 54.0
    static let buttonStep = 62.0
    static let buttonFontSize = 21.0
    static let firstButtonY = 132.0
    static let panelContentHeight = 460.0
    /// Centro Y del botón `index` (0 = Aventura, 3 = Diario).
    static func buttonY(index: Int) -> Double {
        firstButtonY - Double(index) * buttonStep
    }
    /// Rectángulos táctiles de los 5 botones, en orden de dibujo.
    static var hitRects: [(name: String, rect: MenuHitRect)] {
        buttonNames.enumerated().map { (i, name) in
            (name: name,
             rect: MenuHitGeometry.hitRect(centerX: 0, centerY: buttonY(index: i),
                                           width: buttonWidth,
                                           height: buttonHeight))
        }
    }
}

/// Pausa 0.8.1 legible: 3 primarios y 4 secundarios, TODOS a fila
/// completa (248 pt), sin la rejilla 2x2 de 118 que encogía el
/// texto, y sin fila de fragmentos ni contador. Panel de 480 de
/// contenido (560 visual, dentro del techo de 590).
enum PauseLayout081 {
    static let panelContentHeight = 480.0
    static let titleY = 222.0
    static let primaryNames = ["btnResume", "btnRestart", "btnExit"]
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let primaryStep = 58.0
    static let primaryFirstY = 160.0
    static let secondaryNames = ["btnSens", "btnSound",
                                 "btnHaptics", "btnCenter"]
    static let secondaryWidth = 248.0
    static let secondaryHeight = 44.0
    static let secondaryStep = 48.0
    static let secondaryFirstY = -18.0
    static func primaryY(index: Int) -> Double {
        primaryFirstY - Double(index) * primaryStep
    }
    static func secondaryY(index: Int) -> Double {
        secondaryFirstY - Double(index) * secondaryStep
    }
    /// Rectángulos táctiles de los 7 botones, en orden de dibujo.
    static var hitRects: [(name: String, rect: MenuHitRect)] {
        primaryNames.enumerated().map { (i, name) in
            (name: name,
             rect: MenuHitGeometry.hitRect(centerX: 0, centerY: primaryY(index: i),
                                           width: primaryWidth,
                                           height: primaryHeight))
        } + secondaryNames.enumerated().map { (i, name) in
            (name: name,
             rect: MenuHitGeometry.hitRect(centerX: 0, centerY: secondaryY(index: i),
                                           width: secondaryWidth,
                                           height: secondaryHeight))
        }
    }
}

/// Flechas del Bestiario en piedra monumental A: medallón de
/// piedra tallada con chevrón de oro (`flecha-piedra-izquierda` /
/// `-derecha`), 56 pt dibujados y 64x64 de dedo, nunca la flecha
/// oscura del menú viejo. Fila en y=-196: medallones en x=±94 y
/// volver en losa de 128x50 a 17 pt en el centro.
enum BestiaryArrowStyle {
    static let arrowDrawnSize = 56.0
    static let arrowHitWidth = 64.0
    static let arrowHitHeight = 64.0
    static let arrowCenterX = 94.0
    static let backWidth = 128.0
    static let backHeight = 50.0
    static let backFontSize = 17.0
    static let glyphSize = 36.0   // respaldo sin textura
    static let goldBorderWidth = 2.4
}

/// El botón se hunde un poquito al tocarlo + sonidito de piedra,
/// en TODOS los menús (y en la intro y el HUD): baja `sinkY` pt y
/// encoge a `pressedScale`, suena `button-stone` al tocar (no al
/// soltar ni después de cambiar de pantalla) y la acción espera
/// `actionDelaySeconds` para que el hundimiento se vea. Botón
/// bloqueado: se hunde igual y suena «denied», no piedra.
enum MenuPressFeedback {
    static let sinkY = -2.0
    static let pressedScale = 0.94
    static let downSeconds = 0.05
    static let upSeconds = 0.14
    static let actionDelaySeconds = 0.05
    static let soundResource = "button-stone"
    static let soundVolume = 0.55
}
