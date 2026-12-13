# Borikén 0.9.0 build 21 — «Caona despierta», en 3 partes

La 0.9.0 completa no compiló en CI tras muchos intentos; William la
dividió en 3 updates. La copia completa preservada vive en
`proyecto-gravedad-completo-090/` (no tocar). En este proyecto, lo de
Parte 2/3 queda **dormido e inalcanzable** tras las banderas
`Parte090` (CombatLogic.swift), todas en `false`: nada visible, nada
a medias. Encender una bandera es el primer paso de su parte.

## Parte 1 (esta): balance y limpieza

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

Arreglo de compilación encontrado de paso: `abilityCharge` estaba
declarado dos veces en `MatchEffects` (CombatLogic.swift), con un
`abilityGainPercent` fantasma en el struct; queda una sola
declaración, siempre a 0 en Parte 1.

## Parte 2 (plan): supers + amuletos

- Supers desde el portrait de Caona: barra 90, mitad 45. Toque a
  mitad = El Tiempo Quieto (7 s Normal, 5 s Hard/Caos). Mantener con
  barra llena = Cuatro Cielos (4 giros). Toque corto con barra llena
  no gasta. La azul vuelve a llenar la barra (texto ES/EN incluido).
- Amuletos en la previa: +1 escudo (1 animal), barra +25% (2),
  líneas x1.12 (3). Bloqueados oscuros sin candado. Default ninguno.
- Al encender: `Parte090.supersEnabled/amuletsEnabled`, restaurar
  barra en HUD (vertical y lateral), gasto por portrait, fila de
  amuletos en la previa y volver a correr el modelo con supers.

## Parte 3 (plan): Journal + tutorial + música + trucos + cemí

- Diario/Journal con Caona, Kukú, El Quebrantador, Sombras e
  Historia desbloqueada al liberar animales. Botón en el menú
  principal (vuelve a 6 botones, re-centrar).
- Tutorial dentro de los primeros 3 nodos Normal, todos los
  mecanismos, saltable, persistente por paso, repetir en Ajustes
  (vuelve a 7 botones, re-centrar).
- Música original sintetizada por tramo
  (vereda/ceiba/cueva/múcaro/sapo), aprieta con boss <1/4 de vida.
- Sombras con truco en nodos pares: robar escudo, oscurecer fila,
  roca.
- Pantalla del cemí al liberar animal: 2.8 s, saltable, línea
  dorada por animal, luego victoria y Bestiario.
- Al cerrar: correr `tools/test_090.py` y `tools/auditoria_090.py`
  del paquete completo.

Build 21.

CI Parte 1 re-disparo 1.

CI Parte 1 macos-14 re-disparo.

CI Parte 1 macos-26 chunks corregidos.
