# Proyecto Gravedad — prototipo 0.1.0

Vankonig Studios. Match-3 original donde **virar el teléfono cambia la
gravedad del tablero**. Esto es un prototipo de mecánica, sin RPG todavía:
la pregunta que tiene que contestar es si el giro se siente brutal en la
mano. Todo el arte, los sonidos y el código son nuestros.

Repo: `Vankonig/Projecto-Gravedad` (privado). Swift + SpriteKit +
CoreMotion, iPhone, iOS 16+, bundle `com.vankonig.proyectogravedad`.
IPA sin firmar por GitHub Actions, igual que los otros juegos.

## Cómo se juega

- **Desliza una gema de lado a lado** para intercambiarla con la celda de
  al lado (también con un hueco). Solo se puede en el eje perpendicular a
  la gravedad: intentar mover hacia arriba/abajo sacude la gema y suena
  grave. Un intercambio sin match **se queda**, como en Panel de Pon: así
  se acomoda la pila.
- **Vira el teléfono** y la gravedad cambia de verdad: las gemas se
  despegan, caen hacia el borde nuevo y se cobran los matches y cadenas
  que el giro haya creado. Cuatro direcciones. Funciona con el bloqueo de
  rotación puesto, porque la app nunca rota la interfaz: lee CoreMotion
  directo.
- Cada cierto tiempo entra una **línea nueva** empujando la pila (la barra
  dorada bajo los puntos es el reloj). El botón **+ LÍNEA** la trae ya y
  da +75. El ritmo aprieta con los niveles, y de lado la línea tarda x1.5
  porque la profundidad baja de 8 a 6 y la línea trae 8 gemas.
- **Corazones:** empiezas con 10. Si una lane estaba llena cuando entra la
  línea, la gema del borde contrario sale expulsada y pierdes un corazón.
  Una **cadena x2 o más devuelve un corazón** (hasta 10). A cero, fin.
- Botones **↺ ↻** giran la gravedad sin sensor (para jugar acostado).
  Pausa: sensibilidad del giro, sonido, vibración y centrar sensor.

## Decisiones de diseño

- **Tablero fijo al aparato (6x8), interfaz bloqueada en portrait.** Lo
  único que cambia es la dirección de la gravedad dentro del tablero. Sin
  animación lenta de iOS, y el bloqueo de rotación no estorba.
- **Sensor con umbral + histéresis + confirmación breve.** El eje nuevo
  tiene que ganar por margen (x1.40 en normal, x1.18 en alta) y mantenerse
  0.13 s (0.07 en alta). Teléfono plano (gravedad en z) no hace nada. Si
  giras a mitad de una animación, el giro se encola y se aplica al quedar
  quieto el tablero; manda el último giro.
- **Botones = offset manual, no sensor apagado.** Gravedad del juego =
  gravedad física + cuartos de vuelta de ↺ ↻. Predecible siempre, y
  "Centrar sensor" en pausa vuelve el offset a cero.
- **Desborde por corazones, no muerte instantánea.** Esto lo cazaron las
  pruebas de lógica: la fila del suelo casi siempre está completa, y al
  girar 90° se convierte en una lane llena por definición. Con muerte
  instantánea morirías en la siguiente línea con el tablero casi vacío, y
  girar —la mecánica estrella— sería una trampa. Con corazones, girar con
  la pila alta es arriesgado pero es una decisión: tienes el intervalo de
  la línea para hacer matches o virar de vuelta, con una gracia de 4 s
  tras girar (una por ciclo de línea) para que la línea no te caiga encima
  justo al virar. Detalle en
  `BoardLogic.swift`.
- **HUD en coordenadas del jugador.** Puntos/corazones/nivel, barra de la
  próxima línea y botones rotan con la gravedad para leerse derechos en
  cualquier orientación; los puestos se recalculan porque los márgenes
  laterales son estrechos. La barra dorada en el borde del tablero marca
  dónde está el "abajo" (roja y pulsante si la próxima línea va a costar
  corazones). Pausa y fin del juego también se leen derechos.
- **5 gemas por color Y forma** (hexágono, gota, cuadrado, triángulo,
  rombo), pensando en daltonismo.
- **Lógica pura separada** (`BoardLogic.swift`, sin SpriteKit) con espejo
  en Python (`tools/board_logic_mirror.py`) y pruebas ejecutables
  (`python3 tools/test_logic.py`), porque en la máquina de desarrollo no
  hay Swift. Si cambia una regla, cambian los dos archivos.

## Qué probar en el iPhone (en este orden)

1. **El giro en la mano:** ¿responde cuando tú quieres, ni antes ni
   después? Prueba sensibilidad Normal y Alta. ¿Algún giro accidental
   jugando normal, o al acostarte?
2. **Girar para provocar matches:** acomoda gemas y vira a propósito.
   ¿Se siente recompensado? ¿El peso, el aterrizaje, el sonido y la
   vibración convencen?
3. **Corazones y ritmo:** ¿10 corazones y una línea cada ~9 s (apretando)
   dan partidas de buen largo, o se muere muy rápido/lento? ¿Girar de
   lado se siente útil o castigado?
4. **Lectura:** HUD y botones de lado y boca abajo; tamaño de gemas para
   el dedo; la barra dorada/roja se entiende sin explicación.
5. Cadenas, + LÍNEA, pausa, récord, y jugar con el bloqueo de rotación
   puesto (debe funcionar igual).

## Límites conocidos

- **El run #1 compiló el Swift a la primera, pero sin assets:** el
  workflow que quedó en la web decodifica `assets-b64/`, no
  `AssetsBase64/`. Arreglado adaptando los assets a ese formato (ver
  abajo), sin tocar el workflow. Si un build falla,
  `ci-output/error-log.txt` trae el log.
- **El sensor no está probado en aparato:** umbrales, histéresis y tiempos
  de confirmación son valores razonados, no medidos. Es exactamente lo
  que este prototipo viene a medir.
- Sin RPG, sin música (solo efectos sintetizados), sin iPad, sin online.
- El tablero es más pequeño de lo que podría en portrait porque necesita
  márgenes laterales para el HUD cuando la gravedad es de lado.
- **Formato de assets que el workflow remoto realmente lee:
  `assets-b64/<nombre>/chunk-000` con SOLO la ruta destino, y
  `chunk-001`, `chunk-002`... con el base64 en trozos** (orden de
  `sorted()`). `AssetsBase64/*.b64` (primera línea = ruta destino) queda
  como fuente; `python3 tools/make_assets_b64.py` regenera `assets-b64/`
  desde ahí. Si cambias arte o sonidos con `tools/generate_assets.py`,
  corre después `make_assets_b64.py` o el build saldrá con los viejos.

## Build

`workflow-build-ipa.yml.txt` es la copia exacta e inerte del workflow que
vive en el repo (la GitHub App no puede escribir en `.github/workflows/`;
el remoto se creó desde la web y su paso de assets difiere del borrador
original: manda el remoto, ver formato de assets arriba). El workflow
decodifica `assets-b64/`, genera el proyecto con XcodeGen,
compila sin firmar y deja en `ci-output/` el estado, el IPA en trozos
base64 o el log de error.
