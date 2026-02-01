import json
import os

ARCHIVO_JSON = "datos.json"


def inicializar_archivo():
    if not os.path.exists(ARCHIVO_JSON):
        datos_iniciales = {
            "productos": [],
            "proveedores": [],
            "ventas": []
        }
        with open(ARCHIVO_JSON, "w", encoding="utf-8") as archivo:
            json.dump(datos_iniciales, archivo, indent=4, ensure_ascii=False)


def guardar_datos(datos):
    with open(ARCHIVO_JSON, 'w', encoding='utf-8') as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)


def cargar_datos():
    with open(ARCHIVO_JSON, 'r', encoding='utf-8') as archivo:
        return json.load(archivo)
