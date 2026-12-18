# PIGEEM - TechSolutions S.A. (10 empleados)
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from datetime import datetime

# ===== DATOS INICIALES =====
empleados = [
    {"id": 1, "nombre": "Ana", "rol": "Diseñadora UX", "salario_por_hora": 15},
    {"id": 2, "nombre": "Carlos", "rol": "Desarrollador Senior", "salario_por_hora": 25},
    {"id": 3, "nombre": "Luisa", "rol": "Administradora", "salario_por_hora": 20}
]

proyectos = [
    {"id": 1, "nombre": "App Móvil Bancaria", "cliente": "Banco X", "presupuesto": 10000, "estado": "En progreso"},
    {"id": 2, "nombre": "Sistema de Facturación", "cliente": "Empresa Y", "presupuesto": 7500, "estado": "Pendiente"}
]

registro_horas = []
facturas = []

# ===== FUNCIONES VALIDADAS =====
def validar_entero(mensaje):
    while True:
        try:
            valor = int(input(mensaje))
            if valor > 0:
                return valor
            print("Error: Ingresa un número positivo.")
        except ValueError:
            print("Error: Debe ser un número entero.")

def registrar_horas():
    print("\nREGISTRO DE HORAS")
    print("\n--- EMPLEADOS ---")
    for emp in empleados:
        print(f"{emp['id']}. {emp['nombre']} ({emp['rol']})")
    
    id_empleado = validar_entero("\nSelecciona un empleado (ID): ")
    empleado = next((e for e in empleados if e["id"] == id_empleado), None)
    if not empleado:
        print("¡Empleado no encontrado!")
        return
    
    print("\n--- PROYECTOS ---")
    for proy in proyectos:
        print(f"{proy['id']}. {proy['nombre']} ({proy['estado']})")
    
    id_proyecto = validar_entero("Selecciona un proyecto (ID): ")
    proyecto = next((p for p in proyectos if p["id"] == id_proyecto), None)
    if not proyecto:
        print("¡Proyecto no encontrado!")
        return
    
    try:
        horas = float(input("Horas trabajadas hoy: ").replace(",", "."))
    except ValueError:
        print("Ingresá una cantidad de horas válida.")
        return
    if not math.isfinite(horas) or horas <= 0:
        print("¡Las horas deben ser positivas!")
        return
    
    registro = {
        "empleado": empleado["nombre"],
        "proyecto": proyecto["nombre"],
        "horas": horas,
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M")
    }
    guardar_datos([*registro_horas, registro], facturas)
    registro_horas.append(registro)
    print(f"¡Horas registradas para {empleado['nombre']} en {proyecto['nombre']}!")

def generar_factura():
    if not registro_horas:
        print("No hay horas registradas para facturar.")
        return
    
    print("\nGENERAR FACTURA")
    print("\n--- PROYECTOS ---")
    for proy in proyectos:
        print(f"{proy['id']}. {proy['nombre']} (Presupuesto: ${proy['presupuesto']})")
    
    id_proyecto = validar_entero("Selecciona un proyecto (ID): ")
    proyecto = next((p for p in proyectos if p["id"] == id_proyecto), None)
    if not proyecto:
        print("¡Proyecto no encontrado!")
        return
    
    pendientes = [indice for indice, registro in enumerate(registro_horas)
                   if registro["proyecto"] == proyecto["nombre"] and not registro.get("facturado")]
    horas_proyecto = sum(registro_horas[indice]["horas"] for indice in pendientes)
    if horas_proyecto <= 0:
        print("No hay horas pendientes de facturar en este proyecto.")
        return
    
    total = horas_proyecto * 50
    factura = {
        "proyecto": proyecto["nombre"],
        "cliente": proyecto["cliente"],
        "total": total,
        "fecha": datetime.now().strftime("%d/%m/%Y")
    }
    actualizadas = [dict(registro) for registro in registro_horas]
    for indice in pendientes:
        actualizadas[indice]["facturado"] = True
    guardar_datos(actualizadas, [*facturas, factura])
    registro_horas[:] = actualizadas
    facturas.append(factura)
    print(f"Factura generada: ${total} por {horas_proyecto} horas.")

def ver_reportes():
    print("\nREPORTES")
    print("\n--- HORAS POR EMPLEADO ---")
    for emp in empleados:
        horas = sum(r["horas"] for r in registro_horas if r["empleado"] == emp["nombre"])
        print(f"{emp['nombre']}: {horas} horas (${horas * emp['salario_por_hora']})")
    
    print("\n--- FACTURAS ---")
    for fac in facturas:
        print(f"{fac['fecha']} - {fac['proyecto']}: ${fac['total']}")

def ruta_datos():
    return Path(os.environ.get("PIGEEM_HORAS_FILE", "pigeem_horas.json"))


def cargar_datos():
    archivo = ruta_datos()
    if not archivo.exists():
        return
    contenido = json.loads(archivo.read_text(encoding="utf-8"))
    registro_horas[:] = contenido["horas"]
    facturas[:] = contenido["facturas"]


def guardar_datos(horas, emitidas):
    destino = ruta_datos()
    temporal = None
    try:
        with NamedTemporaryFile(dir=destino.parent, mode="w", encoding="utf-8", delete=False) as archivo:
            temporal = Path(archivo.name)
            json.dump({"horas": horas, "facturas": emitidas}, archivo, ensure_ascii=False, indent=2)
        temporal.replace(destino)
    finally:
        if temporal is not None and temporal.exists():
            temporal.unlink()


def menu():
    try:
        cargar_datos()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"No se pudo leer el registro de horas: {error}")
        return
    while True:
        print("\n===== MENÚ PRINCIPAL =====")
        print("1. Registrar horas")
        print("2. Generar factura")
        print("3. Ver reportes")
        print("4. Salir")
        opcion = input("Selecciona una opción: ")
        if opcion == "1":
            try:
                registrar_horas()
            except OSError as error:
                print(f"No se pudieron guardar las horas: {error}")
        elif opcion == "2":
            try:
                generar_factura()
            except OSError as error:
                print(f"No se pudo guardar la factura: {error}")
        elif opcion == "3":
            ver_reportes()
        elif opcion == "4":
            print("¡Hasta luego!")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    menu()
