import csv
import os
import re
import shutil
import sys
import tarfile

import pymysql
from dotenv import dotenv_values
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

APP = "/home/abgroup/catalogo"
OUT = "/tmp/fotos_export"
TAR = "/tmp/fotos_productos.tar.gz"

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)

env = dotenv_values(f"{APP}/.env")
db = pymysql.connect(host=env["DB_HOST"], user=env["DB_USER"], password=env["DB_PASSWORD"],
                     database=env["DB_NAME"], charset="utf8mb4",
                     cursorclass=pymysql.cursors.DictCursor)
with db.cursor() as cur:
    cur.execute("""
        SELECT p.code, p.name, p.slug, p.image, b.name AS marca
        FROM products p JOIN brands b ON b.id = p.brand_id
        WHERE p.image IS NOT NULL AND p.image <> ''
        ORDER BY b.sort_order, b.name, p.sort_order, p.name
    """)
    rows = cur.fetchall()
db.close()


def safe(text):
    text = str(text)
    text = re.sub(r'[\\/:*?"<>|]', "-", text)
    text = re.sub(r"\s+", " ", text).strip(" .")
    return text[:110]


manifest = []
used = set()
sin_archivo = []

for r in rows:
    src = os.path.join(APP, r["image"].lstrip("/"))
    if not os.path.exists(src):
        sin_archivo.append((r["code"], r["name"]))
        continue
    ext = os.path.splitext(src)[1].lower()
    base = f"{safe(r['marca'])} - {safe(r['name'])}"
    fname = base + ext
    n = 2
    while fname.lower() in used:
        fname = f"{base} ({n}){ext}"
        n += 1
    used.add(fname.lower())

    dst = os.path.join(OUT, fname)
    shutil.copy(src, dst)
    try:
        w, h = Image.open(dst).size
    except Exception:
        w = h = ""
    manifest.append({
        "archivo": fname,
        "codigo": r["code"],
        "marca": r["marca"],
        "producto": r["name"],
        "ruta_actual": r["image"],
        "bytes": os.path.getsize(dst),
        "ancho": w,
        "alto": h,
    })

with open(os.path.join(OUT, "indice.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["archivo", "codigo", "marca", "producto",
                                       "ruta_actual", "bytes", "ancho", "alto"])
    w.writeheader()
    w.writerows(manifest)

with tarfile.open(TAR, "w:gz") as tar:
    tar.add(OUT, arcname="fotos-productos")

print(f"productos con imagen: {len(rows)} | exportados: {len(manifest)} | sin archivo: {len(sin_archivo)}")
for c, n in sin_archivo:
    print("  falta:", c, n)
print("tar:", TAR, os.path.getsize(TAR))
