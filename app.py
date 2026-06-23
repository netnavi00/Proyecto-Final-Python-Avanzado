from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from pedido import Pedido

app = Flask(__name__)
# Llave secreta para cifraDO
app.secret_key = 'proyecto_final'

# ---INSTANCIA DEL CONTROLADOR DE TICKETS FÍSICOS ---
control_pedidos = Pedido()

DB_NAME = "happy_burger.db"

def conectar_db():
    return sqlite3.connect(DB_NAME)

def obtener_registros_tabla(tabla_nombre):
    try:
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {tabla_nombre}")
        datos = cursor.fetchall()
        conn.close()
        return datos
    except Exception as e:
        print(f"Error al extraer tabla {tabla_nombre}: {e}")
        return []

@app.route('/', methods=['GET', 'POST'])
def index():
    pedido_datos = None
    desglose_items = []
    buscado = False
    id_buscado = ""
    
    # Extraemos mensajes temporales y la última acción activa de la sesión
    mensaje_exito = session.pop('mensaje_exito', "")
    mensaje_error = session.pop('mensaje_error', "")
    accion = session.pop('accion', None)

    if request.method == 'POST':
        accion_post = request.form.get('accion')

        # 1. ACCIÓN: BUSCAR PEDIDO (Con RE-IMPRESIÓN automática si el .txt no existe)
        if accion_post == 'buscar_pedido':
            accion = accion_post
            id_buscado = request.form.get('id_pedido', '')
            if id_buscado.isdigit():
                try:
                    conn = conectar_db()
                    cursor = conn.cursor()
                    cursor.execute("SELECT pedido, cliente, producto, precio FROM pedido WHERE pedido = ?", (int(id_buscado),))
                    pedido_datos = cursor.fetchone()
                    
                    if pedido_datos:
                        id_real = pedido_datos[0]
                        cliente_nom = pedido_datos[1]
                        string_productos = pedido_datos[2]
                        total_neto = pedido_datos[3]

                        # 1. Generamos el desglose en tiempo real para la pantalla web
                        lista_nombres = [n.strip() for n in string_productos.split('+') if n.strip()]
                        for nombre_item in lista_nombres:
                            cursor.execute("SELECT precio FROM menu WHERE nombre = ?", (nombre_item,))
                            res_precio = cursor.fetchone()
                            precio_unitario = res_precio[0] if res_precio else 0.0
                            desglose_items.append({
                                'nombre': nombre_item,
                                'precio': precio_unitario
                            })
                        
                        # 2. VERIFICACIÓN : ¿Existe el archivo .txt físico?
                        import os
                        ruta_ticket = os.path.join(os.path.dirname(__file__), f"ticket_pedido_{id_real}.txt")
                        
                        if not os.path.exists(ruta_ticket):
                            # Si fue borrado o no existe, dispara la re-impresión forzada
                            try:
                                control_pedidos.crear_pedido(id_real, cliente_nom, string_productos, total_neto)
                                mensaje_exito = f"// RE_PRINT_SUCCESS: El archivo 'ticket_pedido_{id_real}.txt' no se encontró y fue regenerado."
                            except Exception as reprint_err:
                                print(f"Error en re-impresión automática: {reprint_err}")

                    conn.close()
                except Exception as e:
                    mensaje_error = f"Error al consultar la BD: {e}"
            buscado = True

        # 2. ACCIÓN: CREAR PEDIDO (Soporta múltiples ítems separados por comas)
        elif accion_post == 'crear_pedido':
            cliente_clave = request.form.get('cliente_clave').strip().upper()
            productos_raw = request.form.get('producto_clave').strip().upper()
            
            # Separamos los productos por comas y limpiamos espacios vacíos
            lista_claves = [c.strip() for c in productos_raw.split(',') if c.strip()]
            
            if not lista_claves:
                session['mensaje_error'] = "❌ Error: Debe ingresar al menos una clave de suministro."
                session['accion'] = accion_post
                return redirect(url_for('index'))

            try:
                conn = conectar_db()
                cursor = conn.cursor()
                
                # Validar existencia del cliente
                cursor.execute("SELECT nombre FROM clientes WHERE clave = ?", (cliente_clave,))
                cliente_res = cursor.fetchone()
                if not cliente_res:
                    session['mensaje_error'] = f"❌ Error: La clave de Cliente '{cliente_clave}' no existe."
                    conn.close()
                    session['accion'] = accion_post
                    return redirect(url_for('index'))
                
                # Validar cada ítem y acumular precios
                total_pedido = 0.0
                nombres_productos = []
                
                for clave_prod in lista_claves:
                    cursor.execute("SELECT nombre, precio FROM menu WHERE clave = ?", (clave_prod,))
                    prod_res = cursor.fetchone()
                    if not prod_res:
                        session['mensaje_error'] = f"❌ Error: El suministro '{clave_prod}' no existe en el catálogo."
                        conn.close()
                        session['accion'] = accion_post
                        return redirect(url_for('index'))
                    
                    nombres_productos.append(prod_res[0])
                    total_pedido += float(prod_res[1])
                
                # Unificamos los nombres para guardarlos en la celda de la DB
                string_productos = " + ".join(nombres_productos)
                
                # Insertar registro unificado en la base de datos
                cursor.execute("INSERT INTO pedido (cliente, producto, precio) VALUES (?, ?, ?)", 
                               (cliente_res[0], string_productos, total_pedido))
                conn.commit()
                
                # Obtener el ID del pedido recién creado
                cursor.execute("SELECT MAX(pedido) FROM pedido")
                ultimo_id = cursor.fetchone()[0]
                conn.close()
                
                # --- MODIFICACIÓN: EMISIÓN DEL TICKET FÍSICO .TXT ---
                try:
                    control_pedidos.crear_pedido(ultimo_id, cliente_res[0], string_productos, total_pedido)
                except Exception as ticket_err:
                    print(f"Advertencia en generación de archivo físico: {ticket_err}")
                # ----------------------------------------------------
                
                session['mensaje_exito'] = f"¡Pedido #{ultimo_id} registrado! Total: ${total_pedido:.2f} ({len(lista_claves)} ítems)."
                session['accion'] = accion_post
                return redirect(url_for('index'))
                
            except Exception as e:
                session['mensaje_error'] = f"Error en transmisión de pedido: {e}"
                session['accion'] = accion_post
                return redirect(url_for('index'))

        # 2.5 ACCIÓN: CANCELAR PEDIDO (Elimina de la DB y borra el archivo .txt físico)
        elif accion_post == 'cancelar_pedido':
            id_cancelar = request.form.get('id_pedido_cancelar', '').strip()
            if id_cancelar.isdigit():
                try:
                    conn = conectar_db()
                    cursor = conn.cursor()
                    
                    # Verificamos si el pedido realmente existe antes de borrar
                    cursor.execute("SELECT pedido FROM pedido WHERE pedido = ?", (int(id_cancelar),))
                    existe = cursor.fetchone()
                    
                    if existe:
                        # 1. Eliminar de la Base de Datos
                        cursor.execute("DELETE FROM pedido WHERE pedido = ?", (int(id_cancelar),))
                        conn.commit()
                        conn.close()
                        
                        # 2. Intentar borrar el archivo físico .txt si existe en la carpeta
                        try:
                            import os
                            ruta_ticket = os.path.join(os.path.dirname(__file__), f"ticket_pedido_{id_cancelar}.txt")
                            if os.path.exists(ruta_ticket):
                                os.remove(ruta_ticket)
                        except Exception as file_err:
                            print(f"Advertencia al borrar archivo físico: {file_err}")
                            
                        session['mensaje_exito'] = f"// PURGE_SUCCESS: Pedido #{id_cancelar} y su ticket físico han sido destruidos."
                    else:
                        conn.close()
                        session['mensaje_error'] = f"❌ Error: El pedido #{id_cancelar} no existe en el sistema."
                        
                except Exception as e:
                    session['mensaje_error'] = f"Error en transmisión de cancelación: {e}"
            else:
                session['mensaje_error'] = "❌ Error: ID de pedido inválido."
                
            session['accion'] = 'crear_pedido' # Forza a mantener la pestaña 2 abierta
            return redirect(url_for('index'))

        # 3. ACCIÓN: AGREGAR CLIENTE (Con auto-formateo)
        elif accion_post == 'agregar_cliente':
            clave = request.form.get('clave').strip().upper()
            nombre = request.form.get('nombre').strip().title()
            direccion = request.form.get('direccion').strip().title()
            correo = request.form.get('correo').strip().lower()
            telefono = request.form.get('telefono').strip()
            try:
                conn = conectar_db()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO clientes VALUES (?, ?, ?, ?, ?)", (clave, nombre, direccion, correo, telefono))
                conn.commit()
                conn.close()
                session['mensaje_exito'] = f"¡Cliente '{nombre}' (Clave: {clave}) inyectado con éxito!"
            except sqlite3.IntegrityError:
                session['mensaje_error'] = f"❌ Error: La clave '{clave}' ya está asignada a otro cliente."
            except Exception as e:
                session['mensaje_error'] = f"Error: {e}"
            
            session['accion'] = accion_post
            return redirect(url_for('index'))

        # 4. ACCIÓN: AGREGAR PRODUCTO (Con precio flotante)
        elif accion_post == 'agregar_producto':
            clave = request.form.get('clave_prod').strip().upper()
            nombre = request.form.get('nombre_prod').strip().title()
            try:
                precio = float(request.form.get('precio_prod'))
                conn = conectar_db()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO menu VALUES (?, ?, ?)", (clave, nombre, precio))
                conn.commit()
                conn.close()
                session['mensaje_exito'] = f"¡Suministro '{nombre}' (${precio:.2f}) cargado al menú!"
            except sqlite3.IntegrityError:
                session['mensaje_error'] = f"❌ Error: La clave de producto '{clave}' ya existe."
            except ValueError:
                session['mensaje_error'] = "❌ Error: Formato numérico de precio inválido."
            except Exception as e:
                session['mensaje_error'] = f"Error: {e}"
            
            session['accion'] = accion_post
            return redirect(url_for('index'))

        # 5. ACCIÓN: ELIMINAR REGISTRO INDIVIDUAL (Desde las tablas de DB_VIEW)
        elif accion_post == 'eliminar_registro':
            tabla = request.form.get('tabla')
            columna_id = request.form.get('columna_id')
            valor_id = request.form.get('valor_id')
            try:
                conn = conectar_db()
                cursor = conn.cursor()
                cursor.execute(f"DELETE FROM {tabla} WHERE {columna_id} = ?", (valor_id,))
                conn.commit()
                conn.close()
                session['mensaje_exito'] = f"// PURGE_SUCCESS: Registro '{valor_id}' purgado de la tabla '{tabla}'."
            except Exception as e:
                session['mensaje_error'] = f"❌ Error en purga selectiva: {e}"
            
            session['accion'] = 'ver_db' # Forzar que se quede abierto en la pestaña 5
            return redirect(url_for('index'))

        # 6. ACCIÓN: CORRER SEMILLERo
        elif accion_post in ['InfoToTest', 'correr_semillero']:
            try:
                import InfoToTest
                
                # Ejecutamos la función de reinicio dinámicamente según cómo esté definida
                if hasattr(InfoToTest, 'reiniciar_base_de_datos'):
                    InfoToTest.reiniciar_base_de_datos()
                elif hasattr(InfoToTest, 'reiniciar_base_datos'):
                    InfoToTest.reiniciar_base_datos()
                else:
                    raise AttributeError("No se encontró la función de reinicio dentro de InfoToTest.py")
                
                session['mensaje_exito'] = "// SYSTEM_RESET: DATABANK DEPURADO Y SEMBRADO CORRECTAMENTE CON SIMPSONS & MENÚ REAL."
            except Exception as e:
                session['mensaje_error'] = f"❌ Error en inicialización del semillero: {e}"
            
            session['accion'] = 'ver_db' 
            return redirect(url_for('index'))

    # Extracción de datos en tiempo real para alimentar las tablas del Panel 5
    lista_pedidos = obtener_registros_tabla("pedido")
    lista_clientes = obtener_registros_tabla("clientes")
    lista_menu = obtener_registros_tabla("menu")

    return render_template('pedido.html', 
                           pedido=pedido_datos, 
                           desglose=desglose_items,
                           buscado=buscado, 
                           id_buscado=id_buscado,
                           mensaje_exito=mensaje_exito,
                           mensaje_error=mensaje_error,
                           accion=accion,
                           db_pedidos=lista_pedidos,
                           db_clientes=lista_clientes,
                           db_menu=lista_menu)

if __name__ == '__main__':
    app.run(debug=True)