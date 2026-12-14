import oracledb

from models.conexion_bd import ConexionBD


class Destino:
    def __init__(self, id=0, nombre="", ubicacion="", descripcion="", costo=0):
        self.id = id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.descripcion = descripcion
        self.costo = costo

    def __str__(self):
        return f"[{self.id}] {self.nombre} ({self.ubicacion}) ${self.costo} - {self.descripcion}"

    def listar(self):
        c = ConexionBD()
        if c.conexion is None:
            return []
        try:
            c.cursor.execute("""SELECT id, nombre, ubicacion, descripcion, costo
                                FROM destino WHERE disponible = 1 ORDER BY id""")
            destinos = []
            for fila in c.cursor.fetchall():
                destinos.append(Destino(fila[0], fila[1], fila[2], fila[3], fila[4]))
            return destinos
        except oracledb.DatabaseError:
            print("No se pudieron consultar los destinos.")
            return []
        finally:
            c.cerrar()

    def insertar(self, username):
        sql = """INSERT INTO destino (nombre, ubicacion, descripcion, costo)
                 VALUES (:nombre, :ubicacion, :descripcion, :costo)"""
        datos = {"nombre": self.nombre, "ubicacion": self.ubicacion,
                 "descripcion": self.descripcion, "costo": self.costo}
        return self.guardar(sql, datos, username, "crea destino")

    def modificar(self, username):
        sql = """UPDATE destino SET nombre = :nombre, ubicacion = :ubicacion,
                 descripcion = :descripcion, costo = :costo WHERE id = :id"""
        datos = {"nombre": self.nombre, "ubicacion": self.ubicacion,
                 "descripcion": self.descripcion, "costo": self.costo, "id": self.id}
        return self.guardar(sql, datos, username, "modifica destino")

    def desactivar(self, username):
        # Solo se desactiva si no esta en un paquete que aun no termina
        sql = """UPDATE destino SET disponible = 0 WHERE id = :id AND id NOT IN
                 (SELECT pd.destino_id FROM paquete_destino pd
                  JOIN paquete p ON p.id = pd.paquete_id
                  WHERE p.fecha_termino >= CURRENT_DATE)"""
        return self.guardar(sql, {"id": self.id}, username, "desactiva destino")

    def guardar(self, sql, datos, username, accion):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            c.cursor.execute(sql, datos)
            if c.cursor.rowcount == 0:
                return False
            c.auditar(username, accion)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("Ha ocurrido un error al guardar el destino.")
            return False
        finally:
            c.cerrar()
