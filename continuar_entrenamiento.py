"""
continuar_entrenamiento.py - Sigue entrenando TU modelo ya entrenado (no empieza de cero).
Las graficas mostraron que las metricas seguian subiendo en la epoca 15, asi que mas epocas
mejoran la deteccion.

Uso:  python continuar_entrenamiento.py
Tiempo: ~11 min por epoca (10 epocas = ~2 horas). Se puede bajar EPOCHS si hay poco tiempo.
Al terminar, detectar.py usa solo el modelo nuevo.
"""
from pathlib import Path
from ultralytics import YOLO

EPOCHS = 10
IMGSZ = 416
BATCH = 8
PROYECTO = str(Path("runs/detect").resolve())
NOMBRE = "DetectorObjetos_v3"

if __name__ == "__main__":
    base = Path("runs/detect/DetectorObjetos_v2/weights/best.pt")
    data = Path("dataset/data_local.yaml")
    if not base.exists() or not data.exists():
        raise SystemExit("No encuentro runs/detect/DetectorObjetos_v2/weights/best.pt o dataset/data_local.yaml")
    print(f"Continuando desde: {base}")
    modelo = YOLO(str(base))
    modelo.train(data=str(data), epochs=EPOCHS, imgsz=IMGSZ, batch=BATCH,
                 project=PROYECTO, name=NOMBRE, exist_ok=True, workers=2, plots=True,
                 optimizer="AdamW", lr0=0.0002, warmup_epochs=0)  # aprendizaje bajo: solo afinar
    mejor = Path(PROYECTO) / NOMBRE / "weights" / "best.pt"
    YOLO(str(mejor)).val(data=str(data), project=PROYECTO, name=NOMBRE + "_val",
                         exist_ok=True, plots=True)
    print(f"\nListo. Modelo mejorado: {mejor}")
    print("Ahora:  python detectar.py")
