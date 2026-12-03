import csv
import io
import os
import shutil
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
ED = os.path.join(BASE, "editadas")
DEST = os.path.join(ED, "coregir")
MAPEO = os.path.join(ED, "mapeo.csv")

os.makedirs(DEST, exist_ok=True)

FILES = [
    "Gemini_Generated_Image_e6mdce6mdce6mdce.jpeg",
    "Gemini_Generated_Image_kf22lukf22lukf22.jpeg",
]

movidos = []
for f in FILES:
    src = os.path.join(ED, f)
    if os.path.exists(src):
        shutil.move(src, os.path.join(DEST, f))
        movidos.append(f)
        print("movido:", f)
    else:
        print("no encontrado:", f)

rows = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
for r in rows:
    if r["archivo"] in FILES:
        r["confianza"] = "En revision"
        r["segunda"] = "aislado en coregir"

with io.open(MAPEO, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

restantes = [r for r in rows if r["archivo"] not in FILES]
codes = [r["codigo"] for r in restantes]
dup = {c: n for c, n in Counter(codes).items() if n > 1}
print("\nen editadas:", len([f for f in os.listdir(ED) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]))
print("en coregir:", len(os.listdir(DEST)))
print("asignadas:", len(restantes), "| codigos distintos:", len(set(codes)))
print("duplicados:", dup or "ninguno")
print("confianza:", Counter(r["confianza"] for r in restantes))
