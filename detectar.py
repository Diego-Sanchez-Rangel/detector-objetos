"""
detectar.py - Usa tu modelo entrenado (best.pt) para detectar y CONTAR objetos
(celular, lapicera, audifonos, lentes, gorra... las clases que etiquetaste).

Uso:
    python detectar.py                      -> procesa todas las imagenes de la carpeta "pruebas"
    python detectar.py foto.jpg             -> procesa una imagen
    python detectar.py video.mp4            -> procesa un video
    python detectar.py camara               -> usa la webcam (tecla q para salir)

Los resultados anotados se guardan en la carpeta "evidencias".
"""
import sys
from pathlib import Path
import cv2
from ultralytics import YOLO

CONFIANZA = 0.25  # mas bajo = detecta mas objetos (pero con mas errores)
SALIDA = Path("evidencias")
EXT_IMG = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def ultimo_modelo():
    """Devuelve la carpeta del entrenamiento mas reciente (la que tiene weights/best.pt)."""
    runs = [d for d in Path("runs/detect").glob("*") if (d / "weights" / "best.pt").exists()]
    return max(runs, key=lambda d: (d / "weights" / "best.pt").stat().st_mtime) if runs else None


def anotar(resultado):
    """Dibuja las cajas y un letrero con el conteo por clase."""
    img = resultado.plot()
    total = len(resultado.boxes)
    conteo = {}
    for c in resultado.boxes.cls.tolist():
        nombre = resultado.names[int(c)]
        conteo[nombre] = conteo.get(nombre, 0) + 1
    lineas = [f"Objetos detectados: {total}"] + [f"  {k}: {v}" for k, v in sorted(conteo.items())]
    y = 10
    for t in lineas:
        (w, h), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        cv2.rectangle(img, (10, y), (20 + w, y + h + 14), (0, 0, 0), -1)
        cv2.putText(img, t, (15, y + h + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        y += h + 14
    return img, conteo


def procesar_imagenes(modelo, rutas):
    SALIDA.mkdir(exist_ok=True)
    for ruta in rutas:
        r = modelo.predict(str(ruta), conf=CONFIANZA, verbose=False)[0]
        img, total = anotar(r)
        destino = SALIDA / f"det_{ruta.stem}.jpg"
        cv2.imwrite(str(destino), img)
        print(f"{ruta.name}: {total or 'nada'}  ->  {destino}")


def procesar_video(modelo, fuente):
    SALIDA.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(0 if fuente == "camara" else str(fuente))
    if not cap.isOpened():
        print("No se pudo abrir la fuente de video.")
        return
    fps = cap.get(cv2.CAP_PROP_FPS) or 20
    escritor, n = None, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        r = modelo.predict(frame, conf=CONFIANZA, verbose=False)[0]
        img, total = anotar(r)
        if escritor is None:
            alto, ancho = img.shape[:2]
            escritor = cv2.VideoWriter(str(SALIDA / "video_detectado.mp4"),
                                       cv2.VideoWriter_fourcc(*"mp4v"), fps, (ancho, alto))
        escritor.write(img)
        if n % int(fps * 2) == 0:  # guarda una captura cada ~2 s como evidencia
            cv2.imwrite(str(SALIDA / f"frame_{n:05d}.jpg"), img)
        n += 1
        cv2.imshow("Detector de Objetos (q para salir)", img)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    if escritor:
        escritor.release()
    cv2.destroyAllWindows()
    print(f"Video guardado en {SALIDA / 'video_detectado.mp4'}")


if __name__ == "__main__":
    run = ultimo_modelo()
    if run is None:
        sys.exit("No encuentro ningun best.pt. Primero ejecuta: python entrenar.py")
    print(f"Usando modelo: {run / 'weights' / 'best.pt'}")
    modelo = YOLO(str(run / "weights" / "best.pt"))
    arg = sys.argv[1] if len(sys.argv) > 1 else "pruebas"
    p = Path(arg)
    if arg == "camara" or p.suffix.lower() in {".mp4", ".avi", ".mov", ".mkv"}:
        procesar_video(modelo, arg)
    elif p.is_dir():
        imgs = sorted(x for x in p.iterdir() if x.suffix.lower() in EXT_IMG)
        if not imgs:
            sys.exit(f"La carpeta '{p}' no tiene imagenes. Pon ahi fotos que NO usaste para entrenar.")
        procesar_imagenes(modelo, imgs)
    elif p.exists():
        procesar_imagenes(modelo, [p])
    else:
        sys.exit(f"No existe: {arg}")
