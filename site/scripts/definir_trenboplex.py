import csv
import io
import os
import shutil
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
ED = os.path.join(BASE, "editadas")
CORR = os.path.join(ED, "corregir")
MAPEO = os.path.join(ED, "mapeo.csv")

BUENA = "Gemini_Generated_Image_kf22lukf22lukf22.jpeg"
OTRA = "Gemini_Generated_Image_e6mdce6mdce6mdce.jpeg"

src = os.path.join(CORR, BUENA)
dst = os.path.join(ED, BUENA)
if os.path.exists(src):
    shutil.move(src, dst)
    print("devuelta a editadas:", BUENA)

rows = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
for r in rows:
    if r["archivo"] == BUENA:
        r["codigo"] = "XTL-DEF-033"
        r["marca"] = "XTLABS"
        r["producto"] = "Trenboplex Acetato 100 mg"
        r["confianza"] = "Manual"
        r["segunda"] = "version elegida por el usuario"
    if r["archivo"] == OTRA:
        r["confianza"] = "Descartada"
        r["segunda"] = "version alternativa en corregir"

with io.open(MAPEO, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

activas = [r for r in rows if r["confianza"] != "En revision" and r["confianza"] != "Descartada"]
codes = [r["codigo"] for r in activas]
idx = list(csv.DictReader(io.open(os.path.join(BASE, "indice.csv"), encoding="utf-8-sig")))
faltan = [r for r in idx if r["codigo"] not in set(codes)]

print("asignadas:", len(activas), "| codigos distintos:", len(set(codes)))
print("duplicados:", {c: n for c, n in Counter(codes).items() if n > 1} or "ninguno")
print("sin imagen:", len(faltan))
for r in faltan:
    print("  -", r["codigo"], r["marca"], "|", r["producto"])
print("en editadas:", len([f for f in os.listdir(ED) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]))
print("en corregir:", os.listdir(CORR))
