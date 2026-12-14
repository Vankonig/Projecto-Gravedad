import Foundation

// Borikén: El Corazón Roto — 0.8.3 (build 15): textos ES/EN.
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
// el mismo `save`. El reseteo único de la 0.8.0 borró la clave una
// vez; la 0.8.1 NO resetea: el idioma guardado se conserva.
//
// 0.8.1: menú principal limpio y splash de Kukú sin texto escrito.
// Salen 9 claves de la 0.8.0 (193 -> 184): `kukuCall` (el «co-quí»
// del splash es solo audible, nunca escrito), `dailyCard`,
// `dailyLockedSuffix` y las 3 `dailyRule*` (el Desafío Diario es un
// botón normal sin descripción; la regla sigue en la lógica),
// `caonaRole` (sin info de Caona en menús), `menuHint` (fuera
// «Vira el teléfono: la gravedad obedece» del menú principal) y
// `splashStudios` (el logo va pintado en `splash-fondo`).
// `minaRecord` se queda: una línea discreta solo si hay récord. Quedan sin
// uso en escena, a propósito y documentadas: `gameTitle` (el título
// va pintado en el arte de la intro) y `completedNormal/Hard/Chaos`
// (los checks verdes ya dicen completado sin texto).
//
// 0.8.2 (feedback de William, fotos Bestiary/Settings): botón de
// volver sin «‹» del menú viejo (`backToMenu/Map/Title` = solo
// Menú/Menu, Mapa/Map, Título/Title), UN solo borrado (el de
// Desarrollador, doble confirmación) y sin letras de abajo en
// Ajustes. Salen 4 claves (184 -> 180): `deleteProgress`,
// `deleteProgressConfirm`, `deleteProgressNote` (borrado normal
// fuera) y `developerWipeNote` (nota inferior fuera). El botón de
// borrado, ya dentro de la sección Desarrollador desbloqueada,
// dice corto «Borrar todo»/«Delete everything» y armado
// «¿Seguro? Toca otra vez»/«Sure? Tap again»: a 16 pt Georgia-Bold
// caben en la losa de 248 (útil 178 con rombos; estimación en
// `MenuTextWidth082`, tools/test_082.py).
//
// 0.8.3 (feedback de William, foto del mapa Adventure): el volver
// de TODOS los menús secundarios dice Back/Atrás con una clave
// única `.back` (mapa, Ajustes, Bestiario, dificultad, intro de
// nivel, derrota, fin de la Mina y la tecla del teclado
// Desarrollador), y fuera los contadores blancos por animal del
// mapa. Salen 5 claves y entra 1 (180 -> 176): `backToMenu`,
// `backToMap`, `backToTitle` y `titleButton` (cuatro nombres para
// el mismo volver) y `shadowsFreedSegment` (el «0/10» por animal;
// queda solo el contador amarillo global «0/50»). `mapButton`
// («Mapa/Map») se queda SOLO para la pareja de victoria
// Mapa/Rejugar, que es acción, no volver. Las acciones no se
// renombran: Rejugar/Replay, Siguiente nodo, OTRA VEZ, Seguir
// jugando y salir al mapa/título de pausa quedan como están.

// 0.8.7 (feedback de William: victoria limpia). Salen 12 claves
// (176 -> 164): `freed1...5` (línea de liberación del animal),
// `nodeFreedLine` (contador nodo/sombras), `threatBoss` y
// `threatShadow` (amenaza violeta), `allFragments` y
// `fragmentAlready` (la victoria de boss dice solo el dato
// esencial «Fragmento X de 5», clave `fragmentOf`), `noChains`
// (relleno del fin de la Mina: sin cadena no se enseña línea)
// y `shadowsFreedGlobal` (contador X/50: fuera del mapa en la
// 0.8.4 y fuera de la victoria en la 0.8.7, ya no se pinta).
// El dato del animal (`animalInfo*`), su truco y la línea de
// misterio (`mystery*`, intro y pista del Bestiario) se quedan.
//
// 0.8.8 (feedback de William): salen 6 claves (164 -> 158):
// `shadowsOfQuebrantador` («Sombras» a secas en todas partes,
// clave `shadowsTitle`), `shadowStats`/`bossStats` (info de
// velocidad en la previa), `attacksIn` y sufijos de rocas/
// raíces (segundos en el HUD). Sin texto de segundos: el
// anillo visual avisa. Nombres de animales intactos.
//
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
    case gameTitle, pressStart
    case chooseLanguage, languageSpanish, languageEnglish, languageSetting
    // Menú principal y Desafío Diario
    case adventure, freeMode, settings
    case dailyChallenge, minaRecord
    case fragmentsCount, fragmentOf
    // Ajustes y Desarrollador
    case settingsTitle, soundSetting, vibrationSetting, sensitivitySetting
    case yes, no, sensitivityHigh, sensitivityNormal
    case developer, developerLocked, developerWipe, developerWipeConfirm
    case developerUnlockAll, developerFullBars
    case shadowBlack, shadowViolet, hardDuoInfo
    case shadowFusion, chaosFusionInfo
    case shadowDuoName, shadowFusionName
    case atkRocks, atkRoots, atkDarkness, atkMud, atkTurn, atkSteal
    case developerCodeNote
    // Volver de todos los menús secundarios (0.8.3: clave única)
    case back
    // Bestiario
    case animalLockedInfo, sunLine
    case animalInfo1, animalInfo2, animalInfo3, animalInfo4, animalInfo5
    case animalTrick1, animalTrick2, animalTrick3, animalTrick4, animalTrick5
    case animalHint1, animalHint2, animalHint3, animalHint4, animalHint5
    // Dificultades y mapa
    case difficultyNormal, difficultyHard, difficultyChaos
    case shadowsTitle, nodeSegment, bossSuffix
    case chaosUnlockNote, hardUnlockNote, shadowsMystery
    case adventureTitle
    case bossFreed, challengeBoss
    case lockedSegmentMessage, completeShadowsFirst, freePreviousNode
    case dailyLockedMessage, completeNormalFirst, completeHardFirst
    case completedNormal, completedHard, completedChaos
    // Niveles: lugar, animal, misterio, liberación
    case place1, place2, place3, place4, place5
    case enemy1, enemy2, enemy3, enemy4, enemy5
    case mystery1, mystery2, mystery3, mystery4, mystery5
    case startLevel, mapButton
    // Pausa
    case pauseTitle, resume, restartLevel, restart, exitToMap, exitToTitle
    case turnSetting, centerSensor
    // Fin de la Mina Libre
    case minaFell, points, maxChain, newRecord, recordLine
    case playAgain
    // Victoria y derrota
    case victoryTitle, viewInJournal, nextNode, replayNode
    case defeatBossTitle, defeatShadowTitle, defeatBossLine, defeatShadowLine
    case retryNow, caonaNoGiveUp
    // HUD y combate
    case lineLabel, addLineButton, scoreLine, chainText, levelText
    case heartsLostOne, heartsLostMany, heartPlus, kukuSong
    case gravityHit, cemiHit, sunHit, crossLightning, lightning
    case fiveInLine, heartBlast, multiplierOnTurn
    case crystalIntact, crystalCracked, crystalFractured
    case crystalShattering, crystalFree
    case crystalCracksPhrase, crystalBreakingPhrase
    case crystalAlmostPhrase, crystalFreePhrase
    case hintTurn, rockHint, tangledHint, muddyHint, turnPhoneHint
    case rootsAndMudFree, rootsFree, mudFree, rockOut
    case mudWarning, rootsWarning, rootsShort
    case culebronCoils, mucaroDark, gravityTurnCW, gravityTurnCCW
    case gravityReturns, turnWindow, coilingWarning, incoming
    case incomingRocks, incomingRoots, crystalTurnIn
    case journal, journalTitle, storyTitle, journalStoryEmpty
    case story1Title, story1Text, story2Title, story2Text
    case story3Title, story3Text, story4Title, story4Text
    case storyTap, storySkip, storyReplay
    case journalAnimalFrame
    case journalHeroes, journalAnimals, journalGems, journalStory
    case gemRedName, gemBlueName, gemGreenName, gemGoldName
    case gemVioletName, gemCemiName, gemSunName
    case journalCaona, journalCaonaInfo, journalKuku, journalKukuInfo
    case journalQuebrantador, journalQuebrantadorInfo
    case journalSombras, journalSombrasInfo
    case superFreeze, superFourSkies, superHoldHint
    case amuletTitle, amuletHeart, amuletAbility, amuletSlow
    case amuletNone
    case shadowSteal, shadowDarken, shadowRock, shadowTrickWarning
    case gemRedInfo, gemBlueInfo, gemGreenInfo, gemGoldInfo, gemVioletInfo
    case gemCemiInfo, gemSunInfo
    case tutorialSkip, tutorialReplay
    case tutSwap, tutRotate, tutMatchDamage, tutLineWarning, tutPause
    case tutHeartAuto, tutMultiplier, tutCemiSun
    case tutAmulet, tutLives, tutSuperHalf, tutSuperFull, tutKuku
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
        .chooseLanguage: ("Elige tu idioma", "Choose your language"),
        .languageSpanish: ("Español", "Español"),
        .languageEnglish: ("English", "English"),
        .languageSetting: ("Idioma: {0}", "Language: {0}"),
        .adventure: ("AVENTURA", "ADVENTURE"),
        .freeMode: ("MODO LIBRE", "FREE MODE"),
        .settings: ("AJUSTES", "SETTINGS"),
        .dailyChallenge: ("DESAFÍO DIARIO", "DAILY CHALLENGE"),
        .minaRecord: ("Récord de la Mina: {0} pts", "Mine Record: {0} pts"),
        .fragmentsCount: ("Fragmentos  {0} de 5", "Fragments  {0} of 5"),
        .fragmentOf: ("Fragmento {0} de 5", "Fragment {0} of 5"),
        .settingsTitle: ("AJUSTES", "SETTINGS"),
        .soundSetting: ("Sonido: {0}", "Sound: {0}"),
        .vibrationSetting: ("Vibración: {0}", "Vibration: {0}"),
        .sensitivitySetting: ("Sensibilidad: {0}", "Sensitivity: {0}"),
        .yes: ("Sí", "Yes"),
        .no: ("No", "No"),
        .sensitivityHigh: ("Alta", "High"),
        .sensitivityNormal: ("Normal", "Normal"),
        .developer: ("DESARROLLADOR", "DEVELOPER"),
        .developerLocked: ("Desarrollador", "Developer"),
        .developerWipe: ("Borrar todo", "Delete everything"),
        .developerWipeConfirm: ("¿Seguro? Toca otra vez", "Sure? Tap again"),
        .developerCodeNote: ("Teclea el código para abrir la sección Desarrollador.", "Type the code to open the Developer section."),
        .developerUnlockAll: ("Desbloquear todo: {0}", "Unlock everything: {0}"),
        .developerFullBars: ("Barras llenas: {0}", "Full bars: {0}"),
        .shadowDuoName: ("Dúo de Sombras", "Shadow Duo"),
        .shadowFusionName: ("Fusión de Sombras", "Shadow Fusion"),
        .shadowBlack: ("Negra", "Black"),
        .shadowViolet: ("Violeta", "Violet"),
        .hardDuoInfo: ("Hard: dúo negra y violeta en un solo retrato, cada una con su vida y su ataque. El daño va primero a la negra; la violeta prepara el truco.", "Hard: a black and violet duo in a single portrait, each with its own health and attack. Damage hits the black one first; the violet one prepares the trick."),
        .shadowFusion: ("Fusión", "Fusion"),
        .chaosFusionInfo: ("Negra: {0} · Violeta: {1}", "Black: {0} · Violet: {1}"),
        .atkRocks: ("rocas", "rocks"),
        .atkRoots: ("raíces", "roots"),
        .atkDarkness: ("oscuridad", "darkness"),
        .atkMud: ("lodo", "mud"),
        .atkTurn: ("vira la gravedad", "turns gravity"),
        .atkSteal: ("roba carga", "steals charge"),
        .back: ("Atrás", "Back"),
        .animalLockedInfo: ("Libera al animal para verlo.", "Free the animal to see it."),
        .sunLine: ("El sol viejo de la isla limpia la oscuridad.", "The island's old sun cleans the darkness."),
        .animalInfo1: ("Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer.", "A land crab that lives in burrows it digs on the coast and comes out at night to eat."),
        .animalInfo2: ("Araña látigo inofensiva, sin veneno, que vive en cuevas y palpa la oscuridad con sus patas largas.", "A harmless whip spider, with no venom, that lives in caves and feels the darkness with its long legs."),
        .animalInfo3: ("Boa endémica de Puerto Rico que crece hasta casi 2 metros y caza por constricción, sin veneno.", "A boa found only in Puerto Rico that grows to almost 2 meters and hunts by constriction, with no venom."),
        .animalInfo4: ("El único búho endémico de Puerto Rico; caza de noche y su nombre significa «pies desnudos».", "The only owl found only in Puerto Rico; it hunts at night and its name means 'bare feet'."),
        .animalInfo5: ("El único sapo nativo de Puerto Rico, en peligro de extinción, con crestas marcadas sobre los ojos.", "The only toad native to Puerto Rico, endangered, with marked crests over its eyes."),
        .animalTrick1: ("Tira rocas.", "Throws rocks."),
        .animalTrick2: ("Enreda gemas en raíces.", "Tangles gems in roots."),
        .animalTrick3: ("Vira la gravedad y se esconde tras un cristal.", "Turns gravity and hides behind a crystal."),
        .animalTrick4: ("Apaga la luz.", "Turns out the light."),
        .animalTrick5: ("Embarra gemas de lodo.", "Covers gems in mud."),
        .animalHint1: ("Algo se enreda entre las raíces, esperando.", "Something is tangled among the roots, waiting."),
        .animalHint2: ("Algo respira hondo dentro de la cueva.", "Something breathes deep inside the cave."),
        .animalHint3: ("De noche, unos ojos se abren en el árbol hueco.", "At night, eyes open in the hollow tree."),
        .animalHint4: ("Bajo el lodo, algo espera con la boca llena de barro.", "Under the mud, something waits with a mouth full of clay."),
        .animalHint5: ("El corazón late entero. Borikén respira.", "The heart beats whole. Borikén breathes."),
        .difficultyNormal: ("NORMAL", "NORMAL"),
        .difficultyHard: ("HARD", "HARD"),
        .difficultyChaos: ("CAOS", "CHAOS"),
        // 0.8.6/0.8.8: «Sombras» a secas en todas partes (William);
        // los nombres de los 5 animales se quedan como están,
        // solo centrados. El Quebrantador sigue siendo el villano.
        .shadowsTitle: ("Sombras", "Shadows"),
        .nodeSegment: ("Nodo {0} · Tramo {1}", "Node {0} · Stretch {1}"),
        .bossSuffix: (" · Jefe", " · Boss"),
        .chaosUnlockNote: ("Caos se desbloquea al completar este nodo en Hard.", "Chaos unlocks when you complete this node on Hard."),
        .hardUnlockNote: ("Hard se desbloquea al completar este nodo en Normal.", "Hard unlocks when you complete this node on Normal."),
        .shadowsMystery: ("Sombras en la oscuridad.", "Shadows in the darkness."),
        .adventureTitle: ("AVENTURA", "ADVENTURE"),
        .bossFreed: ("Jefe liberado", "Boss freed"),
        .challengeBoss: ("RETAR AL JEFE ›", "CHALLENGE THE BOSS ›"),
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
        .startLevel: ("A LIBERARLO", "SET IT FREE"),
        .mapButton: ("Mapa", "Map"),
        .pauseTitle: ("PAUSA", "PAUSED"),
        .resume: ("Seguir jugando", "Keep playing"),
        .restartLevel: ("Reiniciar el nivel", "Restart the level"),
        .restart: ("Reiniciar", "Restart"),
        .exitToMap: ("Salir al mapa", "Exit to the map"),
        .exitToTitle: ("Salir al título", "Exit to the title"),
        .turnSetting: ("Giro: {0}", "Turn: {0}"),
        .centerSensor: ("Centrar sensor", "Center sensor"),
        .minaFell: ("LA MINA NO AGUANTÓ", "THE MINE GAVE WAY"),
        .points: ("{0} pts", "{0} pts"),
        .maxChain: ("Cadena máxima: x{0}", "Best chain: x{0}"),
        .newRecord: ("¡NUEVO RÉCORD!", "NEW RECORD!"),
        .recordLine: ("Récord: {0} pts", "Record: {0} pts"),
        .playAgain: ("Otra vez", "Play again"),
        .victoryTitle: ("¡Completado!", "Completed!"),
        .viewInJournal: ("Ver en el Diario ›", "See it in the Journal ›"),
        .nextNode: ("Siguiente nodo ›", "Next node ›"),
        .replayNode: ("Rejugar", "Replay"),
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
        .heartPlus: ("+1 corazón", "+1 heart"),
        .kukuSong: ("¡Co-quí!", "Co-quí!"),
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
        .turnPhoneHint: ("Gira el celular", "Turn your phone"),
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
        .turnWindow: ("¡Viraje! La gravedad vuelve…", "Turned! Gravity settles back…"),
        .coilingWarning: ("⚠ Se enrosca… ¡va a virar!", "⚠ It's coiling… it's going to turn!"),
        .incoming: ("¡AHÍ VIENE!", "HERE IT COMES!"),
        .incomingRocks: ("¡AHÍ VIENE! · rocas", "HERE IT COMES! · rocks"),
        .incomingRoots: ("¡AHÍ VIENE! · raíces", "HERE IT COMES! · roots"),
        .crystalTurnIn: ("Cristal · se enrosca…", "Crystal · coiling…"),
        .journal: ("DIARIO", "JOURNAL"),
        .journalTitle: ("DIARIO", "JOURNAL"),
        .journalHeroes: ("Héroes", "Heroes"),
        .journalAnimals: ("Animales", "Animals"),
        .journalGems: ("Gemas", "Gems"),
        .journalStory: ("Historia", "Story"),
        .gemRedName: ("Hematita roja", "Red hematite"),
        .gemBlueName: ("Crisocola azul", "Blue chrysocolla"),
        .gemGreenName: ("Serpentinita verde", "Green serpentinite"),
        .gemGoldName: ("Guanín dorado", "Golden guanín"),
        .gemVioletName: ("Amatista violeta", "Violet amethyst"),
        .gemCemiName: ("Cemí", "Cemí"),
        .gemSunName: ("Piedra del Sol", "Sun Stone"),
        .storyTitle: ("Historia", "Story"),
        .journalStoryEmpty: ("Esta área espera la historia de William.", "This space is waiting for William's story."),
        .story1Title: ("La Isla del Encanto", "The Island of Enchantment"),
        .story1Text: ("Borikén, majestuosa isla en el Caribe, protegida por el coquí y la gran Ceiba en su centro.", "Borikén, a majestic island in the Caribbean, protected by the coquí and the great Ceiba at its center."),
        .story2Title: ("La llegada del Quebrantador", "The Arrival of the Breaker"),
        .story2Text: ("Un día, una figura oscura y llena de maldad corrompió a los animales y hasta a la misma Ceiba.", "One day, a dark figure full of evil corrupted the animals, and even the Ceiba itself."),
        .story3Title: ("La última esperanza", "The Last Hope"),
        .story3Text: ("Caona, taína nativa guiada por Kukú, enviado por la gran Ceiba, baja por el pasadizo secreto bajo sus raíces.", "Caona, a native Taína guided by Kukú, sent by the great Ceiba, descends through the secret passage beneath its roots."),
        .story4Title: ("El gran corazón", "The Great Heart"),
        .story4Text: ("Liberar a los animales y recoger los shards para completar el gran corazón de la isla, contra el reloj. Caona y Kukú son la última esperanza.", "Free the animals and gather the shards to complete the island's great heart, against the clock. Caona and Kukú are the last hope."),
        .storyTap: ("Toca para seguir", "Tap to continue"),
        .storySkip: ("Saltar", "Skip"),
        .storyReplay: ("Ver otra vez", "Watch again"),
        .journalAnimalFrame: ("Su marco lleva el emblema de su poder. En Hard su vida es ×2 y en Caos ×3.", "Its frame carries its power emblem. On Hard its health is ×2 and on Chaos ×3."),
        .journalCaona: ("Caona", "Caona"),
        .journalCaonaInfo: ("Libera a los animales poseídos. Su marco de ceiba lleva heliconia y el anillo de carga va fuera: a mitad y azul, toca su retrato para El Tiempo Quieto; lleno y violeta, mantén para Cuatro Cielos. Solo 1 amuleto por pelea, sellado al empezar.", "She frees the possessed animals. Her ceiba frame carries a heliconia and the charge ring sits outside it: at half and blue, tap her portrait for The Still Time; full and violet, hold for Four Skies. Only 1 amulet per fight, sealed at the start."),
        .journalKuku: ("Kukú", "Kukú"),
        .journalKukuInfo: ("Acompaña y guía a Caona. Dice «co-quí». Su marco de ceiba lleva un coquí y el anillo va fuera: con 8 gemas verdes o azules se llena y vuela solo por la fila más llena; las gemas rompen como match.", "He keeps Caona company and guides her. He says 'co-quí'. His ceiba frame carries a coquí and the ring sits outside it: 8 green or blue gems fill it and he flies across the fullest row on his own; its gems break like a match."),
        .journalQuebrantador: ("El Quebrantador", "El Quebrantador"),
        .journalQuebrantadorInfo: ("Partió el corazón de la isla para beberse su luz. Sus cristales y garras tienen a los animales poseídos. Sus Sombras vienen solas en Normal, en dúo en Hard y fundidas en Caos, sin halos violetas: el marco va en su retrato.", "He broke the island's heart to drink its light. His crystals and claws hold the animals possessed. His Shadows come alone on Normal, as a duo on Hard and fused on Chaos, with no violet halos: the frame is painted into their portrait."),
        .journalSombras: ("Sombras", "Shadows"),
        .journalSombrasInfo: ("No se les mata: se les libera. En Normal viene la negra sola. En Hard, el Dúo de Sombras comparte un solo retrato, cada una con su barra y su semicírculo de reloj; el daño va primero a la negra. En Caos, la Fusión de Sombras ataca dos veces por tramo y su reloj es un solo anillo de un color. Sin bordes ni halos violetas.", "They are not killed: they are freed. On Normal the black one comes alone. On Hard, the Shadow Duo shares a single portrait, each with its own bar and clock semicircle; damage hits the black one first. On Chaos, the Shadow Fusion attacks twice per stretch and its clock is a single one-color ring. No violet borders or halos."),
        .superFreeze: ("¡EL TIEMPO QUIETO!", "THE STILL TIME!"),
        .superFourSkies: ("¡CUATRO CIELOS!", "FOUR SKIES!"),
        .superHoldHint: ("Mantén: Cuatro Cielos", "Hold: Four Skies"),
        .amuletTitle: ("Amuleto: solo 1 por pelea", "Amulet: only 1 per fight"),
        .amuletHeart: ("+1 corazón", "+1 heart"),
        .amuletAbility: ("Anillo +25%", "Ring +25%"),
        .amuletSlow: ("Líneas ×1.12", "Lines ×1.12"),
        .amuletNone: ("Sin amuleto · solo 1 por pelea", "No amulet · only 1 per fight"),
        .shadowSteal: ("¡Roba carga de la barra!", "It steals bar charge!"),
        .shadowDarken: ("¡La sombra oscurece una fila!", "The shadow darkens a row!"),
        .shadowRock: ("¡La sombra deja una roca!", "The shadow drops a rock!"),
        .shadowTrickWarning: ("La sombra prepara un truco…", "The shadow is preparing a trick…"),
        .gemRedInfo: ("Roja: pega 5.", "Red: hits for 5."),
        .gemBlueInfo: ("Azul: pega 3, llena la barra de habilidades y a Kukú.", "Blue: hits for 3 and fills the ability bar and Kukú."),
        .gemGreenInfo: ("Verde: match de 4+ da 1 corazón (con la vida llena pega 3); match de 3 pega 3. Llena a Kukú.", "Green: a match of 4+ gives 1 heart (at full health it hits for 3); a match of 3 hits for 3. It fills Kukú."),
        .gemGoldInfo: ("Dorada: pega 3 y carga el Corazón. Con 10 cargas se dispara solo.", "Gold: hits for 3 and charges the Heart. At 10 charges it fires on its own."),
        .gemVioletInfo: ("Violeta: pega 3 y carga el multiplicador de gravedad.", "Violet: hits for 3 and charges the gravity multiplier."),
        .gemCemiInfo: ("Cemí: 40 perforante, rompe rocas, suelta raíces, +2 Corazón. Sin brillo añadido: se queda en el tablero hasta cobrarla o salir expulsada; puede estar junto al Sol.", "Cemí: 40 piercing, breaks rocks, loosens roots, +2 Heart. No added glow: it stays on the board until collected or pushed out; it can sit beside the Sun."),
        .gemSunInfo: ("Piedra del Sol: limpia lodo y oscuridad, 25 perforante, +1 corazón (con la vida llena, carga el anillo). Sin brillo añadido: se queda hasta cobrarla o salir expulsada; puede estar junto a la Cemí.", "Sun Stone: clears mud and darkness, 25 piercing, +1 heart (at full health, it charges the ring). No added glow: it stays until collected or pushed out; it can sit beside the Cemí."),
        .tutorialSkip: ("Omitir ›", "Skip ›"),
        .tutorialReplay: ("Tutorial: repetir", "Tutorial: replay"),
        .tutSwap: ("Desliza una gema de lado, perpendicular a la gravedad.", "Swipe a gem sideways, perpendicular to gravity."),
        .tutRotate: ("Vira el celular: la gravedad cambia y las gemas caen.", "Turn your phone: gravity changes and gems fall."),
        .tutMatchDamage: ("Todo match pega solo. Las cadenas pegan más.", "Every match hits on its own. Chains hit harder."),
        .tutLineWarning: ("El borde dorado avisa: viene una línea nueva.", "The golden edge warns you: a new line is coming."),
        .tutPause: ("La tableta de pausa detiene la pelea.", "The pause tablet stops the fight."),
        .tutHeartAuto: ("El Corazón se dispara solo con 10 cargas doradas.", "The Heart fires on its own at 10 gold charges."),
        .tutMultiplier: ("El multiplicador se gasta solo en el Golpe de Gravedad.", "The multiplier spends itself on the Gravity Hit."),
        .tutCemiSun: ("Cemí y Sol pueden estar juntos y se quedan hasta cobrarlos o salir expulsados.", "Cemí and Sun can appear together and stay until collected or pushed out."),
        .tutAmulet: ("Escoge solo un amuleto por pelea antes de pelear; no se puede cambiar durante la pelea. Se desbloquean liberando animales.", "Choose only one amulet per fight before fighting; it cannot be changed during the fight. They unlock by freeing animals."),
        .tutLives: ("5 corazones. Cada gema que sale quita 1, máximo 2 por línea.", "5 hearts. Every gem pushed out takes 1, at most 2 per line."),
        .tutSuperHalf: ("Anillo a mitad y brillo azul: toca a Caona, El Tiempo Quieto.", "Ring at half with a blue glow: tap Caona, The Still Time."),
        .tutSuperFull: ("Anillo lleno y brillo violeta: mantén a Caona, Cuatro Cielos.", "Ring full with a violet glow: hold Caona, Four Skies."),
        .tutKuku: ("Kukú se llena con verdes y azules y vuela solo por una fila: «co-quí».", "Kukú fills with greens and blues and flies across a row on his own: 'co-quí'."),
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
