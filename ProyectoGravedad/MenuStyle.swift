import SpriteKit
import UIKit

// Borikén 0.7.0 — MENÚ DE VERDAD: un solo lenguaje visual para menú
// principal, mapa, pausa, Ajustes, Bestiario, victoria y derrota.
//
// La regla es corta: piedra tallada + oro, UNA sola familia de fuente
// (Avenir Next; la Georgia-Bold de los títulos se fue en la 0.6.0 porque
// dos familias peleaban entre sí), jerarquía clara por tamaño/peso y
// botones grandes y legibles. Todo lo que una pantalla de menú dibuja
// sale de aquí: si una pantalla usa un número que no está en este
// archivo, es un número que se coló y hay que traerlo aquí.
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
    /// LA familia: Avenir Next en toda la UI, títulos incluidos.
    static let fontFamily = "AvenirNext"
    static let fontHeavy = "AvenirNext-Heavy"
    static let fontMedium = "AvenirNext-DemiBold"

    /// Jerarquía (tamaño en pt, peso): título > sección > botón >
    /// cuerpo > nota. Un título nunca baja de 25 ni un botón de 18.
    static let titleSize: CGFloat = 27
    /// Título grande de pantalla (AVENTURA, BESTIARIO, ¡Completado!):
    /// enorme, pero en la misma familia y el mismo oro que el resto.
    static let displayTitleSize: CGFloat = 34
    static let sectionSize: CGFloat = 20
    static let buttonSize: CGFloat = 19
    static let bodySize: CGFloat = 16
    static let noteSize: CGFloat = 13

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

    /// Corazones del HUD de combate (0.6.0): la vida se enseña como
    /// fila de 10 corazones rojos, no como número "♥ n/10" solo. El
    /// escudo es contador "🛡 n/5" con el tope visible (ver
    /// INTEGRACION-060.md, § HUD).
    static let maxHeartsShown = CombatBalance.playerMaxHP   // 10
    static let maxShieldsShown = CombatBalance.shieldMax    // 5
}
