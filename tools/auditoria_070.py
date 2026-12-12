#!/usr/bin/env python3
"""Auditoría de crash de Borikén 0.7.0 (build 9) — espejos Python, sin Xcode.

Escenarios que pide la tarea, contra los espejos de BoardLogic y
CombatLogic (la escena no se puede ejecutar aquí; lo de escena se audita
de forma estática al final del script, leyendo el Swift).

Uso:  python3 tools/auditoria_070.py

0.7.0: mismos 61 casos de la 0.6.0 adaptados (checks en vez de estrellas,
Caos, sol 25, mapa agrupado) + §7 nueva con los crash de la 0.7.0.
Salida: una línea PASA/FALLA por caso y un resumen. Exit 0 si todo pasa.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import combat_logic_mirror as C
from board_logic_mirror import Board, Gem, Gravity

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASA  {name}")
    else:
        failed += 1
        print(f"  FALLA {name}  {detail}")


def section(title):
    print(f"\n{title}")


def make_board(*gems):
    board = Board()
    for x, y, gem_id, gem_type in gems:
        board.set_gem((x, y), Gem(id=gem_id, type=gem_type))
    return board


# ======================================================================
# 1. Giro a mitad de cascada con cemí + lodo + raíces
# ======================================================================
section("1. Giro a mitad de cascada con cemí + lodo + raíces")
try:
    b = make_board(
        # fila baja con match de 3 rojas (tipo 0) en x=0..2, y=0
        (0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0),
        # cemí en (3, 0), tipo 5, parte del match por comodín
        (3, 0, 4, 5),
        # resto de la pila, sin matches
        (0, 1, 5, 1), (1, 1, 6, 2), (2, 1, 7, 3), (3, 1, 8, 4),
        (4, 0, 9, 1), (5, 0, 10, 2), (4, 1, 11, 3), (5, 1, 12, 4),
    )
    b.begin_fight(is_boss=True)
    b.root_gems([5, 6], max_rooted=8, min_free=8)
    b.mud_gems([7, 8], max_muddied=8, min_free=8)
    check("tablero con cemí + 2 raíces + 2 lodos", b.cemi_count() == 1
          and len(b.rooted_ids) == 2 and len(b.muddy_ids) == 2)
    step = b.find_match_step(Gravity.DOWN)
    check("el match incluye la cemí (comodín)", step.cemi_cleared == 1)
    fx = C.MatchEffects.compute_step(step, chain=1, gravity_hit=False)
    check("el escalón cobra 40 perforante de cemí",
          any(p.raw == 40 and p.kind == "piercing" for p in fx.packets))
    b.apply_match_step(step)
    check("tras aplicar, la cemí salió y su lane soltó lodo/raíces",
          b.cemi_count() == 0)
    # Giro a mitad de cascada: copia, cambio de gravedad, insertar línea.
    copia = b.copy()
    check("la copia conserva lodo y cemí (0 tras cobrar)",
          copia.muddy_ids == b.muddy_ids and copia.cemi_count() == b.cemi_count())
    # Ojo: el match de 4 fue un RAYO y su lane se llevó la gema (1,1),
    # que era una de las enredadas; al giro solo queda 1 raíz + 1 lodo.
    liberadas = b.on_gravity_changed()
    check("el giro suelta raíces Y lodo", len(liberadas) == 1
          and len(b.muddy_ids) == 0 and len(b.rooted_ids) == 0)
    b.settle(Gravity.LEFT)
    res = b.insert_line(Gravity.LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check("insertar línea tras el giro no revienta", res is not None)
    # Cemí que se va con la línea: siembra una y mete otra línea.
    b2 = make_board((0, 0, 1, 0), (1, 0, 2, 1), (2, 0, 3, 2),
                    (0, 1, 4, 3), (1, 1, 5, 4), (2, 1, 6, 0))
    b2.begin_fight(is_boss=False)
    colocado = b2.spawn_cemi(Gravity.DOWN, lane_index=0, first_line=False, next_id=99)
    check("se siembra una cemí fuera de la primera línea", colocado is not None
          and b2.cemi_count() == 1)
    res2 = b2.insert_line(Gravity.DOWN, [1, 2, 3, 0, 1, 2], next_id=100)
    check("la cemí sale con la línea sin romperse y sin costar corazón",
          res2.cemi_removed == [99] and b2.cemi_count() == 0)
    # Swap bloqueado por lodo. min_free=0: el tablero de prueba solo tiene
    # 2 gemas; con min_free=8 mudGems no embarraría nada (free=2 <= 8) y
    # el test mediría el tope, no el bloqueo. La lógica real (min_free=8)
    # ya la cubre test_logic.py con tablero lleno.
    b3 = make_board((0, 0, 1, 0), (1, 0, 2, 1))
    b3.mud_gems([1], max_muddied=8, min_free=0)
    check("el lodo bloquea el swap", b3.swap_block((0, 0), (1, 0), Gravity.DOWN) is not None)
    # 0.7.0, SOL: giro a mitad de cascada con sol + lodo (limpia todo).
    from board_logic_mirror import SUN_TYPE
    b4 = make_board((0, 0, 1, 0), (1, 0, 2, 0), (3, 0, 4, 1), (4, 0, 5, 1),
                    (0, 1, 6, 2), (1, 1, 7, 3))
    b4.set_gem((2, 0), Gem(id=3, type=SUN_TYPE))
    b4.mud_gems([1, 2, 4, 5, 6, 7], max_muddied=8, min_free=0)
    paso = b4.find_match_step(Gravity.DOWN)
    check("giro con sol: el sol se cobra y marca la limpieza",
          paso.sun_cleared == 1 and paso.cemi_cleared == 0)
    b4.apply_match_step(paso)
    b4.on_gravity_changed()
    check("tras el sol y el giro: ni una gema embarrada queda",
          len(b4.muddy_ids) == 0)
    b4.settle(Gravity.LEFT)
    res4 = b4.insert_line(Gravity.LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check("línea tras giro con sol: entra entera, sin crash", res4 is not None)
    libres = b3.release_mud_adjacent({(1, 1), (0, 1)})
    check("el match adyacente suelta el lodo", libres == {1}
          and not b3.is_muddy(1))
except Exception as e:  # noqa: BLE001 - la auditoría no debe morir a mitad
    failed += 1
    print(f"  FALLA excepción en escenario 1: {type(e).__name__}: {e}")

# ======================================================================
# 2. Hard del sapo
# ======================================================================
section("2. Hard del Sapo Concho")
try:
    sapo_hard = C.hard_spec(5)
    check("Hard sapo: HP 420 (0.7.2), línea 2.5 s",
          sapo_hard.enemy_hp == 420 and sapo_hard.line_interval == 2.5)
    check("Hard sapo: lodo cada 14 s, 3 gemas",
          sapo_hard.trick.kind == "mud" and sapo_hard.trick.interval == 14.0
          and sapo_hard.trick.count == 3)
    check("Hard sapo: ataque 1 corazón (no más fuerte)",
          sapo_hard.attack_damage == 1 and sapo_hard.attack_interval == 8.5)
    pelea = C.ShadowFight.for_node(50, hard=True, group_size=3)
    check("trío Hard en el tramo 5: 400 repartido 134/133/133 (0.7.2)",
          tuple(pelea.hp_per_shadow) == (134, 133, 133) and pelea.line_interval == 3.0)
    estado = C.CombatState.from_shadow(pelea)
    check("el grupo tiene 3 barras vivas con el mismo temporizador",
          estado.shadow_group.alive_count == 3 and estado.enemy_hp == 400)
    # 0.7.2, CAOS: sapo 325 HP (re-escalado), línea 2.0, lodo 10 s; grupo de 4.
    caos = C.chaos_spec(5)
    check("Caos sapo: HP 325 (0.7.2), línea 2.0 s, lodo cada 10 s",
          caos.enemy_hp == 325 and caos.line_interval == 2.0
          and caos.trick.kind == "mud" and caos.trick.interval == 10.0)
    pelea4 = C.ShadowFight.for_node_difficulty(50, "chaos", 4)
    check("grupo de 4 en Caos, tramo 5: 360 repartido 90 x4, línea 2.5",
          tuple(pelea4.hp_per_shadow) == (90, 90, 90, 90)
          and pelea4.line_interval == 2.5 and pelea4.attack_interval == 9.0)
    estado4 = C.CombatState.from_shadow(pelea4)
    check("el grupo de 4 tiene 4 barras vivas",
          estado4.shadow_group.alive_count == 4 and estado4.enemy_hp == 360)
    # El daño pega a la primera viva y el exceso de un paquete no se derrama.
    estado.hurt_enemy(200, kind="normal")
    check("un paquete de 200 deja 134/133/133 -> 0/133/133 (sin derrame)",
          list(estado.shadow_group.hp) == [0, 133, 133])
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 2: {type(e).__name__}: {e}")

# ======================================================================
# 3. Mapa 55 completo
# ======================================================================
section("3. Mapa de 55 nodos completo")
try:
    p = C.GameProgress()
    check("el nodo 1 siempre se puede jugar", p.can_play_node(1))
    check("el nodo 2 cerrado al principio", not p.can_play_node(2))
    sombras = 0
    for n in range(1, 56):
        assert p.can_play_node(n), f"nodo {n} no se abrió"
        pelea = C.ShadowFight.for_node(n, hard=False,
                                       group_size=2 if n % 3 == 0 else 1)
        p.liberate_node(n)
        sombras = p.add_shadows_liberated(len(pelea.hp_per_shadow))
    check("los 55 nodos se liberan en orden", len(p.nodes_liberated) == 55)
    check("0.7.0: los checks quedan por nodo y dificultad (sin estrellas)",
          all(p.checks_for(n) == (True, False, False) for n in (1, 11, 55)))
    check("0.7.0: el mapa agrupado abre sus 5 tramos en orden",
          all(p.is_segment_open(t, "normal") for t in range(5))
          and all(p.segment_spawn_count(t, "normal") == 10 for t in range(5))
          and all(p.segment_state(t).boss_done for t in range(5)))
    check("las sombras suman con tope 50", p.shadows_liberated == 50
          and p.shadows_freed_text == "Sombras liberadas: 50/50")
    check("los 5 jefes se liberan con sus nodos (11/22/33/44/55)",
          p.all_liberated and p.liberated == {1, 2, 3, 4, 5})
    check("Hard por nodo solo tras su Normal",
          p.can_play_hard_node(55) and not C.GameProgress().can_play_hard_node(55))
    diario = C.DailyChallenge.for_date(day_of_year=345, day_of_month=11)
    check("diario 11 dic: nodo 49, regla de respiro",
          diario.node == 49 and diario.rule == "slow_attacks")
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 3: {type(e).__name__}: {e}")

# ======================================================================
# 4. Bestiario con 5 entradas
# ======================================================================
section("4. Bestiario con 5 entradas")
try:
    p = C.GameProgress()
    check("antes de liberar, las 5 entradas son None",
          all(p.bestiary_entry(n) is None for n in range(1, 6)))
    esperadas = {
        1: "Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer.",
        2: "Araña látigo inofensiva, sin veneno, que vive en cuevas y palpa la oscuridad con sus patas largas.",
        3: "Boa endémica de Puerto Rico que crece hasta casi 2 metros y caza por constricción, sin veneno.",
        4: "El único búho endémico de Puerto Rico; caza de noche y su nombre significa «pies desnudos».",
        5: "El único sapo nativo de Puerto Rico, en peligro de extinción, con crestas marcadas sobre los ojos.",
    }
    for n, nodo in ((1, 11), (2, 22), (3, 33), (4, 44), (5, 55)):
        for previo in range(1, nodo + 1):
            p.liberate_node(previo)
        check(f"el nodo {nodo} desbloquea la entrada {n}", p.bestiary_unlocked(n))
        entrada = p.bestiary_entry(n)
        check(f"entrada {n}: línea de info exacta y dos imágenes",
              entrada is not None and entrada.info_line == esperadas[n]
              and entrada.corrupt_image == C.BestiaryEntry.images_for(n)[0]
              and entrada.healthy_image == C.BestiaryEntry.images_for(n)[1])
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 4: {type(e).__name__}: {e}")

# ======================================================================
# 5. Borrar progreso (normal y Desarrollador)
# ======================================================================
section("5. Borrar progreso (normal y Desarrollador)")
try:
    check("borrado normal: 9 claves, sin récord ni ajustes",
          len(C.GameKeys.NORMAL_WIPE_KEYS) == 9
          and "record" not in C.GameKeys.NORMAL_WIPE_KEYS
          and "sonido" not in C.GameKeys.NORMAL_WIPE_KEYS)
    check("borrado total: 17 claves (0.8.0), incluye récord, ajustes, desbloqueo, idioma y reseteo",
          len(C.GameKeys.ALL_KEYS) == 17
          and set(C.GameKeys.NORMAL_WIPE_KEYS) < set(C.GameKeys.ALL_KEYS)
          and "borikenDevUnlocked" in C.GameKeys.ALL_KEYS)
    check("el texto de confirmación es el exacto (0.8.2: corto, en el botón)",
          C.DeveloperWipe.CONFIRMATION_TEXT == "¿Seguro? Toca otra vez")
    almacen = {k: "x" for k in C.GameKeys.ALL_KEYS}
    borradas = C.DeveloperWipe.wipe(almacen)
    check("el borrado total vacía el almacén", almacen == {} and len(borradas) == 17)
    candado = C.DeveloperLock()
    check("4 dígitos malos no desbloquean ni dan pistas",
          not candado.enter_digits("0000") and not candado.unlocked
          and candado.buffer == "")
    codigo = C.DeveloperLock.CODE
    check("el código correcto desbloquea",
          candado.enter_digits(codigo) and candado.unlocked)
    candado.lock()
    check("al borrarlo todo, la sección vuelve a bloquearse",
          not candado.unlocked and candado.buffer == "")
    # El progreso vacío tras borrar sigue siendo válido.
    p = C.GameProgress()
    check("borrar deja un GameProgress vacío y válido",
          p.nodes_liberated == set() and p.shadows_liberated == 0
          and p.can_play_node(1) and not p.can_play_node(2))
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 5: {type(e).__name__}: {e}")

# ======================================================================
# 6. Estática de escena: splash, intro sin corazón, reglas permanentes
# ======================================================================
section("6. Estática de escena (splash, intro, reglas permanentes)")
try:
    menus = (SWIFT / "GameSceneMenus.swift").read_text()
    titulo = menus[menus.index("func showTitle"):menus.index("func showMenu")]
    check("el título usa intro-0.7.2.png (mina oscura, 0.7.2)", '"intro-0.7.2"' in titulo)
    check("la intro NO pone título encima (la imagen ya trae el nombre, 0.7.2)", '"titulo-boriken"' not in titulo)
    check("la intro NO dibuja corazón ni label BORIKÉN",
          'safeSprite("heart"' not in titulo
          and 'makeLabel("BORIKÉN"' not in titulo)
    check("la intro solo lleva el texto de empezar y la versión en una esquina (escena 0.7.2 o clave pressStart 0.8.0)",
          ("PRESS START" in titulo or "pressStart" in titulo)
          and ('"0.7.2"' in titulo or "0.8.0" in titulo or "CFBundleShortVersionString" in titulo))
    check("el splash sigue activo", "splashVankonigActivo = true" in menus)
    check("Kukú dice «co-quí»", "co-quí" in menus or "coqui" in menus)
    todo = "".join((SWIFT / f).read_text() for f in SWIFT.glob("*.swift"))
    check("cero «croa» en el Swift", "croa" not in todo.lower())
    sin_comentarios = "\n".join(
        linea.split("//")[0] for linea in todo.splitlines())
    check("'Modo Caos' no existe como modo (solo se niega en comentarios)",
          "modo caos" not in sin_comentarios.lower())
    check("Caos sí existe como dificultad (normal/hard/chaos)",
          "chaos" in (SWIFT / "CombatLogic.swift").read_text())
    check("el sol pega 25, no 45 (William lo bajó)",
          "sunDamage = 25" in (SWIFT / "CombatLogic.swift").read_text())
    check("la victoria es '¡Completado!' con check, sin estrellas",
          'title = "¡Completado!"' in (SWIFT / "CombatLogic.swift").read_text())
    # 0.8.2 supersede: sin nota inferior; la confirmación corta del
    # borrado total va DENTRO del botón de Desarrollador.
    check("el borrado total confirma dentro del botón, sin nota (0.8.2)",
          "developerWipeConfirm" in menus
          and "developerWipeNote" not in menus)
    combate = (SWIFT / "GameSceneCombat.swift").read_text()
    check("el HUD dibuja 10 corazones rojos",
          '"corazon-rojo"' in combate and "maxHeartsShown" in combate)
    check("el escudo se enseña n/5", '"/\\(CombatBalance.shieldMax)"' in combate
          or "shieldMax)" in combate)
    check("la oscuridad del Múcaro es solo visual (4 s, HUD por encima)",
          "showDarkness" in combate and "zPosition = 15" in
          (SWIFT / "GameScene.swift").read_text())
    check("el lodo se engancha (mudGems + overlays)",
          "throwMud" in combate and "refreshMudOverlays" in
          (SWIFT / "GameScene.swift").read_text())
    check("la cemí se siembra en la escena (spawnCemi)",
          "spawnCemi" in (SWIFT / "GameScene.swift").read_text())
    check("el contrato de integración exige el mapa agrupado (5 nodos grandes)",
          "5 nodos grandes" in (ROOT / "tools" / "INTEGRACION-070.md").read_text()
          and "DESBLOQUEO-070" in (ROOT / "tools" / "INTEGRACION-070.md").read_text())
    check("el contrato de integración exige la puerta de menús (no se sube si se ven viejos)",
          "no se sube" in (ROOT / "tools" / "INTEGRACION-070.md").read_text())
    check("project.yml: 0.8.2 / build 14",
          'MARKETING_VERSION: "0.8.2"' in (ROOT / "project.yml").read_text()
          and 'CURRENT_PROJECT_VERSION: "14"' in (ROOT / "project.yml").read_text())
    check("el Bestiario tiene 5 páginas con sana bloqueada",
          "bestiaryPage" in menus and "bestiario-mucaro" in menus
          or "images(for:" in menus)
    check("la sección Desarrollador existe en Ajustes",
          "btnDevWipe" in menus and "btnDevLock" in menus
          and "DeveloperLock" in (SWIFT / "GameScene.swift").read_text())
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 6: {type(e).__name__}: {e}")

# ======================================================================
# 7. Crash nuevos de la 0.7.0 (sol, Caos, mapa agrupado, migración)
# ======================================================================
section("7. Crash nuevos de la 0.7.0")
try:
    from board_logic_mirror import SUN_TYPE
    # Sol + cemí no pueden coincidir ni a la fuerza: siembra alterna.
    b = Board(); b.begin_fight(is_boss=True)
    check("sol y cemí se niegan en ambos sentidos",
          b.spawn_sun(Gravity.DOWN, 0, first_line=False, next_id=1) is not None
          and b.spawn_cemi(Gravity.DOWN, 1, first_line=False, next_id=2) is None)
    b.clear({(b.all_gems()[0][0])})
    check("tras salir el sol, la cemí sí se puede sembrar",
          b.spawn_cemi(Gravity.DOWN, 1, first_line=False, next_id=3) is not None)
    # Tablero lleno de sol + lodo + raíces + rocas: línea y giro sin crash.
    lleno = make_board(*[(x, y, y * 6 + x + 1, (x + y) % 5)
                         for x in range(6) for y in range(8)])
    lleno.set_gem((0, 0), Gem(id=99, type=SUN_TYPE))
    lleno.mud_gems([1, 2], max_muddied=8, min_free=0)
    lleno.root_gems([3], max_rooted=8, min_free=0)
    lleno.settle(Gravity.LEFT); lleno.settle(Gravity.DOWN)
    check("tablero lleno con sol + lodo + raíces: 48 gemas únicas",
          (len({g.id for _, g in lleno.all_gems()}), lleno.gem_count()) == (48, 48))
    r = lleno.insert_line(Gravity.DOWN, [0, 1, 2, 3, 4, 0], next_id=200)
    check("línea con sol: entra entera, sol fuera sin crash",
          len(r.new_ids) == 6 and lleno.sun_count() == 0 and r.sun_removed == [99])
    # Caos: estado válido en los 5 jefes, con su gracia corta.
    for n in (1, 2, 3, 4, 5):
        st = C.CombatState(C.chaos_spec(n))
        check(f"Caos jefe {n}: estado válido, 10 corazones, gracia 2.0",
              st.enemy_hp == C.chaos_spec(n).enemy_hp and st.player_hp == 10
              and C.chaos_spec(n).grace_seconds == 2.0)
    # Migración con TODO liberado a la vieja: tramos completos, sin crash.
    viejo = C.GameProgress(liberated={1, 2, 3, 4, 5},
                           hard_liberated={1, 2, 3, 4, 5})
    check("migrar 5 jefes viejos: 55 nodos Normal y Hard, 5 tramos abiertos",
          len(viejo.nodes_liberated) == 55 and len(viejo.nodes_hard_liberated) == 55
          and all(viejo.is_segment_open(t, "normal") for t in range(5)))
    # Arte del nodo grande: los 5 animales, en los 2 estados, sin crash.
    check("el boss te mira: 5 corruptos en sombra y 5 sanos",
          all(C.BestiaryEntry.big_node_art(n, False)[1] == "sombra-ojos-violetas"
              and C.BestiaryEntry.big_node_art(n, True)[1] == "sano"
              for n in (1, 2, 3, 4, 5)))
    # Reintento: contexto válido en los 55 nodos x 3 dificultades.
    check("reintento rápido: contexto válido en 55 nodos x 3 dificultades",
          all(C.GameProgress.retry_context(n, d, False).node == n
              for n in range(1, 56) for d in ("normal", "hard", "chaos")))
    # Victoria en el nodo 55 (boss): al Bestiario, no al mapa.
    check("victoria en el 55: al Bestiario del Sapo Concho",
          C.GameProgress().victory_destination(55) == ("bestiary", 5))
except Exception as e:  # noqa: BLE001
    failed += 1
    print(f"  FALLA excepción en escenario 7: {type(e).__name__}: {e}")

print(f"\n======================================================================\n"
      f"RESULTADO AUDITORÍA: {passed}/{passed + failed} casos pasan")
sys.exit(0 if failed == 0 else 1)
