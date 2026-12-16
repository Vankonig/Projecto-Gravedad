#!/usr/bin/env python3
import pathlib,wave,struct,math,base64,hashlib
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
sound=r("ProyectoGravedad/SoundEngine.swift");proj=r("project.yml");fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.10 b40",'MARKETING_VERSION: "1.0.10"' in proj and 'CURRENT_PROJECT_VERSION: "40"' in proj)
check("playback no ambient",".playback" in sound  and ".mixWithOthers" in sound)
check("reactiva sesion",sound.count("activateSession()")>=3)
check("pool gemas retenido","gemPlayers" in sound and "0..<6" in sound and "player.play()" in sound)
w=wave.open(str(root/"ProyectoGravedad/Sounds/gem-pop.wav"));d=w.readframes(w.getnframes());v=struct.unpack('<'+'h'*(len(d)//2),d)
rms=math.sqrt(sum(x*x for x in v)/len(v))/32768
check("wav audible",w.getframerate()==44100 and max(abs(x) for x in v)/32768>0.9 and rms>0.15)
b64=r("AssetsBase64/gem-pop.wav.b64").splitlines();decoded=base64.b64decode(''.join(b64[1:]))
check("asset b64 = wav",hashlib.sha256(decoded).hexdigest()==hashlib.sha256((root/"ProyectoGravedad/Sounds/gem-pop.wav").read_bytes()).hexdigest())
check("chunk-000 solo ruta",r("assets-b64/gem-pop.wav/chunk-000").strip()==b64[0].strip() and len(r("assets-b64/gem-pop.wav/chunk-000").splitlines())==1)
w2=wave.open(str(root/"ProyectoGravedad/Sounds/swap.wav"));d2=w2.readframes(w2.getnframes());v2=struct.unpack('<'+'h'*(len(d2)//2),d2)
check("swap desliza audible",max(abs(x) for x in v2)/32768>0.85)
print("FALLOS",fails or "ninguno");raise SystemExit(1 if fails else 0)
