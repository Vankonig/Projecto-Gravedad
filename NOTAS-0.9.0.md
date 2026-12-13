# Borikén «Caona despierta», en 3 partes (0.9.0 b21 + 0.9.1 b22 + 0.9.2 b23)

La 0.9.0 completa no compiló en CI tras muchos intentos; William la
dividió en 3 updates. La copia completa preservada vive en
`proyecto-gravedad-completo-090/` (no tocar). Parte 1 salió en
0.9.0 build 21 (run 45 verde, macos-26), Parte 2 en 0.9.1 build 22
y Parte 3 en 0.9.2 build 23 (local, sin push ni IPA todavía). Las
siete banderas `Parte090` (CombatLogic.swift) están encendidas.

## Parte 1 (hecha, 0.9.0 build 21): balance y limpieza

- 5 vidas; escudo máx 5, solo Piedra del Sol.
- Enemigos atacan un poco más rápido que en 0.8.8 (boss Normal
  10/9/9/8/8 s).
- Gemas: roja pega 5; azul pega 3 (sin barra de habilidades todavía,
  ni en el texto ES/EN); verde match 4+ da 1 corazón (con la vida
  llena pega 3/gema), match 3 pega 3; dorada pega 3 + carga el
  Corazón; violeta pega 3 + carga el multiplicador de gravedad.
- Piedra del Sol igual que siempre y sale un poco más; Cemí igual;
  Sol = Cemí 18% cada una, máx 1 en tablero, nunca coinciden, nunca
  en la primera línea.
- Líneas más rápidas (boss 4.0/3.6/3.2/3.2/3.2 s), anti-vacío con
  ≤15 gemas jugables y aviso dorado 1 s antes de la línea.
- HP enemigo con geometría determinista al rotar; cristales en
  25/50/75%.
- Icono nuevo sol dorado (opción 10), bundle igual.
- Caos solo dorado; fuera checks de esquina de dificultad; fuera
  sombra verde del animal liberado en el mapa.
- Progreso conservado, sin reseteo.
- Menú principal de vuelta a 5 botones centrados (sin Diario);
  Ajustes de vuelta a 6 botones con layout 0.8.2 (sin
  «Tutorial: repetir»); previa sin fila de amuletos; HUD sin barra
  de habilidades; tocar el portrait de Caona no gasta nada; ambiente
  anterior en vez de música por tramo; sombras sin truco; liberar
  animal va directo a victoria → Bestiario (flujo 0.8.8), sin
  pantalla del cemí.

Balance Parte 1, modelo pareado sin supers ni trucos de sombra
(80/celda, semilla 20261212; los amuletos nunca estuvieron en el
modelo): boss Normal medio 52% (207/400), bueno 84%; Hard medio 12%,
bueno 38%; Caos medio 13%, bueno 31%; sombras Normal medio 66%,
bueno 87%. Normal medio queda sobre ~50%, así que **HP sin ajuste**:
boss Normal 75/100/130/125/100, Hard 220/185/230/175/160, Caos
170/160/190/170/145. Hard/Caos bajan respecto al paquete completo
(bueno 50%/38%) porque faltan los supers; se recupera en Parte 2.
Detalle en `tools/balance_090_parte1_resultados.txt`.

Pruebas de esta parte: `tools/test_090_parte1.py` y
`tools/auditoria_090_parte1.py`. `tools/test_090.py` y
`tools/auditoria_090.py` son del paquete completo: no correr hasta
que las tres partes estén encendidas.

Arreglos de compilación (run 43-45, macos-26): 15 assets tenían el
chunk-000 corrupto (ruta + base64 mezclados: 9 iconos, cemí y 5
músicas); regenerados con make_assets_b64.py y verificados por
SHA-256 contra AssetsBase64 (137/137). `abilityCharge` y
`abilityGainPercent` faltaban en CombatState (estaban solo en
MatchEffects): añadidos, una declaración por struct. Switch de luz
sin caso greenHeal: añadido. Run 45 verde.

## Parte 2 (hecha, 0.9.1 build 22, local): supers + amuletos

- Banderas `Parte090.supersEnabled/amuletsEnabled` en `true` (Swift
  y espejo Python); Journal/tutorial/música/trucos/cemí siguen en
  `false`, menú principal de 5 botones sin Diario, Ajustes de 6 sin
  «Tutorial: repetir», ambiente anterior, victoria directa.
- Supers desde el portrait de Caona: barra 90, mitad 45 (marca de
  mitad en el HUD vertical y lateral; glow pulsante con gasto listo;
  hit mínimo 64). Toque a mitad = El Tiempo Quieto (7 s Normal,
  5 s Hard/Caos, timers enemigos y líneas detenidos). Mantener con
  barra llena = Cuatro Cielos (4 giros, el sensor espera y se
  sincroniza al acabar; gasto encolado si hay cascada). Toque corto
  con barra llena no gasta (avisa «mantén apretado»). Daño normal y
  Corazón automático como siempre.
- Azul pega 3 y llena la barra de habilidades (extra azul incluido);
  textos ES/EN actualizados («Azul: pega 3 y llena la barra de
  habilidades.» / «Blue: hits for 3 and fills the ability bar.»).
- Amuletos en la previa: +1 escudo (1 animal), barra +25% (2),
  líneas x1.12 (3); chips de piedra centrados con etiquetas cortas
  ES/EN («+1 escudo», «Barra +25%», «Líneas ×1.12»), bloqueados
  oscuros sin candado, default ninguno (la elección se guarda).
  Empezar/Atrás de la previa bajan a -152/-204 para la fila.
- Versión 0.9.1 build 22 (project.yml; fallback de intro también).
- Balance con supers (modelo pareado 80/celda, semilla 20261212,
  amuletos fuera del modelo; detalle en
  `tools/balance_091_parte2_resultados.txt`): boss Normal medio
  54% (216/400), bueno 86% (Parte 1: 52/84); Hard medio 18%,
  bueno 50% (12/38); Caos medio 14%, bueno 38% (13/31); sombras
  Normal medio 67%, bueno 89% (66/87). Normal medio sobre ~50% y
  Hard/Caos bueno de vuelta a lo del paquete completo: **HP sin
  ajuste**.
- Pruebas: `tools/test_091_parte2.py` y
  `tools/auditoria_091_parte2.py` (incluye assets-b64 chunk-000
  solo ruta en una línea y decode SHA-256 137/137 contra
  AssetsBase64; ningún asset cambió), `test_090_parte1.py` y
  `auditoria_090_parte1.py` actualizados a la nueva realidad, suite
  histórica verde con pins de versión 0.9.1/22. `test_090.py` y
  `auditoria_090.py` (paquete completo) siguen sin correr: Parte 3.
- Arreglo colateral: el suelo de encogido de texto de botón
  (`buttonFontMin/fontSize`) pasaba de 1 con fuentes <15 y agrandaba
  las etiquetas de chip; ahora `min(1.0, ...)`.

## Parte 3 (hecha, 0.9.2 build 23, local): Journal + tutorial + música + trucos + cemí

- Banderas `Parte090.journal/tutorial/music/shadowTricks/cemiScreen`
  en `true` (Swift y espejo Python); las 7 encendidas.
- Diario/Journal piedra+oro centrado, Back/Atrás, ES/EN, botón en
  el menú principal sin iconos (6 botones re-centrados
  145/87/29/-29/-87/-145, récord en -196): Caona, Kukú («co-quí»,
  nunca croa; arte marrón sin collar), El Quebrantador y Sombras
  con portrait+info+habilidades+motivos solo establecidos, sin
  historia/nombres inventados. Historia (5 páginas) desbloqueada
  al liberar animales reutilizando línea de misterio + pista
  siguiente; bloqueada oscura (alfa 0.30) sin candado. Espacio
  para la historia de 1.0.0 sin construirla.
- Tutorial en los primeros 3 nodos Normal, solo jugador nuevo
  (0 animales, nodos ⊆ {1,2}) o repetición: todos los mecanismos
  (mover perpendicular, girar, matches/cadenas, gemas por color,
  Corazón, multiplicador, Sol/Cemí, supers toque/mantener,
  amuletos, escudo/vidas, línea, pausa), ayuditas de piedra
  saltables que desaparecen al hacer la acción (super al gastarlo,
  no al llenarse la barra; si se llena sin tocar a mitad se pasa a
  Cuatro Cielos), persistente por paso (`tutorialSeen`), avance
  solo a los 9 s si la acción no llega. Repetir en Ajustes
  (7 botones re-centrados 128/76/24/-28/-80/-132/-184, título
  28 pt en 196, `SettingsLayout090`); la bandera de repetición se
  apaga al completar los pasos del nodo 3. ES/EN.
- Música original sintetizada por tramo
  (vereda/ceiba/cueva/múcaro/sapo) al empezar el combate, aprieta
  (volumen+rate) con boss <1/4 de vida, respeta el sonido apagado
  (guard `enabled` + `stopMusic` al apagar en Ajustes/pausa;
  reanuda por tramo al encender en combate). Ambiente sigue.
- Sombras con truco en nodos pares no-boss (18/15/12 s
  Normal/Hard/Caos, aviso 2.5 s, no en Tiempo Quieto): robar
  escudo, oscurecer fila 4 s, roca. Balance pareado 80/celda
  semilla 20261212 (detalle en
  `tools/balance_092_parte3_resultados.txt`, modelo en
  `tools/balance_092_parte3.py`): modelo general idéntico a
  Parte 2; nodos pares 2/4/6/8/10 trucos off→on Normal medio
  85%→86%, bueno 94%→94%; Hard medio 51%→50%, bueno 79%→79%;
  Caos medio 23%→23%, bueno 53%→54%. Normal no se rompe:
  **HP e intervalos sin ajuste**.
- Pantalla del cemí solo al liberar un animal nuevo (boss nuevo):
  2.8 s, saltable al tocar, línea dorada por animal (5 = completo
  pulsante), luego victoria → Bestiario. Sin animal nuevo,
  victoria directa.
- Versión 0.9.2 build 23 (project.yml + fallback de intro).
  Progreso e idioma conservados, sin reseteo.
- Pruebas: `tools/test_092_parte3.py` y
  `tools/auditoria_092_parte3.py` (assets-b64 chunk-000 solo ruta
  en una línea y decode SHA-256 137/137 contra AssetsBase64;
  ningún asset cambió), paquete completo `test_090.py` (OK) y
  `auditoria_090.py` (17/17), Parte 1/2 actualizadas, suite
  histórica `test_*.py` verde con pins 0.9.2/23. Auditorías
  viejas 060-088 siguen rojas como antes (superseded, no Parte 3).
  Sin compilador Swift local: compilación pendiente de CI
  macos-26 al hacer push (no hecho; sin IPA).

Build 21 (Parte 1). Build 22 (Parte 2, 0.9.1). Build 23 (Parte 3,
0.9.2, local sin push ni IPA).

CI Parte 1 re-disparo 1.

CI Parte 1 macos-14 re-disparo.

CI Parte 1 macos-26 chunks corregidos.
