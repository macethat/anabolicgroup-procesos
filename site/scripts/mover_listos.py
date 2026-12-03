import csv
import io
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
DEST = os.path.join(BASE, "listos")
MAPEO = os.path.join(BASE, "editadas", "mapeo.csv")
IDX = os.path.join(BASE, "indice.csv")

os.makedirs(DEST, exist_ok=True)

mapeo = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
indice = {r["codigo"]: r["archivo"] for r in csv.DictReader(io.open(IDX, encoding="utf-8-sig"))}

movidos, faltan = [], []
for m in mapeo:
    codigo = m["codigo"]
    origen_nombre = indice.get(codigo)
    if not origen_nombre:
        faltan.append((codigo, "sin fila en indice"))
        continue
    origen = os.path.join(BASE, origen_nombre)
    if not os.path.exists(origen):
        faltan.append((codigo, f"no existe {origen_nombre}"))
        continue
    destino = os.path.join(DEST, origen_nombre)
    shutil.move(origen, destino)
    movidos.append(origen_nombre)

print(f"movidos: {len(movidos)}")
for n in movidos:
    print("  ", n)
if faltan:
    print("problemas:")
    for c, w in faltan:
        print("  ", c, w)

restantes = [f for f in os.listdir(BASE)
             if os.path.isfile(os.path.join(BASE, f))
             and f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
print(f"\nen la carpeta raiz quedan {len(restantes)} imagenes")
