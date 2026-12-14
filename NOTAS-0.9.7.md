# Borikén 0.9.7 build 28

Feedback de William con foto (Fusión de Sombras, Caos):
Cuatro Cielos no dejaba usarse y el texto salía cortado;
portrait enemigo vibrando; barra de ataque por dos lados
y dos colores.

## Causa y arreglo Cuatro Cielos
- El aviso «Mantén apretado el retrato: Cuatro Cielos» se
  centraba en el portrait de Caona (pegado a la izquierda)
  y el clamp de texto flotante subestimaba el ancho real de
  la etiqueta: se cortaba por la izquierda.
- Ahora: texto corto «Mantén: Cuatro Cielos» / «Hold: Four
  Skies», centrado en la pantalla sobre la tarjeta, y el
  clamp infla el tamaño medido (x1,22 + margen 10).
- Hold: 0,55 -> 0,35 s, hit sobre todo el frame Ceiba +
  anillo (mínimo 88, antes 64 sobre portrait de 31),
  mover el dedo no cancela y al soltar se cobra el hold
  si ya aguantó el tiempo (respaldo si update no lo vio).

## Portrait enemigo sin vibración constante
- Fuera respiración idle y fuera temblor repetido en el
  aviso de ataque. Solo un pulso breve (2 pulsos, 0,44 s)
  al entrar en telegrafiado + embestida al atacar.

## Barra/anillo de ataque
- Normal, jefes y Caos fusión: UN anillo de UN color que
  se llena por un solo lado. En fusión marca el próximo
  ataque (fracción mayor de sus dos relojes; la mecánica
  de 2 ataques no cambia).
- Hard dúo: se quedan los dos semicírculos de dos colores
  (Negra naranja arriba, Violeta crema abajo), porque son
  2 criaturas con 2 ataques distintos.
- Fila de estado Caos corta y centrada: «Negra: lodo ·
  Violeta: raíces» (antes se salía de la tarjeta).

Diario ES/EN actualizado. Sin assets nuevos.

## Victoria/derrota limpias y centradas
- Derrota: fuera «Caona no se rinde» y fuera texto del
  medio «la sombra/el fragmento sigue… Respira…».
- Nombre de la criatura centrado bajo el portrait en
  victoria y derrota, todas: jefes por su nombre, Sombras
  / Dúo de Sombras / Fusión de Sombras según dificultad.
- Bloque de derrota re-centrado; opciones centradas.

## Historia de William
- 4 fotos finales (concepts/historia/) solo título, sin
  capítulos ni números: La Isla del Encanto, La llegada
  del Quebrantador, La última esperanza, El gran corazón,
  con los textos acordados ES/EN.
- Diario > Historia: 4 páginas foto arriba, título y texto
  centrados abajo. Primera vez en Adventure: secuencia a
  pantalla completa, tocar sigue, Saltar va al mapa.
- Diario Héroes/Villanos: Caona, Kukú, Quebrantador y
  Sombras recortados de las mismas fotos de la historia,
  físicamente iguales (diario-caona/kuku/quebrantador/
  sombras, tools/add_assets_097.py).
- Sugerencias 1-4 (no 5): historia ES/EN, botón piedra
  «Ver otra vez» en Diario > Historia, Quebrantador del
  Diario recortado de la foto 2 amenazante, Caona/Kukú de
  la foto 3; portraits de combate Caona/Kukú usan los
  mismos recortes que historia/Diario. Botones nuevos en
  estética piedra, centrados, sin texto tapado.
- Diario personajes recortados a lo esencial de historia y
  personalidad ES/EN; Sombras con portrait más arriba y
  nombre visible centrado, nada tapado.

- Free Mode completo sin enemigos: Kukú automático, barra y 2 habilidades Caona, líneas automáticas lento→rápido, puntos/tiempo, botón Línea piedra, HUD centrado.
- Diario personajes 4 líneas centradas ES/EN.
