import sqlite3

def conectar():
    """Establece conexión con la base de datos SQLite."""
    return sqlite3.connect("happy_burger.db")

def crear_tablas():
    """Crea las tablas de Clientes, Menú y Pedidos si no existen."""
    conexion = conectar()
    cursor = conexion.cursor()
    
    # 1. Tabla Clientes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            clave TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            direccion TEXT,
            correo_electronico TEXT,
            telefono TEXT
        )
    """)
    
    # 2. Tabla Menú
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            clave TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL
        )
    """)
    
    # 3. Tabla Pedido
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedido (
            pedido INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            producto TEXT NOT NULL,
            precio REAL NOT NULL
        )
    """)
    
    conexion.commit()
    conexion.close()

# Ejecutar la creación de tablas al cargar el módulo
if __name__ == "__main__":
    crear_tablas()
    print("¡Base de datos y tablas creadas con éxito!")