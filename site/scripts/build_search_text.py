import re
import sys

import pymysql
from dotenv import dotenv_values

sys.stdout.reconfigure(encoding="utf-8")

env = dotenv_values("/home/abgroup/catalogo/.env")
db = pymysql.connect(host=env["DB_HOST"], user=env["DB_USER"], password=env["DB_PASSWORD"],
                     database=env["DB_NAME"], charset="utf8mb4",
                     cursorclass=pymysql.cursors.DictCursor, autocommit=True)

COMPUESTOS = {
    "trembolona": ["trembolona", "trenbolona", "trembo", "trenbo", "treno", "tritrenbolona", "tren"],
    "testosterona": ["testosterona", "testo", "sustanon", "sustaplex", "durateston", "testenat",
                     "testoland", "testoplex", "testomix", "cyoprime", "cypoprime", "enaprime", "proprime"],
    "nandrolona": ["nandrolona", "deca", "npp", "nandroplex"],
    "boldenona": ["boldenona", "boldeprime", "boldeplex", "boldaplex", "equipoise", "undecilenato"],
    "oxandrolona": ["oxandrolona", "oxanprime", "oxandroland", "oxandroplex", "anavar"],
    "estanozolol": ["estanozolol", "stanozolol", "stano", "stanoplex", "stanoprime", "winstrol"],
    "oximetalona": ["oximetalona", "oxymetholone", "oxymeprime", "oxyplex", "anadrol"],
    "metandienona": ["metandienona", "metandrostenolona", "metaprime", "methandroplex", "dianabol"],
    "mesterolona": ["mesterolona", "proviron", "proviprime", "provix", "androlic"],
    "drostanolona": ["drostanolona", "drosto", "drostoprime", "masteron", "masterolona",
                     "mastaplex", "masteplex", "drostenoland"],
    "turinabol": ["turinabol", "turinaplex"],
    "metenolona": ["metenolona", "primobolan", "primoplex", "primoboland"],
    "clenbuterol": ["clenbuterol", "clembuterol", "clen", "clem", "klen", "klenprime", "clembutrex"],
    "hcg": ["hcg", "gonadotropina", "gonadotrofina", "corionica", "hormoprime"],
    "t3": ["liotironina", "lioprime"],
    "anastrozol": ["anastrozol", "anastrozole", "anastroprime", "arimidex", "arimidext"],
    "tamoxifeno": ["tamoxifeno", "tamoprime", "nolvadex"],
    "clomifeno": ["clomifeno", "cloprime", "clomixt", "clomid"],
    "somatropina": ["somatropina", "somatropin", "gentropin", "hutrope", "landertropin", "hgh"],
    "igf": ["igf", "lr3"],
    "semaglutida": ["semaglutida", "semaglutide"],
    "tirzepatida": ["tirzepatida", "tirzepatide", "mounjaro"],
    "retatrutida": ["retatrutida", "retatrutide"],
    "bpc157": ["bpc"],
    "tb500": ["tb500", "timosina"],
    "ghk": ["ghk"],
    "nad": ["nad"],
    "motsc": ["mots"],
    "aod": ["aod"],
    "ipamorelina": ["ipamorelina", "ipamorelin"],
    "cjc1295": ["cjc"],
    "tesamorelina": ["tesamorelina", "tesamorelin"],
    "glow": ["glow"],
    "cardarina": ["cardarine", "cardarina"],
    "ligandrol": ["ligandrol"],
    "ostarina": ["ostarine"],
    "ibutamoren": ["ibutamoren"],
}

ALIAS = {
    "trembolona": ["trembolona", "trenbolona", "trembo", "tritrenbolona", "tri tren"],
    "testosterona": ["testosterona", "testo", "sustanon", "durateston"],
    "nandrolona": ["nandrolona", "deca", "npp", "fenilpropionato", "decanoato"],
    "boldenona": ["boldenona", "equipoise", "undecilenato"],
    "oxandrolona": ["oxandrolona", "anavar", "oxa"],
    "estanozolol": ["estanozolol", "stanozolol", "winstrol"],
    "oximetalona": ["oximetalona", "oxymetholone", "anadrol"],
    "metandienona": ["metandienona", "dianabol"],
    "mesterolona": ["mesterolona", "proviron"],
    "drostanolona": ["drostanolona", "masteron"],
    "turinabol": ["turinabol"],
    "metenolona": ["metenolona", "primobolan"],
    "clenbuterol": ["clenbuterol", "clen"],
    "hcg": ["hcg", "gonadotropina", "corionica"],
    "t3": ["liotironina", "t3"],
    "anastrozol": ["anastrozol", "arimidex"],
    "tamoxifeno": ["tamoxifeno", "nolvadex"],
    "clomifeno": ["clomifeno", "clomid"],
    "somatropina": ["somatropina", "hgh", "gh"],
    "igf": ["igf", "igf-1"],
    "semaglutida": ["semaglutida", "glp"],
    "tirzepatida": ["tirzepatida", "mounjaro"],
    "retatrutida": ["retatrutida"],
    "bpc157": ["bpc", "bpc-157"],
    "tb500": ["tb500", "tb-500"],
    "ghk": ["ghk", "ghk-cu"],
    "nad": ["nad"],
    "motsc": ["mots", "mots-c"],
    "aod": ["aod", "aod9604"],
    "ipamorelina": ["ipamorelina"],
    "cjc1295": ["cjc", "cjc1295"],
    "tesamorelina": ["tesamorelina"],
    "glow": ["glow"],
    "cardarina": ["cardarine"],
    "ligandrol": ["ligandrol", "lgd"],
    "ostarina": ["ostarine", "mk2866"],
    "ibutamoren": ["ibutamoren", "mk677"],
}

# nombres genericos o mezclas: compuestos asignados a mano
MANUAL = {
    "Razor 200 mg": ["drostanolona", "testosterona"],
    "Titan 400 mg": ["trembolona", "drostanolona", "testosterona"],
    "Sustaplex 275 mg": ["testosterona"],
}


with db.cursor() as cur:
    cur.execute("""SELECT p.id, p.name, p.excerpt, b.name AS marca, c.name AS cat
                   FROM products p JOIN brands b ON b.id=p.brand_id
                   LEFT JOIN categories c ON c.id=p.category_id""")
    rows = cur.fetchall()

    for r in rows:
        nombre = r["name"].lower()
        detectados = []
        for comp, claves in COMPUESTOS.items():
            if any(re.search(r"\b" + re.escape(k), nombre) for k in claves):
                detectados.append(comp)
        for comp in MANUAL.get(r["name"], []):
            if comp not in detectados:
                detectados.append(comp)

        extra = []
        for comp in detectados:
            extra.append(comp)
            extra.extend(ALIAS.get(comp, []))

        search = " ".join(filter(None, [r["name"], r["marca"], r["cat"], r["excerpt"]] + extra))
        search = re.sub(r"\s+", " ", search).strip().lower()
        cur.execute("UPDATE products SET search_text=%s WHERE id=%s", (search, r["id"]))

    print("actualizados:", len(rows))
    cur.execute("SELECT COUNT(*) n FROM products WHERE search_text IS NULL OR search_text=''")
    print("sin terminos:", cur.fetchone()["n"])
db.close()
