import SpriteKit
import UIKit

// Borikén 0.8.2 — MENÚ A, PIEDRA MONUMENTAL (la Opción A que eligió
// William): panel de piedra tallada con oro (`panel-piedra`), botones
// de losa (`boton-piedra` / `-activo`) y letras doradas grabadas en
// TODAS las pantallas: principal, Ajustes, Aventura/mapa, selección
// de nivel/dificultad, pausa, victoria, derrota y Bestiario. Sin
// coquí, sin retrato y sin info de Caona en los menús: Caona vive en
// el HUD de combate y reacciona ahí (ver GameSceneCombat).
//
// La regla es corta: piedra tallada + oro, fuente monumental
// (Georgia-Bold, la serif grabada de la referencia A) en títulos y
// botones, Avenir Next en cuerpo/notas para que lo largo se lea,
// jerarquía clara por tamaño y botones grandes y legibles. Todo lo
// que una pantalla de menú dibuja sale de aquí: si una pantalla usa
// un número que no está en este archivo, es un número que se coló y
// hay que traerlo aquí.
//
// Por qué existe este archivo y no un tema en cada pantalla: en la 0.5.0
// cada pantalla ponía sus propios tamaños (títulos 25/27, botones
// 38/44/48/52/54 de alto, fuentes 13/16/17/18/19/20/21) y el resultado
// se veía armado con piezas de juegos distintos. Aquí vive la rejilla
// y la escena solo la aplica (ver INTEGRACION-070.md, §0).
//
// 0.7.1, PANEL CONTENIDO (hotfix): el panel a pantalla completa de la
// 0.7.0 fue un error de interpretación — William lo vio en su iPhone
// tapando hasta la página de inicio ("te dije que cambiaras el menú no
// que lo agrandaras"). El estilo nuevo se queda (isla de noche, piedra
// tallada + oro, una sola fuente, botones grandes); lo que cambia es
// el TAMAÑO: cada menú es un panel de piedra CONTENIDO y centrado,
// máximo `panelWidthFraction` (85%) del ancho y `panelHeightFraction`
// (70%) del alto del jugador, con la escena/arte visible alrededor por
// los cuatro lados. La página de inicio/intro no lleva panel ninguno:
// la isla, el título y PRESS START se ven completos.
//
// NADA SOLAPADO EN LAS 4 GRAVEDADES: los menús viven en el overlay del
// HUD, que rota con la gravedad como todo el HUD (`moveHUD` /
// `placeHUD`); las medidas de aquí son en puntos del jugador, no de la
// pantalla, así que cada pantalla se coloca desde `playerW`/`playerH`
// (ancho/alto del jugador) y se revisa a ojo con maquetas en las 4
// gravedades antes del push (checklist en INTEGRACION-070.md, §0).

enum MenuStyle {
    /// Monumental grabada (títulos y botones, menú A) y Avenir Next
    /// para cuerpo/notas/HUD.
    static let fontDisplay = "Georgia-Bold"
    static let fontFamily = "AvenirNext"
    static let fontHeavy = "AvenirNext-Heavy"
    static let fontMedium = "AvenirNext-DemiBold"

    /// Texturas del menú A y su 9-slice (ver tools/add_assets_080.py:
    /// panel instalado a 331x520 pt @2x, botón a 260x52 pt @3x, para
    /// que las esquinas del centerRect midan lo que deben en puntos).
    static let panelTexture = "panel-piedra"
    static let panelCenterRect = CGRect(x: 0.12, y: 0.07, width: 0.76, height: 0.86)
    static let buttonTexture = "boton-piedra"
    static let buttonActiveTexture = "boton-piedra-activo"
    static let buttonCenterRect = CGRect(x: 0.17, y: 0.24, width: 0.66, height: 0.52)
    /// Ancho útil dentro del panel contenido (331 pt en 390): el marco
    /// tallado se come ~40 pt por lado, así que el contenido vive en
    /// ±124 y los botones anchos miden 248, no 260-292 como antes.
    static let contentWidth: CGFloat = 248
    /// Desde este ancho la textura va siempre (los rombos
    /// laterales comen 70 pt de texto útil). 0.8.1: sube de 118 a
    /// 150 — a 118 la textura dejaba 26 pt útiles y el auto-ajuste
    /// encogía «Turn: Normal»/«Sensor centered» hasta ilegible.
    static let buttonTextureMinWidth: CGFloat = 150
    /// 0.8.2 (foto de William: el «Menu» 128x50 del Bestiario se
    /// veía como la losa azul del menú viejo): un botón estrecho
    /// con texto corto también usa la textura si mide al menos
    /// esto y el texto medido cabe en ancho - 70. Por debajo (o
    /// con texto largo: Título 104 del mapa, teclas) va la losa
    /// dibujada de piedra marrón monumental con filo de oro de
    /// `drawnSlab`, nunca azul. Excepción 0.8.7: la pareja
    /// Mapa/Rejugar de victoria (120x52) fuerza la textura
    /// monumental como «Siguiente nodo» (`forceTexture` en
    /// makeButton), con el texto auto-ajustado a 72 pt útiles.
    static let buttonTextureShortTextMinWidth: CGFloat = 110
    /// Flechas del Bestiario (0.8.1): chevrón de piedra tallada con
    /// filo de oro (`flecha-piedra-*`, arte concepts/0.8.1) sobre la
    /// losa dibujada. Fuera las ‹ › oscuras del menú viejo.
    static let arrowLeftTexture = "flecha-piedra-izquierda"
    static let arrowRightTexture = "flecha-piedra-derecha"
    /// Mínimos de texto de menú (0.8.1, feedback de William: la pausa
    /// no se leía): ningún botón baja de 15 pt reales tras el
    /// auto-ajuste y ninguna nota de 13,5. Si un texto no cabe a ese
    /// tamaño, se acorta el texto o se re-maqueta, no se encoge.
    static let buttonFontMin: CGFloat = 15
    static let noteFontMin: CGFloat = 13.5

    /// Jerarquía (tamaño en pt, peso): título > sección > botón >
    /// cuerpo > nota. Un título nunca baja de 25 ni un botón de 18.
    static let titleSize: CGFloat = 27
    /// Título grande de pantalla (AVENTURA, BESTIARIO, ¡Completado!):
    /// enorme, pero en la misma familia y el mismo oro que el resto.
    static let displayTitleSize: CGFloat = 34
    static let sectionSize: CGFloat = 20
    static let buttonSize: CGFloat = 19
    static let bodySize: CGFloat = 16.5
    static let noteSize: CGFloat = 14

    /// Botones: grandes y legibles. El principal mide 260x52 como
    /// mínimo; en Ajustes/pausa, 276 de ancho y 44 de alto como mínimo
    /// (el tacto manda: nada por debajo de 44 pt de alto).
    static let buttonMinWidth: CGFloat = 260
    static let buttonMinHeight: CGFloat = 52
    static let buttonSmallHeight: CGFloat = 44
    static let buttonSpacing: CGFloat = 56

    /// Paneles: piedra oscura con filo de oro, radios de HUDPalette.
    /// 0.7.1, CONTENIDOS: el panel de cada menú mide como máximo el
    /// 85% del ancho y el 70% del alto DEL JUGADOR (390x844 siempre,
    /// también de lado: el overlay gira con la gravedad), centrado,
    /// con la escena visible alrededor. En 390x844 eso es 331,5 x
    /// 590,8 pt como techo; cada pantalla pide su alto (ver
    /// `makeContainedMenu`) y nunca pasa de ahí. El ancho además se
    /// topa en 336 pt para que en teléfonos grandes no se estire.
    static let panelWidthFraction: CGFloat = 0.85
    static let panelHeightFraction: CGFloat = 0.70
    static let panelMaxWidth: CGFloat = 336
    static let panelCornerRadius: CGFloat = HUDPalette.radioTarjeta
    /// Grosor del filo de oro del panel (grueso, que se vea tallado).
    static let goldBorderWidth: CGFloat = 3.5

    /// Colores: los de HUDPalette, sin inventar otros. Título en oro
    /// luz, cuerpo en tinta, nota en tinta al 75%.
    static let titleColor = HUDPalette.oroLuz
    static let bodyColor = HUDPalette.tinta
    static let goldColor = HUDPalette.oro
    static let stoneColor = HUDPalette.piedra
    static let stoneDeepColor = HUDPalette.piedraHondo

    /// Mínimos por rol (0.8.1): los números viven en
    /// `MenuTextMinimum` (MenuLogic.swift, lógica pura probada en
    /// tools/test_081.py) y aquí se exponen en CGFloat. Ninguna
    /// etiqueta de menú baja de su rol; el efectivo tras encoger
    /// tampoco baja de `buttonFontMin` (15).
    static let minTitleSize = CGFloat(MenuTextMinimum.titleSize)            // 25
    static let minDisplayTitleSize = CGFloat(MenuTextMinimum.displayTitleSize)  // 32
    static let minButtonSize = CGFloat(MenuTextMinimum.buttonSize)          // 16
    static let pausePrimarySize = CGFloat(MenuTextMinimum.pausePrimarySize)      // 19
    static let pauseSecondarySize = CGFloat(MenuTextMinimum.pauseSecondarySize)  // 17
    static let minBodySize = CGFloat(MenuTextMinimum.bodySize)              // 14,5
    static let minNoteSize = CGFloat(MenuTextMinimum.noteSize)              // 13,5

    /// Corazones del HUD de combate (0.6.0): la vida se enseña como
    /// fila de 10 corazones rojos, no como número "♥ n/10" solo. El
    /// escudo es contador "🛡 n/5" con el tope visible (ver
    /// INTEGRACION-060.md, § HUD).
    static let maxHeartsShown = CombatBalance.playerMaxHP   // 10
    static let maxShieldsShown = CombatBalance.shieldMax    // 5
}
