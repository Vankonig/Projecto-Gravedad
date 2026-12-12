# Borikén 0.8.2 — arte splash sol dorado

William escogió el **sol geométrico dorado sin cara** para el splash
(fuera Kukú brincando de 0.8.1). Solo arte: no se tocó Swift de
escenas ni lógica, no se subió nada a GitHub.

## Opciones (copias byte a byte, 1152×2048)

| Archivo | Peso | Estado |
|---|---|---|
| `splash-sol-escogido.webp` | 365,070 B | **Escogido.** Sol dorado + VANKONIG STUDIOS, texto correcto. |
| `splash-corona-guardado.webp` | 466,500 B | Guardado, no se instala. |
| `splash-cemi-guardado.webp` | 575,422 B | Guardado, no se instala. |
| `splash-gemas-guardado.webp` | 540,676 B | Guardado, no se instala (5 gemas). |

## Asset instalado: `splash-sol`

- `splash-sol.png` (1,621,218 B, 1170×2532) procesado por
  `procesar_082.py`: fuente escalada a 1170×2080 sin deformar +
  extensión espejada desenfocada oscurecida arriba 190 px y abajo
  262 px, fundida a negro (mismo método que `splash-fondo` 0.8.1;
  fondo casi negro, extensión invisible, sin recortar sol ni texto).
- Instalado por `tools/add_assets_082.py` como JPG calidad 92
  (357,307 B) en `ProyectoGravedad/Assets.xcassets/splash-sol.imageset/`
  (1x) + `AssetsBase64/splash-sol.jpg.b64` + `assets-b64/splash-sol.jpg/`
  (chunk-000 + 4 chunks). Texto verificado nítido a tamaño real.
- La escena lo pone a pantalla completa con `setBackground`/
  `fitBackground` (aspect fill, recorte centrado): 1170×2532 ya es
  proporción iPhone, así que en iPhone no recorta nada.

## Medidas (fracciones del asset final 1170×2532, origen arriba-izquierda)

Verificadas a ojo en `check-082-medidas.png`:

- **Disco del sol (con aro, sin rayos):** centro **(0.503, 0.430)**,
  radio **0.178 del ancho** (= 0.084 del alto; ≈208 px). Caja
  x 0.325–0.680, y 0.346–0.514.
- **Sol completo con rayos:** centro (0.502, 0.428), radio
  0.336 del ancho (= 0.158 del alto). Caja x 0.166–0.838,
  y 0.271–0.586.
- **Texto VANKONIG STUDIOS** (ambas líneas + reglas laterales):
  caja **x 0.096–0.904, y 0.588–0.688**, centro (0.500, 0.638).

Para el brillo que cruza: máscara circular centrada en
(0.503, 0.430) con radio 0.178×ancho cubre el disco; si el brillo
debe abarcar rayos y nombre, usar la caja x 0.096–0.904,
y 0.271–0.688. Ojo: en SpriteKit el origen y va invertido
(y_spritekit = 1 − y_asset).

## Assets viejos del splash Kukú

No se tocaron ni se borraron: `splash-fondo`, `kuku-splash-brinca`
y `kuku-splash-aterriza` se quedan en el bundle. Si la escena ya
no los usa, quitarlos es decisión aparte (ahorraría ~1.7 MB).
