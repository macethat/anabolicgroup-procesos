import csv
import os
import shutil
import sys

import pymysql
from dotenv import dotenv_values

sys.stdout.reconfigure(encoding="utf-8")

APP = "/home/abgroup/catalogo"
SRC = "/tmp/subida"
PUB = "/home/abgroup/web/test.anabolicgroup.com/public_html/static/img"
IMG = os.path.join(APP, "static/img")
IDX = os.path.join(SRC, "indice_subida.csv")

env = dotenv_values(f"{APP}/.env")
db = pymysql.connect(host=env["DB_HOST"], user=env["DB_USER"], password=env["DB_PASSWORD"],
                     database=env["DB_NAME"], charset="utf8mb4",
                     cursorclass=pymysql.cursors.DictCursor, autocommit=True)

rows = list(csv.DictReader(open(IDX, encoding="utf-8-sig")))
ok, faltan = 0, []
with db.cursor() as cur:
    for r in rows:
        cur.execute("SELECT id, slug, image, name FROM products WHERE code=%s", (r["codigo"],))
        p = cur.fetchone()
        if not p:
            faltan.append((r["codigo"], "no existe en la base"))
            continue
        src = os.path.join(SRC, r["archivo"])
        if not os.path.exists(src):
            faltan.append((r["codigo"], "archivo no encontrado"))
            continue
        nombre = f"{p['slug']}-v2.webp"
        for d in (IMG, PUB):
            shutil.copy(src, os.path.join(d, nombre))
        cur.execute("UPDATE products SET image=%s WHERE id=%s", (f"/static/img/{nombre}", p["id"]))
        ok += 1

print(f"actualizados: {ok} de {len(rows)}")
for c, w in faltan:
    print("  problema:", c, w)
with db.cursor() as cur:
    cur.execute("SELECT COUNT(*) n, SUM(image LIKE '%-v2.webp') v2 FROM products")
    r = cur.fetchone()
    print("productos:", r["n"], "| con imagen v2:", r["v2"])
db.close()
