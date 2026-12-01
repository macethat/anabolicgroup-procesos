from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

# --- CONFIGURACIÓN ---
CARPETA_ENTRADA = Path(r"c:\anabolicgroup\fotos-productos")
SUBCARPETA_SALIDA = CARPETA_ENTRADA / "editadas"
RUTA_MODELO = CARPETA_ENTRADA / "modelo.jpg"

TAMANO_SALIDA = 1024     # Lienzo cuadrado 1:1 (ratio 0)
CALIDAD_JPG = 95         # Alta calidad JPG
TOLERANCIA_FONDO = 24.0  # Sensibilidad para separar fondo claro/gris de producto
SUAVIZADO_BORDE = 3.0    # Radio de desenfoque para integrar bordes sin cortes duros

EXTENSIONES_VALIDAS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def crear_fondo_satinado(ruta_modelo: Path, tamano: int) -> Image.Image:
    """
    Genera un fondo cuadrado en escala de grises satinado muy suave,
    sin oscurecer esquinas.
    """
    tono_base = 228.0  # Gris satinado claro por defecto

    if ruta_modelo.exists():
        with Image.open(ruta_modelo) as ref:
            gris = np.asarray(ref.convert("L").resize((256, 256), Image.Resampling.LANCZOS), dtype=np.float32)
            candidato = float(np.percentile(gris, 75))
            tono_base = float(np.clip(candidato, 175.0, 242.0))

    yy, xx = np.mgrid[0:tamano, 0:tamano].astype(np.float32)
    ny = yy / max(tamano - 1, 1)
    nx = (xx / max(tamano - 1, 1)) - 0.5
    sutil = tono_base + (0.5 - ny) * 8.0 - (nx ** 2) * 6.0
    fondo_arr = np.clip(sutil, 0, 255).astype(np.uint8)

    fondo_img = Image.fromarray(fondo_arr, mode="L").filter(
        ImageFilter.GaussianBlur(radius=max(2.0, tamano * 0.02))
    )
    return fondo_img.convert("RGB")


def quitar_fondo_perimetral(img_rgb: Image.Image, tolerancia: float, suavizado: float) -> Image.Image:
    """
    Devuelve una máscara alfa (0 = fondo exterior, 255 = producto) usando
    flood-fill desde los bordes para eliminar marcos redondeados y fondos claros
    conectados al exterior, sin borrar zonas claras internas del empaque.
    """
    arr = np.asarray(img_rgb, dtype=np.float32)
    h, w, _ = arr.shape

    borde_pixeles = np.concatenate([
        arr[0, :, :],
        arr[h - 1, :, :],
        arr[:, 0, :],
        arr[:, w - 1, :],
    ], axis=0)
    color_ref = np.median(borde_pixeles, axis=0)

    dist = np.linalg.norm(arr - color_ref, axis=2)
    es_candidato_fondo = dist <= tolerancia

    visitado = np.zeros((h, w), dtype=bool)
    es_fondo_exterior = np.zeros((h, w), dtype=bool)
    cola = deque()

    for x in range(w):
        for y in (0, h - 1):
            if es_candidato_fondo[y, x] and not visitado[y, x]:
                visitado[y, x] = True
                es_fondo_exterior[y, x] = True
                cola.append((y, x))

    for y in range(h):
        for x in (0, w - 1):
            if es_candidato_fondo[y, x] and not visitado[y, x]:
                visitado[y, x] = True
                es_fondo_exterior[y, x] = True
                cola.append((y, x))

    while cola:
        cy, cx = cola.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visitado[ny, nx]:
                visitado[ny, nx] = True
                if es_candidato_fondo[ny, nx]:
                    es_fondo_exterior[ny, nx] = True
                    cola.append((ny, nx))

    alfa_arr = np.where(es_fondo_exterior, 0, 255).astype(np.uint8)
    alfa_img = Image.fromarray(alfa_arr, mode="L")

    if suavizado > 0:
        alfa_img = alfa_img.filter(ImageFilter.GaussianBlur(radius=suavizado))

    return alfa_img


def encuadrar_en_cuadrado(img_rgb: Image.Image, alfa_img: Image.Image, tamano: int) -> tuple[Image.Image, Image.Image]:
    """
    Ajusta proporcionalmente la imagen y su máscara alfa a un lienzo cuadrado 1:1
    sin recortar el producto ni deformarlo.
    """
    w, h = img_rgb.size
    escala = min(tamano / w, tamano / h)
    nuevo_w = max(1, int(round(w * escala)))
    nuevo_h = max(1, int(round(h * escala)))

    img_res = img_rgb.resize((nuevo_w, nuevo_h), Image.Resampling.LANCZOS)
    alfa_res = alfa_img.resize((nuevo_w, nuevo_h), Image.Resampling.LANCZOS)

    lienzo_rgb = Image.new("RGB", (tamano, tamano), (225, 225, 225))
    lienzo_alfa = Image.new("L", (tamano, tamano), 0)

    offset_x = (tamano - nuevo_w) // 2
    offset_y = (tamano - nuevo_h) // 2

    lienzo_rgb.paste(img_res, (offset_x, offset_y))
    lienzo_alfa.paste(alfa_res, (offset_x, offset_y))
    return lienzo_rgb, lienzo_alfa


def optimizar_empaque(img_rgb: Image.Image) -> Image.Image:
    """
    Realza claridad y contraste de los empaques para mejorar la lectura de textos y detalles.
    """
    img_rgb = ImageEnhance.Contrast(img_rgb).enhance(1.14)
    img_rgb = ImageEnhance.Sharpness(img_rgb).enhance(1.25)
    return img_rgb


def procesar_carpeta():
    SUBCARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    fondo = crear_fondo_satinado(RUTA_MODELO, TAMANO_SALIDA)

    archivos_excluidos = {"modelo.jpg", Path(__file__).name.lower()}
    archivos = [
        p for p in sorted(CARPETA_ENTRADA.iterdir())
        if p.is_file()
        and p.suffix.lower() in EXTENSIONES_VALIDAS
        and p.name.lower() not in archivos_excluidos
    ]

    if not archivos:
        print("No se encontraron imágenes para procesar.")
        return

    for ruta_img in archivos:
        try:
            with Image.open(ruta_img) as img:
                rgb_orig = img.convert("RGB")
                alfa_orig = quitar_fondo_perimetral(rgb_orig, TOLERANCIA_FONDO, SUAVIZADO_BORDE)
                rgb_cuad, alfa_cuad = encuadrar_en_cuadrado(rgb_orig, alfa_orig, TAMANO_SALIDA)
                rgb_opt = optimizar_empaque(rgb_cuad)

                resultado = Image.composite(rgb_opt, fondo, alfa_cuad)

                ruta_salida = SUBCARPETA_SALIDA / f"{ruta_img.stem}.jpg"
                resultado.save(
                    ruta_salida,
                    format="JPEG",
                    quality=CALIDAD_JPG,
                    optimize=True,
                    subsampling=0,
                )
                print(f"[OK] {ruta_img.name} -> {ruta_salida}")
        except Exception as e:
            print(f"[ERROR] {ruta_img.name}: {e}")


if __name__ == "__main__":
    procesar_carpeta()