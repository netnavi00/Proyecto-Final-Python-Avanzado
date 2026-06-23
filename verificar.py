import sqlite3

def revisar_base_de_datos():
    conexion = sqlite3.connect("happy_burger.db")
    cursor = conexion.cursor()
    
    print("=== CONTENIDO DE LA TABLA CLIENTES ===")
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    for c in clientes:
        print(f"Clave: {c[0]} | Nombre: {c[1]} | Correo: {c[3]}")
        
    print("\n=== CONTENIDO DE LA TABLA MENU ===")
    cursor.execute("SELECT * FROM menu")
    productos = cursor.fetchall()
    for p in productos:
        print(f"Clave: {p[0]} | Producto: {p[1]} | Precio: ${p[2]:.2f}")
        
    print("\n=== CONTENIDO DE LA TABLA PEDIDOS ===")
    cursor.execute("SELECT * FROM pedido")
    pedidos = cursor.fetchall()
    for ped in pedidos:
        print(f"Pedido #{ped[0]} | Cliente: {ped[1]} | Producto: {ped[2]} | Total: ${ped[3]:.2f}")
        
    conexion.close()

if __name__ == "__main__":
    revisar_base_de_datos()