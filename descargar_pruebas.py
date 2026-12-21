"""
descargar_pruebas.py - Baja fotos de prueba de los 50 objetos a la carpeta "pruebas".
Elige fotos de Open Images que NO se usaron para entrenar (no estan en dataset/),
con el objeto bien visible.

Uso:  python descargar_pruebas.py            (1 foto por objeto = 50 fotos)
      python descargar_pruebas.py --por_clase 2
Necesita internet. Usa las etiquetas que ya bajo descargar_dataset.py (no las vuelve a bajar).
"""
import argparse
import random
from collections import defaultdict
from pathlib import Path

from clases import NOMBRES
from descargar_dataset import (CACHE, URL_BBOX, URL_CLASES, bajar, descargar_imagen,
                               leer_cajas, leer_mids)

ap = argparse.ArgumentParser()
ap.add_argument("--por_clase", type=int, default=1)
a = ap.parse_args()

mids = leer_mids(bajar(URL_CLASES, CACHE / "clases.csv"))
rutas = {s: bajar(u, CACHE / f"{s}-bbox.csv") for s, u in URL_BBOX.items()}
print("Leyendo etiquetas...")
cajas = leer_cajas(rutas, mids)

usadas = {p.stem for p in Path("dataset").glob("*/images/*.jpg")}
candidatas = defaultdict(list)
for (split, img_id), lista in cajas.items():
    if img_id in usadas:
        continue
    for c in {x[0] for x in lista}:
        area = max(w * h for cc, _, _, w, h in lista if cc == c)
        if area >= 0.08:                     # objeto grande y visible
            candidatas[c].append((split, img_id))

salida = Path("pruebas")
salida.mkdir(exist_ok=True)
rnd = random.Random(7)
ok, faltan = 0, []
for c, nombre in enumerate(NOMBRES):
    lista = sorted(candidatas[c])
    rnd.shuffle(lista)
    bajadas = 0
    for split, img_id in lista:
        if bajadas >= a.por_clase:
            break
        destino = salida / f"{c + 1:02d}_{nombre}_{bajadas + 1}.jpg"
        if descargar_imagen(split, img_id, destino):
            bajadas += 1
    ok += bajadas
    if bajadas < a.por_clase:
        faltan.append(nombre)
    print(f"  {nombre}: {bajadas}")

print(f"\n[OK] {ok} fotos de prueba en {salida.resolve()}")
if faltan:
    print("No se encontraron suficientes para:", ", ".join(faltan))
print("Cuando termine el entrenamiento:  python detectar.py   y   python detectar.py camara")
