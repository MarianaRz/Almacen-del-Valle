import tkinter as tk
from tkinter import ttk, messagebox
from datos.jsonutils import cargar_datos, guardar_datos
from utilidades.utilidades import crear_titulo, crear_boton, generar_id, generar_ticket_venta


# --- FUNCION AGREGAR VENTA ---
def mostrar_formulario_venta(mostrar_frame_func, frame_padre, frame_retorno):
    datos = cargar_datos()
    productos = datos["productos"]
    ventas = datos["ventas"]

    for widget in frame_padre.winfo_children():
        widget.destroy()  # limpia el frame para mostrar solo el formulario

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, "AGREGAR VENTA")

    # tabla de productos disponibles y configuracion de estilo
    tree = ttk.Treeview(frame_padre, columns=("ID", "Nombre", "Marca", "Cantidad", "Precio"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Nombre", text="Nombre")
    tree.heading("Marca", text="Marca")
    tree.heading("Cantidad", text="Stock")
    tree.heading("Precio", text="Precio")
    tree.column("ID", width=40)
    tree.column("Nombre", width=130)
    tree.column("Marca", width=100)
    tree.column("Cantidad", width=80)
    tree.column("Precio", width=80)
    tree.pack(pady=(0, 20))

    for producto in productos:  # crea una fila por cada producto para poner en la tabla
        tree.insert("", tk.END, values=(producto["ID"], producto["Nombre"], producto["Marca"],
                                        producto["Cantidad"], producto["Precio"]))

    # frame aparte para productos
    frame_prod = tk.Frame(frame_padre)
    frame_prod.pack(pady=(0, 10))

    # menu desplegable de productos
    tk.Label(frame_prod, text="Producto:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=5)
    nombres_productos = [p["Nombre"] for p in productos if p["Cantidad"] > 0]  # lista productos
    producto_var = tk.StringVar()  # guarda el producto seleccionado
    producto_menu = ttk.Combobox(frame_prod, textvariable=producto_var, values=nombres_productos,
                                 state="readonly", width=35)
    producto_menu.grid(row=0, column=1, pady=5)

    # frame aparte para cantidad
    frame_cantidad = tk.Frame(frame_padre)
    frame_cantidad.pack(pady=(0, 10))

    # menu despeglable para cantidad
    tk.Label(frame_cantidad, text="Cantidad:", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
    cantidad_cb = ttk.Combobox(frame_cantidad, values=[str(i) for i in range(1, 11)], width=5, state="readonly")
    cantidad_cb.current(0)
    cantidad_cb.grid(row=1, column=1, pady=5)

    mensaje = tk.Label(frame_padre, text="", fg="green", font=("Arial", 10))
    mensaje.pack(pady=(0, 10))

    productos_seleccionados = []

    # cuadro que muestra los productos que se van agregando
    texto_seleccionados = tk.Text(frame_padre, height=8, width=70, state=tk.DISABLED, font=("Arial", 10))
    texto_seleccionados.pack(pady=(0, 15))

    def actualizar_texto():
        texto_seleccionados.config(state=tk.NORMAL)  # configuracion para poder editar el cuadro
        texto_seleccionados.delete("1.0", tk.END)  # limpia el widget
        for p in productos_seleccionados:
            linea = f"{p['nombre']} - Cantidad: {p['cantidad']} - Precio unitario: ${p['precio_unitario']}\n"
            texto_seleccionados.insert(tk.END, linea)  # inserta el producto abajo del anterior
        texto_seleccionados.config(state=tk.DISABLED)  # configuracion para que no se pueda editar

    def agregar_producto():
        nombre = producto_var.get()
        if not nombre:
            mensaje.config(text="Debe seleccionar un producto.", fg="red")
            return

        cantidad = int(cantidad_cb.get())

        producto_encontrado = next((p for p in productos if p["Nombre"] == nombre), None)
        if not producto_encontrado:
            mensaje.config(text="Producto no encontrado.", fg="red")
            return

        if cantidad > producto_encontrado["Cantidad"]:
            mensaje.config(text=f"Stock insuficiente. Quedan {producto_encontrado['Cantidad']}.", fg="red")
            return

        # agrega los datos al listado temporal
        productos_seleccionados.append({
            "nombre": producto_encontrado["Nombre"],
            "cantidad": cantidad,
            "precio_unitario": producto_encontrado["Precio"]
        })

        # descuenta el stock para que no se pueda usar más de lo que queda
        producto_encontrado["Cantidad"] -= cantidad

        mensaje.config(text=f"{nombre} agregado a la venta.", fg="green")
        producto_var.set("")  # limpia el combobox
        cantidad_cb.current(0)  # vuelve a poner la cantidad en 1

        actualizar_texto()
        # actualiza la tabla de productos disponible
        for i in tree.get_children():
            tree.delete(i)
        for producto_encontrado in productos:
            if producto_encontrado["Cantidad"] > 0:  # solo muestra si hay stock
                tree.insert("", tk.END, values=(producto_encontrado["ID"], producto_encontrado["Nombre"],
                                                producto_encontrado["Marca"], producto_encontrado["Cantidad"],
                                                producto_encontrado["Precio"]))

    def guardar_venta():
        if not productos_seleccionados:
            mensaje.config(text="No hay productos en la venta.", fg="red")
            return

        total = sum(p["cantidad"] * p["precio_unitario"] for p in productos_seleccionados)
        nueva_venta = {
            "ID": generar_id(ventas),
            "productos": productos_seleccionados.copy(),
            "total": total
        }
        ventas.append(nueva_venta)
        guardar_datos(datos)
        generar_ticket_venta(nueva_venta)

        ruta = f"ventas/venta_{nueva_venta['ID']}_ticket.txt"
        with open(ruta, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()

        ventana_ticket = tk.Toplevel()
        ventana_ticket.title(f"Ticket Venta {nueva_venta['ID']}")
        ventana_ticket.geometry("400x300")

        texto = tk.Text(ventana_ticket, font=("Arial", 10))
        texto.insert(tk.END, contenido)
        texto.config(state=tk.DISABLED)
        texto.pack(fill="both", expand=True, padx=10, pady=10)

        mensaje.config(text="Venta guardada correctamente.", fg="green")
        productos_seleccionados.clear()
        actualizar_texto()

    crear_boton(frame_padre, "Agregar producto a la venta", agregar_producto)
    crear_boton(frame_padre, "Guardar venta", guardar_venta)
    crear_boton(frame_padre, "Volver al menu de ventas", lambda: mostrar_frame_func(frame_retorno))


# --- FUNCION EDITAR VENTA ---
def editar_venta(mostrar_frame_func, frame_padre, frame_retorno):
    #Cargar ventas y productos:
    datos = cargar_datos()
    ventas = datos["ventas"]
    productos = datos["productos"]

    for widget in frame_padre.winfo_children():
        widget.destroy()

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, "EDITAR VENTA")

    tk.Label(frame_padre, text="Seleccione un elemento y cargue la selección",
            font=("Arial", 10), anchor="w").pack(pady=(10, 0))

    tree = ttk.Treeview(frame_padre, columns=("ID", "Productos", "Total"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Productos", text="Productos")
    tree.heading("Total", text="Total")
    tree.column("ID", width=50)
    tree.column("Productos", width=400)
    tree.column("Total", width=100)

    #Mostrar ventas en una tabla:
    for venta in ventas:
        productos_str = ", ".join(f"{p['nombre']} (x{p['cantidad']})" for p in venta.get("productos", []))
        tree.insert("", tk.END, values=(venta["ID"], productos_str, venta.get("total", 0)))

    tree.pack(pady=10)

    tk.Label(frame_padre, text="Modifique los campos deseados:",
             font=("Arial", 10)).pack()

    #Área de texto para editar productos de la venta:
    productos_var = tk.Text(frame_padre, height=8, width=60, font=("Arial", 10))
    productos_var.pack(pady=10)
    productos_var.insert(tk.END, "Ejemplo: Producto1:2\nProducto2:3")

    original_editar_venta = lambda: editar_venta(mostrar_frame_func, frame_padre, frame_retorno)

    def cargar_seleccion():
        seleccion = tree.focus()
        if not seleccion:
            messagebox.showerror("Error", "Seleccioná una venta.")
            return
        item = tree.item(seleccion)
        id_seleccionado = item["values"][0]
        for venta in ventas:
            if venta["ID"] == id_seleccionado:
                texto = ""
                for p in venta["productos"]:
                    texto += f"{p['nombre']}:{p['cantidad']}\n"
                productos_var.delete("1.0", tk.END)
                productos_var.insert(tk.END, texto)
                messagebox.showinfo("Edición", f"Editando venta ID {id_seleccionado}")
                break

    def guardar_edicion():
        seleccion = tree.focus()
        if not seleccion:
            messagebox.showerror("Error", "Seleccioná una venta.")
            return
        item = tree.item(seleccion)
        id_seleccionado = item["values"][0]
        venta_actual = next((v for v in ventas if v["ID"] == id_seleccionado), None)
        if not venta_actual:
            messagebox.showerror("Error", "Venta no encontrada.")
            return

        #Reponer stock anterior
        for p in venta_actual["productos"]:
            prod_stock = next((prod for prod in productos if prod["Nombre"] == p["nombre"]), None)
            if prod_stock:
                prod_stock["Cantidad"] += p["cantidad"]

        nueva_lista = []
        total = 0
        lineas = productos_var.get("1.0", tk.END).strip().split("\n")
        for linea in lineas:
            try:
                #Leer nuevos datos y validar:
                nombre, cantidad_str = linea.split(":")
                nombre = nombre.strip()
                cantidad = int(cantidad_str.strip())
                if cantidad <= 0:
                    raise ValueError
            except:
                messagebox.showerror("Error", "Formato incorrecto. Usá Nombre:Cantidad")
                return

            producto = next((p for p in productos if p["Nombre"] == nombre), None)
            if not producto:
                messagebox.showerror("Error", f"Producto '{nombre}' no encontrado.")
                return
            if producto["Cantidad"] < cantidad:
                messagebox.showerror("Error", f"Stock insuficiente para '{nombre}'. Quedan {producto['Cantidad']}.")
                return

            #Armar la nueva lista de productos:
            nueva_lista.append({
                "nombre": producto["Nombre"],
                "cantidad": cantidad,
                "precio_unitario": producto["Precio"]
            })

            producto["Cantidad"] -= cantidad
            total += cantidad * producto["Precio"]

        #Actualizar el total y guardar:
        venta_actual["productos"] = nueva_lista
        venta_actual["total"] = total

        guardar_datos(datos)
        messagebox.showinfo("Éxito", "Venta actualizada y stock ajustado correctamente.")
        original_editar_venta()

    crear_boton(frame_padre, "Cargar Selección", cargar_seleccion)
    crear_boton(frame_padre, "Guardar Cambios", guardar_edicion)
    crear_boton(frame_padre, "Volver al menú de Ventas", lambda: mostrar_frame_func(frame_retorno))


# --- FUNCION REPORTES ---
def mostrar_reportes(mostrar_frame_func, frame_padre, frame_menu):
    datos = cargar_datos()
    productos = datos["productos"]
    ventas = datos["ventas"]

    for widget in frame_padre.winfo_children():
        widget.destroy()

    def productos_mas_vendidos():
        contador = {}
        for venta in ventas:
            for p in venta["productos"]:
                contador[p["nombre"]] = contador.get(p["nombre"], 0) + p["cantidad"]
        if not contador:
            return "Sin ventas registradas."
        max_cantidad = max(contador.values())
        return ", ".join([f"{k} ({v})" for k, v in contador.items() if v == max_cantidad])

    def productos_menos_vendidos():
        contador = {}
        for venta in ventas:
            for p in venta["productos"]:
                contador[p["nombre"]] = contador.get(p["nombre"], 0) + p["cantidad"]
        if not contador:
            return "Sin ventas registradas."
        min_cantidad = min(contador.values())
        return ", ".join([f"{k} ({v})" for k, v in contador.items() if v == min_cantidad])

    def productos_stock_bajo():
        bajos = [f"{p['Nombre']} (Stock: {p['Cantidad']})" for p in productos if p["Cantidad"] < 10]
        return "\n".join(bajos) if bajos else "Todos los productos tienen buen stock."

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, "REPORTE DE INVENTARIO Y VENTAS")

    info = tk.Text(frame_padre, width=70, height=15, font=("Arial", 10))
    info.pack(pady=10)

    reporte = f"""
Producto(s) más vendido: {productos_mas_vendidos()}\n
Producto(s) menos vendido: {productos_menos_vendidos()}

Productos con stock bajo (<10 unidades):
{productos_stock_bajo()}
"""
    info.insert(tk.END, reporte)
    info.config(state=tk.DISABLED)

    crear_boton(frame_padre, "Volver al menú principal", lambda: mostrar_frame_func(frame_menu))
