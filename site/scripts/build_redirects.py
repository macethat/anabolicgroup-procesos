import csv
import io
import sys

sys.stdout.reconfigure(encoding="utf-8")

LINKS = r"C:\anabolicgroup\wc_links.csv"
SLUGS = r"C:\anabolicgroup\slugs_by_wc.tsv"
OUT = r"C:\anabolicgroup\site\public_html\redirects.php"

slug_by_wc = {}
rows = list(csv.DictReader(open(SLUGS, encoding="utf-8-sig"), delimiter="\t"))
for r in rows:
    if r.get("wc_id"):
        slug_by_wc[str(r["wc_id"]).strip()] = (r["slug"] or "").strip()

pairs = {}
for r in csv.DictReader(open(LINKS, encoding="utf-8")):
    url = (r.get("wc_url") or "").strip()
    wid = str(r.get("wc_id") or "").strip()
    if "/product/" not in url or not wid:
        continue
    new_slug = slug_by_wc.get(wid)
    if not new_slug:
        continue
    path = "/product/" + url.rstrip("/").split("/product/")[-1].strip("/") + "/"
    pairs[path] = "/producto/" + new_slug + "/"

lines = ["<?php", "// Redirecciones 301: WooCommerce -> catalogo nuevo", "return ["]
for old, new in sorted(pairs.items()):
    lines.append(f'    "{old}" => "{new}",')
lines.append("];")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

print("redirecciones:", len(pairs))
for k in ["/product/androlic-25-mg-oximetolona/", "/product/clenbutrex-hcl-0-40-mg/"]:
    print(k, "->", pairs.get(k, "(no está)"))
