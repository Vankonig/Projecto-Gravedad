import AVFoundation
import Foundation

// Borikén — sonidos cortos sintetizados por nosotros,
// sin música ni samples de nadie. Reproductor mínimo: cada efecto crea su
// AVAudioPlayer y se limpia solo; en un prototipo eso es más robusto que
// un pool con estados que se pueden quedar pegados.

final class SoundEngine {
    static let shared = SoundEngine()

    var enabled = true          // efectos
    var musicEnabled = true     // música y ambiente (1.0.1)
    private var active: [AVAudioPlayer] = []
    private var ambience: AVAudioPlayer?
    private var music: AVAudioPlayer?
    private var musicName = ""
    private var dataCache: [String: Data] = [:]   // 0.3.0: el wav se lee del disco una vez

    private init() {
        // .ambient: respeta el interruptor de silencio y no pelea con
        // la música que William tenga puesta.
        try? AVAudioSession.sharedInstance().setCategory(.ambient, mode: .default)
        try? AVAudioSession.sharedInstance().setActive(true)
    }

    func play(_ name: String, volume: Float = 0.9) {
        guard enabled else { return }
        active.removeAll { !$0.isPlaying }
        // Crear el player desde archivo en cada match era lectura de
        // disco en el peor momento; desde Data en memoria, no.
        if dataCache[name] == nil {
            guard let url = Bundle.main.url(forResource: name, withExtension: "wav"),
                  let data = try? Data(contentsOf: url) else { return }
            dataCache[name] = data
        }
        guard let data = dataCache[name],
              let player = try? AVAudioPlayer(data: data) else { return }
        player.volume = volume
        player.prepareToPlay()
        player.play()
        active.append(player)
    }

    /// 1.0.9 (William): sonido 12 "corazón" ES el sonido de
    /// gemas rompiendo. Antes sonaba junto al match viejo al
    /// mismo volumen y quedaba tapado/no se distinguía. Ahora va
    /// solo, a volumen completo y sube un poco con la cadena.
    func playGemPop(chain: Int = 1) {
        guard enabled else { return }
        active.removeAll { !$0.isPlaying }
        if dataCache["gem-pop"] == nil {
            guard let url = Bundle.main.url(forResource: "gem-pop", withExtension: "wav"),
                  let data = try? Data(contentsOf: url) else { return }
            dataCache["gem-pop"] = data
        }
        guard let data = dataCache["gem-pop"],
              let player = try? AVAudioPlayer(data: data) else { return }
        player.volume = 1.0
        player.enableRate = true
        player.rate = min(1.35, 1.0 + Float(max(1, chain) - 1) * 0.07)
        player.prepareToPlay()
        player.play()
        active.append(player)
    }

    /// Ambiente de monte en bucle, bajito. OPCIONAL de verdad: si
    /// ambience.wav no está en el bundle, silencio y ya — ningún error,
    /// ningún reintento por frame.
    func startAmbience() {
        guard musicEnabled, ambience == nil,
              let url = Bundle.main.url(forResource: "ambience", withExtension: "wav"),
              let player = try? AVAudioPlayer(contentsOf: url) else { return }
        player.numberOfLoops = -1
        player.volume = 0.55   // pico del wav 0.62: se oye el monte sin tapar efectos
        player.prepareToPlay()
        player.play()
        ambience = player
    }

    func stopAmbience() {
        ambience?.stop()
        ambience = nil
    }

    /// 0.9.2 Parte 3: música original por tramo, en bucle discreto.
    /// Respeta el sonido apagado (guard enabled; al apagar en
    /// Ajustes/pausa la escena llama stopMusic).
    func startMusic(_ name: String) {
        guard Parte090.musicEnabled, musicEnabled else { return }
        if musicName == name, music?.isPlaying == true { return }
        stopMusic()
        guard let url = Bundle.main.url(forResource: name, withExtension: "wav"),
              let player = try? AVAudioPlayer(contentsOf: url) else { return }
        player.numberOfLoops = -1
        player.volume = 0.42
        player.enableRate = true
        player.prepareToPlay()
        player.play()
        music = player
        musicName = name
    }

    /// Aprieta cuando al boss le queda menos de 1/4 de vida.
    func setMusicIntense(_ intense: Bool) {
        guard Parte090.musicEnabled else { return }
        music?.volume = intense ? 0.58 : 0.42
        music?.rate = intense ? 1.12 : 1.0
    }

    func stopMusic() {
        music?.stop()
        music = nil
        musicName = ""
    }
}
