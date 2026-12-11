import SpriteKit
import UIKit

// Borikén 0.6.0 — MENÚ DE VERDAD: un solo lenguaje visual para menú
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
// y la escena solo la aplica (ver INTEGRACION-060.md, § Menú).
//
// NADA SOLAPADO EN LAS 4 GRAVEDADES: los menús viven en el overlay del
// HUD, que rota con la gravedad como todo el HUD (`moveHUD` /
// `placeHUD`); las medidas de aquí son en puntos del panel, no de la
// pantalla, así que un panel de 326 pt cabe de lado (390/375 pt de alto
// útil) con los mismos botones. El agente de escenas lo revisa a ojo
// con maquetas/capturas en las 4 gravedades antes del push (checklist
// en INTEGRACION-060.md).

enum MenuStyle {
    /// LA familia: Avenir Next en toda la UI, títulos incluidos.
    static let fontFamily = "AvenirNext"
    static let fontHeavy = "AvenirNext-Heavy"
    static let fontMedium = "AvenirNext-DemiBold"

    /// Jerarquía (tamaño en pt, peso): título > sección > botón >
    /// cuerpo > nota. Un título nunca baja de 25 ni un botón de 18.
    static let titleSize: CGFloat = 27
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
    /// Ancho máximo 336 pt (cabe en portrait y de lado sin recortar).
    static let panelMaxWidth: CGFloat = 336
    static let panelCornerRadius: CGFloat = HUDPalette.radioTarjeta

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
