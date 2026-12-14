#!/usr/bin/env python3
"""0.9.7 historia: 4 fotos finales de William (concepts/historia/)
como historia-1..4.jpg + recortes Diario de Caona/Kukú/
Quebrantador/Sombras DESDE esas mismas fotos, para que los
personajes sean físicamente iguales a la historia."""
import base64, hashlib, io, json, pathlib
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parent.parent
XC=ROOT/"ProyectoGravedad/Assets.xcassets"; B64=ROOT/"AssetsBase64"; CH=ROOT/"assets-b64"
def install(data,target,name):
    dest=ROOT/target; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
    b=base64.b64encode(data).decode()
    (B64/f"{name}.b64").write_text(target+"\n"+"\n".join(b[i:i+76] for i in range(0,len(b),76))+"\n")
    out=CH/name; out.mkdir(parents=True,exist_ok=True)
    for old in out.glob("chunk-*"): old.unlink()
    (out/"chunk-000").write_text(target+"\n")
    pieces=[b[i:i+120000] for i in range(0,len(b),120000)]
    for i,p in enumerate(pieces,1): (out/f"chunk-{i:03d}").write_text(p+"\n")
    joined="".join((out/f"chunk-{i:03d}").read_text().strip() for i in range(1,len(pieces)+1))
    assert hashlib.sha256(base64.b64decode(joined)).hexdigest()==hashlib.sha256(data).hexdigest()
    print(name,len(data),"chunks",len(pieces))
def imageset(name,ext,data):
    d=XC/f"{name}.imageset"; d.mkdir(parents=True,exist_ok=True)
    (d/"Contents.json").write_text(json.dumps({"images":[{"filename":f"{name}.{ext}","idiom":"universal","scale":"1x"}],"info":{"author":"xcode","version":1}},indent=2)+"\n")
    install(data,f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{name}.{ext}",f"{name}.{ext}")
STORY=[("historia-1","1-la-isla-del-encanto.webp"),("historia-2","2-la-llegada-del-quebrantador.webp"),("historia-3","3-la-ultima-esperanza.webp"),("historia-4","4-el-gran-corazon.webp")]
for name,src in STORY:
    im=Image.open(ROOT/"concepts/historia"/src).convert("RGB")
    im.thumbnail((720,1280),Image.LANCZOS)
    buf=io.BytesIO(); im.save(buf,format="JPEG",quality=82,optimize=True)
    imageset(name,"jpg",buf.getvalue())
# Recortes desde las fotos finales (fracciones medidas)
CROPS=[("diario-caona","3-la-ultima-esperanza.webp",(0.16,0.36,0.58,0.60)),
("diario-kuku","3-la-ultima-esperanza.webp",(0.10,0.45,0.36,0.60)),
("diario-quebrantador","2-la-llegada-del-quebrantador.webp",(0.36,0.02,0.96,0.42)),
("diario-sombras","2-la-llegada-del-quebrantador.webp",(0.28,0.52,0.74,0.74))]
for name,src,(x0,y0,x1,y1) in CROPS:
    im=Image.open(ROOT/"concepts/historia"/src).convert("RGB")
    w,h=im.size; crop=im.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1)))
    lado=min(crop.size); cx,cy=crop.size[0]//2,crop.size[1]//2
    crop=crop.crop((cx-lado//2,cy-lado//2,cx+lado//2,cy+lado//2)).resize((512,512),Image.LANCZOS)
    buf=io.BytesIO(); crop.save(buf,format="PNG",optimize=True)
    imageset(name,"png",buf.getvalue())
