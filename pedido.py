import os
import sqlite3

class Pedido:
    def __init__(self):
        self.ruta_tickets = os.path.dirname(__file__)
        self.db_name = "happy_burger.db"

    def crear_pedido(self, id_pedido, cliente_nombre, productos_string, total_precio):
        try:
            # 1. Usar el ID real de la DB para el nombre del archivo .txt
            archivo_nombre = os.path.join(self.ruta_tickets, f"ticket_pedido_{id_pedido}.txt")
            
            # 2. Conectar a la base de datos para extraer los precios reales del menú
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            lista_nombres = [n.strip() for n in productos_string.split('+') if n.strip()]
            
            # 3. Escribir el archivo con el ID de la base de datos unificado
            with open(archivo_nombre, "w", encoding="utf-8") as ticket:
                ticket.write("========================================\n")
                ticket.write("      == HAPPY BURGER ==          \n")
                ticket.write(f"      TICKET DE PEDIDO #{id_pedido}  \n") # <-- ID Sincronizado
                ticket.write("========================================\n")
                ticket.write(f"CLIENTE: {cliente_nombre}\n")
                ticket.write("----------------------------------------\n")
                ticket.write("DESGLOSE DE ITEMS:\n")
                
                for item in lista_nombres:
                    cursor.execute("SELECT precio FROM menu WHERE nombre = ?", (item,))
                    res = cursor.fetchone()
                    precio_u = res[0] if res else 0.0
                    
                    texto_producto = f" 1x {item}"
                    texto_precio = f"${precio_u:.2f}"
                    ticket.write(f"{texto_producto:<30}{texto_precio:>10}\n")
                
                conn.close()
                
                ticket.write("----------------------------------------\n")
                texto_total_label = "TOTAL:"
                texto_total_valor = f"${total_precio:.2f}"
                ticket.write(f"{texto_total_label:<30}{texto_total_valor:>10}\n")
                ticket.write("========================================\n")
                ticket.write("    || TICKET_EMITIDO ||\n")
                
            print(f"// TICKET SYSTEM: Fichero 'ticket_pedido_{id_pedido}.txt' generado en perfecta sincronía.")
            return True
        except Exception as e:
            print(f"❌ Error al escribir ticket físico: {e}")
            return False