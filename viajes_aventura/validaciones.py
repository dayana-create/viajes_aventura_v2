# Funciones que repiten la pregunta hasta que el dato sea valido
from datetime import datetime


def pedir_texto(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto != "" and len(texto) <= 100:
            return texto
        print("El dato es obligatorio (máximo 100 caracteres).")


def pedir_numero(mensaje, minimo, maximo):
    while True:
        try:
            numero = int(input(mensaje))
            if minimo <= numero <= maximo:
                return numero
        except ValueError:
            pass
        print(f"Ingrese un número entre {minimo} y {maximo}.")


def pedir_fecha(mensaje, minima):
    while True:
        try:
            fecha = datetime.strptime(input(mensaje).strip(), "%Y-%m-%d")
            if fecha.date() >= minima.date():
                return fecha
            print(f"La fecha no puede ser anterior a {minima.date()}.")
        except ValueError:
            print("Use el formato AAAA-MM-DD.")
