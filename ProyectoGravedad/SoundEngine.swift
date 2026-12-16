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
    private var gemPlayers: [AVAudioPlayer] = []  // fallback archivo
    private var gemIndex = 0
    // 1.1.0: match/swap ya no dependen de encontrar/cargar un wav ni de
    // que AVAudioPlayer arranque. Se sintetizan en memoria (12 corazón:
    // 440+660 Hz; 1 desliza: ruido suavizado) y suenan por AVAudioEngine.
    private let audioEngine = AVAudioEngine()
    private var engineNodes: [AVAudioPlayerNode] = []
    private var engineIndex = 0
    private var engineReady = false
    private var matchBuffers: [Int: AVAudioPCMBuffer] = [:]
    private var swapBuffer: AVAudioPCMBuffer?

    private init() {
        activateSession()
    }

    /// 1.0.10: .ambient quedaba mudo con el interruptor de silencio.
    /// Un juego usa .playback; mixWithOthers no pelea con su música.
    /// Se reactiva antes de cada efecto por si iOS desactivó la sesión.
    private func activateSession() {
        let session = AVAudioSession.sharedInstance()
        try? session.setCategory(.playback, mode: .default, options: [])
        try? session.setActive(true)
    }

    func play(_ name: String, volume: Float = 0.9) {
        guard enabled else { return }
        activateSession()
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

    private func ensureEngine() -> Bool {
        activateSession()
        if engineNodes.isEmpty {
            let format = AVAudioFormat(standardFormatWithSampleRate: 44_100, channels: 1)!
            for _ in 0..<6 {
                let node = AVAudioPlayerNode()
                audioEngine.attach(node)
                audioEngine.connect(node, to: audioEngine.mainMixerNode, format: format)
                engineNodes.append(node)
            }
            audioEngine.mainMixerNode.outputVolume = 1.0
            audioEngine.prepare()
        }
        if !audioEngine.isRunning {
            do { try audioEngine.start() } catch { engineReady = false; return false }
        }
        engineReady = true
        return true
    }

    private func makeBuffer(seconds: Double, sample: (Double) -> Float) -> AVAudioPCMBuffer? {
        let rate = 44_100.0
        let frames = AVAudioFrameCount(seconds * rate)
        guard let format = AVAudioFormat(standardFormatWithSampleRate: rate, channels: 1),
              let buffer = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: frames),
              let channel = buffer.floatChannelData?[0] else { return nil }
        buffer.frameLength = frames
        for i in 0..<Int(frames) { channel[i] = sample(Double(i) / rate) }
        return buffer
    }

    private func playEngine(_ buffer: AVAudioPCMBuffer) -> Bool {
        guard ensureEngine(), !engineNodes.isEmpty else { return false }
        let node = engineNodes[engineIndex % engineNodes.count]
        engineIndex += 1
        node.stop()
        node.volume = 1.0
        node.scheduleBuffer(buffer, at: nil, options: [], completionHandler: nil)
        node.play()
        return true
    }

    /// 1.1.0 sonido 12 "corazón", sintetizado y audible por motor.
    func playGemPop(chain: Int = 1) {
        guard enabled else { return }
        let level = min(6, max(1, chain))
        if matchBuffers[level] == nil {
            let pitch = 1.0 + Double(level - 1) * 0.07
            matchBuffers[level] = makeBuffer(seconds: 0.5) { t in
                let env = exp(-7.0 * t)
                let v = 0.72 * sin(2 * Double.pi * 440 * pitch * t)
                    + 0.30 * sin(2 * Double.pi * 660 * pitch * t)
                return Float(max(-0.96, min(0.96, v * env)))
            }
        }
        if let buffer = matchBuffers[level], playEngine(buffer) { return }
        playGemPopFile(chain: chain)
    }

    /// 1.1.0 sonido 1 "desliza" al mover gema de lado, por motor.
    func playSwap() {
        guard enabled else { return }
        if swapBuffer == nil {
            var seed: UInt64 = 0xB04_1CE5
            var smooth = 0.0
            swapBuffer = makeBuffer(seconds: 0.35) { t in
                seed = seed &* 6364136223846793005 &+ 1442695040888963407
                let raw = Double(Int64(bitPattern: seed >> 11)) / Double(Int64.max)
                smooth += 0.18 * (raw - smooth)  // ruido suave, no hiss
                let env = sin(Double.pi * min(1, t / 0.35)) * exp(-2.5 * t)
                return Float(max(-0.92, min(0.92, smooth * 2.4 * env)))
            }
        }
        if let buffer = swapBuffer, playEngine(buffer) { return }
        play("swap", volume: 1.0)
    }

    private func playGemPopFile(chain: Int = 1) {
        activateSession()
        if gemPlayers.isEmpty {
            guard let url = Bundle.main.url(forResource: "gem-pop", withExtension: "wav"),
                  let data = try? Data(contentsOf: url) else { return }
            for _ in 0..<6 {
                guard let player = try? AVAudioPlayer(data: data) else { continue }
                player.volume = 1.0
                player.enableRate = true
                player.prepareToPlay()
                gemPlayers.append(player)
            }
        }
        guard !gemPlayers.isEmpty else { return }
        let player = gemPlayers[gemIndex % gemPlayers.count]
        gemIndex += 1
        player.stop()
        player.currentTime = 0
        player.volume = 1.0
        player.rate = min(1.35, 1.0 + Float(max(1, chain) - 1) * 0.07)
        player.prepareToPlay()
        player.play()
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
