import bcrypt
import oracledb

from models.conexion_bd import ConexionBD


class Usuario:
    def __init__(self):
        self.id = 0
        self.nombre = ""
        self.username = ""
        self.password_hash = ""
        self.rol = "cliente"

    def es_admin(self):
        return self.rol == "admin"

    def encriptar(self, password):
        hash_bytes = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        self.password_hash = hash_bytes.decode("utf-8")

    def insertar(self):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO usuario (nombre, username, password_hash, rol)
                     VALUES (:nombre, :username, :passh, :rol)"""
            c.cursor.execute(sql, nombre=self.nombre, username=self.username,
                             passh=self.password_hash, rol=self.rol)
            c.auditar(self.username, "registro")
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo registrar el usuario (ya existe?).")
            return False
        finally:
            c.cerrar()

    def login(self, password):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = "SELECT id, nombre, password_hash, rol FROM usuario WHERE username = :username"
            c.cursor.execute(sql, username=self.username)
            fila = c.cursor.fetchone()
            correcto = False
            if fila:
                correcto = bcrypt.checkpw(password.encode("utf-8"), fila[2].encode("utf-8"))
            if correcto:
                self.id = fila[0]
                self.nombre = fila[1]
                self.rol = fila[3]
                c.auditar(self.username, "acceso correcto")
            else:
                c.auditar(self.username, "acceso fallido")
            c.conexion.commit()
            return correcto
        except (oracledb.DatabaseError, ValueError):
            print("No se pudo iniciar sesión.")
            return False
        finally:
            c.cerrar()
