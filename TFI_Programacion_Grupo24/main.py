import tkinter as tk
from datos.jsonutils import inicializar_archivo
from utilidades.utilidades import crear_titulo, crear_boton

from funciones.operaciones import (
    mostrar_formulario_agregar,
    listar_elementos,
    eliminar_elemento,
    editar_elemento,
)
from funcionesventas.operaciones import (
    mostrar_formulario_venta,
    editar_venta,
    mostrar_reportes,
)


# --- VENTANA PRINCIPAL ---
ventana = tk.Tk()
ventana.title("Sistema de Gestión")
ventana.geometry("800x800")

# --- DEFINICIÓN DE TODOS LOS FRAMES ---
# MENUS
frame_menu = tk.Frame(ventana)
frame_productos = tk.Frame(ventana)
frame_proveedores = tk.Frame(ventana)
frame_ventas = tk.Frame(ventana)
frame_reportes = tk.Frame(ventana)

# FORMULARIOS
frame_formulario_productos = tk.Frame(ventana)
frame_formulario_proveedores = tk.Frame(ventana)
frame_formulario_ventas = tk.Frame(ventana)

# LISTADOS
frame_listado_productos = tk.Frame(ventana)
frame_listado_proveedores = tk.Frame(ventana)
frame_listado_ventas = tk.Frame(ventana)

# ELIMINAR
frame_eliminar_producto = tk.Frame(ventana)
frame_eliminar_proveedor = tk.Frame(ventana)
frame_eliminar_venta = tk.Frame(ventana)

# EDITAR
frame_editar_producto = tk.Frame(ventana)
frame_editar_proveedor = tk.Frame(ventana)
frame_editar_venta = tk.Frame(ventana)


# se define aca en main.py para tener acceso a la lista de todos los frames
ALL_FRAMES = [
    frame_menu, frame_proveedores, frame_productos, frame_ventas,
    frame_formulario_productos, frame_formulario_proveedores, frame_listado_proveedores,
    frame_listado_ventas, frame_listado_productos, frame_formulario_ventas,
    frame_eliminar_producto, frame_eliminar_proveedor, frame_eliminar_venta,
    frame_editar_producto, frame_editar_proveedor, frame_editar_venta, frame_reportes
]


def mostrar_frame(frame):
    for f in ALL_FRAMES:
        f.pack_forget()
    frame.pack(fill="both", expand=True)


# --- CONFIGURACIÓN DE LOS MENÚS ---

# --- FRAME MENU PRINCIPAL ---
crear_titulo(frame_menu, "ALMACEN DEL VALLE")
crear_boton(frame_menu, "Productos", lambda: mostrar_frame(frame_productos))
crear_boton(frame_menu, "Proveedores", lambda: mostrar_frame(frame_proveedores))
crear_boton(frame_menu, "Ventas", lambda: mostrar_frame(frame_ventas))
crear_boton(frame_menu, "Reportes", lambda: mostrar_reportes(mostrar_frame, frame_reportes, frame_menu))
crear_boton(frame_menu, "SALIR", ventana.destroy, bg="#B2B3B4", fg="black", active_bg="#2c3e50", active_fg="white")

# --- FRAME PRODUCTOS ---
crear_titulo(frame_productos, "GESTIÓN DE PRODUCTOS")
crear_boton(frame_productos, "Agregar Producto",
            lambda: mostrar_formulario_agregar(mostrar_frame, frame_formulario_productos, "producto",
                                               ["Nombre", "Marca", "Cantidad", "Precio"], frame_productos))
crear_boton(frame_productos, "Editar Producto", lambda: editar_elemento(mostrar_frame, frame_editar_producto, "producto", frame_productos))
crear_boton(frame_productos, "Eliminar Producto", lambda: eliminar_elemento(mostrar_frame, frame_eliminar_producto, "producto", frame_menu))
crear_boton(frame_productos, "Listado de Productos", lambda: listar_elementos(mostrar_frame, frame_listado_productos, "producto", frame_menu))
crear_boton(frame_productos, "VOLVER AL MENÚ PRINCIPAL", lambda: mostrar_frame(frame_menu), bg="#B2B3B4", fg="black", active_bg="#2c3e50", active_fg="white")

# --- FRAME PROVEEDORES ---
crear_titulo(frame_proveedores, "GESTIÓN DE PROVEEDORES")
crear_boton(frame_proveedores, "Agregar Proveedor",
            lambda: mostrar_formulario_agregar(mostrar_frame, frame_formulario_proveedores, "proveedor",
                                               ["Nombre", "Producto", "Marca", "Telefono"], frame_proveedores))
crear_boton(frame_proveedores, "Editar Proveedor", lambda: editar_elemento(mostrar_frame, frame_editar_proveedor, "proveedor", frame_proveedores))
crear_boton(frame_proveedores, "Eliminar Proveedor", lambda: eliminar_elemento(mostrar_frame, frame_eliminar_proveedor, "proveedor", frame_menu))
crear_boton(frame_proveedores, "Listado de Proveedores", lambda: listar_elementos(mostrar_frame, frame_listado_proveedores, "proveedor", frame_menu))
crear_boton(frame_proveedores, "VOLVER AL MENÚ PRINCIPAL", lambda: mostrar_frame(frame_menu), bg="#B2B3B4", fg="black", active_bg="#2c3e50", active_fg="white")

# --- FRAME VENTAS ---
crear_titulo(frame_ventas, "GESTIÓN DE VENTAS")
crear_boton(frame_ventas, "Agregar Venta", lambda: mostrar_formulario_venta(mostrar_frame, frame_formulario_ventas, frame_ventas))
crear_boton(frame_ventas, "Editar Venta", lambda: editar_venta(mostrar_frame, frame_editar_venta, frame_ventas))
crear_boton(frame_ventas, "Eliminar Venta", lambda: eliminar_elemento(mostrar_frame, frame_eliminar_venta, "venta", frame_menu))
crear_boton(frame_ventas, "Listado de Ventas", lambda: listar_elementos(mostrar_frame, frame_listado_ventas, "venta", frame_menu))
crear_boton(frame_ventas, "VOLVER AL MENÚ PRINCIPAL", lambda: mostrar_frame(frame_menu), bg="#B2B3B4", fg="black", active_bg="#2c3e50", active_fg="white")


# --- INICIO DE LA APLICACIÓN ---
if __name__ == "__main__":
    inicializar_archivo()
    mostrar_frame(frame_menu)  # mostrar el menú principal al iniciar
    ventana.mainloop()
