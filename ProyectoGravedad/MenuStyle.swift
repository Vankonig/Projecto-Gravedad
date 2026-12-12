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
// 0.7.0, PANTALLA COMPLETA: los menús ya no son paneles pequeños
// flotando sobre el tablero. Cada pantalla ocupa la pantalla entera:
// fondo de la isla de noche (`fondo-menu-noche`) + panel de piedra
// grande con filo de oro grueso que cubre casi toda la pantalla
// (`fullPanelMargin`, `goldBorderWidth`). Los paneles pequeños de
// 326-336 pt solo viven DENTRO de una pantalla completa (p. ej. el
// teclado de Desarrollador) y nunca como la pantalla entera.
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
    /// Título de pantalla completa (AVENTURA, BESTIARIO, ¡Completado!):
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
    /// Ancho máximo 336 pt (cabe en portrait y de lado sin recortar)
    /// para paneles *dentro* de una pantalla completa. La pantalla
    /// completa en sí usa `fullPanelMargin`: el panel grande cubre
    /// casi toda la pantalla, con el fondo de noche asomando en el borde.
    static let panelMaxWidth: CGFloat = 336
    static let panelCornerRadius: CGFloat = HUDPalette.radioTarjeta
    /// Margen del panel grande a pantalla completa (8 pt por lado) y
    /// grosor de su filo de oro (grueso, que se vea tallado).
    static let fullPanelMargin: CGFloat = 8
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
