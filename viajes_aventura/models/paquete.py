import oracledb

from models.conexion_bd import ConexionBD
from models.destino import Destino


class Paquete:
    def __init__(self):
        self.id = 0
        self.nombre = ""
        self.fecha_inicio = None
        self.fecha_termino = None
        self.cupos = 0
        self.recargo = 0
        self.reservados = 0
        self.destinos = []   # lista de objetos Destino

    def calcular_costo(self):
        # Costo por persona: suma de los destinos mas el recargo (%)
        suma = 0
        for destino in self.destinos:
            suma = suma + destino.costo
        return round(suma + suma * self.recargo / 100)

    def cupos_disponibles(self):
        return self.cupos - self.reservados

    def __str__(self):
        nombres = []
        for destino in self.destinos:
            nombres.append(destino.nombre)
        return (f"[{self.id}] {self.nombre} | {str(self.fecha_inicio)[:10]} a "
                f"{str(self.fecha_termino)[:10]} | ${self.calcular_costo()} por persona | "
                f"cupos: {self.cupos_disponibles()} | {', '.join(nombres)}")

    def insertar(self, ids_destinos, username):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos, recargo)
                     VALUES (:nombre, :inicio, :termino, :cupos, :recargo)"""
            c.cursor.execute(sql, nombre=self.nombre, inicio=self.fecha_inicio,
                             termino=self.fecha_termino, cupos=self.cupos, recargo=self.recargo)
            # Se busca el id que Oracle le asigno al paquete (el nombre es unico)
            c.cursor.execute("SELECT id FROM paquete WHERE nombre = :nombre", nombre=self.nombre)
            self.id = c.cursor.fetchone()[0]
            for id_destino in ids_destinos:
                c.cursor.execute("INSERT INTO paquete_destino VALUES (:paquete, :destino)",
                                 paquete=self.id, destino=id_destino)
            c.auditar(username, "crea paquete")
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo crear el paquete (revise el nombre y los destinos).")
            return False
        finally:
            c.cerrar()

    def actualizar(self, username):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """UPDATE paquete SET fecha_inicio = :inicio, fecha_termino = :termino,
                     cupos = :cupos, recargo = :recargo WHERE id = :id"""
            c.cursor.execute(sql, inicio=self.fecha_inicio, termino=self.fecha_termino,
                             cupos=self.cupos, recargo=self.recargo, id=self.id)
            c.auditar(username, "actualiza paquete")
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo actualizar el paquete.")
            return False
        finally:
            c.cerrar()

    def listar(self):
        c = ConexionBD()
        if c.conexion is None:
            return []
        try:
            c.cursor.execute("""SELECT id, nombre, fecha_inicio, fecha_termino, cupos, recargo
                                FROM paquete ORDER BY id""")
            paquetes = []
            for fila in c.cursor.fetchall():
                p = Paquete()
                p.id, p.nombre, p.fecha_inicio, p.fecha_termino, p.cupos, p.recargo = fila

                c.cursor.execute("""SELECT d.id, d.nombre, d.ubicacion, d.descripcion, d.costo
                                    FROM destino d JOIN paquete_destino pd ON d.id = pd.destino_id
                                    WHERE pd.paquete_id = :id""", id=p.id)
                for d in c.cursor.fetchall():
                    p.destinos.append(Destino(d[0], d[1], d[2], d[3], d[4]))

                c.cursor.execute("""SELECT NVL(SUM(pasajeros), 0) FROM reserva
                                    WHERE paquete_id = :id AND estado = 'confirmada'""", id=p.id)
                p.reservados = c.cursor.fetchone()[0]
                paquetes.append(p)
            return paquetes
        except oracledb.DatabaseError:
            print("No se pudieron consultar los paquetes.")
            return []
        finally:
            c.cerrar()

    def buscar_por_id(self, id_paquete):
        for p in self.listar():
            if p.id == id_paquete:
                return p
        return None
