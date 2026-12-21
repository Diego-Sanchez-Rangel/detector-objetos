"""
agregar_mis_fotos.py - Copia tus fotos etiquetadas (fotos/<objeto>/) al dataset.
  - 85% a dataset/train (repetidas 3 veces para que pesen mas que las de Open Images)
  - 15% a dataset/valid
Se puede ejecutar varias veces: primero borra lo que agrego antes.

Uso:  python agregar_mis_fotos.py
"""
import random
from collections import Counter
from pathlib import Path
import cv2
from clases import NOMBRES

FOTOS = Path("fotos")
DATASET = Path("dataset")
REPETIR = 3
LADO_MAX = 1024
EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

if not (DATASET / "train" / "images").exists():
    raise SystemExit("Primero ejecuta:  python descargar_dataset.py")

# Limpiar lo agregado anteriormente
for f in DATASET.glob("*/*/propia_*"):
    f.unlink()

pares = []
for img in sorted(FOTOS.glob("*/*")):
    txt = img.with_suffix(".txt")
    if img.suffix.lower() in EXT and txt.exists() and txt.read_text().strip():
        pares.append((img, txt))
if not pares:
    raise SystemExit("No hay fotos etiquetadas. Usa:  python etiquetar.py")

random.Random(0).shuffle(pares)
n_val = max(1, int(len(pares) * 0.15))
conteo = Counter()

for k, (img, txt) in enumerate(pares):
    parte = "valid" if k < n_val else "train"
    copias = 1 if parte == "valid" else REPETIR
    im = cv2.imread(str(img))
    if im is None:
        continue
    h, w = im.shape[:2]
    if max(h, w) > LADO_MAX:
        s = LADO_MAX / max(h, w)
        im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    etiquetas = txt.read_text()
    for c in etiquetas.split("\n"):
        if c.strip():
            conteo[NOMBRES[int(c.split()[0])]] += 1
    for r in range(copias):
        nombre = f"propia_{img.parent.name}_{img.stem}_{r}"
        cv2.imwrite(str(DATASET / parte / "images" / f"{nombre}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        (DATASET / parte / "labels" / f"{nombre}.txt").write_text(etiquetas)

print(f"[OK] {len(pares)} fotos propias agregadas ({len(pares) - n_val} train x{REPETIR}, {n_val} valid)")
print("Objetos marcados por clase:", dict(conteo))
print("Siguiente paso:  python entrenar.py")
