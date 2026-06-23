from CRUD.clientes import Clientes
from CRUD.menu import Menu
from CRUD.pedido import Pedido

# Instancias de los controladores
control_clientes = Clientes()
control_menu = Menu()
control_pedidos = Pedido()

def mostrar_menu_principal():
    """Muestra el menú principal en la consola."""
    print("\n" + "="*35)
    print("      HAPPY BURGER SYSTEM          ")
    print("="*35)
    print("a. Pedidos")
    print("b. Clientes (CRUD)")
    print("c. Menú (CRUD)")
    print("d. Salir")
    print("="*35)

def gestionar_clientes():
    """Submenú para las operaciones de Clientes."""
    print("\n--- GESTIÓN DE CLIENTES ---")
    print("1. Agregar Cliente")
    print("2. Eliminar Cliente")
    print("3. Actualizar Cliente")
    print("4. Volver al menú principal")
    opc = input("Seleccione una opción (1-4): ").strip()

    if opc == '1':
        clave = input("Clave del cliente: ")
        nombre = input("Nombre completo: ")
        direccion = input("Dirección: ")
        correo = input("Correo electrónico: ")
        telefono = input("Teléfono: ")
        if control_clientes.agregar_cliente(clave, nombre, direccion, correo, telefono):
            print("✅ Cliente guardado en la base de datos.")
    elif opc == '2':
        clave = input("Ingrese la clave del cliente a eliminar: ")
        control_clientes.eliminar_cliente(clave)
        print("🗑️ Registro eliminado (si existía).")
    elif opc == '3':
        clave = input("Ingrese la clave del cliente a actualizar: ")
        nombre = input("Nuevo nombre: ")
        direccion = input("Nueva dirección: ")
        correo = input("Nuevo correo: ")
        telefono = input("Nuevo teléfono: ")
        control_clientes.actualizar_cliente(clave, nombre, direccion, correo, telefono)
        print("🔄 Registro actualizado.")

def gestionar_menu():
    """Submenú para las operaciones del Menú de productos."""
    print("\n--- GESTIÓN DEL MENÚ DE PRODUCTOS ---")
    print("1. Agregar Producto")
    print("2. Eliminar Producto")
    print("3. Actualizar Producto")
    print("4. Volver al menú principal")
    opc = input("Seleccione una opción (1-4): ").strip()

    if opc == '1':
        clave = input("Clave del producto (ej. H01): ")
        nombre = input("Nombre del producto (ej. Cheeseburger): ")
        try:
            precio = float(input("Precio ($): "))
            if control_menu.agregar_producto(clave, nombre, precio):
                print("✅ Producto agregado al menú.")
        except ValueError:
            print("❌ Precio inválido.")
    elif opc == '2':
        clave = input("Ingrese la clave del producto a eliminar: ")
        control_menu.eliminar_producto(clave)
        print("🗑️ Producto eliminado (si existía).")
    elif opc == '3':
        clave = input("Ingrese la clave del producto a actualizar: ")
        nombre = input("Nuevo nombre: ")
        try:
            precio = float(input("Nuevo precio ($): "))
            control_menu.actualizar_producto(clave, nombre, precio)
            print("🔄 Producto actualizado.")
        except ValueError:
            print("❌ Precio inválido.")

def gestionar_pedidos():
    """Módulo para generar pedidos y tickets."""
    print("\n--- REGISTRO DE PEDIDOS ---")
    cliente_clave = input("Ingrese la clave del cliente: ")
    producto_clave = input("Ingrese la clave del producto a solicitar: ")
    # Ejecuta la consulta cruzada en la BD e imprime el ticket txt
    control_pedidos.crear_pedido(cliente_clave, producto_clave)

def controlar_flujo():
    """Controlador de flujo principal de la aplicación."""
    while True:
        mostrar_menu_principal()
        opcion = input("Seleccione una opción (a-d): ").strip().lower()

        if opcion == 'a':
            gestionar_pedidos()
        elif opcion == 'b':
            gestionar_clientes()
        elif opcion == 'c':
            gestionar_menu()
        elif opcion == 'd':
            print("\n¡Gracias por usar Happy Burger System! Saliendo...")
            break
        else:
            print("\n❌ Opción no válida. Intente de nuevo.")

if __name__ == "__main__":
    controlar_flujo()