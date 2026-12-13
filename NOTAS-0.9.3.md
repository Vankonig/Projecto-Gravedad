# Borikén 0.9.3 build 24 — notas

Local, sin push ni IPA. Base 0.9.2 build 23. Progreso e idioma
conservados (sin reseteo nuevo; amuleto guardado «shield» migra a
corazón y paso de tutorial «livesShield» migra a «lives»).

## Cambios

1. Previa sin círculo/filo de color alrededor de animal/Sombras.
2. **HP de TODOS los enemigos ×3 literal en TODAS las dificultades,
   sin excepciones y sin compensar** (tabla y win rates en
   `tools/balance_093_resultados.txt`). Normal medio boss 54%→17%,
   sombras 67%→22%; Hard/Caos bueno 5–17%. Nada se ajustó.
3. Textos centrados ES/EN en juego y menús: chips de amuletos ya no
   pisan los rombos (`smallText`: losa sin rombos y texto que encoge
   hasta caber), misterio de Sombras localizado («Shadows in the
   darkness.»), 215 claves ES/EN completas, sin español en EN salvo
   nombres propios, labels centrados.
4. **Sistema de escudos del jugador eliminado por completo**: sin
   contador HUD, sin menciones en tutorial/Diario/textos. HUD con
   corazones grandes centrados (29 pt vertical, 24 lateral, hasta 6
   con amuleto) y barra de supers ancha. El cristal del culebrón se
   conserva: es mecánica enemiga, no escudo del jugador.
5. Gemas: roja 5; azul 3 + barra de supers + Kukú; verde match 4+
   cura 1 (lleno pega 3/gema), match 3 pega 3, llena a Kukú; dorada
   3 + Corazón; violeta 3 + multiplicador; Sol limpia lodo/oscuridad,
   25 perforante, da 1 corazón y con vida llena carga +15 a la barra
   de supers; Cemí 40, rompe rocas/suelta raíces. Sol = Cemí 18%,
   máximo 1, nunca coinciden ni en primera línea.
6. Amuleto «+1 escudo» → «+1 corazón» al empezar (empieza 6/6, icono
   corazón, texto centrado). Otros amuletos igual.
7. Truco «robar escudo» → roba 15 de carga de la barra de supers.
   Otros trucos igual.
8. **Bestiary fuera del menú** (5 botones). Su información vive en el
   **Diario/Journal por secciones: Héroes / Animales / Gemas /
   Historia** (21 páginas: 4+5+7+5). Animales corrupta/sana + dato
   real + misterio; entrada por gema incluidos Cemí y Sol, con arte
   y explicación ES/EN centrada. Victoria de boss va a Diario/Animales.
9. Tercer check de dificultad verde como los demás; fuera la
   explicación de Chaos en ES/EN.
10. Tutorial y Diario sin escudos; paso nuevo de Kukú en nodo 3.
11. **Kukú A+1**: icono junto a Caona con barrita propia. Carga 30,
    +3 por gema verde o azul cobrada (match de 3 = 9, ~4 matches),
    nada por tiempo. Al brillar se toca (hit 64 pt): canta «co-quí»
    y retrasa 4 s el próximo ataque enemigo y la próxima línea.
    Marrón sin collar, arte existente, ES/EN, 4 gravedades.

## Pruebas

- Nuevas: `tools/test_093.py`, `tools/auditoria_093.py` (assets
  137/137 intactos).
- Suite `tools/test_*.py` completa actualizada y verde (19 archivos,
  incluido `test_logic.py` 422/422).
- Auditorías vivas 090/090-parte1/091-parte2/092-parte3/093 verdes.
  Auditorías 060–088 siguen rojas como superseded, igual que antes
  de 0.9.3.
- Sin compilador Swift local: compilación pendiente de CI macos-26
  cuando se decida push. No se tocó la copia `proyecto-gravedad-
  completo-090/` ni assets.
