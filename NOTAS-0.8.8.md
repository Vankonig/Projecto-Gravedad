# Borikén 0.8.8 (build 20)

Feedback de William sobre la 0.8.7 (3 fotos) + aclaraciones:

- Enemigos atacan más seguido: -1.5 s en todo. Bosses Normal
  12/11/11/10/10 -> 10.5/9.5/9.5/8.5/8.5 s; Hard
  10.5/9.5/9.5/8.5/8.5 -> 9/8/8/7/7; Caos 9.5/8.5/8.5/7.5/7.5
  -> 8/7/7/6/6. Sombras 12/10.5/9 -> 10.5/9/7.5.
  Modelo pareado 80 partidas/celda: con HP de bosses Normal
  -5% (240/325/410/395/310 -> 228/309/390/375/294) el jugador
  medio gana 50.8% en bosses Normal; Hard razonable para el
  bueno y Caos sigue más duro que Hard y ganable. HP de
  Sombras y de Hard/Caos intactos. Líneas intactas (lo de
  líneas más rápidas es de la 0.9.0 guardada).
- Previa al combate centrada y organizada: nombre y portrait
  centrados dentro del recuadro (LevelIntroLayout088), fuera
  el encabezado de tramo («Aventura» / «La Vereda Mojada»...)
  y fuera la info de velocidad («HP 240 · ataca cada 12 s ·
  línea cada 4.5 s»). En el HUD fuera «Ataca en X s» y la
  cuenta atrás; el anillo visual de ataque se queda.
- «Sombras del Quebrantador» -> «Sombras» / «Shadows» en
  todas partes. Los nombres de los 5 animales quedan como
  están, centrados en previa, HUD, mapa y Bestiario.
- Bestiario centrado (BestiaryLayout088): retratos, nombre,
  fragmento, dato, truco, pista violeta, fila del sol y
  conteo de fragmentos centrados dentro del recuadro, sin
  solapamientos en los 5 animales, ES y EN.
- Sugerencia 1 aprobada: aviso visual antes del ataque —
  brillo violeta sobre el portrait y temblor leve en los
  últimos 2.5 s, sombras y bosses, 4 gravedades.
- Sugerencia 3 aprobada: filo de dificultad en la previa —
  verde Normal, rojo Hard, dorado con filo violeta Caos.
- Giro más rápido y fluido: transición 0.42 -> 0.30 s,
  confirmación del sensor 0.16/0.10 -> 0.11/0.07 s (misma
  histéresis), espera de asiento 0.05 -> 0.02 s, sincronía
  de gemas 0.30 -> 0.24 s y rodada en el sitio tope
  0.44 -> 0.30 s. Reglas intactas.

Nada de la 0.9.0 guardada: icono intacto, Caos dorado+violeta
sigue, líneas intactas. Progreso e idioma se conservan;
localización 164 -> 158 claves.
