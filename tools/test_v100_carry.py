#!/usr/bin/env python3
"""b30: Los100/BossRush estado corrido entre enemigos (audita Swift)."""
import pathlib, sys
root = pathlib.Path(__file__).parent.parent
s = (root/"ProyectoGravedad/GameSceneV100.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("snapshot existe", "var v100Carry" in s)
check("restaura tras beginCombat", s.index("beginCombat()") < s.index("c.playerHP = carry.hp"))
for f in ["c.playerMaxHP = carry.maxHP","c.abilityCharge = carry.ability",
          "c.kukuCharge = carry.kuku","c.heartCharge = carry.heart",
          "c.gravityCharge = carry.gravity","c.usedFreeze = carry.usedFreeze",
          "c.usedFourSkies = carry.usedFourSkies"]:
    check(f, f in s)
check("solo los100/bossrush restaura", 'v100Mode == "los100" || v100Mode == "bossrush"' in s)
check("los100 ya no cero barras", "combat?.abilityCharge = 0" not in s and "combat?.kukuCharge = 0" not in s)
check("guarda al ganar", "v100Carry = (c.playerHP" in s)
check("corrida nueva fresca", s.count("v100Carry = nil") >= 2)
check("+1 corazon los100 sigue", "c.playerHP = min(c.playerMaxHP + 1, c.playerHP + 1)" in s)
print("FALLOS:", fails or "ninguno"); sys.exit(1 if fails else 0)
