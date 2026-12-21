"""
capturar_fotos.py - Toma fotos con la webcam para armar tu dataset.

Uso:  python capturar_fotos.py gorra        (las fotos van a fotos/gorra)
      python capturar_fotos.py audifonos    (una carpeta por objeto)
  ESPACIO -> guarda una foto
  A       -> modo automatico ON/OFF (guarda 1 foto cada 0.7 s; mueve los objetos mientras tanto)
  ESC     -> salir
Despues marca los objetos con:  python etiquetar.py
"""
import sys
import time
from pathlib import Path
import cv2
from clases import NOMBRES

if len(sys.argv) < 2 or sys.argv[1] not in NOMBRES:
    raise SystemExit("Indica el objeto, por ejemplo:  python capturar_fotos.py gorra\n"
                     "Clases validas: " + ", ".join(NOMBRES))
CLASE = sys.argv[1]
CARPETA = Path("fotos") / CLASE
CARPETA.mkdir(parents=True, exist_ok=True)
INTERVALO = 0.7

cam = cv2.VideoCapture(0)
if not cam.isOpened():
    raise SystemExit("No se pudo abrir la camara")

n = len(list(CARPETA.glob("*.jpg")))
auto, ultimo = False, 0.0
print("ESPACIO = foto | A = automatico | ESC = salir")

while True:
    ok, frame = cam.read()
    if not ok:
        break
    guardar = False
    tecla = cv2.waitKey(1) & 0xFF
    if tecla == 27:
        break
    if tecla == 32:
        guardar = True
    if tecla in (ord("a"), ord("A")):
        auto = not auto
    if auto and time.time() - ultimo > INTERVALO:
        guardar = True

    if guardar:
        n += 1
        cv2.imwrite(str(CARPETA / f"{CLASE}_{n:04d}.jpg"), frame)
        ultimo = time.time()

    vista = frame.copy()
    estado = f"{CLASE} - Fotos: {n}   Auto: {'ON' if auto else 'OFF'}"
    cv2.putText(vista, estado, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
    cv2.putText(vista, estado, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imshow("Captura de dataset (ESC para salir)", vista)

cam.release()
cv2.destroyAllWindows()
print(f"{n} fotos en {CARPETA.resolve()}")
