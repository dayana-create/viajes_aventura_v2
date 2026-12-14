import getpass

from models.usuario import Usuario
from validaciones import pedir_texto


def registrar(rol):
    u = Usuario()
    u.nombre = pedir_texto("Nombre: ")
    u.username = pedir_texto("Usuario: ")
    u.rol = rol
    password = getpass.getpass("Contraseña (8 a 50 caracteres): ")
    if len(password) < 8 or len(password) > 50:
        print("La contraseña no cumple el largo pedido.")
        return
    u.encriptar(password)
    if u.insertar():
        print("Usuario registrado exitosamente.")


# Ejecutar este archivo directamente sirve para crear el administrador
if __name__ == "__main__":
    registrar("admin")
