import Foundation

// Borikén: El Corazón Roto — 0.8.2 (build 14): geometría y reglas
// puras de menús. SIN SpriteKit ni UIKit: números y rectángulos que
// la escena aplica y que `tools/test_081.py`/`test_082.py` prueban en el espejo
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
//
// 0.8.2 (feedback de William, fotos Bestiary/Settings): TODOS los
// menús centralizados con el título DENTRO del marco interior
// tallado (SETTINGS/BESTIARY quedaban fuera del recuadro), fuera
// el título BORIKÉN del menú principal y fuera el botón «‹ Menú»
// del menú viejo. La geometría exacta que aplica la escena vive
// abajo: `MenuPanel082` (marco interior), `MenuCentering082`
// (regla general) y un layout 082 por pantalla. Contrato en
// `tools/INTEGRACION-082.md`; los layouts 081 se conservan como
// historia probada, pero ya no mandan en pantalla.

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

// MARK: - 0.8.2: menús centralizados, título dentro del marco
//
// GEOMETRÍA DEL PANEL (referencia 390x844, coordenadas del jugador,
// origen en el centro del panel): el panel visual mide como máximo
// 331,5 x 590,8 (85% x 70%, tope de ancho 336). La escena pide un
// alto de contenido y el visual crece 80 pt sobre él, sin pasar
// del techo: visual = min(contenido + 80, 590,8). El marco tallado
// de `panel-piedra` se come ~40 pt por lado (contenido útil ±124,
// botones de 248) y ~52 pt arriba/abajo. Para que NINGÚN título
// vuelva a quedar sobre el tallado, el marco interior de la 0.8.2
// es CONSERVADOR: 64 pt arriba/abajo (52 del tallado + 12 de
// respiro) y ±124 a los lados. Todo título y todo contenido de
// menú vive dentro de ese rectángulo, centrado en x=0 (salvo filas
// que se centran como conjunto: cabecera del mapa, fila del sol
// del Bestiario, pareja de victoria), y el bloque de cada pantalla
// se centra verticalmente en y=0: ni pegado arriba ni con letras
// sueltas abajo.

/// Marco interior útil de un panel, relativo a su centro.
struct MenuInnerFrame082: Equatable {
    let top: Double
    let bottom: Double
    let left: Double
    let right: Double

    /// ¿Cabe un elemento centrado en (`centerX`, `centerY`) de
    /// `width`x`height` entero dentro del marco interior?
    func contains(centerX: Double, centerY: Double,
                  width: Double, height: Double) -> Bool {
        centerX - width / 2 >= left && centerX + width / 2 <= right
            && centerY - height / 2 >= bottom
            && centerY + height / 2 <= top
    }
}

enum MenuPanel082 {
    /// Teléfono de referencia de todas las medidas 082.
    static let referencePlayerWidth = 390.0
    static let referencePlayerHeight = 844.0
    /// Panel visual máximo en la referencia: 85% x 70%.
    static let visualWidthMax = 331.5
    static let visualHeightMax = 590.8
    /// Lo que el marco tallado se come por lado (~40) y el respiro
    /// que deja el contenido útil en ±124 (botones de 248).
    static let frameSideInset = 41.75
    static let contentHalfWidth = 124.0
    static let contentWidth = 248.0
    /// Tallado vertical (~52) + respiro conservador (12).
    static let frameVerticalInset = 64.0
    /// El visual crece esto sobre el alto de contenido pedido.
    static let visualGrowthOverContent = 80.0

    /// Alto visual de un panel que pide `contentHeight` de contenido.
    static func visualHeight(contentHeight: Double) -> Double {
        min(contentHeight + visualGrowthOverContent, visualHeightMax)
    }

    /// Marco interior de ese panel: top/bottom/left/right relativos
    /// al centro. Ej.: contenido 510 -> visual 590 -> ±231;
    /// contenido 460 -> visual 540 -> ±206; 340 -> 420 -> ±146.
    static func innerFrame(contentHeight: Double) -> MenuInnerFrame082 {
        let half = visualHeight(contentHeight: contentHeight) / 2
            - frameVerticalInset
        return MenuInnerFrame082(top: half, bottom: -half,
                                 left: -contentHalfWidth,
                                 right: contentHalfWidth)
    }
}

/// Regla general de centrado 082, aplicable a mapa, dificultad,
/// pausa, victoria, derrota, idioma, intro de nivel, fin de Mina y
/// cualquier pantalla con panel (el Desafío Diario no tiene
/// pantalla: es un botón del principal): título y contenido
/// dentro de `MenuPanel082.innerFrame`, x=0, bloque centrado en
/// y=0. Si un bloque no cabe, se comprime el bloque o crece el
/// panel hasta el techo; nunca se sale del marco ni se encoge el
/// texto bajo los mínimos de `MenuTextMinimum`.
enum MenuCentering082 {
    /// Centro X de todo título/botón de menú.
    static let centerX = 0.0
    /// Centro Y del bloque completo de cada pantalla.
    static let blockCenterY = 0.0

    /// Centros Y de `count` filas con paso `step`, bloque centrado
    /// en y=0: el primero en +(count-1)*step/2 y bajando.
    static func rowCenters(count: Int, step: Double) -> [Double] {
        (0..<count).map { (Double(count - 1) / 2 - Double($0)) * step }
    }

    /// ¿El bloque [bottom, top] está centrado en y=0 (tolerancia
    /// 2 pt por redondeos de maquetación) y dentro del marco?
    static func blockIsCentered(top: Double, bottom: Double,
                                contentHeight: Double) -> Bool {
        let frame = MenuPanel082.innerFrame(contentHeight: contentHeight)
        return abs(top + bottom) <= 4 && top <= frame.top
            && bottom >= frame.bottom
    }
}

/// Estimación de ancho Georgia-Bold (la fuente de botones) para
/// decidir si un texto cabe SIN encoger: anchos medios por clase
/// de carácter en em (mayúscula 0,72; minúscula 0,53; estrechas
/// iljtf 0,32; r 0,38; m/w 0,85; espacio 0,25; signos según tabla).
/// Es una estimación conservadora de maquetación, no una medida
/// tipográfica exacta: se exige además margen sobre el ancho útil.
enum MenuTextWidth082 {
    static func estimatedGeorgiaBoldWidth(_ text: String,
                                          fontSize: Double) -> Double {
        var em = 0.0
        for ch in text {
            switch ch {
            case " ": em += 0.25
            case ":", ".": em += 0.28
            case "?", "!": em += 0.50
            case "¿", "¡": em += 0.40
            case "-", "(", ")": em += 0.36
            case "i", "l", "j", "t", "f", "I": em += 0.32
            case "r": em += 0.38
            case "m", "w": em += 0.85
            default: em += ch.isUppercase ? 0.72 : 0.53
            }
        }
        return em * fontSize
    }

    /// Ancho útil de texto en la losa texturizada de 248: los
    /// rombos laterales comen 70 (ver `MenuTextMinimum`).
    static let texturedButtonUsableWidth = 178.0

    /// ¿Cabe el texto en el botón de 248 a ese tamaño sin encoger?
    static func fitsIn248Button(_ text: String,
                                fontSize: Double) -> Bool {
        estimatedGeorgiaBoldWidth(text, fontSize: fontSize)
            <= texturedButtonUsableWidth
    }
}

/// Menú principal 082: SIN título BORIKÉN (fuera, feedback de
/// William; el nombre ya va pintado en la intro). Los 5 botones de
/// siempre, centrados verticalmente en el panel: centros
/// 124/62/0/-62/-124, bloque [151, -151] centrado en y=0 dentro
/// del marco interior ±206 (contenido 460, visual 540). El récord
/// de la Mina, solo si existe, va en su hueco reservado y= -178
/// SIN mover los botones: con récord o sin él, el bloque de
/// botones queda exactamente igual de centrado.
enum MainMenuLayout082 {
    static let hasTitle = false
    static let buttonNames = MainMenuLayout081.buttonNames
    static let buttonWidth = 248.0
    static let buttonHeight = 54.0
    static let buttonStep = 62.0
    static let buttonFontSize = 21.0
    static let panelContentHeight = 460.0
    static let recordY = -178.0
    static let recordFontSize = 14.5
    static func buttonY(index: Int) -> Double {
        MenuCentering082.rowCenters(count: 5, step: buttonStep)[index]
    }
    static var hitRects: [(name: String, rect: MenuHitRect)] {
        buttonNames.enumerated().map { (i, name) in
            (name: name,
             rect: MenuHitGeometry.hitRect(centerX: 0, centerY: buttonY(index: i),
                                           width: buttonWidth,
                                           height: buttonHeight))
        }
    }
}

/// Ajustes 082: título DENTRO del marco (y=173, 32 pt, borde
/// superior 192 < 231), 6 botones y NADA abajo (fuera la nota
/// inferior y fuera el borrado normal: queda UN solo borrado, el
/// de Desarrollador con doble confirmación). Orden: Sonido,
/// Vibración, Sensibilidad, Idioma, Desarrollador (candado /
/// Borrar todo / confirmación armada), Menú. Bloque completo
/// [192, -192] centrado en y=0; panel contenido 510 (visual 590,
/// marco interior ±231). La confirmación armada va a 16 pt para
/// caber en la losa de 248 sin encoger (ver `MenuTextWidth082`);
/// el resto a 17.
enum SettingsLayout082 {
    static let panelContentHeight = 510.0
    static let titleY = 173.0
    static let titleFontSize = 32.0
    /// Huecos en orden; el quinto es btnDevLock bloqueado y
    /// btnDevWipe desbloqueado (mismo hueco, mismo rectángulo).
    static let buttonSlots = ["btnSound", "btnHaptics", "btnSens",
                              "btnLanguage", "btnDeveloper", "btnMenu"]
    static let buttonWidth = 248.0
    static let buttonHeight = 48.0
    static let buttonStep = 56.0
    static let buttonFontSize = 17.0
    static let wipeConfirmFontSize = 16.0
    static let firstButtonY = 112.0
    static let hasBottomNote = false
    static let deleteButtonCount = 1
    static func buttonY(index: Int) -> Double {
        firstButtonY - Double(index) * buttonStep
    }
    static var hitRects: [(name: String, rect: MenuHitRect)] {
        buttonSlots.enumerated().map { (i, name) in
            (name: name,
             rect: MenuHitGeometry.hitRect(centerX: 0, centerY: buttonY(index: i),
                                           width: buttonWidth,
                                           height: buttonHeight))
        }
    }
}

/// Bestiario 082: título DENTRO del marco (y=198, borde 217 <
/// 231) y bloque completo [217, -218] centrado en y=0, panel
/// contenido 510 (visual 590, interior ±231). Fila inferior:
/// medallones de 56 en x=±94 (borde exterior ±122, dentro de
/// ±124) y Menú de piedra de 128x50 en el centro. Un Menú de 150
/// (mínimo para textura) NO cabe en esa fila: 75 + 56 = 131 > 124
/// ni siquiera con hueco cero, y encoger los medallones a 44
/// haría solapar su hit de 64 con el botón. Por eso el Menú va en
/// losa de piedra dibujada de 128 (bajo el mínimo de textura de
/// 150, como teclas y parejas de victoria) con el texto corto
/// «Menú»/«Menu» a 17 pt: piedra monumental igual, sin flecha
/// «‹» del menú viejo. Retratos D=72 (marco ~122x108) en x=±62:
/// conjunto ±123, dentro del marco.
enum BestiaryLayout082 {
    static let panelContentHeight = 510.0
    static let titleY = 192.0
    static let titleFontSize = 30.0
    static let pageY = 164.0
    static let portraitY = 104.0
    static let portraitD = 72.0
    static let portraitCenterX = 62.0
    static let nameY = 28.0
    static let fragmentY = 4.0
    static let infoY = -30.0
    static let trickY = -66.0
    static let hintY = -94.0
    static let sunRowY = -124.0
    static let fragmentsY = -154.0
    static let navRowY = -190.0
    static let arrowDrawnSize = 56.0
    static let arrowHitWidth = 64.0
    static let arrowHitHeight = 64.0
    static let arrowCenterX = 94.0
    static let menuWidth = 128.0
    static let menuHeight = 50.0
    static let menuFontSize = 17.0
}

/// Pausa 082: mismos tamaños legibles de la 081, bloque
/// recentrado con el título dentro del marco. Panel contenido
/// 510 (visual 590, interior ±231; el 480 de la 081 dejaba el
/// título de y=222 sobre el tallado). Título y=192 (borde 211),
/// primarios 248x52 a 19 pt en 128/70/12, secundarios 248x44 a
/// 17 pt en -46/-94/-142/-190, bloque [211, -212] centrado.
enum PauseLayout082 {
    static let panelContentHeight = 510.0
    static let titleY = 192.0
    static let titleFontSize = 34.0
    static let primaryNames = PauseLayout081.primaryNames
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let primaryStep = 58.0
    static let primaryFirstY = 128.0
    static let secondaryNames = PauseLayout081.secondaryNames
    static let secondaryWidth = 248.0
    static let secondaryHeight = 44.0
    static let secondaryStep = 48.0
    static let secondaryFirstY = -46.0
    static func primaryY(index: Int) -> Double {
        primaryFirstY - Double(index) * primaryStep
    }
    static func secondaryY(index: Int) -> Double {
        secondaryFirstY - Double(index) * secondaryStep
    }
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

/// Selector de idioma 082: bloque [106, -106] centrado, panel
/// contenido 340 (visual 420, interior ±146). Títulos ES/EN a
/// 24 pt en 91/55, botones 248x58 a 24 pt en -3/-77.
enum LanguageLayout082 {
    static let panelContentHeight = 340.0
    static let titleEsY = 91.0
    static let titleEnY = 55.0
    static let titleFontSize = 24.0
    static let buttonWidth = 248.0
    static let buttonHeight = 58.0
    static let buttonStep = 74.0
    static let buttonFontSize = 24.0
    static let firstButtonY = -3.0
    static func buttonY(index: Int) -> Double {
        firstButtonY - Double(index) * buttonStep
    }
}

/// Dificultad 082: panel contenido 500 (visual 580, interior
/// ±226), bloque [219, -222] centrado. Retrato D=58 en y=176,
/// título 116, subtítulo 90, checks 64, dificultades 248x52 a
/// 20 pt en 18/-42/-102, nota -148, Mapa 160x48 a 17 pt en -198
/// (texto «Mapa»/«Map» sin «‹», con textura por pasar de 150).
enum DifficultyLayout082 {
    static let panelContentHeight = 500.0
    static let portraitY = 176.0
    static let portraitD = 58.0
    static let titleY = 116.0
    static let subtitleY = 90.0
    static let checksY = 64.0
    static let buttonWidth = 248.0
    static let buttonHeight = 52.0
    static let buttonStep = 60.0
    static let buttonFontSize = 20.0
    static let firstButtonY = 18.0
    static let noteY = -148.0
    static let backWidth = 160.0
    static let backHeight = 48.0
    static let backFontSize = 17.0
    static let backY = -198.0
    static func buttonY(index: Int) -> Double {
        firstButtonY - Double(index) * buttonStep
    }
}

/// Mapa 082: panel contenido 510 (visual 590, interior ±231),
/// bloque [226, -230] centrado. Cabecera como conjunto centrado
/// ±124: botón Título 104x44 a 16 pt en x=-72 (borde -124) y
/// título AVENTURA 24 pt en x=58 (borde ~123); es la única
/// pantalla donde el título no va en x=0, porque comparte fila
/// con el botón de volver y el conjunto sí queda centrado.
/// Contador de sombras y=174; filas desde y=160: expandida 186
/// (antes 198: esos 12 pt son los que sacaban la cabecera del
/// marco), cerradas 48, hueco 3; total 390, fondo en -230.
enum MapLayout082 {
    static let panelContentHeight = 510.0
    static let headerY = 204.0
    static let backWidth = 104.0
    static let backHeight = 44.0
    static let backFontSize = 16.0
    static let backCenterX = -72.0
    static let titleCenterX = 58.0
    static let titleFontSize = 24.0
    static let shadowsY = 174.0
    static let rowsTopY = 160.0
    static let expandedRowHeight = 186.0
    static let closedRowHeight = 48.0
    static let rowGap = 3.0
    static let rowWidth = 248.0
}

/// Victoria 082: panel contenido 510 (interior ±231), bloque
/// [215, -218] centrado, sin Caona (celebra en el HUD). Título
/// y=196, check 80 en 140, retrato D=84 y corazón en 48, líneas
/// en -28/-60/-90, primario 248x52 en -140, pareja Mapa/Rejugar
/// 120x48 a 16 pt en x=±64, y=-194 (conjunto ±124 exacto).
enum VictoryLayout082 {
    static let panelContentHeight = 510.0
    static let titleY = 196.0
    static let titleFontSize = 34.0
    static let checkY = 140.0
    static let checkSize = 80.0
    static let portraitY = 48.0
    static let portraitD = 84.0
    static let freedY = -28.0
    static let fragmentY = -60.0
    static let threatY = -90.0
    static let primaryY = -140.0
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let pairY = -194.0
    static let pairWidth = 120.0
    static let pairHeight = 48.0
    static let pairCenterX = 64.0
    static let pairFontSize = 16.0
}

/// Derrota 082: panel contenido 510 (interior ±231; el 470 de
/// antes dejaba el título sobre el tallado), bloque [211, -185]
/// dentro del marco con respiro. Título 25 pt en y=196, retrato
/// D=84 en 112, línea 16, OTRA VEZ 248x52 en -56, Mapa 160x48
/// en -120, ánimo -176.
enum DefeatLayout082 {
    static let panelContentHeight = 510.0
    static let titleY = 196.0
    static let titleFontSize = 25.0
    static let portraitY = 112.0
    static let portraitD = 84.0
    static let lineY = 16.0
    static let retryY = -56.0
    static let retryWidth = 248.0
    static let retryHeight = 52.0
    static let mapY = -120.0
    static let mapWidth = 160.0
    static let mapHeight = 48.0
    static let encouragementY = -176.0
}

/// Intro de nivel 082: panel contenido 510 (interior ±231),
/// bloque [215, -214] centrado. Lugar 206, nombre 180, retrato
/// D=92 en 102, sello 18, misterio -14, sol/tutorial -52,
/// números -86 (nodo 1) o -52, A LIBERARLO 248x54 en -134,
/// Mapa 150x48 en -190.
enum LevelIntroLayout082 {
    static let panelContentHeight = 510.0
    static let placeY = 206.0
    static let nameY = 180.0
    static let portraitY = 102.0
    static let portraitD = 92.0
    static let sealY = 18.0
    static let mysteryY = -14.0
    static let sunRowY = -52.0
    static let numbersYFirstNode = -86.0
    static let numbersY = -52.0
    static let startY = -134.0
    static let startWidth = 248.0
    static let startHeight = 54.0
    static let mapY = -190.0
    static let mapWidth = 150.0
    static let mapHeight = 48.0
}

/// Fin de la Mina Libre 082: panel contenido 340 (visual 420,
/// interior ±146), bloque [134, -133] centrado. Título 26 pt en
/// y=119, puntos 38 pt en 71, cadena 31, récord 3, Otra vez
/// 248x52 en -53, Título 248x48 en -109.
enum GameOverLayout082 {
    static let panelContentHeight = 340.0
    static let titleY = 119.0
    static let titleFontSize = 26.0
    static let pointsY = 71.0
    static let chainY = 31.0
    static let recordY = 3.0
    static let againY = -53.0
    static let againWidth = 248.0
    static let againHeight = 52.0
    static let homeY = -109.0
    static let homeWidth = 248.0
    static let homeHeight = 48.0
}
