import getpass
from datetime import datetime

from models.usuario import Usuario
from models.destino import Destino
from models.paquete import Paquete
from models.reserva import Reserva
from registro import registrar
from validaciones import pedir_texto, pedir_numero, pedir_fecha


def mostrar(lista):
    if len(lista) == 0:
        print("Sin resultados.")
    for elemento in lista:
        print(elemento)


def pedir_destino(id_destino=0):
    return Destino(id_destino,
                   pedir_texto("Nombre: "),
                   pedir_texto("Ubicación: "),
                   pedir_texto("Descripción: "),
                   pedir_numero("Costo (CLP): ", 0, 100000000))


def pedir_datos_paquete(p):
    p.fecha_inicio = pedir_fecha("Inicio (AAAA-MM-DD): ", datetime.now())
    p.fecha_termino = pedir_fecha("Término (AAAA-MM-DD): ", p.fecha_inicio)
    p.cupos = pedir_numero("Cupos: ", p.reservados, 1000)
    p.recargo = pedir_numero("Recargo % (0 si no hay): ", 0, 200)


def buscar_paquetes():
    destino = input("Destino (Enter para todos): ").strip().lower()
    desde = pedir_fecha("Desde (AAAA-MM-DD): ", datetime.now())
    encontrados = []
    for p in Paquete().listar():
        coincide = destino == ""
        for d in p.destinos:
            if destino in d.nombre.lower():
                coincide = True
        if coincide and p.fecha_inicio >= desde and p.cupos_disponibles() > 0:
            encontrados.append(p)
    mostrar(encontrados)


def menu_admin(opcion, u):
    if opcion == "6":
        if pedir_destino().insertar(u.username):
            print("Destino creado.")
    elif opcion == "7":
        mostrar(Destino().listar())
        d = pedir_destino(pedir_numero("Id del destino: ", 1, 999999))
        print("Destino modificado." if d.modificar(u.username) else "No se modificó.")
    elif opcion == "8":
        mostrar(Destino().listar())
        d = Destino(pedir_numero("Id del destino: ", 1, 999999))
        if d.desactivar(u.username):
            print("Destino desactivado.")
        else:
            print("No existe o está en un paquete vigente.")
    elif opcion == "9":
        mostrar(Destino().listar())
        p = Paquete()
        p.nombre = pedir_texto("Nombre del paquete: ")
        cantidad = pedir_numero("Cantidad de destinos (2 a 10): ", 2, 10)
        ids = []
        while len(ids) < cantidad:
            id_destino = pedir_numero("Id del destino: ", 1, 999999)
            if id_destino not in ids:
                ids.append(id_destino)
        pedir_datos_paquete(p)
        if p.insertar(ids, u.username):
            print("Paquete creado.")
    elif opcion == "10":
        p = Paquete().buscar_por_id(pedir_numero("Id del paquete: ", 1, 999999))
        if p is None:
            print("El paquete no existe.")
            return
        print(p)
        pedir_datos_paquete(p)
        if p.actualizar(u.username):
            print("Paquete actualizado.")
    else:
        print("Opción no válida.")


def menu_principal(u):
    while True:
        print("\n1. Ver destinos\n2. Buscar paquetes\n3. Reservar")
        print("4. Historial de reservas\n5. Cancelar reserva")
        if u.es_admin():
            print("6. Crear destino\n7. Modificar destino\n8. Desactivar destino")
            print("9. Crear paquete\n10. Actualizar paquete")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()

        if opcion == "0":
            break
        elif opcion == "1":
            mostrar(Destino().listar())
        elif opcion == "2":
            buscar_paquetes()
        elif opcion == "3":
            id_paquete = pedir_numero("Id del paquete: ", 1, 999999)
            pasajeros = pedir_numero("Pasajeros: ", 1, 50)
            if Reserva().insertar(u, id_paquete, pasajeros):
                print("Reserva confirmada.")
        elif opcion == "4":
            print("(id, usuario, paquete, pasajeros, total, estado, fecha)")
            mostrar(Reserva().historial(u))
        elif opcion == "5":
            id_reserva = pedir_numero("Id de la reserva: ", 1, 999999)
            if Reserva().cancelar(u, id_reserva):
                print("Reserva cancelada.")
            else:
                print("No se encontró una reserva confirmada con ese id.")
        elif u.es_admin():
            menu_admin(opcion, u)
        else:
            print("Opción no válida.")


def iniciar_sesion():
    # Maximo 3 intentos
    for intento in range(3):
        u = Usuario()
        u.username = input("USUARIO: ").strip()
        password = getpass.getpass("PASSWORD: ")
        if u.login(password):
            print(f"Bienvenido/a, {u.nombre}")
            menu_principal(u)
            return
        print("Usuario o contraseña incorrectos.")
    print("Se acabaron los intentos.")


while True:
    print("\n=== VIAJES AVENTURA ===\n1. Iniciar sesión\n2. Registrarse\n0. Salir")
    opcion = input("Opción: ").strip()
    if opcion == "1":
        iniciar_sesion()
    elif opcion == "2":
        registrar("cliente")
    elif opcion == "0":
        break
    else:
        print("Opción no válida.")
print("FIN DEL PROGRAMA")
