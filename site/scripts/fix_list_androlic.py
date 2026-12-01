import os
import shutil
import sys

import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

SRC = r"C:\anabolicgroup\upgrade-data\cat-prod-actualizado.xlsx"
BK = r"C:\anabolicgroup\upgrade-data\backups\cat-prod-actualizado-20261130-antes-androlic.xlsx"
os.makedirs(os.path.dirname(BK), exist_ok=True)
if not os.path.exists(BK):
    shutil.copy(SRC, BK)
    print("backup:", BK)

wb = openpyxl.load_workbook(SRC)
ws = wb["Catálogo"]
hecho = False
for r in range(2, 130):
    marca = ws.cell(row=r, column=1).value
    prod = ws.cell(row=r, column=2).value
    if marca and prod and "androlic" in str(prod).lower():
        print("antes:", [ws.cell(row=r, column=c).value for c in range(1, 8)])
        ws.cell(row=r, column=2).value = "Androlic 25 mg - Mesterolona"
        ws.cell(row=r, column=3).value = "Definición + Dureza"
        print("despues:", [ws.cell(row=r, column=c).value for c in range(1, 8)])
        hecho = True
        break
if hecho:
    wb.save(SRC)
else:
    print("no encontrado")
