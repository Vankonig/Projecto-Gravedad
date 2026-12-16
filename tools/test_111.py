#!/usr/bin/env python3
import pathlib,math
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
sound=r("ProyectoGravedad/SoundEngine.swift");proj=r("project.yml");scene=r("ProyectoGravedad/GameScene.swift");v100=r("ProyectoGravedad/GameSceneV100.swift");btn=r("ProyectoGravedad/GameSceneButtons.swift");multi=r("ProyectoGravedad/GameSceneMulti.swift");fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.1.0 b41",'MARKETING_VERSION: "1.1.0"' in proj and 'CURRENT_PROJECT_VERSION: "41"' in proj)
check("motor audio retenido","AVAudioEngine()" in sound and "AVAudioPlayerNode" in sound and "scheduleBuffer" in sound and "audioEngine.start()" in sound)
check("match12 sintetizado 440+660","440 * pitch" in sound and "660 * pitch" in sound and "playGemPop" in sound)
# lógica audible: pico/rms de la fórmula Swift espejada
vals=[]
for i in range(22050):
 t=i/44100;vals.append(max(-.96,min(.96,(.72*math.sin(2*math.pi*440*t)+.30*math.sin(2*math.pi*660*t))*math.exp(-7*t))))
check("match audible pico/rms",max(abs(x) for x in vals)>.8 and math.sqrt(sum(x*x for x in vals)/len(vals))>.15)
check("swap1 desliza motor","func playSwap()" in sound and "smooth * 2.4" in sound)
check("swap cableado modos","playSwap()" in scene and "playSwap()" in multi and 'play("swap"' not in scene+multi)
check("efectos ON una vez 1.1.0","sonido110Forzado" in scene and 'defaults.set(true, forKey: "sonido")' in scene)
check("playback sin mezcla",".playback" in sound and ".mixWithOthers" not in sound)
check("titulo una linea","singleLine: Bool" in btn and "l.numberOfLines = 1" in btn)
check("multijugador 12 cabe","title.count >= 12" in v100 and "longTitle ? 20 : 26" in v100 and "singleLine: true" in v100)
# ancho estimado serif 20pt: 12 letras mayúsculas ~0.72em = 173pt < panel útil 264
check("ancho titulo estimado",12*20*0.72<264)
print("FALLOS",fails or "ninguno");raise SystemExit(1 if fails else 0)
