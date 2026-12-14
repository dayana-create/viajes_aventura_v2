import oracledb

from models.conexion_bd import ConexionBD
from models.paquete import Paquete


class Reserva:
    def insertar(self, usuario, id_paquete, pasajeros):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            # FOR UPDATE bloquea el paquete para que dos personas no tomen el mismo cupo
            c.cursor.execute("""SELECT id FROM paquete
                                WHERE id = :id AND fecha_inicio >= CURRENT_DATE FOR UPDATE""",
                             id=id_paquete)
            if c.cursor.fetchone() is None:
                print("El paquete no existe o ya comenzó.")
                return False

            paquete = Paquete().buscar_por_id(id_paquete)
            if pasajeros > paquete.cupos_disponibles():
                print(f"Solo quedan {paquete.cupos_disponibles()} cupos.")
                return False

            sql = """INSERT INTO reserva (usuario_id, paquete_id, pasajeros, total)
                     VALUES (:usuario, :paquete, :pasajeros, :total)"""
            c.cursor.execute(sql, usuario=usuario.id, paquete=id_paquete, pasajeros=pasajeros,
                             total=paquete.calcular_costo() * pasajeros)
            c.auditar(usuario.username, "crea reserva")
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo guardar la reserva.")
            return False
        finally:
            c.cerrar()

    def historial(self, usuario):
        c = ConexionBD()
        if c.conexion is None:
            return []
        try:
            sql = """SELECT id, usuario_id, paquete_id, pasajeros, total, estado, fecha_registro
                     FROM reserva"""
            if usuario.es_admin():
                c.cursor.execute(sql)
            else:
                c.cursor.execute(sql + " WHERE usuario_id = :usuario", usuario=usuario.id)
            return c.cursor.fetchall()
        except oracledb.DatabaseError:
            print("No se pudo consultar el historial.")
            return []
        finally:
            c.cerrar()

    def cancelar(self, usuario, id_reserva):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """UPDATE reserva SET estado = 'cancelada'
                     WHERE id = :id AND estado = 'confirmada'"""
            if usuario.es_admin():
                c.cursor.execute(sql, id=id_reserva)
            else:
                c.cursor.execute(sql + " AND usuario_id = :usuario",
                                 id=id_reserva, usuario=usuario.id)
            if c.cursor.rowcount == 0:
                return False
            c.auditar(usuario.username, "cancela reserva")
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo cancelar la reserva.")
            return False
        finally:
            c.cerrar()
