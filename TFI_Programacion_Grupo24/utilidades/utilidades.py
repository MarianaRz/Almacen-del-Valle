import os
import tkinter as tk
from datetime import datetime


def generar_id(lista):
    if not lista:
        return 1
    ids_existentes = [elem.get("ID", 0) for elem in lista]
    return max(ids_existentes) + 1


def generar_ticket_venta(venta):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ticket = [
        "=== RECIBO DE VENTA ===",
        f"Fecha: {now}",
        f"ID Venta: {venta['ID']}",
        "--------------------------"
    ]
    for item in venta["productos"]:
        ticket.append(f"{item['nombre']} x{item['cantidad']} - ${item['precio_unitario']} c/u")
    ticket.append("--------------------------")
    ticket.append(f"TOTAL: ${venta['total']}")
    ticket.append("==========================")

    os.makedirs("../ventas", exist_ok=True)
    ruta = f"ventas/venta_{venta['ID']}_ticket.txt"
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write("\n".join(ticket))


def crear_titulo(frame, texto):
    titulo = tk.Label(frame, text=texto, font=("Arial", 20))
    titulo.pack(pady=15)  # coloca el titulo dentro del frame
    return titulo


def crear_boton(frame, texto, comando=None):
    boton = tk.Button(frame, text=texto, font=("Arial", 9), width=30, height=2, command=comando)
    boton.pack(pady=5)  # coloca un boton dentro del frame
    return boton

def crear_boton(frame, texto, comando=None, bg="#ffffff", fg="black", active_bg="#cceeff", active_fg="black"):
    boton = tk.Button(frame, text=texto, font=("Arial", 9), width=30, height=2, command=comando, bg=bg, fg=fg, activebackground=active_bg, activeforeground=active_fg)
    boton.pack(pady=5)  # coloca un boton dentro del frame
    return boton