"""
entrenar.py - Entrena YOLO con tu propio dataset (exportado de Roboflow en formato YOLO).

Uso (con el entorno virtual activado, dentro de C:\\Practicas_Python\\DetectorObjetos):
    python entrenar.py

Ajusta las variables de CONFIGURACION si lo necesitas.
"""
from pathlib import Path
import yaml
from ultralytics import YOLO

# ------------------ CONFIGURACION ------------------
CARPETA_DATASET = "dataset"     # carpeta donde descomprimiste el ZIP de Roboflow
# Si ya entrenaste antes, parte de ese modelo (aprende mas rapido); si no, del preentrenado
_ANTERIOR       = Path("runs/detect/DetectorObjetos/weights/best.pt")
MODELO_BASE     = str(_ANTERIOR) if _ANTERIOR.exists() else "yolo26n.pt"
EPOCHS          = 15            # 50 objetos: ~10 min por epoca en CPU (unas 2.5 horas)
IMGSZ           = 416           # en CPU lento puedes usar 416
BATCH           = 8
NOMBRE          = "DetectorObjetos_v2"
PROYECTO        = str(Path("runs/detect").resolve())  # ruta absoluta
# ---------------------------------------------------


def preparar_yaml(carpeta: Path) -> Path:
    """Crea data_local.yaml con rutas absolutas, acepte la estructura de Roboflow
    (train/images, valid/images) o la de la infografia (images/train, images/val)."""
    carpeta = carpeta.resolve()
    original = carpeta / "data.yaml"
    datos = yaml.safe_load(original.read_text(encoding="utf-8")) if original.exists() else {}

    # Detectar estructura
    if (carpeta / "train" / "images").exists():
        train = "train/images"
        val = "valid/images" if (carpeta / "valid" / "images").exists() else "val/images"
        test = "test/images" if (carpeta / "test" / "images").exists() else None
    else:
        train, val = "images/train", "images/val"
        test = "images/test" if (carpeta / "images" / "test").exists() else None

    nombres = datos.get("names", ["auto"])
    if isinstance(nombres, list):
        nombres = {i: n for i, n in enumerate(nombres)}

    nuevo = {"path": str(carpeta), "train": train, "val": val, "names": nombres}
    if test:
        nuevo["test"] = test

    destino = carpeta / "data_local.yaml"
    destino.write_text(yaml.safe_dump(nuevo, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"[OK] data_local.yaml creado -> {destino}")
    print(yaml.safe_dump(nuevo, allow_unicode=True, sort_keys=False))
    return destino


# En Windows el entrenamiento DEBE ir dentro de este bloque (multiprocessing)
if __name__ == "__main__":
    data_yaml = preparar_yaml(Path(CARPETA_DATASET))

    print(f"Modelo base: {MODELO_BASE}")
    modelo = YOLO(MODELO_BASE)
    modelo.train(
        data=str(data_yaml),
        epochs=EPOCHS,
        imgsz=IMGSZ,
        batch=BATCH,
        name=NOMBRE,
        project=PROYECTO,
        exist_ok=True,   # sobrescribe la misma carpeta si vuelves a entrenar
        workers=2,
        plots=True,      # genera matriz de confusion, curvas y results.png
    )

    # Validacion final con el mejor modelo (genera de nuevo las graficas)
    mejor = Path(PROYECTO) / NOMBRE / "weights" / "best.pt"
    print(f"\n[OK] Mejor modelo: {mejor.resolve()}")
    YOLO(str(mejor)).val(data=str(data_yaml), project=PROYECTO,
                         name=NOMBRE + "_val", exist_ok=True, plots=True)
    print("\nListo. Ahora ejecuta:  python detectar.py")
