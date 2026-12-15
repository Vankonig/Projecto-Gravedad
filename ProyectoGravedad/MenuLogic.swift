import Foundation

// Borikén: El Corazón Roto — 0.8.3 (build 15): geometría y reglas
// puras de menús. SIN SpriteKit ni UIKit: números y rectángulos que
// la escena aplica y que `tools/test_081.py`/`test_082.py`/`test_083.py`
// prueban en el espejo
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
//
// 0.8.3 (feedback de William, foto del mapa Adventure): fuera los
// contadores blancos «Shadows freed: 0/10» por animal (queda solo
// el amarillo global 0/50 centrado), ADVENTURE baja y se centra
// dentro del recuadro, el volver de todos los menús secundarios
// dice Back/Atrás en piedra, y los nodos de selección son tabletas
// de piedra, no circulitos negros. Geometría del mapa en
// `MapLayout083` al final; contrato en `tools/INTEGRACION-083.md`.
// Los layouts 082 se conservan como historia probada.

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
    static let primaryHeight = 46.0
    static let primaryStep = 52.0
    static let primaryFirstY = 160.0
    static let secondaryNames = ["btnSens", "btnSound",
                                 "btnHaptics", "btnCenter"]
    static let secondaryWidth = 248.0
    static let secondaryHeight = 34.0
    static let secondaryStep = 38.0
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
    static let titleY = 190.0  // 1.0.3 dentro del cuadro
    static let titleFontSize = 30.0
    static let primaryNames = PauseLayout081.primaryNames
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let primaryStep = 58.0
    static let primaryFirstY = 128.0
    static let secondaryNames = PauseLayout081.secondaryNames
    static let secondaryWidth = 248.0
    static let secondaryHeight = 44.0
    static let secondaryStep = 48.0
    static let secondaryFirstY = -24.0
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

/// Pausa multijugador 1.0.4 (feedback de William): sin Música,
/// Giro, Ayuda/Tutorial ni Vibración. Quedan 5 botones — Seguir,
/// Reiniciar, Salir, Efectos y Centrar sensor — en un panel
/// contenido 430 (visual 510, interior ±191) con el bloque
/// simétrico [169, -169] centrado exacto en y=0: título 154,
/// primarios 248x52 en 88/28/-32, secundarios 248x46 en
/// -92/-146. Nada se sale del recuadro.
enum MultiPauseLayout104 {
    static let panelContentHeight = 430.0
    static let titleY = 154.0
    static let titleFontSize = 30.0
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let primaryStep = 60.0
    static let primaryFirstY = 88.0
    static let secondaryWidth = 248.0
    static let secondaryHeight = 46.0
    static let secondaryStep = 54.0
    static let secondaryFirstY = -92.0
    static func primaryY(index: Int) -> Double {
        primaryFirstY - Double(index) * primaryStep
    }
    static func secondaryY(index: Int) -> Double {
        secondaryFirstY - Double(index) * secondaryStep
    }
}

/// Adventure 1.0.4 rework pasadizo premium: título centrado,
/// progreso de zona arriba, animal grande en la zona expandida
/// iluminada, camino serpiente entre tabletas y Kukú caminando
/// hasta el nodo actual. Panel 510 interior ±231 x ±124;
/// filas 150..-182, expandida 188 (Sombras finales 248),
/// cerradas 34, todo dentro del recuadro.
enum AdventureLayout104 {
    static let titleY = 196.0
    static let zoneY = 172.0
    static let progressBarY = 159.0
    static let rowsTopY = 150.0
    static let rowsAreaHeight = 332.0
    static let expandedHeight = 188.0
    static let finalShadowsHeight = 248.0
    static let closedHeight = 34.0
    static let rowGap = 2.0
    static let bigAnimalD = 48.0
    static let bigAnimalX = -76.0
    static let bigAnimalY = 56.0
    static let tabletRowYs = [-2.0, -44.0]
    static let bottomY = -80.0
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
    // 0.9.7: sin línea «sigue/respira» ni «Caona no se
    // rinde»; nombre de la criatura centrado bajo el portrait
    // y bloque re-centrado (título a botones).
    static let titleY = 162.0
    static let titleFontSize = 25.0
    static let portraitY = 68.0
    static let portraitD = 84.0
    static let nameY = -16.0
    static let nameFontSize = 19.0
    static let retryY = -80.0
    static let retryWidth = 248.0
    static let retryHeight = 52.0
    static let mapY = -144.0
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

// MARK: - 0.8.3: mapa Adventure sin contadores por animal
//
// Todo en coordenadas del jugador, origen en el centro del panel
// (contenido 510, visual 590, marco interior ±231 x ±124 de
// `MenuPanel082`). Título y contador amarillo centrados en x=0
// dentro del recuadro, SIN botón encima del título: el volver
// (Back/Atrás) baja a su propio botón de piedra bajo las filas.
// El contador amarillo global «Sombras liberadas: X/50» es el
// ÚNICO contador de sombras del mapa: fuera los blancos por
// animal (el conteo por tramo sigue en la lógica, no se pinta).
// Bloque completo [222, -228], centrado en y=0 dentro del marco.
// Añadidos 083: iconitos de piedra del menú principal (§5) y
// botones del juego en piedra + marco del portrait de Caona
// (§6, `GameButtonStyle083`/`CaonaFrame083` al final).

/// Mapa 083: título AVENTURA/ADVENTURE centrado y dentro del
/// marco, un solo contador, filas 176/40, Back de piedra abajo,
/// tramo expandido con tabletas de piedra y tramo cerrado
/// compacto. Contrato exacto en `tools/INTEGRACION-083.md` §1.
enum MapLayout083 {
    static let panelContentHeight = 510.0
    /// Título: x=0, y=208, 28 pt; borde superior ~222 < 231,
    /// dentro del marco y sin botón encima.
    static let titleCenterX = 0.0
    static let titleY = 208.0
    static let titleFontSize = 28.0
    /// Contador amarillo global: x=0, y=178, 15,5 pt, oro.
    /// «Sombras liberadas: X/50» / «Shadows freed: X/50».
    static let shadowsCenterX = 0.0
    static let shadowsY = 178.0
    static let shadowsFontSize = 15.5
    /// Sin contadores blancos por animal: solo el global.
    static let hasSegmentCounters = false
    /// Filas: arriba y=164; expandida 176, cerradas 40, hueco 3,
    /// ancho 248. Total 176 + 4x40 + 4x3 = 348, fondo y=-184.
    static let rowsTopY = 164.0
    static let expandedRowHeight = 176.0
    static let closedRowHeight = 40.0
    static let rowGap = 3.0
    static let rowWidth = 248.0
    static let rowsTotalHeight = 348.0
    static let rowsBottomY = -184.0
    /// Back del mapa: 160x40 a 17 pt en x=0, y=-208 (fondo -228,
    /// dentro del marco), textura `boton-piedra`, texto
    /// Back/Atrás (clave única `.back`).
    static let backWidth = 160.0
    static let backHeight = 40.0
    static let backFontSize = 17.0
    static let backCenterX = 0.0
    static let backY = -208.0
    static let backTexture = "boton-piedra"
    /// Bloque del mapa [222, -228], centrado en y=0.
    static let blockTopY = 222.0
    static let blockBottomY = -228.0

    // Tramo expandido, relativo al centro de la fila (±88):
    /// Medallón con marco elemental D=44 (marco ~75x66) en
    /// x=-84, y=50. Bloqueado: alfa 0,55 y candado piedra+oro
    /// de 16 sobre el medallón, nunca sobre el nombre. Sin
    /// badge de check sobre el marco.
    static let expandedMedallionD = 44.0
    static let expandedFrameWidth = 75.0
    static let expandedFrameHeight = 66.0
    static let expandedMedallionX = -84.0
    static let expandedMedallionY = 50.0
    static let expandedLockedAlpha = 0.55
    static let expandedLockSize = 16.0
    static let hasCheckBadgeOnFrame = false
    /// Nombre del boss centrado en x=42, y=68, 16,5 pt.
    static let expandedNameCenterX = 42.0
    static let expandedNameY = 68.0
    static let expandedNameFontSize = 16.5
    /// Checks del boss (Normal/Hard/Caos) en x=42, y=42,
    /// medallones de piedra de 18 pt, hueco 6 (conjunto 9..75).
    static let expandedBossChecksCenterX = 42.0
    static let expandedBossChecksY = 42.0
    static let expandedBossCheckSize = 18.0
    static let expandedBossCheckGap = 6.0
    /// 10 tabletas de piedra 46x40 en rejilla 5x2: columnas
    /// x=-98/-49/0/49/98 (conjunto -121..121, dentro de ±124),
    /// filas y=8 e y=-34. Losa piedra monumental (sombra, fondo
    /// marrón, filo de oro interior), esquinas redondeadas;
    /// nada de círculos negros de borde fino. Filo: oro si
    /// abierta, verde si liberada, oro tenue y alfa menor si
    /// bloqueada; la disponible pulsa.
    static let tabletWidth = 46.0
    static let tabletHeight = 40.0
    static let tabletColumnXs = [-98.0, -49.0, 0.0, 49.0, 98.0]
    static let tabletRowYs = [8.0, -34.0]
    /// Dentro de la tableta: número (13 pt) o candado (15)
    /// centrado en y=8; checks de dificultad en y=-11,
    /// medallones de 13 pt, hueco 1 (verde / verde / verde con
    /// filo violeta; vacío = surco). Hit registrado 46x44.
    static let tabletNumberFontSize = 13.0
    static let tabletNumberY = 8.0
    static let tabletLockSize = 15.0
    static let tabletChecksY = -11.0
    static let tabletCheckSize = 13.0
    static let tabletCheckGap = 1.0
    static let tabletHitWidth = 46.0
    static let tabletHitHeight = 44.0
    /// Abajo del expandido: «El jefe se reta con 10/10 sombras»
    /// / «The boss opens at 10/10 shadows» centrado en y=-72 a
    /// 13,5 pt, o «Jefe liberado/Boss freed» en y=-72, o botón
    /// RETAR AL JEFE 228x36 a 16 pt en y=-70.
    static let expandedBottomY = -72.0
    static let bossNeedsFontSize = 13.5
    static let challengeWidth = 228.0
    static let challengeHeight = 36.0
    static let challengeFontSize = 16.0
    static let challengeY = -70.0

    // Tramo cerrado (alto 40, relativo al centro):
    /// Medallón D=24 (marco ~41x36) en x=-100, y=0; candado de
    /// 16 sobre el medallón si bloqueado; sin badge de check.
    static let closedMedallionD = 24.0
    static let closedFrameWidth = 41.0
    static let closedFrameHeight = 36.0
    static let closedMedallionX = -100.0
    static let closedMedallionY = 0.0
    static let closedLockSize = 16.0
    /// Nombre alineado a la izquierda desde x=-74, y=0, 15,5 pt,
    /// ancho máximo 137 (encoger solo si se pasa): su borde
    /// derecho queda en 63, sin tocar los checks.
    static let closedNameLeftX = -74.0
    static let closedNameY = 0.0
    static let closedNameFontSize = 15.5
    static let closedNameMaxWidth = 137.0
    /// Checks del boss en x=94, y=0, medallones de 16 pt,
    /// hueco 3 (conjunto 67..121, sin tocar el nombre). Sin
    /// contador blanco; la fila de Sapo Concho queda dentro del
    /// marco con aire (fondo de filas -184, Back en -208).
    static let closedBossChecksCenterX = 94.0
    static let closedBossChecksY = 0.0
    static let closedBossCheckSize = 16.0
    static let closedBossCheckGap = 3.0
}

/// Botones tocables dentro del juego 083 (§6 del contrato,
/// pedido de William): `btnCCW`/`btnCW` (↺ ↻) y `btnPause`
/// (❚❚) como medallón de piedra tallada, la misma estética de
/// los menús — disco de piedra marrón, filo de oro
/// GRUESO (3 pt: más que el 2,2 del circulito plano viejo y que
/// el 2,4 de las flechas del Bestiario), anillo interior tallado
/// y rombitos de oro arriba/abajo sobre el borde, como las
/// flechas del Bestiario — con el glifo dorado grande (21 pt,
/// antes 19) y legible dentro del anillo. Mismo tamaño dibujado
/// de siempre (radio 21) y mismo hit 48x48: las posiciones del
/// HUD no se mueven, no tapan tablero ni pelean con la Dynamic
/// Island en las 4 gravedades. Lo visual vive en `btnInner`
/// para hundirse al tocar (`MenuPressFeedback`), con su
/// sonidito de piedra de siempre. `btnLine` (+LÍNEA, solo Mina)
/// sigue siendo losa de piedra dibujada de 92x44 a 16 pt, texto
/// dorado. Los chips Corazón/gravedad no son botones
/// (automáticos) y no se tocan: ya viven en tarjeta de piedra.
enum GameButtonStyle083 {
    /// Botones medallón del juego, en orden de creación.
    static let buttonNames = ["btnCCW", "btnCW", "btnPause"]
    /// Radio dibujado del medallón (diámetro 42, como siempre).
    static let drawnRadius = 21.0
    /// Hit registrado 48x48: 3 pt de dedo por lado sobre lo
    /// dibujado, por encima del mínimo táctil de 44.
    static let hitWidth = 48.0
    static let hitHeight = 48.0
    /// Filo de oro grueso del borde (el circulito viejo: 2,2).
    static let goldBorderWidth = 3.0
    /// Anillo interior tallado: radio y grosor de su filo tenue.
    static let innerRingRadius = 17.5
    static let innerRingWidth = 1.2
    /// Glifo dorado (↺ ↻ ❚❚): grande y legible, dentro del
    /// anillo interior (diámetro 35) sin tocar los rombitos.
    static let glyphSize = 21.0
    /// Rombitos de oro arriba/abajo sobre el borde: lado del
    /// cuadrado girado y distancia de su centro al centro del
    /// medallón. Su punta llega a 18,5 + 6/√2 ≈ 22,7: asoma
    /// sobre el borde (21) sin salirse del hit (24).
    static let diamondSize = 6.0
    static let diamondOffsetY = 18.5
    /// `btnLine` (+LÍNEA, solo Mina): losa de piedra dibujada
    /// de siempre, texto dorado a 16 pt.
    static let lineButtonWidth = 92.0
    static let lineButtonHeight = 44.0
    static let lineButtonFontSize = 16.0

    /// Rectángulo táctil del medallón centrado en
    /// (`centerX`, `centerY`): 48x48 entero, bordes incluidos.
    static func hitRect(centerX: Double, centerY: Double) -> MenuHitRect {
        MenuHitGeometry.hitRect(centerX: centerX, centerY: centerY,
                                width: hitWidth, height: hitHeight)
    }
}

/// Marco/diseño del portrait de Caona en combate y Mina 083
/// (§6 del contrato, pedido de William): tableta arqueada de
/// piedra tallada DETRÁS del portrait — arco de piedra marrón
/// con filo de oro, filo interior, disco dorado pequeño en lo
/// alto del arco, dos rombitos de oro a los lados y plinto de
/// piedra abajo. Diseño geométrico original, sin símbolos
/// sagrados copiados ni soles con cara, sin texto. El arte
/// circular de Caona no se toca: misma cara, mismo vestuario,
/// 3 reacciones (normal/dolor/celebración) sobre
/// `caonaReactNode`; el marco vive en `caonaWrap` detrás de ese
/// nodo, así las reacciones mueven el portrait y el marco se
/// queda quieto.
///
/// Todo son proporciones respecto al tamaño del portrait, para
/// escalar con un solo helper de escena
/// `setCaonaPortraitSize(_:)` en los 4 sitios de siempre: 44
/// combate vertical, 56 combate lateral, 52 Mina vertical y 56
/// Mina lateral. El marco crece ~5-6 pt por lado sobre el
/// portrait (ancho 1,22x, alto 1,24x) y nunca más de 7: no
/// tapa el tablero ni se sale de los huecos actuales del HUD.
enum CaonaFrame083 {
    /// Tamaños del portrait en los 4 sitios, en este orden:
    /// combate vertical, combate lateral, Mina vertical, Mina
    /// lateral. Son los de siempre; el marco escala con ellos.
    static let portraitSizes = [44.0, 56.0, 52.0, 56.0]
    /// Ancho y alto del marco como múltiplos del portrait:
    /// crece (1,22-1)/2 = 0,11x por lado en horizontal y
    /// (1,24-1)/2 = 0,12x en vertical (44 -> 4,8/5,3 pt por
    /// lado; 56 -> 6,2/6,7 pt), siempre bajo el techo de 7.
    static let frameWidthRatio = 1.22
    static let frameHeightRatio = 1.24
    /// Techo de crecimiento por lado sobre el portrait (pt):
    /// el marco no se sale de su hueco en ningún tamaño.
    static let maxGrowthPerSide = 7.0
    /// Filo de oro del arco, como fracción del portrait
    /// (44 -> ~2,0 pt; 56 -> ~2,5 pt).
    static let goldBorderRatio = 0.045
    /// Filo interior tallado: anillo de radio 0,54x (diámetro
    /// 1,08x, justo por fuera del arte circular) y grosor
    /// 0,025x.
    static let innerRingRadiusRatio = 0.54
    static let innerRingWidthRatio = 0.025
    /// Disco dorado pequeño en lo alto del arco: radio 0,06x
    /// con el centro a 0,55x sobre el centro del portrait; su
    /// borde superior (0,61x) queda dentro del arco (0,62x),
    /// sin crecer el conjunto, y el inferior (0,49x) apenas
    /// roza el borde superior del arte circular (0,50x).
    static let discRadiusRatio = 0.06
    static let discCenterYRatio = 0.55
    /// Rombitos de oro a los lados: diagonal 0,11x, centros a
    /// ±0,55x sobre el eje horizontal; su punta (0,605x) queda
    /// dentro del ancho del marco (0,61x).
    static let diamondDiagonalRatio = 0.11
    static let diamondCenterXRatio = 0.55
    /// Plinto de piedra abajo: ancho 0,92x y alto 0,12x, con
    /// el centro a -0,56x; su fondo (-0,62x) coincide con el
    /// fondo del marco y su techo (-0,50x) con el borde
    /// inferior del portrait, como una base que lo sostiene.
    static let plinthWidthRatio = 0.92
    static let plinthHeightRatio = 0.12
    static let plinthCenterYRatio = -0.56

    /// Tamaño del marco para un portrait de `portraitSize` pt:
    /// (ancho, alto) = portrait x (1,22, 1,24). Ej.: 44 ->
    /// 53,7x54,6; 52 -> 63,4x64,5; 56 -> 68,3x69,4.
    static func frameSize(portraitSize: Double)
        -> (width: Double, height: Double) {
        (width: portraitSize * frameWidthRatio,
         height: portraitSize * frameHeightRatio)
    }

    /// Cuánto crece el marco por lado sobre el portrait, en
    /// horizontal y en vertical (pt): ~5-6 en los 4 tamaños,
    /// nunca más de `maxGrowthPerSide`.
    static func growthPerSide(portraitSize: Double)
        -> (x: Double, y: Double) {
        let marco = frameSize(portraitSize: portraitSize)
        return (x: (marco.width - portraitSize) / 2,
                y: (marco.height - portraitSize) / 2)
    }
}

// MARK: - 0.8.4: sin sombra negra, menú limpio, mapa centrado

/// 0.8.4 (fotos de William): FUERA toda sombra/placa negra
/// detrás del panel de menús, de los botones (franjas negras),
/// de Back, de las flechas, de los medallones del juego y del
/// marco de Caona. Ningún nodo de sombra/backing se dibuja: se
/// ve la escena y la piedra limpias. El velo `dim` de pantalla
/// completa de pausa/victoria no es una placa y se queda.
enum MenuShadow084 {
    static let hasBlackBacking = false
    static let hasPanelShadow = false
    static let hasButtonShadow = false
}

/// Menú principal 084: SIN iconitos (los de la 0.8.3 no le
/// gustaron en pantalla) y SIN candado. Botones de piedra
/// limpios con el texto centrado (bloque de MainMenuLayout082).
/// Si el Desafío Diario aún no se desbloqueó, su botón se ve
/// más oscuro (alfa 0,55) en vez de candado; al desbloquearse,
/// normal. Tocar el Daily bloqueado: golpe sordo de piedra
/// (`locked-stone`) sin entrar.
enum MainMenuLayout084 {
    static let hasIcons = false
    static let hasDailyLock = false
    static let dailyLockedAlpha = 0.55
    static let labelShiftX = 0.0
}

/// Mapa Adventure 084: de verdad centrado dentro del recuadro
/// (panel contenido 510, marco interior ±231 x ±124) y SIN
/// ningún texto de sombras: fuera el contador amarillo X/50 y
/// fuera «The boss opens at 10/10 shadows» (la regla 10/10 y el
/// boss que despierta siguen igual, solo sin esos textos).
/// Título centrado y=210; filas desde y=184 (expandida 184,
/// cerradas 40, hueco 3, fondo -172); Back 160x40 en y=-202,
/// dentro del marco con aire y sin montarse sobre el adorno.
/// Bloque [224, -222], centrado en y=0 dentro del marco.
enum MapLayout084 {
    static let panelContentHeight = 510.0
    static let titleCenterX = 0.0
    static let titleY = 210.0
    static let titleFontSize = 28.0
    /// Sin contador de sombras y sin texto de boss-opens.
    static let hasShadowsCounter = false
    static let hasBossNeedsText = false
    static let rowsTopY = 184.0
    static let expandedRowHeight = 184.0
    static let closedRowHeight = 40.0
    static let rowGap = 3.0
    static let rowWidth = 248.0
    static let rowsTotalHeight = 356.0
    static let rowsBottomY = -172.0
    static let backWidth = 160.0
    static let backHeight = 40.0
    static let backFontSize = 17.0
    static let backCenterX = 0.0
    static let backY = -202.0
    static let backTexture = "boton-piedra"
    static let blockTopY = 224.0
    static let blockBottomY = -222.0

    // Tramo expandido, relativo al centro de la fila (±92). El
    // grupo de cabecera (marco + nombre/checks) va centrado como
    // grupo: -111,5..111,5. El marco (61x54, fondo y=35) ya no
    // se monta sobre la tableta 1 (techo y=26).
    static let expandedMedallionD = 36.0
    static let expandedFrameWidth = 61.0
    static let expandedFrameHeight = 54.0
    static let expandedMedallionX = -81.0
    static let expandedMedallionY = 62.0
    static let expandedLockedAlpha = 0.55
    static let expandedLockSize = 16.0
    static let hasCheckBadgeOnFrame = false
    static let expandedNameCenterX = 36.5
    static let expandedNameY = 74.0
    static let expandedNameFontSize = 16.5
    static let expandedNameMaxWidth = 150.0
    static let expandedBossChecksCenterX = 36.5
    static let expandedBossChecksY = 48.0
    static let expandedBossCheckSize = 18.0
    static let expandedBossCheckGap = 6.0
    static let headerGroupLeftX = -111.5
    static let headerGroupRightX = 111.5
    /// 10 tabletas de piedra 46x40, rejilla 5x2 centrada
    /// (-121..121 dentro de ±124), filas y=6 e y=-38.
    static let tabletWidth = 46.0
    static let tabletHeight = 40.0
    static let tabletColumnXs = [-98.0, -49.0, 0.0, 49.0, 98.0]
    static let tabletRowYs = [6.0, -38.0]
    static let tabletNumberFontSize = 13.0
    static let tabletNumberY = 8.0
    static let tabletLockSize = 15.0
    static let tabletChecksY = -11.0
    static let tabletCheckSize = 13.0
    static let tabletCheckGap = 1.0
    static let tabletHitWidth = 46.0
    static let tabletHitHeight = 44.0
    /// Abajo del expandido: «Jefe liberado/Boss freed» o botón
    /// RETAR 228x32, centrados en y=-76. Sin texto de espera.
    static let expandedBottomY = -76.0
    static let challengeWidth = 228.0
    static let challengeHeight = 32.0
    static let challengeFontSize = 16.0
    static let challengeY = -76.0

    // Tramo cerrado (alto 40): grupo candado+nombre+checks
    // centrado como grupo (-121,5..121,5), nombre CENTRADO en
    // su columna x=-5,5 (ancho máximo 130), checks x=94,5.
    static let closedMedallionD = 24.0
    static let closedFrameWidth = 41.0
    static let closedFrameHeight = 36.0
    static let closedMedallionX = -101.0
    static let closedMedallionY = 0.0
    static let closedLockSize = 16.0
    static let closedNameCenterX = -5.5
    static let closedNameY = 0.0
    static let closedNameFontSize = 15.5
    static let closedNameMaxWidth = 130.0
    static let closedBossChecksCenterX = 94.5
    static let closedBossChecksY = 0.0
    static let closedBossCheckSize = 16.0
    static let closedBossCheckGap = 3.0
    static let closedGroupLeftX = -121.5
    static let closedGroupRightX = 121.5
}

// MARK: - 0.8.5: título dentro del cuadro, mapa sin bolitas

/// 0.8.5 (foto de William tras la 0.8.4: «todavía la palabra
/// adventure está fuera del cuadro, bájala más para que quede
/// centralizada, y quítale los marcadores a cada nivel, que se
/// vea solo al escoger el nivel, y centraliza el número»).
/// Panel contenido 510, marco interior ±231 x ±124.
/// Título 26 pt centrado en y=192: techo ~210, con ~21 pt de
/// aire hasta el filo interior (231) y sin pisar el adorno
/// superior; fondo del título ~174. Filas desde y=168
/// (expandida 180, cerradas 38, hueco 2; total 340, fondo
/// -172) y Back 160x40 en y=-202, dentro con aire.
/// SIN bolitas/checks en el mapa: ni en las tabletas de sombra
/// ni junto a los nombres de bosses. Los checks de
/// Normal/Hard/Caos se ven solo al escoger el nivel, en la
/// pantalla de dificultad (fila de checks centrada + check en
/// cada botón). El número (o candado) de cada tableta va
/// centrado horizontal y vertical (y=0).
enum MapLayout085 {
    static let panelContentHeight = 510.0
    static let innerTopY = 231.0
    static let innerHalfWidth = 124.0
    static let titleCenterX = 0.0
    static let titleY = 186.0  // 0.9.5: nivel común
    static let titleFontSize = 26.0
    /// Techo/fondo estimados del título (26 pt, display).
    static let titleTopY = 204.0
    static let titleBottomY = 168.0
    static let hasShadowsCounter = false
    static let hasBossNeedsText = false
    /// Sin marcadores en el mapa; solo en dificultad.
    static let hasChecksOnMap = false
    static let hasTabletChecks = false
    static let hasBossChecksOnMap = false
    static let checksOnlyInDifficulty = true
    static let rowsTopY = 162.0  // 0.9.5: bajo el título en 186
    static let expandedRowHeight = 180.0
    static let closedRowHeight = 38.0
    static let rowGap = 2.0
    static let rowWidth = 248.0
    static let rowsTotalHeight = 340.0
    static let rowsBottomY = -178.0
    static let backWidth = 160.0
    static let backHeight = 40.0
    static let backFontSize = 17.0
    static let backCenterX = 0.0
    static let backY = -202.0
    static let backTexture = "boton-piedra"
    static let blockTopY = 204.0
    static let blockBottomY = -222.0

    // Tramo expandido, relativo al centro de la fila (±90). Sin
    // checks bajo el nombre: el nombre se centra verticalmente
    // con el medallón (y=58) y el grupo marco+nombre sigue
    // centrado como grupo (-111,5..111,5). Marco 61x54, fondo
    // y=31; techo de tabletas y=26, sin montarse.
    static let expandedMedallionD = 36.0
    static let expandedFrameWidth = 61.0
    static let expandedFrameHeight = 54.0
    static let expandedMedallionX = -81.0
    static let expandedMedallionY = 58.0
    static let expandedLockedAlpha = 0.55
    static let expandedLockSize = 16.0
    static let hasCheckBadgeOnFrame = false
    static let expandedNameCenterX = 36.5
    static let expandedNameY = 58.0
    static let expandedNameFontSize = 16.5
    static let expandedNameMaxWidth = 150.0
    static let headerGroupLeftX = -111.5
    static let headerGroupRightX = 111.5
    /// 10 tabletas de piedra 46x40, rejilla 5x2 centrada
    /// (-121..121 dentro de ±124), filas y=6 e y=-36. Número o
    /// candado CENTRADO en la tableta (x=0, y=0), sin bolitas.
    static let tabletWidth = 46.0
    static let tabletHeight = 40.0
    static let tabletColumnXs = [-98.0, -49.0, 0.0, 49.0, 98.0]
    static let tabletRowYs = [6.0, -36.0]
    static let tabletNumberFontSize = 15.0
    static let tabletNumberX = 0.0
    static let tabletNumberY = 0.0
    static let tabletLockSize = 17.0
    static let tabletHitWidth = 46.0
    static let tabletHitHeight = 42.0
    /// Abajo del expandido: «Jefe liberado/Boss freed» o botón
    /// RETAR 228x28, centrados en y=-74 (fondo -88, dentro de
    /// la fila ±90). Sin texto de espera.
    static let expandedBottomY = -74.0
    static let challengeWidth = 228.0
    static let challengeHeight = 28.0
    static let challengeFontSize = 16.0
    static let challengeY = -74.0

    // Tramo cerrado (alto 38): sin checks, el grupo
    // medallón+nombre se recentra como grupo (-111,5..111,5):
    // marco 41x36 en x=-91, nombre centrado en su columna
    // x=26,5 (ancho máximo 170).
    static let closedMedallionD = 24.0
    static let closedFrameWidth = 41.0
    static let closedFrameHeight = 36.0
    static let closedMedallionX = -91.0
    static let closedMedallionY = 0.0
    static let closedLockSize = 16.0
    static let closedNameCenterX = 26.5
    static let closedNameY = 0.0
    static let closedNameFontSize = 15.5
    static let closedNameMaxWidth = 170.0
    static let closedGroupLeftX = -111.5
    static let closedGroupRightX = 111.5
}

/// 0.8.5 (pedido de William): FUERA los botones de virar ↺ ↻ en
/// todos los modos; la gravedad vira solo girando el celular
/// (sensor) más el viraje forzado del culebrón. El único botón
/// redondo del juego es la pausa, y se hace más evidente como
/// medallón de piedra monumental: radio dibujado 23 (antes 21),
/// filo de oro 3,5, anillo interior 19, glifo ❚❚ dorado de 22 y
/// hit 52x52. Se hunde con sonidito de piedra como siempre.
enum PauseStone085 {
    static let buttonNames = ["btnPause"]
    static let hasTurnButtons = false
    static let gravityFromSensorOnly = true
    static let drawnRadius = 23.0
    static let hitWidth = 52.0
    static let hitHeight = 52.0
    static let goldBorderWidth = 3.5
    static let innerRingRadius = 19.0
    static let innerRingWidth = 1.4
    static let glyphSize = 22.0
    static let diamondSize = 6.5
    static let diamondOffsetY = 20.0
}

/// 0.8.5: marco de Caona más evidente en piedra: filo de oro del
/// arco 0,06x (antes 0,045x), anillo interior 0,035x y disco
/// dorado 0,07x. Mismo tamaño de marco (1,22x1,24), mismas
/// reacciones, sin tapar tablero.
enum CaonaFrame085 {
    static let goldBorderRatio = 0.06
    static let innerRingWidthRatio = 0.035
    static let discRadiusRatio = 0.07
}

/// 0.8.5 (refinamiento de William): el borde de la tableta en el
/// mapa cuenta la MEJOR dificultad ganada de ese nivel, sin
/// bolitas: Normal ganado = borde verde, Hard ganado = borde
/// rojo, Caos ganado = borde dorado con filo violeta por dentro
/// y brillo suave. Disponible sin ganar pulsa con filo de oro;
/// bloqueada, oro tenue y candado centrado. Aplica también al
/// resplandor del marco del boss. Detalle de checks solo en
/// selección de dificultad.
enum MapBorder085 {
    static let normalBorder = "verde"
    static let hardBorder = "rojo"
    static let chaosBorder = "dorado"
    static let chaosInnerViolet = false
    static let chaosSoftGlow = true

    /// Mejor dificultad ganada: "chaos" > "hard" > "normal" > nil.
    static func bestDifficulty(normalDone: Bool, hardDone: Bool,
                               chaosDone: Bool) -> String? {
        if chaosDone { return "chaos" }
        if hardDone { return "hard" }
        if normalDone { return "normal" }
        return nil
    }
}

/// 0.8.6 (pedido de William sobre la pantalla de dificultad):
/// el título de un nodo sombra dice solo «Sombras» / «Shadows»
/// (antes «Sombras del Quebrantador», que se salía del recuadro),
/// centrado en x=0 dentro del marco interior (ancho útil 248) y
/// al mismo tamaño que un nombre de boss (23 pt). Las opciones
/// de dificultad no disponibles NO llevan candado: se ven más
/// oscuras (alfa 0,55, como el Daily bloqueado) hasta ser
/// accesibles; tocarlas da el golpe sordo de piedra sin entrar.
/// Los checks se quedan en esta pantalla. Las tabletas y bosses
/// bloqueados del mapa conservan su candado centrado.
enum DifficultyLayout086 {
    static let titleCenterX = 0.0
    static let titleFontSize = 23.0
    /// Nombre de boss largo (Guabá de las Raíces): baja a 19 pt
    /// para caber en una línea dentro del recuadro, sin cambiar
    /// el nombre ni envolver sobre el subtítulo.
    static let titleLongFontSize = 19.0
    static let titleLongThreshold = 16
    static let titleMaxWidth = 248.0
    static let hasLockOnLockedOption = false
    static let lockedOptionAlpha = 0.55
    static let unlockedOptionAlpha = 1.0
}

/// 0.8.6 (pedido de William sobre la vista de combate): botón de
/// pausa SIN círculo ni anillo. Tableta de piedra monumental
/// rectangular 52x44 con esquinas talladas (radio 8), filo de oro
/// 2,6, filo interior rectangular y glifo ❚❚ dorado de 20 pt
/// centrado. Hit completo 52x44, se hunde con sonidito de piedra.
/// El portrait de Caona conserva su marco como está.
enum PauseTablet086 {
    static let hasCircle = false
    static let hasRing = false
    static let width = 52.0
    static let height = 44.0
    static let cornerRadius = 8.0
    static let goldBorderWidth = 2.6
    static let innerInset = 4.0
    static let innerCornerRadius = 5.0
    static let glyphSize = 20.0
}

/// 0.8.6 (sugerencia 2 escogida por William): filo de cada
/// dificultad en su color en la pantalla de selección, igual que
/// las tabletas del mapa: Normal verde, Hard rojo, Caos dorado
/// con filo violeta por dentro. En opción bloqueada/oscura el
/// color se apaga junto con el botón (alfa 0,55); desbloqueada,
/// vivo. Checks como están.
enum DifficultyBorder086 {
    static let normalBorder = "verde"
    static let hardBorder = "rojo"
    static let chaosBorder = "dorado"
    static let chaosInnerViolet = false
    static let innerInset = 4.0
    static let innerCornerRadius = 9.0
    static let innerLineWidth = 1.8
}

/// 0.8.7 (feedback de William: victoria limpia). La victoria de
/// sombra y de boss enseña SOLO lo esencial, centrado dentro del
/// marco interior (panel contenido 510, interior ±231 x ±124):
/// título «¡Completado!»/«Completed!», check verde grande,
/// retrato con marco elemental + corazón como conjunto centrado
/// (marco 142,3x126,5 en x=-45 y corazón 72 en x=80: conjunto
/// -116...116 exacto), en boss la línea esencial del fragmento
/// («Fragmento X de 5») y los botones. FUERA la línea de
/// liberación, el contador de nodo/sombras y la amenaza violeta
/// del Quebrantador; el dato del animal y la línea de misterio
/// se quedan donde viven (Bestiario e intro), no en la victoria.
/// El boss sigue yendo a su entrada del Bestiario. Sin brillo
/// nuevo en el check, sin retrato deshaciéndose y sin pulso en
/// «Siguiente nodo»: nada de eso se pidió.
/// Bloque [209, -222] dentro del marco, con aire entre piezas;
/// en sombra el hueco del fragmento queda como aire y los
/// botones no se mueven entre pantallas.
enum VictoryLayout087 {
    static let panelContentHeight = 510.0
    static let innerHalfHeight = 231.0
    static let innerHalfWidth = 124.0
    static let titleY = 186.0  // 0.9.5: nivel común
    static let titleFontSize = 32.0
    static let checkY = 122.0  // 0.9.5: sin pisar el título
    static let checkSize = 80.0
    static let portraitY = 12.0
    static let portraitD = 84.0
    static let portraitFrameWidth = 142.296   // 84 x 1,694
    static let portraitFrameHeight = 126.504  // 84 x 1,506
    static let portraitCenterX = -45.0
    static let heartCenterX = 80.0
    static let heartSize = 72.0
    /// Solo boss: «Fragmento X de 5» / «Fragment X of 5».
    // 0.9.7: nombre centrado bajo portrait+corazón.
    static let nameY = -68.0
    static let nameFontSize = 19.0
    static let fragmentY = -96.0
    static let fragmentFontSize = 16.0
    static let hasFreedLine = false
    static let hasNodeCounterLine = false
    static let hasThreatLine = false
    static let primaryY = -134.0
    static let primaryWidth = 248.0
    static let primaryHeight = 52.0
    static let primaryFontSize = 18.0
    /// Pareja Mapa/Rejugar en piedra monumental como el botón
    /// principal (textura `boton-piedra` forzada a 120x52, filo
    /// dorado de la propia textura, texto centrado, hit completo
    /// 120x52; se hunde y suena como los demás). FUERA la losa
    /// dibujada oscura con rombos de la 0.8.2. Conjunto ±124.
    static let pairY = -196.0
    static let pairWidth = 120.0
    static let pairHeight = 52.0
    static let pairCenterX = 64.0
    static let pairFontSize = 17.0
    static let pairUsesStoneTexture = true
    static let pairHasDrawnDiamonds = false
    /// Ancho útil del texto dentro de la textura a 120 pt: el
    /// marco interior de la textura mide ~79 pt; con respiro, 72.
    static let pairTextMaxWidth = 72.0
}

/// 0.8.7 (feedback de William: la pausa se veía apagada, «greyed
/// out», abajo a la derecha del HUD). Misma tableta rectangular
/// 52x44 sin círculo ni anillo, pero ILUMINADA y centrada en su
/// espacio: piedra clara legible (96,80,58, contra el 53,47,38
/// de antes y la tarjeta 38,32,28), filo de oro vivo a alfa 1
/// y 3,2 de grueso, filo interior a 0,75 y glifo ❚❚ dibujado
/// como dos barras sólidas de oro brillante centradas exactas
/// (6x20, hueco 6, centros x=±6, y=0) en vez de la fuente, cuyo
/// ❚ caía fino y gris. Alfa 1 y z 6 sobre las tarjetas. Hit
/// completo 52x44, se hunde con sonidito de piedra. Vale en
/// Aventura, Modo Libre (Mina) y Desafío Diario, en las 4
/// gravedades, sin tapar tablero ni Dynamic Island: el sitio
/// lo sigue dando el layout de cada modo (ver GameSceneCombat
/// y placeHUD), centrado en la mitad superior de la tarjeta del
/// jugador en vertical y en su hueco lateral de lado.
enum PauseTablet087 {
    static let hasCircle = false
    static let hasRing = false
    static let width = 52.0
    static let height = 44.0
    static let cornerRadius = 8.0
    static let fillRed = 96.0
    static let fillGreen = 80.0
    static let fillBlue = 58.0
    static let goldBorderWidth = 3.2
    static let goldBorderAlpha = 1.0
    static let innerInset = 4.0
    static let innerCornerRadius = 5.0
    static let innerBorderAlpha = 0.75
    static let innerBorderWidth = 1.4
    static let barWidth = 6.0
    static let barHeight = 20.0
    static let barGap = 6.0
    static let barCenterX = 6.0   // (6 + 6) / 2
    static let barCornerRadius = 2.0
    static let glyphRed = 255.0
    static let glyphGreen = 214.0
    static let glyphBlue = 92.0
    static let alpha = 1.0
    static let zPosition = 6.0
}

/// 0.8.8 (feedback de William): previa al combate centrada y
/// organizada, sin encabezado de tramo («Aventura» / «La Vereda
/// Mojada») y sin info de velocidad (HP/ataca cada/línea cada).
/// Nombre y portrait como conjunto centrado en x=0 dentro del
/// marco interior (panel 510, ±231 x ±124): nombre 26 pt en
/// y=198 (borde 211), portrait D=92 (marco ~156x139) en y=106,
/// sello de dificultad 20, misterio -16, fila del sol (solo
/// nodo 1) -60, A LIBERARLO 248x54 en -128 y Back 150x48 en
/// -190. Bloque [211, -214] centrado, con aire entre piezas.
enum LevelIntroLayout088 {
    static let panelContentHeight = 510.0
    static let innerHalfHeight = 231.0
    static let innerHalfWidth = 124.0
    static let nameCenterX = 0.0
    static let nameY = 186.0  // 0.9.5: nivel común de títulos
    static let nameFontSize = 26.0
    static let portraitCenterX = 0.0
    static let portraitY = 98.0
    static let portraitD = 92.0
    static let sealY = 4.0  // 0.9.5: HARD/CAOS bajo la imagen, sin tapar
    static let mysteryY = -24.0  // bajo el sello, sin pisar amuletos
    static let sunRowY = -60.0
    // 1.0.0 b30: Empezar/Atrás bajan y se achican un poco para
    // dar sitio al grid de 5 amuletos (2 filas) sin solapar.
    static let startY = -160.0
    static let startWidth = 248.0
    static let startHeight = 46.0
    static let mapY = -206.0
    static let mapWidth = 150.0
    static let mapHeight = 42.0
    static let hasPlaceHeader = false
    static let hasSpeedInfo = false
}

/// 0.8.8 (feedback de William): Bestiario con TODA la
/// información de los 5 animales centrada dentro del recuadro
/// y sin solapamientos (en su foto el texto violeta se montaba
/// sobre el dorado de la Piedra del Sol). Mismo panel 510
/// (interior ±231 x ±124), retratos corrupta/sana D=72 en
/// x=±62 como conjunto centrado, y filas de texto con hueco
/// real para su alto envuelto: dato hasta 3 líneas a 14,5 pt
/// (~52 de alto) en y=-20, truco 1-2 líneas en -62, pista
/// violeta hasta 2 líneas (~35) en -94, fila del sol en -132
/// y fragmentos en -160; navegación en -196 (fondo -221,
/// dentro del marco). Todo en x=0 salvo la fila del sol, que
/// va como conjunto centrado (gema + línea).
enum BestiaryLayout088 {
    static let panelContentHeight = 510.0
    static let innerHalfHeight = 231.0
    static let innerHalfWidth = 124.0
    static let titleY = 196.0
    static let titleFontSize = 30.0
    static let pageY = 170.0
    static let portraitY = 112.0
    static let portraitD = 72.0
    static let portraitCenterX = 62.0
    static let nameY = 36.0
    static let fragmentY = 14.0
    static let infoY = -22.0
    static let infoMaxLines = 3
    static let trickY = -66.0
    static let hintY = -102.0
    static let hintMaxLines = 2
    static let sunRowY = -138.0
    static let fragmentsY = -164.0
    static let navRowY = -198.0
    static let arrowDrawnSize = 56.0
    static let arrowHitWidth = 64.0
    static let arrowHitHeight = 64.0
    static let arrowCenterX = 94.0
    static let menuWidth = 128.0
    static let menuHeight = 50.0
    static let menuFontSize = 17.0
}

// MARK: - 0.9.0 «Caona despierta»

/// Caos SOLO dorado (William): fuera el filo violeta en mapa,
/// dificultad y previa. Normal verde, Hard rojo, Caos dorado solo.
enum ChaosGold090 {
    static let normalBorder = "verde"
    static let hardBorder = "rojo"
    static let chaosBorder = "dorado"
    static let chaosInnerViolet = false
    static let cornerChecksOnDifficultyButtons = false
    static let checksRowAboveNode = true
    static let liberatedAnimalGreenShadowOnMap = false
    static let normalTabletGreenBorder = true
}

/// Barra de HP enemiga rework: geometría determinista en las 4
/// gravedades. El relleno se calcula desde la fracción (no escala
/// acumulada), las marcas de cuarto van en 25/50/75 exactos y el
/// cristal de cada cuarto se enciende según cuartos restantes.
enum EnemyHPBarGeometry090 {
    static func innerWidth(pillWidth: Double) -> Double {
        max(4, pillWidth - 4)
    }
    static func fillWidth(pillWidth: Double, fraction: Double) -> Double {
        innerWidth(pillWidth: pillWidth) * min(1, max(0, fraction))
    }
    static func fillLeftX(pillWidth: Double) -> Double {
        -innerWidth(pillWidth: pillWidth) / 2
    }
    static func quarterMarkX(pillWidth: Double, quarter: Int) -> Double {
        let iw = innerWidth(pillWidth: pillWidth)
        return -iw / 2 + iw * Double(max(1, min(3, quarter))) / 4
    }
    /// Cristal del cuarto q (1...3) encendido si aún queda ese cuarto.
    static func crystalLit(quarter: Int, quartersRemaining: Int) -> Bool {
        quartersRemaining > quarter
    }
}

/// Menú principal (0.9.3): 5 botones piedra centrados, sin iconos
/// y SIN Bestiario (su info vive en el Diario). Centros con paso
/// 58: 116/58/0/-58/-116, bloque centrado en y=0.
enum MainMenuLayout090 {
    static let buttonNames = ["btnPlay","btnFree","btnVChallenges","btnVGuerraMenu","btnJournal","btnVGallery","btnSettings"]
    static let buttonWidth = 248.0
    static let buttonHeight = 50.0
    static let buttonStep = 52.0
    static let buttonFontSize = 20.0
    static let panelContentHeight = 510.0
    static let recordY = -168.0  // hueco reservado bajo el bloque de 5
    static let recordFontSize = 14.5
    static func buttonY(index: Int) -> Double {
        MenuCentering082.rowCenters(count: buttonNames.count,
                                    step: buttonStep)[index]
    }
}

/// Diario/Journal (0.9.4): título DIARIO/JOURNAL DENTRO del
/// recuadro y centrado (titleY 186, borde superior ~200, lejos del
/// marco interior que pisaba en la foto de William), SIN contador
/// #/#, y categorías Héroes/Animales/Gemas/Historia como botones
/// de piedra monumental (textura boton-piedra/-activa forzada),
/// texto centrado ES/EN y hit box completo. Todo en x=0 dentro
/// del marco interior (±124 x, ±231 y). Animales: corrupta/sana a
/// ±60 con D=64 (marco ~108, conjunto ±114).
enum JournalLayout090 {
    static let panelContentHeight = 510.0
    static let titleY = 186.0
    static let titleFontSize = 28.0
    static let tabY = 146.0
    static let tabWidth = 58.0
    static let tabHeight = 38.0
    static let tabGap = 4.0
    static func tabX(index: Int) -> Double {
        (Double(index) - 1.5) * (tabWidth + tabGap)
    }
    // 0.9.6: portraits que no cubren el nombre en ninguna
    // página (el marco elemental mide 1,506xD de alto: con
    // D=84 en y=74 su fondo caía sobre el nombre en y=16).
    // Ahora: fondo del marco >=30, nombre en y=14 centrado y
    // visible, techo del marco bajo las pestañas (fondo 127).
    static let portraitY = 78.0
    static let portraitD = 64.0
    static let animalPortraitD = 58.0
    static let animalPortraitCenterX = 60.0
    static let gemArtSize = 88.0
    static let nameY = 14.0
    static let fragmentY = -8.0
    static let infoY = -52.0
    static let extraY = -112.0
    static let fragmentsY = -152.0
    static let navRowY = -198.0
    static let arrowCenterX = 94.0
    static let menuWidth = 128.0
    static let menuHeight = 50.0
    static let menuFontSize = 17.0
}

/// 0.9.6, PORTRAITS DE SOMBRAS por dificultad: UN solo portrait
/// circular por pelea, con su marco pintado en el arte aprobado
/// (Normal negra sola; Hard dúo negra+violeta con marco
/// negro/violeta; Caos fusión negra/violeta). Sin dos círculos
/// solapados y sin bordes/halos violetas añadidos (ni marco Hard
/// cuadrado, ni marca Caos, ni glow circular) en HUD, previa ni
/// Diario. El PNG lleva alfa fuera del círculo: nada cuadrado.
/// Tamaños centrados: previa 140 en y=98 (nombre 186 arriba,
/// sello y=4 abajo, sin tocarse); Diario las tres formas en fila
/// centrada como grupo (lado 70 en x=-80/0/80, rótulo bajo cada
/// una); HUD el lado del medallón de siempre.
enum ShadowPortrait096 {
    static func imageName(difficulty: Difficulty) -> String {
        switch difficulty {
        case .normal: return "sombra-negra"
        case .hard: return "sombra-duo-hard"
        case .chaos: return "sombra-fusion-caos"
        }
    }
    static let previewSide = 140.0
    static let difficultySide = 84.0
    static let victorySide = 110.0
    static let defeatSide = 128.0
    static let journalSide = 68.0
    static let journalY = 84.0
    static let journalLabelY = 38.0
    static func journalCenterX(index: Int) -> Double {
        Double(index - 1) * 80.0
    }
    /// Grupo del Diario centrado en x=0 dentro del marco ±124.
    static var journalGroupHalfWidth: Double {
        80.0 + journalSide / 2
    }
}

/// 0.9.6, FRAMES CEIBA de Caona y Kukú (arte aprobado con
/// ambos; izquierdo con coquí = Kukú, derecho con heliconia =
/// Caona): cada portrait va majestuoso DENTRO de su frame, con
/// el anillo redondo de progreso visible FUERA del frame,
/// separados y centrados en su hueco. La abertura del frame es
/// 0,61 del lado del sprite recortado (centro transparente).
enum CeibaFrame096 {
    static let innerRatio = 0.61
    static func frameSide(portraitSide: Double) -> Double {
        portraitSide / innerRatio
    }
    /// Anillo de progreso fuera del frame, sin taparlo.
    static func ringRadius(portraitSide: Double) -> Double {
        frameSide(portraitSide: portraitSide) / 2 + 2
    }
    static let journalPortraitSide = 52.0
}

/// 0.9.6 sugerencia 3: números de daño (y textos flotantes)
/// centrados sin cortarse. El punto se acota al rectángulo
/// visible de la escena con margen, contando el tamaño real de
/// la etiqueta y el giro lateral (ancho/alto se intercambian).
enum FloatingTextLayout097 {
    static let margin = 10.0
    static func clamped(x: Double, y: Double,
                        labelWidth: Double, labelHeight: Double,
                        sceneWidth: Double, sceneHeight: Double,
                        lateral: Bool) -> (x: Double, y: Double) {
        // 0.9.7: el frame de SKLabelNode subestima el texto real
        // (foto de William: «Mantén…» se cortaba a la izquierda);
        // se acota con el tamaño inflado y margen de sobra.
        let w = (lateral ? labelHeight : labelWidth) * 1.22 + 10
        let h = (lateral ? labelWidth : labelHeight) * 1.25 + 6
        let maxX = max(0, sceneWidth / 2 - w / 2 - margin)
        let maxY = max(0, sceneHeight / 2 - h / 2 - margin)
        return (min(maxX, max(-maxX, x)),
                min(maxY, max(-maxY, y)))
    }
}

/// 0.9.6 sugerencia 1: frames de animales según su poder —
/// Juey rocas, Guabá raíces, Culebrón cristal, Múcaro
/// oscuridad, Sapo lodo. El marco elemental ya lo cuenta y un
/// emblema circular como cresta centrada sobre el frame lo
/// remata, sin tapar portrait ni nombre (HUD/previa/Diario).
enum AnimalPowerFrame096 {
    static func frameImage(level: Int) -> String {
        ["marco-juey","marco-culebron","marco-mucaro","marco-sapo","marco-juey","marco-mucaro","marco-sapo","marco-culebron","marco-juey","marco-sapo","marco-mucaro","marco-mucaro"][max(0, min(11, level - 1))]
    }
    static func badgeImage(level: Int) -> String {
        // roca / raíces / cristal / oscuridad (luna dibujada,
        // sin imagen) / lodo (roca teñida de marrón)
        ["rock","shard1","","rock","gem2","gem4","gem1","gem3","rock","gem0","shard1","shard1"][max(0, min(11, level - 1))]
    }
    static let badgeSideRatio = 0.30
    // Cresta centrada arriba del frame: abajo vive la
    // pastilla de cuenta atrás del HUD.
    static let badgeCenterYRatio = 0.58
}

/// Previa con amuletos (1.0.0 b30): GRID centrado de los 5
/// amuletos en 2 filas (3 arriba, 2 abajo centrados), chips
/// piedra 78x40 con hueco real de 5 entre ellos — nada se
/// monta, todo se lee y se puede escoger. Antes el layout era
/// de 3 chips con paso 52 y los 5 nuevos salían uno encima
/// del otro (foto de William). Solo el seleccionado alumbra
/// (alpha 1); abierto sin escoger 0.65 legible, bloqueado
/// 0.40 oscuro sin candado.
enum AmuletLayout090 {
    static let titleY = -44.0
    static let chipWidth = 78.0
    static let chipHeight = 40.0
    static let chipGap = 5.0
    static let rowGap = 4.0
    static let firstRowY = -70.0
    static let count = 5
    static let firstRowCount = 3
    static let unselectedAlpha = 0.65
    static let lockedAlpha = 0.40
    static let hasLockOnLockedOption = false
    static func chipPosition(index: Int) -> (x: Double, y: Double) {
        let row = index < firstRowCount ? 0 : 1
        let col = index - row * firstRowCount
        let inRow = row == 0 ? firstRowCount : count - firstRowCount
        let x = (Double(col) - Double(inRow - 1) / 2)
            * (chipWidth + chipGap)
        let y = firstRowY - Double(row) * (chipHeight + rowGap)
        return (x, y)
    }
    static func chipX(index: Int) -> Double {
        chipPosition(index: index).x
    }
    static func chipY(index: Int) -> Double {
        chipPosition(index: index).y
    }
}

/// Barra de habilidades junto al portrait de Caona, con marca de
/// mitad. Hit del portrait cómodo (mínimo 64) sin tapar el tablero.
enum SuperBarLayout090 {
    static let portraitHitMin = 88.0
    static let barHeight = 12.0
    static let halfMarkFraction = 0.5
}

/// Ajustes (Parte 3): 7 botones con «Tutorial: repetir», bloque
/// re-centrado en el panel contenido 510 (interior ±231): título
/// 28 pt en y=196 (borde 213) y botones 248x46 paso 52 en
/// 128/76/24/-28/-80/-132/-184 (borde inferior -207); bloque
/// [213, -207] centrado en y≈0, sin solapar título ni marco.
enum SettingsLayout090 {
    static let panelContentHeight = 510.0
    static let titleY = 186.0  // 0.9.5: bajado al nivel común
    static let titleFontSize = 28.0
    static let buttonSlots = ["btnSound", "btnHaptics", "btnSens",
                              "btnLanguage", "btnDeveloper",
                              "btnTutorialReplay", "btnMenu"]
    static let buttonWidth = 248.0
    static let buttonHeight = 46.0
    static let buttonStep = 52.0
    static let buttonFontSize = 17.0
    static let wipeConfirmFontSize = 16.0
    static let firstButtonY = 128.0
    /// 0.9.6: con Desarrollador abierto hay 9 botones (entran
    /// «Desbloquear todo» y «Barras llenas»): 248x36 paso 42 en
    /// 140/98/56/14/-28/-70/-112/-154/-196, centrados en x=0;
    /// techo 158 bajo el título (fondo ~172) y suelo -214 dentro
    /// del marco interior ±231.
    static let devButtonCount = 9
    static let devButtonHeight = 36.0
    static let devButtonStep = 42.0
    static let devFirstButtonY = 140.0
    static func devButtonY(index: Int) -> Double {
        devFirstButtonY - Double(index) * devButtonStep
    }
    static func buttonY(index: Int) -> Double {
        firstButtonY - Double(index) * buttonStep
    }
}

/// 0.9.6, CORAZONES CENTRADOS con espacio fijo para 6: el paso
/// se calcula SIEMPRE para 6 huecos (5 de vida + 1 del amuleto),
/// así el tamaño no cambia al ganar el sexto corazón, y cada
/// fila se centra en su zona con los corazones que tenga
/// (vertical 5 o 6 en una fila; lateral 3+2 o 3+3, la segunda
/// fila centrada y no pegada a la izquierda).
enum HeartsRowLayout096 {
    static let fixedSlots = 6
    static func paso(size: Double, ancho: Double,
                     porFila: Int) -> Double {
        let huecos = max(1, min(porFila, fixedSlots))
        return min(size + 2, ancho / Double(huecos))
    }
    /// Centro x del corazón `index` (0-based) en su fila.
    static func centerX(index: Int, visibles: Int, porFila: Int,
                        paso: Double) -> Double {
        let fila = index / max(1, porFila)
        let enFila = min(porFila, visibles - fila * porFila)
        let col = index % max(1, porFila)
        return (Double(col) - Double(enFila - 1) / 2) * paso
    }
}

/// Ayudita de tutorial: losa piedra centrada, corta, saltable.
/// Desaparece al hacer la acción; si no llega, avanza sola a los
/// 9 s para que los pasos de un nodo quepan en la pelea.
enum TutorialLayout090 {
    static let chipWidth = 300.0
    static let chipHeight = 72.0
    static let fontSize = 14.0
    static let autoAdvanceSeconds = 9.0
}
