import SpriteKit
import UIKit

// Borikén 0.4.0 — las piezas del HUD moderno: tarjeta de piedra y oro,
// píldora con recorte de verdad, y los dos indicadores automáticos
// (Corazón y multiplicador de gravedad).
//
// POR QUÉ EXISTE ESTE ARCHIVO. William jugó la 0.3.0: "las barras de
// ataque y de vida se salían del espacio y se veían fuera de lugar". Y
// tenía razón por dos motivos distintos:
//
//  1. Las barras eran sprites rectangulares sueltos, sin marco y sin
//     recorte: el relleno era un `xScale` sobre un rectángulo, así que
//     cualquier fracción mal calculada (una carga que pasa del coste, un
//     fantasma de daño que se queda más ancho que la vida) se dibujaba
//     FUERA de su fondo, y aun bien calculada se veía como un rectángulo
//     pegado encima del arte, no como parte del juego.
//  2. Cada barra se colocaba con sus propias cuentas dentro de una
//     tarjeta que cambiaba de tamaño según la gravedad. Nada garantizaba
//     que el ancho de la barra y el hueco de la tarjeta fueran el mismo
//     número.
//
// La respuesta es un solo componente con una sola medida: `HUDPill` sabe
// su ancho y su alto, dibuja sombra, hueco, fantasma, relleno, brillo y
// marco desde ESE tamaño, y todo lo de dentro vive en un `SKCropNode`
// cuya máscara es el rectángulo redondeado interior. La fracción además
// se acota a 0...1 al entrar. O sea que salirse ya no es "algo que hay
// que tener cuidado de no hacer": es imposible por dos caminos
// independientes, y el segundo (la máscara) también recorta las esquinas
// redondeadas, que es lo que hacía que un relleno lleno se viera cuadrado
// dentro de un marco redondo.
//
// Colores de tools/ARTE-040.md: la misma familia que el panel y los
// medallones (piedra cálida oscura, oro 206/164/92, luz 246/216/154).
// Por código y sin asset, como recomendó el arte: escala a cualquier
// ancho sin estirar esquinas y el filo queda a un píxel de verdad.

enum HUDPalette {
    static let piedra = UIColor(red: 38 / 255, green: 32 / 255,
                                blue: 28 / 255, alpha: 0.95)
    static let piedraHondo = UIColor(red: 20 / 255, green: 17 / 255,
                                     blue: 15 / 255, alpha: 0.97)
    static let oro = UIColor(red: 206 / 255, green: 164 / 255,
                             blue: 92 / 255, alpha: 1)
    static let oroLuz = UIColor(red: 246 / 255, green: 216 / 255,
                                blue: 154 / 255, alpha: 1)
    static let oroSombra = UIColor(red: 96 / 255, green: 72 / 255,
                                   blue: 34 / 255, alpha: 1)
    static let tinta = UIColor(red: 0.96, green: 0.93, blue: 0.86, alpha: 1)
    static let cristal = UIColor(red: 168 / 255, green: 92 / 255,
                                 blue: 255 / 255, alpha: 1)
    /// Radio único de tarjeta y radio de chip: la rejilla se nota en que
    /// todo comparte estos dos números.
    static let radioTarjeta: CGFloat = 18
    static let radioChip: CGFloat = 13
}

/// Rectángulo redondeado centrado en el origen, que es como se coloca
/// todo en este HUD.
func hudRoundedPath(width: CGFloat, height: CGFloat, radius: CGFloat) -> CGPath {
    let w = max(2, width), h = max(2, height)
    let r = max(0, min(radius, min(w, h) / 2))
    return CGPath(roundedRect: CGRect(x: -w / 2, y: -h / 2, width: w, height: h),
                  cornerWidth: r, cornerHeight: r, transform: nil)
}

/// Tarjeta de piedra oscura con filo de oro y sombra. Se remide en cada
/// layout (cuatro paths, nunca por frame) y no sabe nada de su contenido:
/// quien la coloca coloca también lo de dentro con las mismas cuentas.
final class HUDCard: SKNode {
    private let sombra = SKShapeNode()
    private let cuerpo = SKShapeNode()
    private let filo = SKShapeNode()
    private(set) var cardSize = CGSize(width: 100, height: 60)

    override init() {
        super.init()
        sombra.fillColor = UIColor.black.withAlphaComponent(0.42)
        sombra.strokeColor = .clear
        sombra.position = CGPoint(x: 0, y: -3)
        sombra.zPosition = -2
        cuerpo.fillColor = HUDPalette.piedra
        cuerpo.strokeColor = HUDPalette.oro.withAlphaComponent(0.85)
        cuerpo.lineWidth = 1.5
        cuerpo.zPosition = -1
        filo.fillColor = .clear
        filo.strokeColor = HUDPalette.oroLuz.withAlphaComponent(0.20)
        filo.lineWidth = 1
        addChild(sombra)
        addChild(cuerpo)
        addChild(filo)
    }

    required init?(coder aDecoder: NSCoder) { fatalError("HUDCard va por código") }

    func resize(width: CGFloat, height: CGFloat,
                radius: CGFloat = HUDPalette.radioTarjeta) {
        cardSize = CGSize(width: max(20, width), height: max(16, height))
        sombra.path = hudRoundedPath(width: cardSize.width, height: cardSize.height,
                                     radius: radius)
        cuerpo.path = sombra.path
        filo.path = hudRoundedPath(width: cardSize.width - 5, height: cardSize.height - 5,
                                   radius: max(4, radius - 3))
    }

    /// Para los chips: mismo dibujo, piedra más honda y oro más callado,
    /// para que se lean como huecos tallados en la tarjeta y no como
    /// tarjetas encima de tarjetas.
    func makeInset() {
        cuerpo.fillColor = HUDPalette.piedraHondo
        cuerpo.strokeColor = HUDPalette.oro.withAlphaComponent(0.38)
        cuerpo.lineWidth = 1.2
        sombra.alpha = 0.35
    }

    func setAccentLit(_ lit: Bool, color: UIColor) {
        cuerpo.strokeColor = lit ? color : HUDPalette.oro.withAlphaComponent(0.38)
        cuerpo.lineWidth = lit ? 2.0 : 1.2
    }
}

/// Píldora de barra: vida del animal, tu vida, escudo, próxima línea y la
/// carga violeta son TODAS esto. Ver la nota de cabecera: fracción acotada
/// a 0...1 y máscara redondeada, así que relleno, fantasma y brillo no
/// pueden salir del marco ni queriendo.
final class HUDPill: SKNode {
    private let sombra = SKShapeNode()
    private let hueco = SKShapeNode()
    private let recorte = SKCropNode()
    private let mascara = SKShapeNode()
    private let fantasma: SKSpriteNode
    private let relleno: SKSpriteNode
    private let brillo = SKSpriteNode(color: UIColor.white.withAlphaComponent(0.20),
                                      size: CGSize(width: 10, height: 4))
    private let marco = SKShapeNode()
    let label = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    private(set) var pillSize = CGSize(width: 120, height: 22)
    /// La fracción lógica que se pidió la última vez, ya acotada. El
    /// fantasma se compara contra esto y no contra la escala de mitad de
    /// una animación, así dos golpes seguidos no lo dejan corto.
    private(set) var fraction: CGFloat = 1
    /// 0.7.2, MARCAS POR CUARTOS (solo la barra del enemigo): tres
    /// rayitas en 25/50/75% del interior, para ver de un vistazo
    /// cuándo el cristal pasa al siguiente cuarto y se agrieta más
    /// (las etapas cracks1/2/3 ya cambiaban en esos umbrales; la
    /// barra no los enseñaba). Vacío en las demás píldoras.
    private var quarterMarks: [SKSpriteNode] = []

    init(fill: UIColor, ghost: UIColor) {
        relleno = SKSpriteNode(color: fill, size: CGSize(width: 10, height: 10))
        fantasma = SKSpriteNode(color: ghost, size: CGSize(width: 10, height: 10))
        super.init()
        sombra.fillColor = UIColor.black.withAlphaComponent(0.40)
        sombra.strokeColor = .clear
        sombra.position = CGPoint(x: 0, y: -2)
        sombra.zPosition = -2
        hueco.fillColor = UIColor(red: 12 / 255, green: 10 / 255, blue: 12 / 255, alpha: 0.98)
        hueco.strokeColor = .clear
        hueco.zPosition = -1
        mascara.fillColor = .white
        mascara.strokeColor = .clear
        recorte.maskNode = mascara
        for sprite in [fantasma, relleno] {
            sprite.anchorPoint = CGPoint(x: 0, y: 0.5)
        }
        fantasma.zPosition = 0
        relleno.zPosition = 1
        brillo.anchorPoint = CGPoint(x: 0, y: 1)
        brillo.zPosition = 2
        recorte.addChild(fantasma)
        recorte.addChild(relleno)
        recorte.addChild(brillo)
        marco.fillColor = .clear
        marco.strokeColor = HUDPalette.oro.withAlphaComponent(0.90)
        marco.lineWidth = 1.5
        marco.zPosition = 3
        label.fontSize = 13
        label.fontColor = .white
        label.verticalAlignmentMode = .center
        label.horizontalAlignmentMode = .center
        label.zPosition = 4
        addChild(sombra)
        addChild(hueco)
        addChild(recorte)
        addChild(marco)
        addChild(label)
    }

    required init?(coder aDecoder: NSCoder) { fatalError("HUDPill va por código") }

    var fillColor: UIColor {
        get { relleno.color }
        set { relleno.color = newValue }
    }

    func resize(width: CGFloat, height: CGFloat) {
        pillSize = CGSize(width: max(24, width), height: max(8, height))
        let w = pillSize.width, h = pillSize.height
        let radio = h / 2
        sombra.path = hudRoundedPath(width: w, height: h, radius: radio)
        hueco.path = sombra.path
        marco.path = sombra.path
        // Interior: 2 pt de marco por lado. La máscara ES este rectángulo
        // redondeado, y los sprites miden exactamente eso de ancho.
        let iw = max(4, w - 4), ih = max(4, h - 4)
        mascara.path = hudRoundedPath(width: iw, height: ih, radius: ih / 2)
        for sprite in [fantasma, relleno] {
            sprite.size = CGSize(width: iw, height: ih)
            sprite.position = CGPoint(x: -iw / 2, y: 0)
        }
        brillo.size = CGSize(width: iw, height: ih * 0.44)
        brillo.position = CGPoint(x: -iw / 2, y: ih / 2)
        layoutQuarterMarks()
    }

    /// Enciende (o apaga) las marcas de cuarto. Idempotente: se
    /// puede llamar en cada refresco del HUD sin crear nodos de más.
    func setQuarterMarks(_ show: Bool) {
        if show, quarterMarks.isEmpty {
            for _ in 0..<3 {
                // Rayita clara con borde oscuro a los lados no: una
                // sola, blanca al 90%, se lee sobre el rojo del
                // relleno y sobre el hueco oscuro por igual. Encima
                // del marco (3) y debajo del número (4).
                let marca = SKSpriteNode(color: UIColor.white.withAlphaComponent(0.9),
                                         size: CGSize(width: 2, height: 10))
                marca.zPosition = 3.5
                quarterMarks.append(marca)
                addChild(marca)
            }
            layoutQuarterMarks()
            refreshQuarterMarks()
        } else if !show, !quarterMarks.isEmpty {
            for marca in quarterMarks { marca.removeFromParent() }
            quarterMarks = []
        }
    }

    private func layoutQuarterMarks() {
        guard !quarterMarks.isEmpty else { return }
        let iw = max(4, pillSize.width - 4), ih = max(4, pillSize.height - 4)
        for (i, marca) in quarterMarks.enumerated() {
            // 25/50/75% del interior: el mismo interior que rellena
            // la fracción, así la marca y el umbral coinciden.
            marca.size = CGSize(width: 2, height: ih)
            marca.position = CGPoint(x: -iw / 2 + iw * CGFloat(i + 1) / 4, y: 0)
        }
    }

    /// El cuarto ya cruzado se apaga a oro tenue; los que quedan por
    /// cruzar siguen blancos y visibles.
    private func refreshQuarterMarks() {
        for (i, marca) in quarterMarks.enumerated() {
            let umbral = CGFloat(i + 1) / 4
            marca.color = fraction <= umbral
                ? HUDPalette.oro.withAlphaComponent(0.55)
                : UIColor.white.withAlphaComponent(0.9)
        }
    }

    static func clamp(_ f: CGFloat) -> CGFloat {
        min(1, max(0, f.isFinite ? f : 0))
    }

    /// Barra de juego: el relleno llega en 0.22 s y el fantasma se queda
    /// 0.35 s enseñando lo que acabas de quitar antes de encogerse. Curar
    /// no deja fantasma. Llaves fijas y estado final exacto: dos golpes
    /// seguidos no dejan acciones peleando ni la barra a mitad.
    func setFraction(_ raw: CGFloat, animated: Bool = true) {
        let f = HUDPill.clamp(raw)
        let antes = fraction
        fraction = f
        refreshQuarterMarks()
        guard animated else {
            relleno.removeAction(forKey: "barra")
            fantasma.removeAction(forKey: "fantasma")
            relleno.xScale = f
            fantasma.xScale = f
            return
        }
        let llega = SKAction.scaleX(to: f, duration: 0.22)
        llega.timingMode = .easeOut
        relleno.run(llega, withKey: "barra")
        if f >= antes - 0.001 {
            fantasma.removeAction(forKey: "fantasma")
            fantasma.xScale = f
        } else {
            // El fantasma parte de donde estaba la vida, no de donde lo
            // pilló la animación anterior.
            fantasma.xScale = max(fantasma.xScale, antes)
            let encoge = SKAction.scaleX(to: f, duration: 0.40)
            encoge.timingMode = .easeInEaseOut
            fantasma.run(SKAction.sequence([SKAction.wait(forDuration: 0.35), encoge]),
                         withKey: "fantasma")
        }
    }

    /// Para relojes que se refrescan cada frame (la próxima línea): sin
    /// acciones, sin nodos nuevos, solo la escala acotada.
    func setClockFraction(_ raw: CGFloat) {
        let f = HUDPill.clamp(raw)
        fraction = f
        refreshQuarterMarks()
        relleno.xScale = f
        fantasma.xScale = f
    }

    func setText(_ text: String) {
        if label.text != text { label.text = text }
    }
}

/// El Corazón automático como indicador, no como botón: el corazón del
/// juego y seis cuentas de guanín que se encienden. Cuando se llena no
/// espera a nadie — se dispara solo al cerrar la cascada —, así que esto
/// solo tiene que decir cuánto falta, y lo dice sin números que leer de
/// reojo. La carga puede pasar de 6 durante una cascada enorme (el
/// excedente no se pierde, dispara el siguiente); aquí se acota, porque
/// siete cuentas encendidas de seis era justo la clase de cosa que se
/// salía del espacio.
final class HeartChip: SKNode {
    private let fondo = HUDCard()
    private let icono: SKSpriteNode
    private var cuentas: [SKShapeNode] = []
    private let coste: Int

    init(icon: SKSpriteNode, cost: Int) {
        icono = icon
        coste = max(1, cost)
        super.init()
        fondo.makeInset()
        fondo.zPosition = -1
        addChild(fondo)
        icono.zPosition = 2
        addChild(icono)
        for _ in 0..<coste {
            let c = SKShapeNode(circleOfRadius: 4.6)
            c.lineWidth = 1.2
            c.zPosition = 2
            cuentas.append(c)
            addChild(c)
        }
        setCharge(0)
    }

    required init?(coder aDecoder: NSCoder) { fatalError("HeartChip va por código") }

    /// `stacked` es la versión de tarjeta lateral estrecha: corazón
    /// arriba, cuentas debajo. Mismas piezas, otro acomodo.
    func layout(width: CGFloat, height: CGFloat, stacked: Bool) {
        fondo.resize(width: width, height: height, radius: HUDPalette.radioChip)
        let paso: CGFloat = 12.5
        let fila = paso * CGFloat(coste - 1)
        if stacked {
            icono.size = CGSize(width: 30, height: 30)
            icono.position = CGPoint(x: 0, y: height / 2 - 19)
            for (i, c) in cuentas.enumerated() {
                c.position = CGPoint(x: -fila / 2 + paso * CGFloat(i),
                                     y: -height / 2 + 13)
            }
        } else {
            let lado = min(32, height - 10)
            icono.size = CGSize(width: lado, height: lado)
            icono.position = CGPoint(x: -width / 2 + 10 + lado / 2, y: 0)
            let x0 = icono.position.x + lado / 2 + 8
            let hueco = width / 2 - 8 - x0
            let p = coste > 1 ? min(paso, hueco / CGFloat(coste - 1)) : paso
            let total = p * CGFloat(coste - 1)
            for (i, c) in cuentas.enumerated() {
                c.position = CGPoint(x: x0 + (hueco - total) / 2 + p * CGFloat(i), y: 0)
            }
        }
    }

    func setCharge(_ charge: Int) {
        let llenas = min(coste, max(0, charge))
        for (i, c) in cuentas.enumerated() {
            let encendida = i < llenas
            c.fillColor = encendida
                ? UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1)
                : UIColor.black.withAlphaComponent(0.65)
            c.strokeColor = encendida ? HUDPalette.oroLuz
                : HUDPalette.oro.withAlphaComponent(0.45)
        }
        icono.alpha = llenas == 0 ? 0.55 : 1
        fondo.setAccentLit(llenas >= coste,
                           color: UIColor(red: 1.0, green: 0.78, blue: 0.25, alpha: 1))
        if llenas >= coste {
            if icono.action(forKey: "late") == nil {
                icono.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.scale(to: 1.16, duration: 0.26),
                    SKAction.scale(to: 1.0, duration: 0.26),
                ])), withKey: "late")
            }
        } else {
            icono.removeAction(forKey: "late")
            icono.setScale(1)
        }
    }

    /// De dónde sale el Corazón cuando se dispara: el icono de verdad.
    var iconNode: SKNode { icono }
}

/// El multiplicador de amatista: la gema violeta, una píldora de tres
/// tramos (3 / 6 / 9 cargas) y el ×1.5 / ×2 / ×2.5 en grande cuando está
/// listo. Tampoco es un botón: se aplica solo al próximo Golpe de
/// Gravedad que cobre, y girar en vacío no lo gasta. Apagado dice ×1 en
/// gris, para que "no hay multiplicador" también se lea y no sea un hueco.
final class GravityChip: SKNode {
    private let fondo = HUDCard()
    private let icono: SKSpriteNode
    private let barra = HUDPill(fill: UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1),
                                ghost: UIColor(red: 0.66, green: 0.42, blue: 0.95, alpha: 1))
    private var marcas: [SKSpriteNode] = []
    private let etiqueta = SKLabelNode(fontNamed: "AvenirNext-Heavy")

    init(icon: SKSpriteNode) {
        icono = icon
        super.init()
        fondo.makeInset()
        fondo.zPosition = -1
        addChild(fondo)
        icono.zPosition = 2
        addChild(icono)
        barra.label.isHidden = true
        barra.zPosition = 2
        addChild(barra)
        for _ in 0..<2 {
            // Las rayas de 3 y 6: los pasos del multiplicador se ven antes
            // de llegar, no solo cuando el número cambia.
            let m = SKSpriteNode(color: HUDPalette.oroLuz.withAlphaComponent(0.75),
                                 size: CGSize(width: 1.6, height: 12))
            m.zPosition = 3
            marcas.append(m)
            addChild(m)
        }
        etiqueta.fontSize = 17
        etiqueta.verticalAlignmentMode = .center
        etiqueta.horizontalAlignmentMode = .center
        etiqueta.zPosition = 3
        addChild(etiqueta)
        setCharge(0, tenths: 10)
    }

    required init?(coder aDecoder: NSCoder) { fatalError("GravityChip va por código") }

    func layout(width: CGFloat, height: CGFloat, stacked: Bool) {
        fondo.resize(width: width, height: height, radius: HUDPalette.radioChip)
        if stacked {
            icono.size = CGSize(width: 26, height: 26)
            icono.position = CGPoint(x: -24, y: height / 2 - 18)
            etiqueta.fontSize = 19
            etiqueta.position = CGPoint(x: 14, y: height / 2 - 18)
            colocarBarra(centro: CGPoint(x: 0, y: -height / 2 + 14),
                         ancho: width - 18)
        } else {
            // Amatista a la izquierda y, a su derecha, el multiplicador
            // encima de una barra ANCHA. La primera versión ponía icono,
            // barra y número en fila y la barra salía de 28 pt en un chip
            // de 124: tres tramos ilegibles. Lo vio la maqueta, no el ojo.
            let lado = min(30, height - 10)
            icono.size = CGSize(width: lado, height: lado)
            icono.position = CGPoint(x: -width / 2 + 8 + lado / 2, y: 0)
            etiqueta.fontSize = 17
            let x0 = icono.position.x + lado / 2 + 7
            let x1 = width / 2 - 9
            etiqueta.position = CGPoint(x: (x0 + x1) / 2, y: 10)
            colocarBarra(centro: CGPoint(x: (x0 + x1) / 2, y: -11),
                         ancho: max(30, x1 - x0))
        }
    }

    private func colocarBarra(centro: CGPoint, ancho: CGFloat) {
        barra.resize(width: ancho, height: 12)
        barra.position = centro
        for (i, m) in marcas.enumerated() {
            // Dentro del interior de la píldora (ancho - 4), no del marco.
            let interior = max(4, ancho - 4)
            m.position = CGPoint(x: centro.x - interior / 2
                                    + interior * CGFloat(i + 1) / 3,
                                 y: centro.y)
        }
    }

    static func texto(tenths: Int) -> String {
        switch tenths {
        case 15: return "×1.5"
        case 20: return "×2"
        case 25: return "×2.5"
        default: return "×1"
        }
    }

    func setCharge(_ charge: Int, tenths: Int) {
        barra.setFraction(CGFloat(min(9, max(0, charge))) / 9)
        let listo = tenths > 10
        let texto = GravityChip.texto(tenths: tenths)
        if etiqueta.text != texto { etiqueta.text = texto }
        etiqueta.fontColor = listo
            ? UIColor(red: 0.82, green: 0.62, blue: 1.0, alpha: 1)
            : HUDPalette.tinta.withAlphaComponent(0.42)
        icono.alpha = charge > 0 ? 1 : 0.55
        fondo.setAccentLit(listo, color: HUDPalette.cristal)
        if listo {
            if etiqueta.action(forKey: "late") == nil {
                etiqueta.run(SKAction.repeatForever(SKAction.sequence([
                    SKAction.scale(to: 1.14, duration: 0.45),
                    SKAction.scale(to: 1.0, duration: 0.45),
                ])), withKey: "late")
            }
        } else {
            etiqueta.removeAction(forKey: "late")
            etiqueta.setScale(1)
        }
    }
}
