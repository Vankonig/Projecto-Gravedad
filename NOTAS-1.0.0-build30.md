# Borikén 1.0.0 build 30 — fix amuletos previa
William (2026-12-14, captura): los 5 amuletos salían uno encima
del otro, ni leer ni escoger. Causa: layout viejo de 3 chips
con paso 52 para 5 amuletos nuevos.
Fix global (todas las previas, ES/EN): grid centrado 3+2,
chips piedra 78x40 con hueco, solo el seleccionado alumbra
(abierto 0.65 legible, bloqueado 0.40 sin candado), Empezar/
Atrás reacomodados sin solapar, texto dúo Hard acortado.
Versión se mantiene 1.0.0 (build 30): la 1.0.1 QoL sigue
guardada sin empezar. Test: tools/test_amuletos_grid.py.
CI compila, no ejecuta: falta prueba iPhone de William.
Añadido (William): Los 100 y Boss Rush, próximo enemigo corrido:
no se resetean corazones ni barras de Kukú/Caona (ni carga de
Corazón/multiplicador ni supers usados); todo queda como estaba.
Los 100 ya no pone las barras a cero. Corrida nueva arranca fresca.
Añadido Contra el Reloj: tiempo restante grande (40pt) centrado
arriba, rojo bajo 10s; abajo +LÍNEA/Caona/Kukú/pausa centrados
(pareja Caona-Kukú en el centro). Gema reloj de piedra exclusiva
del modo (arte reloj-piedra-gema, piedra/oro/violeta), aparición
mediana 35% por línea desde la 2ª, máx 1, comodín; al romperla
+5s con texto grande y sonido reloj.
Añadido: récord fuera del menú principal (tapaba Ajustes);
récord dentro de Free Mode bajo los puntos, centrado.
Boss Rush (Derrotados X/13) y Los 100 (Derrotados X/100)
centrados bajo el nombre del enemigo, ES/EN.
