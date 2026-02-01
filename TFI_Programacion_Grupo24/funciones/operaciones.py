import tkinter as tk
from tkinter import ttk, messagebox
from datos.jsonutils import cargar_datos, guardar_datos
from utilidades.utilidades import crear_titulo, crear_boton, generar_id


# --- FUNCION AGREGAR PRODUCTOS Y PROVEEDORES ---
def mostrar_formulario_agregar(mostrar_frame_func, frame_padre, tipo, campos_requeridos, frame_retorno):
    datos = cargar_datos()
    lista = datos["productos"] if tipo == "producto" else datos["proveedores"]

    for widget in frame_padre.winfo_children():
        widget.destroy()  # limpia el frame, para q solo se muestre el formulario

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, f"AGREGAR {tipo.upper()}")

    form = tk.Frame(frame_padre)
    form.pack(pady=(20, 10), anchor="center")

    campos = {campo: tk.StringVar() for campo in campos_requeridos}  # se le asigna una variable de tkinter a cada campo

    for i, (etiqueta, var) in enumerate(campos.items()):  # estilos
        tk.Label(form, text=etiqueta + ":", font=("Arial", 10)).grid(row=i, column=0, sticky="e", padx=(0, 5), pady=12)
        tk.Entry(form, textvariable=var, font=("Arial", 10), width=40).grid(row=i, column=1, padx=(0, 0), pady=12)

    mensaje = tk.Label(frame_padre, text="", font=("Arial", 10))
    mensaje.pack(pady=(10, 5))

    def guardar():  # funcion para guardar en el json los datos del formulario y validaciones
        entrada = {campo: w.get().strip() for campo, w in campos.items()}

        if any(not valor for valor in entrada.values()):
            mensaje.config(text="Todos los campos son obligatorios.", fg="red")
            return

        if tipo == "producto":
            try:
                cantidad = int(entrada["Cantidad"])
                precio = int(entrada["Precio"])
                if cantidad < 0 or precio < 0:
                    raise ValueError
            except ValueError:
                mensaje.config(text="Los campos Cantidad y Precio deben ser números enteros positivos.", fg="red")
                return

            entrada["Cantidad"] = cantidad
            entrada["Precio"] = precio

        elif tipo == "proveedor":
            telefono = entrada.get("Telefono", "")
            if not telefono.isdigit():
                mensaje.config(text="El campo Teléfono debe contener solo números.", fg="red")
                return
            if len(telefono) != 10:
                mensaje.config(text="El campo Teléfono debe tener exactamente 10 dígitos (sin código de país).",
                               fg="red")
                return

        entrada["ID"] = generar_id(lista)
        lista.append(entrada)
        guardar_datos(datos)

        mensaje.config(text=f"{tipo.capitalize()} guardado correctamente.", fg="green")
        for campo_widget in campos.values():
            campo_widget.set("")

    crear_boton(frame_padre, f"Guardar {tipo}", guardar)
    crear_boton(
        frame_padre,
        f"Volver al menú de {'Productos' if tipo == 'producto' else 'Proveedores'}",
        lambda: mostrar_frame_func(frame_retorno)
    )


# --- FUNCION LISTADO ---
def listar_elementos(mostrar_frame_func, frame_padre, tipo, frame_menu):
    datos = cargar_datos()

    for widget in frame_padre.winfo_children():
        widget.destroy()

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, f"LISTADO DE {tipo.upper()}S")

    # campo de búsqueda (solo para productos y proveedores)
    busqueda_var = None
    if tipo in ["producto", "proveedor"]:
        busqueda_var = tk.StringVar()
        frame_busqueda = tk.Frame(frame_padre)
        frame_busqueda.pack(pady=10)

        tk.Label(frame_busqueda, text="Buscar por nombre:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        entry_busqueda = tk.Entry(frame_busqueda, textvariable=busqueda_var, width=40, font=("Arial", 10))
        entry_busqueda.pack(side=tk.LEFT)

    mensaje_sin_resultados = tk.Label(frame_padre, text="", fg="red", font=("Arial", 10))
    mensaje_sin_resultados.pack()

    tree = ttk.Treeview(frame_padre, show="headings")
    tree.pack(pady=10)

    if tipo == "producto":
        columnas = ("ID", "Nombre", "Marca", "Cantidad", "Precio")
        tree["columns"] = columnas
        for col in columnas:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        def cargar_datos_filtrados():
            tree.delete(*tree.get_children())
            texto = busqueda_var.get().lower()
            coincidencias = 0
            for item in datos["productos"]:
                if texto in item["Nombre"].lower():
                    tree.insert("", tk.END, values=(item["ID"], item["Nombre"], item["Marca"],
                                                    item["Cantidad"], item["Precio"]))
                    coincidencias += 1
            if coincidencias == 0 and texto:
                mensaje_sin_resultados.config(text="No se encontró ningún producto con ese nombre.")
            else:
                mensaje_sin_resultados.config(text="")

    elif tipo == "proveedor":
        columnas = ("ID", "Nombre", "Producto", "Marca", "Telefono")
        tree["columns"] = columnas
        for col in columnas:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        def cargar_datos_filtrados():
            tree.delete(*tree.get_children())
            texto = busqueda_var.get().lower()
            coincidencias = 0
            for item in datos["proveedores"]:
                if texto in item.get("Nombre", "").lower():
                    tree.insert("", tk.END, values=(
                        item.get("ID", ""),
                        item.get("Nombre", ""),
                        item.get("Producto", ""),
                        item.get("Marca", ""),
                        item.get("Telefono", ""),
                    ))
                    coincidencias += 1
            if coincidencias == 0 and texto:
                mensaje_sin_resultados.config(text="No se encontró ningún proveedor con ese nombre.")
            else:
                mensaje_sin_resultados.config(text="")

    elif tipo == "venta":
        columnas = ("ID", "Productos", "Total")
        tree["columns"] = columnas
        tree.heading("ID", text="ID")
        tree.column("ID", width=50)
        tree.heading("Productos", text="Productos")
        tree.column("Productos", width=400)
        tree.heading("Total", text="Total")
        tree.column("Total", width=100)

        for venta in datos["ventas"]:
            productos_str = ", ".join(
                f"{p['nombre']} (x{p['cantidad']})" for p in venta.get("productos", []))
            tree.insert("", tk.END, values=(venta["ID"], productos_str, venta.get("total", 0)))
        cargar_datos_filtrados = None  # no aplica

    else:
        tk.Label(frame_padre, text="Tipo inválido para listado.", fg="red").pack()
        return

    # activar búsqueda solo para producto o proveedor
    if cargar_datos_filtrados and busqueda_var:
        cargar_datos_filtrados()
        busqueda_var.trace_add("write", lambda *args: cargar_datos_filtrados())

    crear_boton(frame_padre, "Volver al menú principal", lambda: mostrar_frame_func(frame_menu))


# --- FUNCION ELIMINAR ---
def eliminar_elemento(mostrar_frame_func, frame_padre, tipo, frame_menu):
    datos = cargar_datos()

    for widget in frame_padre.winfo_children():
        widget.destroy()

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, f"ELIMINAR {tipo.upper()}")

    tipo_plural = {
        "producto": "productos",
        "proveedor": "proveedores",
        "venta": "ventas"
    }[tipo]

    if tipo == "producto":
        columnas = ("ID", "Nombre", "Marca", "Cantidad", "Precio")
    elif tipo == "proveedor":
        columnas = ("ID", "Nombre", "Producto", "Marca", "Telefono")
    elif tipo == "venta":
        columnas = ("ID", "Productos", "Total")
    else:
        tk.Label(frame_padre, text="Tipo inválido para eliminar.", fg="red").pack()
        return

    tree = ttk.Treeview(frame_padre, columns=columnas, show="headings")
    for col in columnas:
        tree.heading(col, text=col)
        if tipo == "venta" and col == "Productos":
            tree.column(col, width=300)  # ancho mayor para productos en ventas
        else:
            tree.column(col, width=150 if tipo != "producto" else 100)

    tree.pack(pady=20)

    def cargar_datos_tree():
        for row in tree.get_children():
            tree.delete(row)

        if tipo == "producto":
            for item in datos["productos"]:
                tree.insert("", tk.END,
                            values=(item["ID"], item["Nombre"], item["Marca"], item["Cantidad"], item["Precio"]))
        elif tipo == "proveedor":
            for item in datos["proveedores"]:
                tree.insert("", tk.END, values=(
                    item.get("ID", ""),
                    item.get("Nombre", ""),
                    item.get("Producto", ""),
                    item.get("Marca", ""),
                    item.get("Telefono", ""),
                ))
        elif tipo == "venta":
            for venta in datos["ventas"]:
                productos_str = ", ".join(f"{p['nombre']} (x{p['cantidad']})" for p in venta.get("productos", []))
                tree.insert("", tk.END, values=(venta["ID"], productos_str, venta.get("total", 0)))

    cargar_datos_tree()

    # --- combobox ---
    def generar_opciones():
        opciones = []
        for elem in datos[tipo_plural]:
            if tipo == "venta":
                productos_str = ", ".join(f"{p['nombre']} (x{p['cantidad']})" for p in elem.get("productos", []))
                texto = f"{elem['ID']} - {productos_str}"
            else:
                texto = f"{elem['ID']} - {elem.get('Nombre', '')}"
            opciones.append(texto)
        return opciones

    frame_combo = tk.Frame(frame_padre)
    frame_combo.pack(pady=10)

    tk.Label(frame_padre, text="Seleccione aquí el que desea eliminar", font=("Arial", 10)).pack(pady=(10, 0))

    seleccion_var = tk.StringVar()
    combo = ttk.Combobox(frame_padre, textvariable=seleccion_var, values=generar_opciones(), state="readonly", width=50)
    combo.pack(pady=5)

    mensaje_estado = tk.Label(frame_padre, text="", fg="green")
    mensaje_estado.pack(pady=5)

    def refrescar_lista():
        combo['values'] = generar_opciones()
        seleccion_var.set("")
        cargar_datos_tree()

    def eliminar_seleccion():
        seleccion = seleccion_var.get()
        if not seleccion:
            mensaje_estado.config(text="Seleccione un elemento para eliminar.", fg="red")
            return

        id_seleccionado = int(seleccion.split(" - ")[0])

        confirmar = messagebox.askyesno("Confirmar eliminación",
                                        f"¿Esta seguro que desea eliminar el {tipo} seleccionado?")
        if not confirmar:
            return

        lista_datos = datos[tipo_plural]
        for i, elem in enumerate(lista_datos):
            if elem["ID"] == id_seleccionado:
                del lista_datos[i]
                break

        guardar_datos(datos)
        datos_actualizados = cargar_datos()
        datos.clear()
        datos.update(datos_actualizados)

        mensaje_estado.config(text=f"{tipo.capitalize()} eliminado correctamente.")

        refrescar_lista()

    crear_boton(frame_padre, "Eliminar seleccionado", eliminar_seleccion)
    crear_boton(frame_padre, "Volver al menú principal", lambda: mostrar_frame_func(frame_menu))


# --- FUNCION EDITAR PROVEEDORES Y PRODUCTOS ----
def editar_elemento(mostrar_frame_func, frame_padre, tipo, frame_retorno):
    #Cargar los datos:
    datos = cargar_datos()
    tipo_plural = {"producto": "productos", "proveedor": "proveedores"}[tipo]
    lista = datos[tipo_plural]

    #Limpiar la pantalla e iniciar la interfaz de edición:
    for widget in frame_padre.winfo_children():
        widget.destroy()

    mostrar_frame_func(frame_padre)
    crear_titulo(frame_padre, f"EDITAR {tipo.upper()}")

    if tipo == "producto":
        columnas = ("ID", "Nombre", "Marca", "Cantidad", "Precio")
        campos = ["Nombre", "Marca", "Cantidad", "Precio"]
    elif tipo == "proveedor":
        columnas = ("ID", "Nombre", "Producto", "Marca", "Telefono")
        campos = ["Nombre", "Producto", "Marca", "Telefono"]
    else:
        return

    tk.Label(frame_padre, text="Seleccione un elemento y cargue la selección",
             font=("Arial", 10), anchor="w").pack(pady=(10, 0))

    #Mostrar la lista en pantalla:
    tree = ttk.Treeview(frame_padre, columns=columnas, show="headings")
    for col in columnas:
        tree.heading(col, text=col)
        if col == "Nombre":
            tree.column(col, width=200)  # más ancho para 'Nombre'
        else:
            tree.column(col, width=100)
    for item in lista:
        valores = tuple(item.get(k, "") for k in columnas)
        tree.insert("", tk.END, values=valores)
    tree.pack(pady=10)

    tk.Label(frame_padre, text="Modifique los campos deseados:",
             font=("Arial", 10)).pack()

    entradas = {}
    frame_edit = tk.Frame(frame_padre)
    frame_edit.pack(pady=10)

    #Crear el formulario de edición:
    for i, campo in enumerate(campos):
        tk.Label(frame_edit, text=campo + ":").grid(row=i, column=0, sticky="e", padx=5, pady=5)
        entrada = tk.Entry(frame_edit, width=30)
        entrada.grid(row=i, column=1, padx=5, pady=5)
        entradas[campo] = entrada

    mensaje = tk.Label(frame_padre, text="", fg="red")
    mensaje.pack()

    def cargar_datos_edicion():
        seleccion = tree.focus()
        if not seleccion:
            mensaje.config(text="Seleccioná un elemento.")
            return
        item = tree.item(seleccion)
        valores = item["values"]
        for i, campo in enumerate(campos):
            entradas[campo].delete(0, tk.END)
            entradas[campo].insert(0, valores[i + 1])

    def guardar_cambios():
        seleccion = tree.focus()
        if not seleccion:
            mensaje.config(text="Seleccioná un elemento.")
            return
        item = tree.item(seleccion)
        id_edit = item["values"][0]

        for elem in lista:
            if elem["ID"] == id_edit:
                for campo in campos:
                    nuevo_valor = entradas[campo].get().strip()
                    if campo in ["Cantidad", "Precio"] and tipo == "producto":
                        try:
                            nuevo_valor = int(nuevo_valor)
                        except ValueError:
                            mensaje.config(text=f"{campo} debe ser un número.")
                            return
                    if campo == "Telefono" and tipo == "proveedor":
                        if not nuevo_valor.isdigit() or len(nuevo_valor) != 10:
                            mensaje.config(text="Teléfono debe tener 10 dígitos.")
                            return
                    elem[campo] = nuevo_valor
                break

        guardar_datos(datos)
        editar_elemento(mostrar_frame_func, frame_padre, tipo, frame_retorno)

    crear_boton(frame_padre, "Cargar Selección", cargar_datos_edicion)
    crear_boton(frame_padre, "Guardar Cambios", guardar_cambios)
    crear_boton(frame_padre, "Volver al Menú", lambda: mostrar_frame_func(frame_retorno))
