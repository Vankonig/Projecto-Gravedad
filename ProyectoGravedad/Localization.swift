import Foundation

// Borikén: El Corazón Roto — 0.8.0 (build 12): textos ES/EN.
//
// LÓGICA PURA: este archivo no importa SpriteKit ni UIKit. La escena
// pide cada texto visible con `L10n.t(.clave, idioma)` (o con
// argumentos `L10n.t(.clave, idioma, ["3"])` para los `{0}`/`{1}`) y
// NO escribe textos visibles a mano. Si un texto nuevo aparece en una
// pantalla, entra aquí primero en los dos idiomas; la prueba
// `tools/test_080.py` lee esta tabla tal cual y falla si falta una
// clave, si los `{n}` no coinciden entre idiomas, o si en English
// queda español fuera de la lista blanca de nombres propios.
//
// DECISIÓN PRESS START (0.8.0): se localiza. ES «TOCA PARA EMPEZAR»,
// EN «TAP TO START». No se conserva «PRESS START» en ambos: en un
// teléfono no se presiona nada, se toca, y la intro ya dice tocar en
// cualquier parte. La clave es `.pressStart`.
//
// NOMBRES PROPIOS SIN TRADUCIR (lista blanca explícita, ver
// `L10n.properNames`): Borikén, Caona, Kukú, El Quebrantador,
// Vankonig Studios. Kukú dice «co-quí» en los dos idiomas y
// ningún otro sonido. Los nombres de animal de raíz (juey, guabá, culebrón,
// múcaro, sapo concho, cemí, ceiba) se conservan también en English:
// son el nombre de la criatura, no una frase; lo que se traduce es
// todo lo que los rodea. «Español»/«English» se enseñan siempre en
// su propio idioma en el selector, como manda cualquier selector.
//
// PRIMERA APERTURA: si la clave `borikenIdioma` no existe (o trae un
// valor que no es «es»/«en»), `LanguageStore.needsChoice` es true y
// la escena enseña el selector ANTES del menú; al tocar un idioma se
// guarda con `LanguageStore.save`. Después se cambia en Ajustes con
// el mismo `save`. El reseteo único de la 0.8.0 borra la clave, así
// que el idioma se pide de nuevo (ver `Reset080` en CombatLogic).

/// Idioma del juego. El valor guardado es el rawValue («es»/«en»).
enum GameLanguage: String, CaseIterable, Equatable {
    case es
    case en

    /// Nombre del idioma en su propio idioma (selector y Ajustes).
    var nativeName: String {
        switch self {
        case .es: return "Español"
        case .en: return "English"
        }
    }

    /// El otro idioma (botón de Ajustes: tocar alterna).
    var other: GameLanguage { self == .es ? .en : .es }
}

/// Cada texto visible del juego, una clave por texto. Los `{0}`,
/// `{1}`… de la tabla se rellenan con `L10n.t(_:_:_:)`.
enum L10nKey: String, CaseIterable {
    // Título, splash e idioma
    case gameTitle, pressStart, splashStudios, kukuCall
    case chooseLanguage, languageSpanish, languageEnglish, languageSetting
    // Menú principal y Desafío Diario
    case adventure, freeMode, bestiary, settings
    case dailyChallenge, dailyCard, dailyLockedSuffix
    case dailyRuleRapid, dailyRuleDoubleGravity, dailyRuleSlowAttacks
    case caonaRole, minaRecord, menuHint
    case fragmentsCount, fragmentOf
    // Ajustes y Desarrollador
    case settingsTitle, soundSetting, vibrationSetting, sensitivitySetting
    case yes, no, sensitivityHigh, sensitivityNormal
    case deleteProgress, deleteProgressConfirm, deleteProgressNote
    case developer, developerLocked, developerWipe, developerWipeConfirm
    case developerWipeNote, developerCodeNote, backToMenu
    // Bestiario
    case bestiaryTitle, bestiaryLockedInfo, sunLine, bestiaryPage
    case bestiaryInfo1, bestiaryInfo2, bestiaryInfo3, bestiaryInfo4, bestiaryInfo5
    case bestiaryTrick1, bestiaryTrick2, bestiaryTrick3, bestiaryTrick4, bestiaryTrick5
    case bestiaryHint1, bestiaryHint2, bestiaryHint3, bestiaryHint4, bestiaryHint5
    // Dificultades y mapa
    case difficultyNormal, difficultyHard, difficultyChaos
    case shadowsOfQuebrantador, nodeSegment, bossSuffix
    case chaosUnlockNote, hardUnlockNote, chaosBossNote, chaosShadowNote
    case backToMap, backToTitle, adventureTitle
    case shadowsFreedSegment, shadowsFreedGlobal
    case bossFreed, challengeBoss, bossNeedsShadows
    case lockedSegmentMessage, completeShadowsFirst, freePreviousNode
    case dailyLockedMessage, completeNormalFirst, completeHardFirst
    case completedNormal, completedHard, completedChaos
    // Niveles: lugar, animal, misterio, liberación
    case place1, place2, place3, place4, place5
    case enemy1, enemy2, enemy3, enemy4, enemy5
    case mystery1, mystery2, mystery3, mystery4, mystery5
    case freed1, freed2, freed3, freed4, freed5
    case shadowStats, bossStats, startLevel, mapButton
    // Pausa
    case pauseTitle, resume, restartLevel, restart, exitToMap, exitToTitle
    case turnSetting, sensorCentered, centerSensor
    // Fin de la Mina Libre
    case minaFell, points, maxChain, noChains, newRecord, recordLine
    case playAgain, titleButton
    // Victoria y derrota
    case victoryTitle, viewInBestiary, nextNode, replayNode
    case allFragments, fragmentAlready, nodeFreedLine
    case threatBoss, threatShadow
    case defeatBossTitle, defeatShadowTitle, defeatBossLine, defeatShadowLine
    case retryNow, caonaNoGiveUp
    // HUD y combate
    case lineLabel, addLineButton, scoreLine, chainText, levelText
    case heartsLostOne, heartsLostMany, shieldPlus
    case gravityHit, cemiHit, sunHit, crossLightning, lightning
    case fiveInLine, heartBlast, multiplierOnTurn
    case crystalIntact, crystalCracked, crystalFractured
    case crystalShattering, crystalFree
    case crystalCracksPhrase, crystalBreakingPhrase
    case crystalAlmostPhrase, crystalFreePhrase
    case hintTurn, rockHint, tangledHint, muddyHint
    case rootsAndMudFree, rootsFree, mudFree, rockOut
    case mudWarning, rootsWarning, rootsShort
    case culebronCoils, mucaroDark, gravityTurnCW, gravityTurnCCW
    case gravityReturns, turnWindow, coilingWarning, incoming
    case incomingRocks, incomingRoots, crystalTurnIn, attacksIn
    case rocksSuffix, rootsSuffix
}

enum L10n {
    /// Nombres propios que NO se traducen. La prueba automática de
    /// «en English no queda español» usa esta lista blanca exacta
    /// (más los nombres de animal de raíz y «Español» del selector).
    static let properNames = ["Borikén", "Caona", "Kukú",
                              "El Quebrantador", "Vankonig Studios"]

    /// Texto de una clave en un idioma, sin argumentos.
    static func t(_ key: L10nKey, _ language: GameLanguage) -> String {
        t(key, language, [])
    }

    /// Texto con argumentos: `{0}` es `args[0]`, `{1}` es `args[1]`…
    /// Un `{n}` sin argumento se queda tal cual (visible en pruebas,
    /// nunca se inventa un número).
    static func t(_ key: L10nKey, _ language: GameLanguage,
                  _ args: [String]) -> String {
        guard let pair = table[key] else { return key.rawValue }
        var text = language == .es ? pair.es : pair.en
        for (i, arg) in args.enumerated() {
            text = text.replacingOccurrences(of: "{\(i)}", with: arg)
        }
        return text
    }

    /// La tabla completa. Una línea por clave: (español, english).
    /// El español es el texto que ya enseñaba la 0.7.2, tal cual,
    /// salvo PRESS START (decisión de arriba) y los textos nuevos
    /// de idioma/checks de la 0.8.0.
    static let table: [L10nKey: (es: String, en: String)] = [
        .gameTitle: ("Borikén: El Corazón Roto", "Borikén: The Broken Heart"),
        .pressStart: ("TOCA PARA EMPEZAR", "TAP TO START"),
        .splashStudios: ("S T U D I O S", "S T U D I O S"),
        .kukuCall: ("co-quí", "co-quí"),
        .chooseLanguage: ("Elige tu idioma", "Choose your language"),
        .languageSpanish: ("Español", "Español"),
        .languageEnglish: ("English", "English"),
        .languageSetting: ("Idioma: {0}", "Language: {0}"),
        .adventure: ("AVENTURA", "ADVENTURE"),
        .freeMode: ("MODO LIBRE", "FREE MODE"),
        .bestiary: ("BESTIARIO", "BESTIARY"),
        .settings: ("AJUSTES", "SETTINGS"),
        .dailyChallenge: ("DESAFÍO DIARIO", "DAILY CHALLENGE"),
        .dailyCard: ("{0} · Nodo {1}", "{0} · Node {1}"),
        .dailyLockedSuffix: (" · bloqueado", " · locked"),
        .dailyRuleRapid: ("Líneas rapidísimas hoy", "Super-fast lines today"),
        .dailyRuleDoubleGravity: ("Golpes de Gravedad ×2 hoy", "Gravity Hits ×2 today"),
        .dailyRuleSlowAttacks: ("La sombra ataca más despacio hoy", "The shadow attacks more slowly today"),
        .caonaRole: ("La que cose el corazón", "The one who mends the heart"),
        .minaRecord: ("Récord de la Mina: {0} pts", "Mine Record: {0} pts"),
        .menuHint: ("Vira el teléfono: la gravedad obedece", "Turn the phone: gravity obeys"),
        .fragmentsCount: ("Fragmentos  {0} de 5", "Fragments  {0} of 5"),
        .fragmentOf: ("Fragmento {0} de 5", "Fragment {0} of 5"),
        .settingsTitle: ("AJUSTES", "SETTINGS"),
        .soundSetting: ("Sonido: {0}", "Sound: {0}"),
        .vibrationSetting: ("Vibración: {0}", "Vibration: {0}"),
        .sensitivitySetting: ("Sensibilidad del giro: {0}", "Turn sensitivity: {0}"),
        .yes: ("Sí", "Yes"),
        .no: ("No", "No"),
        .sensitivityHigh: ("Alta", "High"),
        .sensitivityNormal: ("Normal", "Normal"),
        .deleteProgress: ("Borrar progreso", "Delete progress"),
        .deleteProgressConfirm: ("¿SEGURO? Toca otra vez para borrar", "ARE YOU SURE? Tap again to delete"),
        .deleteProgressNote: ("Borrar quita liberados, Hard, Caos, diario, nodos y sombras. El récord de la Mina se queda.", "Deleting removes freed animals, Hard, Chaos, daily, nodes and shadows. The Mine record stays."),
        .developer: ("DESARROLLADOR", "DEVELOPER"),
        .developerLocked: ("Desarrollador 🔒", "Developer 🔒"),
        .developerWipe: ("Desarrollador: borrar TODO", "Developer: delete EVERYTHING"),
        .developerWipeConfirm: ("¿SEGURO? Toca otra vez para borrarlo TODO", "ARE YOU SURE? Tap again to delete EVERYTHING"),
        .developerWipeNote: ("¿Seguro? Se borra todo: niveles, fragmentos, Bestiario y récord de Mina Libre", "Are you sure? Everything goes: levels, fragments, Bestiary and Free Mine record"),
        .developerCodeNote: ("Teclea el código para abrir la sección Desarrollador.", "Type the code to open the Developer section."),
        .backToMenu: ("‹ Menú", "‹ Menu"),
        .bestiaryTitle: ("BESTIARIO", "BESTIARY"),
        .bestiaryLockedInfo: ("Libera al animal para verlo.", "Free the animal to see it."),
        .sunLine: ("El sol viejo de la isla limpia la oscuridad.", "The island's old sun cleans the darkness."),
        .bestiaryPage: ("{0} / 5", "{0} / 5"),
        .bestiaryInfo1: ("Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer.", "A land crab that lives in burrows it digs on the coast and comes out at night to eat."),
        .bestiaryInfo2: ("Araña látigo inofensiva, sin veneno, que vive en cuevas y palpa la oscuridad con sus patas largas.", "A harmless whip spider, with no venom, that lives in caves and feels the darkness with its long legs."),
        .bestiaryInfo3: ("Boa endémica de Puerto Rico que crece hasta casi 2 metros y caza por constricción, sin veneno.", "A boa found only in Puerto Rico that grows to almost 2 meters and hunts by constriction, with no venom."),
        .bestiaryInfo4: ("El único búho endémico de Puerto Rico; caza de noche y su nombre significa «pies desnudos».", "The only owl found only in Puerto Rico; it hunts at night and its name means 'bare feet'."),
        .bestiaryInfo5: ("El único sapo nativo de Puerto Rico, en peligro de extinción, con crestas marcadas sobre los ojos.", "The only toad native to Puerto Rico, endangered, with marked crests over its eyes."),
        .bestiaryTrick1: ("Tira rocas.", "Throws rocks."),
        .bestiaryTrick2: ("Enreda gemas en raíces.", "Tangles gems in roots."),
        .bestiaryTrick3: ("Vira la gravedad y se esconde tras un cristal.", "Turns gravity and hides behind a crystal."),
        .bestiaryTrick4: ("Apaga la luz.", "Turns out the light."),
        .bestiaryTrick5: ("Embarra gemas de lodo.", "Covers gems in mud."),
        .bestiaryHint1: ("Algo se enreda entre las raíces, esperando.", "Something is tangled among the roots, waiting."),
        .bestiaryHint2: ("Algo respira hondo dentro de la cueva.", "Something breathes deep inside the cave."),
        .bestiaryHint3: ("De noche, unos ojos se abren en el árbol hueco.", "At night, eyes open in the hollow tree."),
        .bestiaryHint4: ("Bajo el lodo, algo espera con la boca llena de barro.", "Under the mud, something waits with a mouth full of clay."),
        .bestiaryHint5: ("El corazón late entero. Borikén respira.", "The heart beats whole. Borikén breathes."),
        .difficultyNormal: ("NORMAL", "NORMAL"),
        .difficultyHard: ("HARD", "HARD"),
        .difficultyChaos: ("CAOS", "CHAOS"),
        .shadowsOfQuebrantador: ("Sombras del Quebrantador", "Shadows of El Quebrantador"),
        .nodeSegment: ("Nodo {0} · Tramo {1}", "Node {0} · Stretch {1}"),
        .bossSuffix: (" · Jefe", " · Boss"),
        .chaosUnlockNote: ("Caos se desbloquea al completar este nodo en Hard.", "Chaos unlocks when you complete this node on Hard."),
        .hardUnlockNote: ("Hard se desbloquea al completar este nodo en Normal.", "Hard unlocks when you complete this node on Normal."),
        .chaosBossNote: ("Caos: más vida, líneas rapidísimas, trucos cada 10–12 s.", "Chaos: more health, super-fast lines, tricks every 10–12 s."),
        .chaosShadowNote: ("Caos: más vida, líneas rapidísimas, en grupos de 3 o 4 sombras.", "Chaos: more health, super-fast lines, in groups of 3 or 4 shadows."),
        .backToMap: ("‹ Mapa", "‹ Map"),
        .backToTitle: ("‹ Título", "‹ Title"),
        .adventureTitle: ("AVENTURA", "ADVENTURE"),
        .shadowsFreedSegment: ("Sombras liberadas: {0}/10", "Shadows freed: {0}/10"),
        .shadowsFreedGlobal: ("Sombras liberadas: {0}/50", "Shadows freed: {0}/50"),
        .bossFreed: ("Jefe liberado", "Boss freed"),
        .challengeBoss: ("RETAR AL JEFE ›", "CHALLENGE THE BOSS ›"),
        .bossNeedsShadows: ("El jefe se reta con 10/10 sombras", "The boss opens at 10/10 shadows"),
        .lockedSegmentMessage: ("Libera al animal anterior primero", "Free the previous animal first"),
        .completeShadowsFirst: ("Completa las 10 sombras primero", "Complete the 10 shadows first"),
        .freePreviousNode: ("Libera primero el nodo anterior", "Free the previous node first"),
        .dailyLockedMessage: ("El reto de hoy es el nodo {0}: libéralo primero en Aventura", "Today's challenge is node {0}: free it in Adventure first"),
        .completeNormalFirst: ("Completa el Normal primero", "Complete Normal first"),
        .completeHardFirst: ("Completa el Hard primero", "Complete Hard first"),
        .completedNormal: ("Completado en Normal", "Completed on Normal"),
        .completedHard: ("Completado en Hard", "Completed on Hard"),
        .completedChaos: ("Completado en Caos", "Completed on Chaos"),
        .place1: ("La Vereda Mojada", "The Wet Trail"),
        .place2: ("Las Raíces de la Ceiba", "The Roots of the Ceiba"),
        .place3: ("La Boca de la Cueva", "The Mouth of the Cave"),
        .place4: ("El Árbol Hueco", "The Hollow Tree"),
        .place5: ("La Charca Escondida", "The Hidden Pond"),
        .enemy1: ("Juey Enredado", "Tangled Juey"),
        .enemy2: ("Guabá de las Raíces", "Guabá of the Roots"),
        .enemy3: ("El Culebrón", "The Culebrón"),
        .enemy4: ("Múcaro", "Múcaro"),
        .enemy5: ("Sapo Concho", "Sapo Concho"),
        .mystery1: ("Algo brilla bajo el agua.", "Something shines under the water."),
        .mystery2: ("Las raíces se mueven solas.", "The roots move on their own."),
        .mystery3: ("Algo respira dentro de la cueva.", "Something breathes inside the cave."),
        .mystery4: ("Algo parpadea en la oscuridad.", "Something blinks in the darkness."),
        .mystery5: ("Algo se mueve bajo el lodo.", "Something moves under the mud."),
        .freed1: ("El juey se sacude el cristal y se va de lado, libre.", "The juey shakes off the crystal and sidesteps away, free."),
        .freed2: ("La guabá se pierde entre las raíces de la ceiba, libre.", "The guabá slips away among the ceiba roots, free."),
        .freed3: ("El culebrón suelta el fragmento y duerme en la cueva, libre.", "The culebrón lets go of the fragment and sleeps in the cave, free."),
        .freed4: ("El múcaro abre los ojos, libre, y la noche se aclara.", "The múcaro opens its eyes, free, and the night clears."),
        .freed5: ("El sapo concho se hunde en la charca, libre, sin dejar rastro.", "The sapo concho sinks into the pond, free, leaving no trace."),
        .shadowStats: ("Sombras ×{0} · HP {1} · ataca cada {2} s · línea cada {3} s", "Shadows ×{0} · HP {1} · attacks every {2} s · line every {3} s"),
        .bossStats: ("HP {0} · ataca cada {1} s · línea cada {2} s", "HP {0} · attacks every {1} s · line every {2} s"),
        .startLevel: ("A LIBERARLO", "SET IT FREE"),
        .mapButton: ("Mapa", "Map"),
        .pauseTitle: ("PAUSA", "PAUSED"),
        .resume: ("Seguir jugando", "Keep playing"),
        .restartLevel: ("Reiniciar el nivel", "Restart the level"),
        .restart: ("Reiniciar", "Restart"),
        .exitToMap: ("Salir al mapa", "Exit to the map"),
        .exitToTitle: ("Salir al título", "Exit to the title"),
        .turnSetting: ("Giro: {0}", "Turn: {0}"),
        .sensorCentered: ("Sensor centrado", "Sensor centered"),
        .centerSensor: ("Centrar sensor", "Center sensor"),
        .minaFell: ("LA MINA NO AGUANTÓ", "THE MINE GAVE WAY"),
        .points: ("{0} pts", "{0} pts"),
        .maxChain: ("Cadena máxima: x{0}", "Best chain: x{0}"),
        .noChains: ("Sin cadenas esta vez", "No chains this time"),
        .newRecord: ("¡NUEVO RÉCORD!", "NEW RECORD!"),
        .recordLine: ("Récord: {0} pts", "Record: {0} pts"),
        .playAgain: ("Otra vez", "Play again"),
        .titleButton: ("Título", "Title"),
        .victoryTitle: ("¡Completado!", "Completed!"),
        .viewInBestiary: ("Ver en el Bestiario ›", "See it in the Bestiary ›"),
        .nextNode: ("Siguiente nodo ›", "Next node ›"),
        .replayNode: ("Rejugar el nodo", "Replay the node"),
        .allFragments: ("Los cinco fragmentos laten juntos. Borikén respira.", "The five fragments beat together. Borikén breathes."),
        .fragmentAlready: ("Ya tenías este fragmento · {0} de 5", "You already had this fragment · {0} of 5"),
        .nodeFreedLine: ("Nodo {0} liberado · {1}", "Node {0} freed · {1}"),
        .threatBoss: ("En la oscuridad, El Quebrantador ríe. Esto no ha terminado.", "In the darkness, El Quebrantador laughs. This is not over."),
        .threatShadow: ("El Quebrantador pierde otra sombra. Sigue.", "El Quebrantador loses another shadow. Keep going."),
        .defeatBossTitle: ("EL CRISTAL AGUANTÓ", "THE CRYSTAL HELD"),
        .defeatShadowTitle: ("LA SOMBRA AGUANTÓ", "THE SHADOW HELD"),
        .defeatBossLine: ("El fragmento sigue en {0}. Respira, acomoda las gemas y vira con intención.", "The fragment is still in {0}. Breathe, settle the gems and turn with intent."),
        .defeatShadowLine: ("La sombra sigue en el nodo {0}. Respira, acomoda las gemas y vira con intención.", "The shadow is still on node {0}. Breathe, settle the gems and turn with intent."),
        .retryNow: ("OTRA VEZ, YA", "AGAIN, NOW"),
        .caonaNoGiveUp: ("Caona no se rinde.", "Caona does not give up."),
        .lineLabel: ("LÍNEA", "LINE"),
        .addLineButton: ("+ LÍNEA", "+ LINE"),
        .scoreLine: ("♥ {0}  ·  {1} pts{2}  ·  nivel {3}", "♥ {0}  ·  {1} pts{2}  ·  level {3}"),
        .chainText: ("¡CADENA x{0}!", "CHAIN x{0}!"),
        .levelText: ("NIVEL {0}", "LEVEL {0}"),
        .heartsLostOne: ("-1 corazón", "-1 heart"),
        .heartsLostMany: ("-{0} corazones", "-{0} hearts"),
        .shieldPlus: ("+1 escudo", "+1 shield"),
        .gravityHit: ("¡GOLPE DE GRAVEDAD!{0}", "GRAVITY HIT!{0}"),
        .cemiHit: ("¡CEMÍ! 40 perforante", "CEMÍ! 40 piercing"),
        .sunHit: ("¡LUZ DEL SOL! 25 perforante", "SUNLIGHT! 25 piercing"),
        .crossLightning: ("¡CRUCE! ¡RAYO!", "CROSS! LIGHTNING!"),
        .lightning: ("¡RAYO!", "LIGHTNING!"),
        .fiveInLine: ("¡5 EN LÍNEA!", "5 IN A LINE!"),
        .heartBlast: ("¡CORAZÓN!", "HEART!"),
        .multiplierOnTurn: ("¡{0} al virar!", "{0} on the turn!"),
        .crystalIntact: ("FRAGMENTO", "FRAGMENT"),
        .crystalCracked: ("RAJADO", "CRACKED"),
        .crystalFractured: ("PARTIDO", "SPLIT"),
        .crystalShattering: ("¡SE SUELTA!", "IT'S LETTING GO!"),
        .crystalFree: ("LIBRE", "FREE"),
        .crystalCracksPhrase: ("¡El cristal se raja!", "The crystal is cracking!"),
        .crystalBreakingPhrase: ("¡Se está partiendo!", "It's splitting!"),
        .crystalAlmostPhrase: ("¡Ya casi se suelta!", "Almost free!"),
        .crystalFreePhrase: ("¡LIBRE!", "FREE!"),
        .hintTurn: ("Vira el teléfono: ahí está la jugada", "Turn the phone: that's the move"),
        .rockHint: ("Roca: rómpela con un match pegado", "Rock: break it with a match beside it"),
        .tangledHint: ("Enredada: vira el teléfono", "Tangled: turn the phone"),
        .muddyHint: ("Embarrada: haz match al lado o vira", "Muddy: match beside it or turn"),
        .rootsAndMudFree: ("¡Raíces y lodo sueltos!", "Roots and mud loose!"),
        .rootsFree: ("¡Raíces sueltas!", "Roots loose!"),
        .mudFree: ("¡Lodo suelto!", "Mud loose!"),
        .rockOut: ("¡Roca fuera!", "Rock out!"),
        .mudWarning: ("¡Lodo! Haz match al lado o vira", "Mud! Match beside it or turn"),
        .rootsWarning: ("¡Raíces! Vira el teléfono para soltarlas", "Roots! Turn the phone to shake them loose"),
        .rootsShort: ("¡Raíces!", "Roots!"),
        .culebronCoils: ("El culebrón se enrosca…", "The culebrón coils…"),
        .mucaroDark: ("El múcaro apaga la luz…", "The múcaro turns out the light…"),
        .gravityTurnCW: ("¡VIRA LA GRAVEDAD ↻!", "GRAVITY TURNS ↻!"),
        .gravityTurnCCW: ("¡VIRA LA GRAVEDAD ↺!", "GRAVITY TURNS ↺!"),
        .gravityReturns: ("La gravedad vuelve a su sitio", "Gravity settles back"),
        .turnWindow: ("¡Viraje! Vuelve en {0} s", "Turned! It settles in {0} s"),
        .coilingWarning: ("⚠ Se enrosca… ¡va a virar!", "⚠ It's coiling… it's going to turn!"),
        .incoming: ("¡AHÍ VIENE!", "HERE IT COMES!"),
        .incomingRocks: ("¡AHÍ VIENE! · rocas", "HERE IT COMES! · rocks"),
        .incomingRoots: ("¡AHÍ VIENE! · raíces", "HERE IT COMES! · roots"),
        .crystalTurnIn: ("Cristal · viraje en {0} s", "Crystal · turn in {0} s"),
        .attacksIn: ("Ataca en {0} s{1}", "Attacks in {0} s{1}"),
        .rocksSuffix: (" · rocas", " · rocks"),
        .rootsSuffix: (" · raíces", " · roots"),
    ]
}

/// Elección de idioma guardada. La escena pregunta al arrancar
/// (después del reseteo 0.8.0) y en Ajustes; aquí solo vive la regla.
enum LanguageStore {
    /// Clave de UserDefaults (`GameKeys.language`, mismo valor).
    static let key = "borikenIdioma"

    /// Idioma guardado, o `nil` si nunca se eligió (primera apertura,
    /// tras el reseteo 0.8.0 o tras el borrado de desarrollador) o si
    /// el valor guardado no es «es»/«en».
    static func chosen(defaults: UserDefaults = .standard) -> GameLanguage? {
        guard let raw = defaults.string(forKey: key) else { return nil }
        return GameLanguage(rawValue: raw)
    }

    /// ¿Hay que enseñar el selector de idioma antes del menú?
    static func needsChoice(defaults: UserDefaults = .standard) -> Bool {
        chosen(defaults: defaults) == nil
    }

    /// Guarda la elección (primera apertura y Ajustes usan esto).
    static func save(_ language: GameLanguage,
                     defaults: UserDefaults = .standard) {
        defaults.set(language.rawValue, forKey: key)
    }

    /// Idioma para pintar mientras no hay elección (selector y
    /// splash): español, el idioma de la casa. En cuanto se elige,
    /// manda lo elegido en todas las pantallas.
    static func current(defaults: UserDefaults = .standard) -> GameLanguage {
        chosen(defaults: defaults) ?? .es
    }
}
