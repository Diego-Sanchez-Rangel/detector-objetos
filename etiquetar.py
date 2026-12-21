"""
etiquetar.py - Etiquetador sencillo (sin Roboflow) para TUS fotos.

Pon tus fotos en  fotos/<objeto>/  (capturar_fotos.py ya lo hace; si son del celular,
copialas a mano en la carpeta del objeto, p.ej. fotos/reloj/).

Uso:  python etiquetar.py              (todas las carpetas)
      python etiquetar.py gorra        (solo una carpeta)

CONTROLES (en la ventana):
  Arrastrar con el mouse  -> dibuja una caja de la clase actual
  1..7                    -> 1 celular 2 lapicera 3 audifonos 4 lentes 5 gorra 6 reloj 7 mouse
  TAB / N                 -> siguiente clase de la lista completa   (P = anterior)
  Z                       -> borra la ultima caja
  ESPACIO o ENTER         -> guarda y pasa a la siguiente foto
  X                       -> descarta la foto (no se usa)
  B                       -> regresa a la foto anterior
  ESC                     -> salir (lo guardado no se pierde; al volver sigue donde ibas)

La clase inicial es la de la carpeta. Si en la foto hay otros objetos de la lista, marcalos tambien.
"""
import sys
from pathlib import Path
import cv2
from clases import NOMBRES

RAIZ = Path("fotos")
EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ANCHO_MAX, ALTO_MAX = 1200, 800
COLORES = [(0, 200, 255), (255, 120, 0), (0, 255, 0), (255, 0, 255), (0, 0, 255), (255, 255, 0), (128, 0, 255)]

estado = {"cajas": [], "ini": None, "act": None, "clase": 0}


def etiqueta_de(img_path: Path) -> Path:
    return img_path.with_suffix(".txt")


def descartada(img_path: Path) -> bool:
    return img_path.with_suffix(".descartada").exists()


def mouse(ev, x, y, flags, _):
    if ev == cv2.EVENT_LBUTTONDOWN:
        estado["ini"], estado["act"] = (x, y), (x, y)
    elif ev == cv2.EVENT_MOUSEMOVE and estado["ini"]:
        estado["act"] = (x, y)
    elif ev == cv2.EVENT_LBUTTONUP and estado["ini"]:
        (x1, y1), (x2, y2) = estado["ini"], (x, y)
        if abs(x2 - x1) > 5 and abs(y2 - y1) > 5:
            estado["cajas"].append((estado["clase"], min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        estado["ini"] = estado["act"] = None


def cargar_cajas(txt: Path, w, h):
    cajas = []
    if txt.exists():
        for linea in txt.read_text().split("\n"):
            p = linea.split()
            if len(p) == 5:
                c, xc, yc, bw, bh = int(p[0]), *map(float, p[1:])
                cajas.append((c, int((xc - bw / 2) * w), int((yc - bh / 2) * h),
                              int((xc + bw / 2) * w), int((yc + bh / 2) * h)))
    return cajas


def guardar(txt: Path, cajas, w, h):
    lineas = []
    for c, x1, y1, x2, y2 in cajas:
        x1, x2 = max(0, x1), min(w, x2)
        y1, y2 = max(0, y1), min(h, y2)
        lineas.append(f"{c} {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}")
    txt.write_text("\n".join(lineas) + ("\n" if lineas else ""))


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else None
    carpetas = [RAIZ / sub] if sub else sorted(d for d in RAIZ.iterdir() if d.is_dir())
    fotos = [f for d in carpetas if d.exists() for f in sorted(d.iterdir()) if f.suffix.lower() in EXT]
    if not fotos:
        sys.exit("No hay fotos. Usa:  python capturar_fotos.py gorra   (o copia fotos a fotos/<objeto>/)")

    pendientes = [i for i, f in enumerate(fotos) if not etiqueta_de(f).exists() and not descartada(f)]
    i = pendientes[0] if pendientes else 0
    print(f"{len(fotos)} fotos, {len(pendientes)} sin etiquetar.")

    cv2.namedWindow("Etiquetar")
    cv2.setMouseCallback("Etiquetar", mouse)

    while 0 <= i < len(fotos):
        f = fotos[i]
        original = cv2.imread(str(f))
        if original is None:
            i += 1
            continue
        h0, w0 = original.shape[:2]
        esc = min(ANCHO_MAX / w0, ALTO_MAX / h0, 1.0)
        img = cv2.resize(original, (int(w0 * esc), int(h0 * esc)))
        h, w = img.shape[:2]
        estado["cajas"] = cargar_cajas(etiqueta_de(f), w, h)
        carpeta = f.parent.name
        if carpeta in NOMBRES:
            estado["clase"] = NOMBRES.index(carpeta)

        while True:
            vista = img.copy()
            for c, x1, y1, x2, y2 in estado["cajas"]:
                col = COLORES[c % len(COLORES)]
                cv2.rectangle(vista, (x1, y1), (x2, y2), col, 2)
                cv2.putText(vista, NOMBRES[c], (x1, max(15, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
            if estado["ini"] and estado["act"]:
                cv2.rectangle(vista, estado["ini"], estado["act"], (255, 255, 255), 1)
            info = f"[{i + 1}/{len(fotos)}] clase: {NOMBRES[estado['clase']]}  | ESPACIO guardar X descartar Z deshacer 1-7/TAB clase B atras ESC salir"
            cv2.rectangle(vista, (0, 0), (w, 26), (0, 0, 0), -1)
            cv2.putText(vista, info, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Etiquetar", vista)
            k = cv2.waitKey(20) & 0xFF
            if k == 27:
                cv2.destroyAllWindows()
                return
            if k in (32, 13):
                if not estado["cajas"]:
                    print("  (sin cajas: usa X si quieres descartarla)")
                    continue
                guardar(etiqueta_de(f), estado["cajas"], w, h)
                f.with_suffix(".descartada").unlink(missing_ok=True)
                i += 1
                break
            if k in (ord("x"), ord("X")):
                f.with_suffix(".descartada").touch()
                etiqueta_de(f).unlink(missing_ok=True)
                i += 1
                break
            if k in (ord("b"), ord("B")):
                i = max(0, i - 1)
                break
            if k in (ord("z"), ord("Z")) and estado["cajas"]:
                estado["cajas"].pop()
            if k in (9, ord("n"), ord("N")):
                estado["clase"] = (estado["clase"] + 1) % len(NOMBRES)
            if ord("1") <= k <= ord("7"):
                estado["clase"] = k - ord("1")
            if k in (ord("p"), ord("P")):
                estado["clase"] = (estado["clase"] - 1) % len(NOMBRES)

    cv2.destroyAllWindows()
    hechas = sum(1 for f in fotos if etiqueta_de(f).exists())
    print(f"Listo: {hechas} fotos etiquetadas. Siguiente:  python agregar_mis_fotos.py")


if __name__ == "__main__":
    main()
