"""Módulo para la gestión del menú en SQLite."""
from conexion import conectar

class Menu:
    """Clase para administrar los productos del menú en la base de datos."""

    def agregar_producto(self, clave, nombre, precio):
        """Inserta un nuevo producto al menú."""
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO menu VALUES (?, ?, ?)", (clave, nombre, precio))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error al agregar producto: {e}")
            return False

    def eliminar_producto(self, clave):
        """Elimina un producto por su clave."""
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM menu WHERE clave = ?", (clave,))
        conn.commit()
        conn.close()

    def actualizar_producto(self, clave, nombre, precio):
        """Actualiza el nombre y precio de un producto."""
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("UPDATE menu SET nombre=?, precio=? WHERE clave=?", (nombre, precio, clave))
        conn.commit()
        conn.close()