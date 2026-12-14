#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
c=(root/"ProyectoGravedad/CombatLogic.swift").read_text()
o=(root/"ProyectoGravedad/GameScene090.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("barra 90 mitad45", "maxCharge = 90" in c and "halfCharge = 45" in c)
check("freeze gasta mitad", "abilityCharge -= SuperBalance.halfCharge" in c)
check("cuatro cielos gasta completa", "abilityCharge -= SuperBalance.maxCharge" in c)
check("una vez por pelea", "usedFreeze = true" in c and "usedFourSkies = true" in c and "!usedFreeze" in c and "!usedFourSkies" in c)
check("freeze con barra llena", "if charge >= halfCharge { return \"freeze\" }" in c)
check("auto-match copia real", "board.findHint(gravity: gravity)" in o )
check("multiplicador 3/6/9", "[(9, 25), (6, 20), (3, 15)]" in c)
check("multiplicador solo si cobra", "if !matched" in c and "reservedCharge" in c)
check("kuku 8 gemas", "maxCharge = 32" in c and "chargePerGem = 4" in c)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
