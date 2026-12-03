import csv
import io
import os
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
rows = list(csv.DictReader(io.open(os.path.join(BASE, "editadas", "mapeo.csv"), encoding="utf-8-sig")))
idx = list(csv.DictReader(io.open(os.path.join(BASE, "indice.csv"), encoding="utf-8-sig")))

codes = [r["codigo"] for r in rows]
dup = {c: n for c, n in Counter(codes).items() if n > 1}
print("resultados mapeados:", len(rows), "| codigos distintos:", len(set(codes)))
print("repetidos:", dup or "ninguno")

faltan = [r for r in idx if r["codigo"] not in set(codes)]
print("productos sin resultado:", len(faltan))
for r in faltan:
    print("  -", r["codigo"], r["marca"], "|", r["producto"])

print("\narchivos del indice que no estan en disco:")
for r in idx:
    p1 = os.path.join(BASE, r["archivo"])
    p2 = os.path.join(BASE, "listos", r["archivo"])
    if not os.path.exists(p1) and not os.path.exists(p2):
        print("  -", r["codigo"], r["archivo"])

print("\nconfianza:", Counter(r["confianza"] for r in rows))
