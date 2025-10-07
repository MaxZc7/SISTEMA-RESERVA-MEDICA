import json
import os
from datetime import datetime

ARCHIVO_JSON = "turnos.json"
ESPECIALIDADES = [
    "Cardiología", "Dermatología", "Ginecología", "Neurología", "Oftalmología",
    "Otorrinolaringología", "Pediatría", "Traumatología", "Urología", "Odontología"
]

def cargar_datos():
    """Carga el archivo JSON de turnos o lo crea vacío si no existe."""
    if not os.path.exists(ARCHIVO_JSON):
        datos = {esp: {} for esp in ESPECIALIDADES}
        guardar_datos(datos)
        return datos

    try:
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        # Si el archivo está vacío o dañado, lo recrea
        print("Archivo JSON dañado o vacío. Se creará uno nuevo.")
        datos = {esp: {} for esp in ESPECIALIDADES}
        guardar_datos(datos)
        return datos


def guardar_datos(datos):
    """Guarda el diccionario de turnos en el archivo JSON."""
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def pedir_especialidad():
    print("\n--- ESPECIALIDADES ---")
    for i, esp in enumerate(ESPECIALIDADES, start=1):
        print(f"{i}. {esp}")
    while True:
        try:
            opcion = int(input("Seleccione especialidad (1-{}): ".format(len(ESPECIALIDADES))))
            if 1 <= opcion <= len(ESPECIALIDADES):
                return ESPECIALIDADES[opcion - 1]
            else:
                raise ValueError
        except ValueError:
            print("Opción inválida. Intente nuevamente.")


def pedir_fecha():
    while True:
        fecha_str = input("Ingrese la fecha del turno (AAAA-MM-DD): ")
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
            return str(fecha)
        except ValueError:
            print("Fecha inválida. Formato correcto: AAAA-MM-DD")


def pedir_hora():
    while True:
        hora_str = input("Ingrese la hora del turno (8-18): ")
        try:
            hora = int(hora_str)
            if 8 <= hora <= 18:
                return f"{hora:02d}:00"
            else:
                raise ValueError
        except ValueError:
            print("Hora inválida. Debe ser entre 8 y 18.")

def reservar_turno(datos):
    print("\n=== RESERVAR TURNO ===")
    especialidad = pedir_especialidad()
    fecha = pedir_fecha()
    hora = pedir_hora()

    if fecha not in datos[especialidad]:
        datos[especialidad][fecha] = {}

    if hora in datos[especialidad][fecha]:
        print("Ese horario ya está reservado en esta especialidad.")
        return

    paciente = input("Ingrese el nombre del paciente: ").strip().title()
    dni = input("Ingrese el DNI del paciente: ").strip()

    turno = {
        "paciente": paciente,
        "dni": dni,
        "fecha": fecha,
        "hora": hora
    }

    datos[especialidad][fecha][hora] = turno
    guardar_datos(datos)

    print(f"Turno reservado para {paciente} (DNI {dni}) en {especialidad}, el {fecha} a las {hora}.")


def mostrar_turnos(datos):
    print("\n=== TURNOS RESERVADOS ===")
    for esp, fechas in datos.items():
        print(f"\n {esp.upper()}")
        if not fechas:
            print("  (sin turnos)")
            continue
        for fecha, horas in fechas.items():
            for hora, info in horas.items():
                print(f"  {fecha} - {hora} → {info['paciente']} (DNI {info['dni']})")


def buscar_turno_por_especialidad(datos):
    print("\n=== BUSCAR POR ESPECIALIDAD / FECHA / HORA ===")
    especialidad = pedir_especialidad()
    fecha = pedir_fecha()
    hora = pedir_hora()

    turno = datos.get(especialidad, {}).get(fecha, {}).get(hora)

    if turno:
        print(f"\nTurno encontrado:")
        print(f"Paciente: {turno['paciente']} (DNI {turno['dni']})")
        print(f"Especialidad: {especialidad}")
        print(f"Fecha: {turno['fecha']} - Hora: {turno['hora']}")
    else:
        print("No se encontró ningún turno para esa fecha, hora y especialidad.")


def buscar_por_dni(datos):
    print("\n=== BUSCAR TURNOS POR DNI ===")
    dni = input("Ingrese el DNI del paciente: ").strip()

    encontrados = []
    for esp, fechas in datos.items():
        for fecha, horas in fechas.items():
            for hora, info in horas.items():
                if info.get("dni") == dni:
                    encontrados.append((esp, fecha, hora, info["paciente"]))

    if encontrados:
        print(f"\nSe encontraron {len(encontrados)} turno(s) para el DNI {dni}:")
        for esp, fecha, hora, paciente in encontrados:
            print(f"  {esp}: {fecha} {hora} - {paciente}")
    else:
        print("No se encontraron turnos con ese DNI.")


def buscar_turno(datos):
    while True:
        print("\n=== BUSCAR TURNO ===")
        print("1. Buscar por especialidad, fecha y hora")
        print("2. Buscar por DNI")
        print("3. Volver al menú principal")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            buscar_turno_por_especialidad(datos)
        elif opcion == "2":
            buscar_por_dni(datos)
        elif opcion == "3":
            break
        else:
            print("Opción inválida. Intente nuevamente.")

def actualizar_turno(datos):
    print("\n=== ACTUALIZAR / CANCELAR TURNO ===")
    especialidad = pedir_especialidad()
    fecha = pedir_fecha()
    hora = pedir_hora()

    turno = datos.get(especialidad, {}).get(fecha, {}).get(hora)
    if not turno:
        print("No existe un turno en esa fecha y hora para esta especialidad.")
        return

    print(f"\nTurno encontrado: {turno['paciente']} (DNI {turno['dni']}) - {fecha} {hora} ({especialidad})")
    print("1. Cancelar turno")
    print("2. Reprogramar turno")
    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        del datos[especialidad][fecha][hora]
        if not datos[especialidad][fecha]:
            del datos[especialidad][fecha]
        guardar_datos(datos)
        print("✅ Turno cancelado correctamente.")

    elif opcion == "2":
        nueva_fecha = pedir_fecha()
        nueva_hora = pedir_hora()

        if nueva_fecha not in datos[especialidad]:
            datos[especialidad][nueva_fecha] = {}

        if nueva_hora in datos[especialidad][nueva_fecha]:
            print("El nuevo horario ya está ocupado.")
            return

        datos[especialidad][nueva_fecha][nueva_hora] = turno
        datos[especialidad][nueva_fecha][nueva_hora]["fecha"] = nueva_fecha
        datos[especialidad][nueva_fecha][nueva_hora]["hora"] = nueva_hora

        del datos[especialidad][fecha][hora]
        if not datos[especialidad][fecha]:
            del datos[especialidad][fecha]

        guardar_datos(datos)
        print("Turno reprogramado correctamente.")
    else:
        print("Opción inválida.")

def menu():
    datos = cargar_datos()

    while True:
        print("\n=== SISTEMA DE RESERVA DE TURNOS MÉDICOS ===")
        print("1. Reservar un turno")
        print("2. Mostrar todos los turnos")
        print("3. Buscar un turno")
        print("4. Actualizar o cancelar turno")
        print("5. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            reservar_turno(datos)
        elif opcion == "2":
            mostrar_turnos(datos)
        elif opcion == "3":
            buscar_turno(datos)
        elif opcion == "4":
            actualizar_turno(datos)
        elif opcion == "5":
            print("Gracias por usar el sistema de reservas.")
            break
        else:
            print("Opción inválida. Intente nuevamente.")

menu()
