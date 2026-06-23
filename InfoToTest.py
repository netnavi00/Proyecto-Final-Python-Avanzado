import sqlite3

DB_NAME = "happy_burger.db"

def reiniciar_base_de_datos():
    print("// INICIANDO PROCESO DE DEPURACIÓN Y SEMILLERO DE BASE DE DATOS...")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Purga total de históricos
    print("> Eliminando registros históricos...")
    cursor.execute("DROP TABLE IF EXISTS pedido")
    cursor.execute("DROP TABLE IF EXISTS clientes")
    cursor.execute("DROP TABLE IF EXISTS menu")
    
    # 2. Configuración de Estructura de Tablas
    print("> Reconfigurando TABLA: clientes...")
    cursor.execute('''
        CREATE TABLE clientes (
            clave TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            direccion TEXT,
            correo TEXT,
            telefono TEXT
        )
    ''')
    
    print("> Reconfigurando TABLA: menu...")
    cursor.execute('''
        CREATE TABLE menu (
            clave TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL
        )
    ''')
    
    print("> Reconfigurando TABLA: pedido...")
    cursor.execute('''
        CREATE TABLE pedido (
            pedido INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            producto TEXT NOT NULL,
            precio REAL NOT NULL
        )
    ''')
    
    # 3. Inyección de Datos: 10 Clientes (Universo Springfield)
    print("> Inyectando directorio de 10 clientes...")
    clientes_seed = [
        ("C01", "Homer Simpson", "Avenida Siempreviva 742", "homero@springfield.com", "555-0101"),
        ("C02", "Marge Simpson", "Avenida Siempreviva 742", "marge@springfield.com", "555-0102"),
        ("C03", "Bart Simpson", "Avenida Siempreviva 742", "el_barto@springfield.com", "555-0103"),
        ("C04", "Lisa Simpson", "Avenida Siempreviva 742", "lisa.jazz@springfield.com", "555-0104"),
        ("C05", "Ned Flanders", "Avenida Siempreviva 744", "perfectirijillo@flanders.com", "555-0199"),
        ("C06", "Charles Montgomery Burns", "Mansión Burns Sector 1", "excelente@nuclear.com", "555-0001"),
        ("C07", "Waylon Smithers", "Mansión Burns Sector 2", "waylon@nuclear.com", "555-0002"),
        ("C08", "Seymour Skinner", "Calle De Las Escuelas 412", "seymour@springfield-edu.com", "555-0155"),
        ("C09", "Moe Szyslak", "Calle Tabernas 20", "moe@tavernszyslak.com", "555-9632"),
        ("C10", "Clancy Wiggum", "Estación Central de Policía", "jefe.wiggum@springfield-pd.com", "555-9111")
    ]
    cursor.executemany("INSERT INTO clientes VALUES (?, ?, ?, ?, ?)", clientes_seed)
    
    # 4. Inyección de Datos: 20 Productos de Menú
    print("> Inyectando catálogo de 20 suministros...")
    menu_seed = [
        ("H01", "Hamburguesa Clasica", 8.50),
        ("H02", "Hamburguesa Con Queso", 9.50),
        ("H03", "Hamburguesa Doble Con Tocino", 12.50),
        ("H04", "Hamburguesa Bbq", 11.00),
        ("H05", "Hamburguesa De Pollo Crujiente", 10.00),
        ("H06", "Hamburguesa Vegetariana", 10.50),
        ("P01", "Papas Fritas Medianas", 3.50),
        ("P02", "Papas Fritas Grandes", 4.50),
        ("P03", "Papas Con Queso Y Tocino", 6.00),
        ("P04", "Aros De Cebolla", 4.00),
        ("P05", "Nuggets De Pollo (6 Pzs)", 5.00),
        ("P06", "Nuggets De Pollo (10 Pzs)", 7.50),
        ("R01", "Refresco De Cola Mediano", 2.50),
        ("R02", "Refresco De Cola Grande", 3.50),
        ("R03", "Te Frio De Limon", 3.00),
        ("R04", "Agua Embotellada", 2.00),
        ("D01", "Malteada De Vainilla", 4.50),
        ("D02", "Malteada De Chocolate", 4.50),
        ("D03", "Pay De Manzana Caliente", 4.00),
        ("D04", "Cono De Helado Suave", 1.50)
    ]
    cursor.executemany("INSERT INTO menu VALUES (?, ?, ?)", menu_seed)
    
    conn.commit()
    conn.close()
    print("// SYSTEM_LOG: BASE DE DATOS REINICIADA Y SEMBRADA CON ÉXITO.")

if __name__ == "__main__":
    reiniciar_base_de_datos()