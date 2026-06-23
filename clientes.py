"""Módulo para la gestión de clientes en SQLite."""
from conexion import conectar

class Clientes:
    """Clase para administrar los registros de clientes en la base de datos."""

    def agregar_cliente(self, clave, nombre, direccion, correo, telefono):
        """Inserta un nuevo cliente en la base de datos."""
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO clientes VALUES (?, ?, ?, ?, ?)",
                (clave, nombre, direccion, correo, telefono)
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error al agregar cliente: {e}")
            return False

    def eliminar_cliente(self, clave):
        """Elimina un cliente por su clave."""
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clientes WHERE clave = ?", (clave,))
        conn.commit()
        conn.close()

    def actualizar_cliente(self, clave, nombre, direccion, correo, telefono):
        """Actualiza los datos de un cliente existente."""
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE clientes 
            SET nombre=?, direccion=?, correo_electronico=?, telefono=? 
            WHERE clave=?
        """, (nombre, direccion, correo, telefono, clave))
        conn.commit()
        conn.close()