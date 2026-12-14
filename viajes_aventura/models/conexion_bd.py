import oracledb


class ConexionBD:
    def __init__(self):
        self.conexion = None
        self.cursor = None
        try:
            self.conexion = oracledb.connect(user="INACAP", password="inacap", dsn="localhost/xe")
            self.cursor = self.conexion.cursor()
        except oracledb.DatabaseError:
            print("No se pudo conectar a la base de datos. Revise la configuración.")

    def auditar(self, username, accion):
        # Deja registro de lo que hace cada usuario (no hace commit por si solo)
        sql = "INSERT INTO auditoria (username, accion) VALUES (:username, :accion)"
        self.cursor.execute(sql, username=username, accion=accion)

    def cerrar(self):
        if self.cursor is not None:
            self.cursor.close()
        if self.conexion is not None:
            self.conexion.close()
