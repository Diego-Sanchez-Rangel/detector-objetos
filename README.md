# Detector de objetos

Detector de 50 tipos de objetos cotidianos en imágenes y cámara en vivo, hecho con Python, YOLO y OpenCV. Proyecto escolar.

## Cómo funciona

| Script | Función |
| --- | --- |
| `clases.py` | Lista de los 50 objetos |
| `descargar_dataset.py` | Descarga imágenes ya etiquetadas de Open Images |
| `capturar_fotos.py` | Toma fotos propias con la cámara |
| `etiquetar.py` | Marca los objetos en las fotos |
| `agregar_mis_fotos.py` | Agrega las fotos propias al dataset |
| `entrenar.py` | Entrena el modelo |
| `continuar_entrenamiento.py` | Sigue entrenando el modelo anterior |
| `descargar_pruebas.py` | Descarga fotos de prueba que no se usaron para entrenar |
| `detectar.py` | Prueba el modelo con imágenes o cámara |

## Resultados

Última época del entrenamiento de 50 clases (15 épocas), sobre el conjunto de validación:

| Métrica | Valor |
| --- | --- |
| Precisión | 0.63 |
| Recall | 0.53 |
| mAP50 | 0.59 |
| mAP50-95 | 0.48 |

## Uso

```bash
pip install ultralytics opencv-python numpy pyyaml
python descargar_dataset.py
python entrenar.py
python descargar_pruebas.py
python detectar.py
python detectar.py camara
```

Para analizar tus propias imágenes, ponlas en la carpeta `pruebas` y ejecuta `python detectar.py`. Los resultados se guardan en `evidencias`.

El dataset y los modelos entrenados no se incluyen por su tamaño. El entrenamiento puede tardar varias horas.
