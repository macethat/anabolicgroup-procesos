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

FILE = "Gemini_Generated_Image_wxw0fpwxw0fpwxw0.jpeg"

src = os.path.join(CORR, FILE)
dst = os.path.join(ED, FILE)
if os.path.exists(src):
    shutil.move(src, dst)
    print("movida a editadas:", FILE)

rows = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
if not any(r["archivo"] == FILE for r in rows):
    rows.append({
        "archivo": FILE,
        "codigo": "LAN-DEF-022",
        "marca": "LANDERLAN",
        "producto": "Trembolona Acetato 100 mg",
        "score": "",
        "clave": "",
        "nombre": "",
        "dosis": "",
        "imagen": "",
        "margen": "",
        "confianza": "Manual",
        "segunda": "verificada a ojo (Landergold 100 mg/ml, frasco 10 ml)",
        "ocr": "TREMBOLONA ACETATO | 100mg/mL LANDERLAN | Frasco x 10 mL (Multidosis) | Gold Premium Series",
    })
else:
    for r in rows:
        if r["archivo"] == FILE:
            r["codigo"] = "LAN-DEF-022"
            r["marca"] = "LANDERLAN"
            r["producto"] = "Trembolona Acetato 100 mg"
            r["confianza"] = "Manual"

with io.open(MAPEO, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

activas = [r for r in rows if r["confianza"] not in ("En revision", "Descartada")]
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
