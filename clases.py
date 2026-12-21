"""
clases.py - Lista UNICA de clases del detector (la usan todos los scripts).
Nombre en espanol -> nombres equivalentes en Open Images (para descargar fotos ya etiquetadas).
NO cambies el orden despues de etiquetar: el numero de cada clase es su posicion.
"""
CLASES = {
    # --- Tus objetos (tambien se agregan fotos propias) ---
    "celular":        ["Mobile phone"],
    "lapicera":       ["Pencil case"],          # estuche / lapicera
    "audifonos":      ["Headphones"],           # + tus fotos de audifonos de boton con estuche
    "lentes":         ["Glasses", "Sunglasses"],
    "gorra":          ["Hat"],
    "reloj":          ["Watch"],
    "mouse":          ["Computer mouse"],
    # --- 15 objetos extra ---
    "carro":          ["Car"],
    "balon":          ["Football", "Ball (Object)", "Tennis ball"],
    "botella":        ["Bottle"],
    "taza":           ["Mug", "Coffee cup"],
    "libro":          ["Book"],
    "mochila":        ["Backpack"],
    "laptop":         ["Laptop"],
    "silla":          ["Chair"],
    "bicicleta":      ["Bicycle"],
    "perro":          ["Dog"],
    "gato":           ["Cat"],
    "teclado":        ["Computer keyboard"],
    "tijeras":        ["Scissors"],
    "platano":        ["Banana"],
    "control_remoto": ["Remote control"],
    # --- 28 objetos mas (total 50) ---
    "reloj_pared":    ["Clock"],
    "television":     ["Television"],
    "guitarra":       ["Guitar"],
    "cuchara":        ["Spoon"],
    "cuchillo":       ["Knife"],
    "plato":          ["Plate"],
    "tetera":         ["Kettle"],
    "almohada":       ["Pillow"],
    "tablet":         ["Tablet computer"],
    "peluche":        ["Teddy bear"],
    "cepillo_dientes": ["Toothbrush"],
    "paraguas":       ["Umbrella"],
    "manzana":        ["Apple"],
    "naranja":        ["Orange (fruit)"],
    "pizza":          ["Pizza"],
    "tenedor":        ["Fork"],
    "moto":           ["Motorcycle"],
    "autobus":        ["Bus"],
    "camion":         ["Truck"],
    "avion":          ["Aircraft", "Fixed-wing aircraft"],
    "semaforo":       ["Traffic light"],
    "pajaro":         ["Bird"],
    "caballo":        ["Horse"],
    "cama":           ["Bed"],
    "sillon":         ["Couch"],
    "planta":         ["Houseplant"],
    "lampara":        ["Lamp"],
    "monitor":        ["Computer monitor"],
}
NOMBRES = list(CLASES)
