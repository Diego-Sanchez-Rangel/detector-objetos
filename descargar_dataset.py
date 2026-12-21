"""
descargar_dataset.py - Descarga un dataset YA ETIQUETADO de Open Images (Google, licencia CC BY)
con las clases definidas en clases.py (50 objetos).
Lo deja en la carpeta "dataset" en formato YOLO, listo para:  python entrenar.py

Uso (con el entorno activado, dentro de DetectorObjetos):
    python descargar_dataset.py
    python descargar_dataset.py --por_clase 300     (mas imagenes = mejor, pero tarda mas en entrenar)

Necesita internet. Descarga ~110 MB de etiquetas (solo la primera vez) + las imagenes.
"""
import argparse
import csv
import random
import shutil
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import cv2
import numpy as np

from clases import CLASES  # lista de clases en clases.py

URL_CLASES = "https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions-boxable.csv"
URL_BBOX = {
    "validation": "https://storage.googleapis.com/openimages/v5/validation-annotations-bbox.csv",
    "test":       "https://storage.googleapis.com/openimages/v5/test-annotations-bbox.csv",
}
URL_IMAGEN = "https://open-images-dataset.s3.amazonaws.com/{split}/{id}.jpg"
CACHE = Path("_cache_openimages")
LADO_MAX = 1024  # se reducen las imagenes grandes para ahorrar espacio


def bajar(url, destino: Path):
    if destino.exists() and destino.stat().st_size > 0:
        return destino
    print(f"Descargando {url.rsplit('/', 1)[-1]} ...")
    tmp = destino.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    tmp.rename(destino)
    return destino


def leer_mids(ruta: Path):
    """Devuelve {MID: indice_clase} buscando los nombres de Open Images."""
    por_nombre = {}
    with open(ruta, newline="", encoding="utf-8") as f:
        for fila in csv.reader(f):
            if len(fila) >= 2:
                por_nombre[fila[1].strip().lower()] = fila[0].strip()
    mids = {}
    for i, (esp, nombres) in enumerate(CLASES.items()):
        for n in nombres:
            mid = por_nombre.get(n.lower())
            if mid:
                mids[mid] = i
            else:
                print(f"  [Aviso] No encontre '{n}' en Open Images")
    return mids


def leer_cajas(rutas_split, mids):
    """Lee los CSV de cajas y devuelve {(split, id): [(clase, xc, yc, w, h)]} y las imagenes a descartar."""
    cajas = defaultdict(list)
    descartar = set()
    for split, ruta in rutas_split.items():
        with open(ruta, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                c = mids.get(r["LabelName"])
                if c is None:
                    continue
                clave = (split, r["ImageID"])
                if r.get("IsGroupOf") == "1" or r.get("IsDepiction") == "1":
                    descartar.add(clave)  # grupos o dibujos: confunden al modelo
                    continue
                x1, x2 = float(r["XMin"]), float(r["XMax"])
                y1, y2 = float(r["YMin"]), float(r["YMax"])
                cajas[clave].append((c, (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1))
    for k in descartar:
        cajas.pop(k, None)
    return cajas


def elegir(cajas, por_clase, semilla=0):
    """Elige hasta 'por_clase' imagenes por clase (balanceado)."""
    por_cls = defaultdict(list)
    for clave, lista in cajas.items():
        for c in {x[0] for x in lista}:
            por_cls[c].append(clave)
    rnd = random.Random(semilla)
    elegidas = set()
    for c in sorted(por_cls):
        lista = sorted(por_cls[c])
        rnd.shuffle(lista)
        elegidas.update(lista[:por_clase])
    return sorted(elegidas)


def descargar_imagen(split, img_id, destino: Path):
    if destino.exists():
        return True
    try:
        with urllib.request.urlopen(URL_IMAGEN.format(split=split, id=img_id), timeout=60) as r:
            datos = np.frombuffer(r.read(), np.uint8)
        img = cv2.imdecode(datos, cv2.IMREAD_COLOR)
        if img is None:
            return False
        h, w = img.shape[:2]
        if max(h, w) > LADO_MAX:
            s = LADO_MAX / max(h, w)
            img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(destino), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--por_clase", type=int, default=60)
    ap.add_argument("--destino", default="dataset")
    ap.add_argument("--hilos", type=int, default=16)
    a = ap.parse_args()

    CACHE.mkdir(exist_ok=True)
    mids = leer_mids(bajar(URL_CLASES, CACHE / "clases.csv"))
    rutas = {s: bajar(u, CACHE / f"{s}-bbox.csv") for s, u in URL_BBOX.items()}
    print("Leyendo etiquetas...")
    cajas = leer_cajas(rutas, mids)
    nombres = list(CLASES)
    disp = defaultdict(int)
    for lista in cajas.values():
        for c in {x[0] for x in lista}:
            disp[c] += 1
    print("Imagenes disponibles por clase:", {nombres[c]: disp[c] for c in sorted(disp)})

    elegidas = elegir(cajas, a.por_clase)
    random.Random(1).shuffle(elegidas)
    n_val = max(1, int(len(elegidas) * 0.15))
    reparto = {"valid": elegidas[:n_val], "train": elegidas[n_val:]}

    raiz = Path(a.destino)
    if (raiz / "train").exists():
        respaldo = Path(str(raiz) + "_anterior")
        if respaldo.exists():
            shutil.rmtree(respaldo)
        raiz.rename(respaldo)
        print(f"Dataset anterior respaldado en {respaldo}")
    for parte in reparto:
        (raiz / parte / "images").mkdir(parents=True, exist_ok=True)
        (raiz / parte / "labels").mkdir(parents=True, exist_ok=True)

    print(f"Descargando {len(elegidas)} imagenes (puede tardar varios minutos)...")
    ok = 0
    with ThreadPoolExecutor(a.hilos) as ex:
        futuros = {}
        for parte, lista in reparto.items():
            for split, img_id in lista:
                dest = raiz / parte / "images" / f"{img_id}.jpg"
                futuros[ex.submit(descargar_imagen, split, img_id, dest)] = (parte, split, img_id)
        for i, fut in enumerate(as_completed(futuros), 1):
            parte, split, img_id = futuros[fut]
            if fut.result():
                ok += 1
                lineas = [f"{c} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}" for c, xc, yc, w, h in cajas[(split, img_id)]]
                (raiz / parte / "labels" / f"{img_id}.txt").write_text("\n".join(lineas) + "\n")
            if i % 50 == 0 or i == len(futuros):
                print(f"  {i}/{len(futuros)}  (correctas: {ok})")

    (raiz / "data.yaml").write_text(
        "train: train/images\nval: valid/images\n"
        f"nc: {len(nombres)}\nnames: {nombres}\n", encoding="utf-8")

    conteo = defaultdict(int)
    for txt in raiz.glob("*/labels/*.txt"):
        for linea in txt.read_text().split("\n"):
            if linea.strip():
                conteo[nombres[int(linea.split()[0])]] += 1
    print("\n[OK] Dataset listo en", raiz.resolve())
    print("  train:", len(list((raiz / "train/images").glob("*.jpg"))),
          " valid:", len(list((raiz / "valid/images").glob("*.jpg"))))
    print("  Objetos etiquetados por clase:", dict(conteo))
    print("Siguiente paso: tus fotos (capturar_fotos.py / etiquetar.py / agregar_mis_fotos.py) y luego python entrenar.py")


if __name__ == "__main__":
    main()
