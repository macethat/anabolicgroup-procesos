import csv
import io
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
ED = os.path.join(BASE, "editadas")
OUT = os.path.join(BASE, "subida")
CANVAS = (1060, 1080)

os.makedirs(OUT, exist_ok=True)

rows = [r for r in csv.DictReader(io.open(os.path.join(ED, "mapeo.csv"), encoding="utf-8-sig"))
        if r["confianza"] not in ("En revision", "Descartada")]

salida = []
for r in rows:
    src = os.path.join(ED, r["archivo"])
    if not os.path.exists(src):
        print("FALTA:", r["archivo"])
        continue
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # color de fondo desde las esquinas
    px = [im.getpixel((2, 2)), im.getpixel((w - 3, 2)), im.getpixel((2, h - 3)), im.getpixel((w - 3, h - 3))]
    bg = tuple(sum(c[i] for c in px) // len(px) for i in range(3))

    escala = min(CANVAS[0] / w, CANVAS[1] / h)
    nw, nh = max(1, round(w * escala)), max(1, round(h * escala))
    im = im.resize((nw, nh), Image.LANCZOS)

    canvas = Image.new("RGB", CANVAS, bg)
    canvas.paste(im, ((CANVAS[0] - nw) // 2, (CANVAS[1] - nh) // 2))

    nombre = f"{r['codigo']}.webp"
    canvas.save(os.path.join(OUT, nombre), "WEBP", quality=88, method=6)
    salida.append({"codigo": r["codigo"], "archivo": nombre,
                   "producto": r["producto"], "marca": r["marca"]})

with io.open(os.path.join(OUT, "indice_subida.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=["codigo", "archivo", "producto", "marca"])
    wr.writeheader()
    wr.writerows(salida)

total = sum(os.path.getsize(os.path.join(OUT, s["archivo"])) for s in salida)
print(f"procesadas {len(salida)} | peso {total/1024/1024:.1f} MB")
print("muestra:", sorted(os.listdir(OUT))[:4])
