import smtplib
from email.message import EmailMessage
from fpdf import FPDF
import datetime
import matplotlib.pyplot as plt
import pandas as pd
import os

# Productos disponibles
productos = {
    "Camisa": {"precio": 15.00, "descripcion": "Camisa de algodón, cómoda y fresca."},
    "Pantalon": {"precio": 25.00, "descripcion": "Pantalón de mezclilla resistente."},
    "Zapatos": {"precio": 40.00, "descripcion": "Zapatos deportivos de alta calidad."},
    "Gorra": {"precio": 10.00, "descripcion": "Gorra ajustable de diferentes colores."}
}

# Usuarios del sistema (empleados y propietario)
usuarios = {
    "empleado1": {"contrasena": "1234", "fecha_ingreso": "2023-01-01", "salario": 500},
    "empleado2": {"contrasena": "abcd", "fecha_ingreso": "2023-03-15", "salario": 550},
    "empleado3": {"contrasena": "5678", "fecha_ingreso": "2024-01-10", "salario": 600},
    "empleado4": {"contrasena": "wxyz", "fecha_ingreso": "2024-05-20", "salario": 580},
    "propietario": {"contrasena": "admin123"}
}

# Datos globales para el carrito, gastos, ventas y clientes
carrito = []
gastos = []
ventas = []
clientes = {} 

# Validar nombre (solo letras y espacios)
def validar_nombre(nombre):
    return nombre.replace(' ', '').isalpha()

# Generar factura PDF
def generar_factura(nombre, correo, direccion, telefono, items_carrito):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Factura PIGEEM", 0, 1, "C")
    pdf.ln(10)
    pdf.set_font("Arial", "", 12)
    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pdf.cell(0, 10, f"Cliente: {nombre}", 0, 1)
    pdf.cell(0, 10, f"Correo: {correo}", 0, 1)
    pdf.cell(0, 10, f"Dirección: {direccion}", 0, 1)
    pdf.cell(0, 10, f"Teléfono: {telefono}", 0, 1)
    pdf.cell(0, 10, f"Fecha y hora: {fecha}", 0, 1)
    pdf.ln(10)
    pdf.cell(0, 10, "Detalle de compra", 0, 1)
    total = 0
    for item in items_carrito:
        pdf.cell(0, 10, f"{item[0]} x {item[1]}  Precio total ${item[2]:.2f}", 0, 1)
        total += item[2]
    pdf.ln(5)
    pdf.cell(0, 10, f"Total a pagar: ${total:.2f}", 0, 1)
    archivo = "factura.pdf"
    pdf.output(archivo)
    print(f"\n✅ Factura generada: {archivo}")
    ventas.append(total) # Asegúrate de que esta venta se registre
    return archivo

# Enviar factura por correo
def enviar_correo(destinatario, archivo):
    remitente = os.getenv("PIGEEM_SMTP_USER")
    clave = os.getenv("PIGEEM_SMTP_PASSWORD")
    if not remitente or not clave:
        print("Correo desactivado. La factura queda disponible como archivo PDF.")
        return

    mensaje = EmailMessage()
    mensaje["Subject"] = "Factura de su compra"
    mensaje["From"] = remitente
    mensaje["To"] = destinatario
    mensaje.set_content("Adjunto encontrará su factura de compra. Muchas gracias por su preferencia.")

    try:
        with open(archivo, "rb") as adjunto:
            mensaje.add_attachment(adjunto.read(), maintype="application", subtype="pdf", filename=archivo)
        with smtplib.SMTP_SSL(os.getenv("PIGEEM_SMTP_HOST", "smtp.gmail.com"), 465, timeout=15) as smtp:
            smtp.login(remitente, clave)
            smtp.send_message(mensaje)
        print("\n✅ Factura enviada por correo")
    except Exception as e:
        print(f"🚫 Error al enviar correo. Asegúrate de que el remitente y la clave sean correctos y que tu configuración de correo permite el acceso de aplicaciones: {e}")

# Formulario de datos del cliente
def formulario():
    print("\n📝 Formulario de compra")
    while True:
        nombre = input("Ingrese su nombre completo: ")
        if validar_nombre(nombre):
            break
        else:
            print("🚫 Nombre inválido. Solo se permiten letras y espacios.")

    correo = input("Ingrese su correo electrónico: ")
    direccion = input("Ingrese su dirección: ")
    telefono = input("Ingrese su número de teléfono: ")

    # Asegúrate de pasar el carrito actual a generar_factura
    archivo = generar_factura(nombre, correo, direccion, telefono, carrito)

    # Actualizaciones para el registro de clientes
    fecha_registro = datetime.datetime.now().strftime("%Y-%m-%d")
    total_compra_actual = sum(item[2] for item in carrito)
    
    if correo not in clientes:
        clientes[correo] = {
            "nombre": nombre,
            "direccion": direccion,
            "telefono": telefono,
            "registro": fecha_registro,
            "compras": []
        }
    clientes[correo]["compras"].append(total_compra_actual)
    recomendar_productos(correo)

    enviar = input("\nDesea que le enviemos la factura por correo? (si/no): ").lower()
    if enviar == "si":
        enviar_correo(correo, archivo)
    else:
        print("\nPuede descargar su factura desde el archivo generado.")

# Mostrar carrito
def ver_carrito():
    if not carrito:
        print("\n🛒 Su carrito está vacío.")
    else:
        print("\n🛒 Su carrito contiene:")
        total = 0
        for item in carrito:
            print(f"➡ {item[0]} x {item[1]}  Precio total ${item[2]:.2f}")
            total += item[2]
        print(f"\n💰 Total a pagar: ${total:.2f}")

# Agregar al carrito
def agregar_al_carrito():
    os.system("cls")
    print("\n🛍 Productos disponibles:")
    for producto, detalle in productos.items():
        print(f"➡ {producto} - ${detalle['precio']:.2f}")
        print(f"    📄 Descripción: {detalle['descripcion']}")

    producto = input("\nIngrese el nombre del producto que desea agregar: ").capitalize()
    if producto in productos:
        while True:
            try:
                cantidad = int(input("Ingrese la cantidad: "))
                if cantidad > 0:
                    break
                else:
                    print("🚫 La cantidad debe ser mayor a cero.")
            except ValueError: # Capturar el error específico
                print("🚫 Ingrese un número válido.")

        subtotal = productos[producto]['precio'] * cantidad
        carrito.append((producto, cantidad, subtotal))
        print(f"\n✅ {producto} agregado al carrito.")
    else:
        print("🚫 Producto no disponible.")

# Eliminar del carrito
def eliminar_del_carrito():
    if not carrito:
        print("\n🛒 Su carrito está vacío.")
        return

    print("\n🗑 Productos en el carrito:")
    for i, item in enumerate(carrito, 1):
        print(f"{i}. {item[0]} x {item[1]}")

    while True:
        try:
            seleccion = int(input("Ingrese el número del producto que desea eliminar: "))
            if 1 <= seleccion <= len(carrito):
                eliminado = carrito.pop(seleccion - 1)
                print(f"\n✅ {eliminado[0]} eliminado del carrito.")
                break
            else:
                print("🚫 Selección inválida.")
        except ValueError: # Capturar el error específico
            print("🚫 Ingrese un número válido.")

# Registrar nuevo empleado
def agregar_empleado():
    usuario = input("Ingrese nombre de usuario: ")
    if usuario in usuarios:
        print("🚫 Usuario ya existente.")
        return

    contrasena = input("Ingrese contraseña: ")
    fecha_ingreso = datetime.datetime.now().strftime("%Y-%m-%d")
    
    while True:
        try:
            salario = float(input("Ingrese salario mensual: "))
            if salario > 0:
                break
            else:
                print("🚫 El salario debe ser mayor a cero.")
        except ValueError:
            print("🚫 Ingrese un número válido para el salario.")

    usuarios[usuario] = {"contrasena": contrasena, "fecha_ingreso": fecha_ingreso, "salario": salario}
    print("✅ Empleado registrado exitosamente.")

# Ver empleados
def ver_empleados():
    print("\n📋 Lista de empleados:")
    for usuario, datos in usuarios.items():
        if usuario != "propietario": 
            print(f"➡ Usuario: {usuario} | Contraseña: {datos['contrasena']} | Ingreso: {datos['fecha_ingreso']} | Salario: ${datos['salario']:.2f}")

# Agregar gasto
def agregar_gasto():
    descripcion = input("Ingrese descripción del gasto: ")
    while True:
        try:
            monto = float(input("Ingrese el monto del gasto: "))
            if monto > 0:
                break
            else:
                print("🚫 El monto debe ser mayor a cero.")
        except ValueError:
            print("🚫 Ingrese un número válido para el monto.")
    gastos.append({"descripcion": descripcion, "monto": monto})
    print("✅ Gasto registrado.")

# Generar reporte contable
def reporte_contable():
    total_ventas = sum(ventas)
    total_gastos = sum([gasto['monto'] for gasto in gastos])
    ganancia = total_ventas - total_gastos

    df = pd.DataFrame({
        'Concepto': ['Ventas', 'Gastos', 'Ganancia'],
        'Monto': [total_ventas, total_gastos, ganancia]
    })

    archivo = 'reporte_contable.xlsx'
    df.to_excel(archivo, index=False)
    print(f"\n✅ Reporte contable generado: {archivo}")

    plt.figure(figsize=(6, 4))
    plt.bar(df['Concepto'], df['Monto'], color=['green', 'red', 'blue'])
    plt.title('Estado de cuentas')
    plt.ylabel('Monto ($)')
    plt.savefig('grafico_estado_cuentas.png')
    plt.show()

def calcular_nomina():
    print("\n📊 Cálculo de nómina mensual:")
    total = 0
    for usuario, datos in usuarios.items():
        if usuario != "propietario": 
            print(f"➡ {usuario}: ${datos['salario']:.2f}")
            total += datos['salario']
    print(f"\n💰 Total de nómina: ${total:.2f}")
    return total

def liquidar_empleado():
    empleado = input("Ingrese el usuario del empleado a liquidar: ")
    if empleado in usuarios and empleado != "propietario": 
        fecha_ingreso = datetime.datetime.strptime(usuarios[empleado]["fecha_ingreso"], "%Y-%m-%d")
        hoy = datetime.datetime.now()
        antiguedad = (hoy - fecha_ingreso).days / 365
        salario = usuarios[empleado]["salario"]
        liquidacion = antiguedad * salario * 0.5
        print(f"\n📤 Liquidación para {empleado}: ${liquidacion:.2f}")
        del usuarios[empleado]
        print(f"✅ Empleado {empleado} liquidado y eliminado del sistema.")
    else:
        print("🚫 Empleado no encontrado o inválido.")

def recomendar_productos(correo_cliente): 
    if correo_cliente in clientes and clientes[correo_cliente]["compras"]:
        print("\n🧠 Recomendaciones inteligentes:")
        ult_compra = clientes[correo_cliente]["compras"][-1] 
        if ult_compra < 20:
            print("🛍 Te recomendamos nuestra sección de accesorios.")
        elif ult_compra < 60:
            print("👕 Te pueden interesar nuestros productos de ropa.")
        else:
            print("👞 Tal vez te gusten nuestros productos premium.")
    else:
        print("\nNo hay historial de compras para hacer recomendaciones aún.")

def mostrar_clientes():
    if not clientes:
        print("\n👥 No hay clientes registrados aún.")
        return
    print("\n👥 Clientes registrados:")
    for correo, datos in clientes.items():
        print(f"➡ {datos['nombre']} | Correo: {correo} | Tel: {datos['telefono']}")
        print(f"    📅 Registrado: {datos['registro']} | 🛒 Compras: {len(datos['compras'])}")
        
        total_gastado = sum(datos['compras'])
        print(f"    💰 Total gastado: ${total_gastado:.2f}")
        if datos['compras']:
            promedio = total_gastado / len(datos['compras'])
            clasificacion = "Premium" if promedio > 60 else "Frecuente" if promedio > 20 else "Ocasional"
            print(f"    📊 Promedio por compra: ${promedio:.2f} | Tipo de cliente: {clasificacion}\n")
        else:
            print("    📊 Sin compras registradas. | Tipo de cliente: Nuevo\n")

def estado_de_cuenta_completo():
    total_ventas = sum(ventas)
    total_gastos = sum(g["monto"] for g in gastos)
    total_nomina = calcular_nomina() 
    ganancia = total_ventas - total_gastos - total_nomina

    print("\n📄 ESTADO DE CUENTA INTEGRAL")
    print(f"🟢 Ventas totales: ${total_ventas:.2f}")
    print(f"🔴 Gastos operativos: ${total_gastos:.2f}")
    print(f"🟠 Nómina mensual: ${total_nomina:.2f}")
    print(f"🔵 Ganancia neta: ${ganancia:.2f}")

    # Gráfico principal
    df_financiero = pd.DataFrame({
        'Concepto': ['Ventas', 'Gastos', 'Nómina', 'Ganancia'],
        'Monto': [total_ventas, total_gastos, total_nomina, ganancia]
    })
    df_financiero.to_excel("estado_cuenta.xlsx", index=False)

    plt.figure(figsize=(7, 5))
    colores = ['green', 'red', 'orange', 'blue']
    plt.bar(df_financiero['Concepto'], df_financiero['Monto'], color=colores)
    plt.title('Resumen Financiero')
    plt.ylabel('Monto ($)')
    plt.savefig('estado_cuenta_grafico.png')
    plt.show()

    # Gráfico ventas por cliente
    if clientes:
        totales_por_cliente = {datos['nombre']: sum(datos['compras']) for datos in clientes.values() if datos['compras']}
        if totales_por_cliente: # Asegúrate de que haya datos para graficar
            df_clientes = pd.DataFrame(list(totales_por_cliente.items()), columns=['Cliente', 'Total Gastado'])
            plt.figure(figsize=(8, 5))
            plt.bar(df_clientes['Cliente'], df_clientes['Total Gastado'], color='purple')
            plt.title('Ventas por Cliente')
            plt.ylabel('Monto ($)')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig('ventas_por_cliente.png')
            plt.show()
        else:
            print("\nNo hay compras registradas por clientes para generar el gráfico de ventas por cliente.")
    else:
        print("\nNo hay clientes registrados para generar el gráfico de ventas por cliente.")

# Menú tienda
def menu_tienda():
    global carrito # Indicar que se modificará la variable global carrito
    while True:
        print("\n🏬 Bienvenido a la tienda PIGEEM 🏬")
        print("1. Ver productos")
        print("2. Agregar producto al carrito")
        print("3. Ver carrito")
        print("4. Eliminar producto del carrito")
        print("5. Confirmar compra")
        print("6. Volver al menú principal")

        opcion = input("Seleccione una opción ➡ ")

        if opcion == "1":
            print("\n🛍 Productos disponibles:")
            for producto, detalle in productos.items():
                print(f"➡ {producto} - ${detalle['precio']:.2f}")
                print(f"    📄 Descripción: {detalle['descripcion']}")
        elif opcion == "2":
            agregar_al_carrito()
        elif opcion == "3":
            ver_carrito()
        elif opcion == "4":
            eliminar_del_carrito()
        elif opcion == "5":
            if carrito:
                formulario()
                carrito.clear() # Limpiar el carrito después de una compra exitosa
            else:
                print("🚫 No hay productos en el carrito para confirmar la compra.")
        elif opcion == "6":
            break
        else:
            print("🚫 Opción inválida.")

# Login para empleados y dueño
def login():
    usuario = input("Ingrese su nombre de usuario: ")
    if usuario in usuarios:
        contrasena = input("Ingrese su contraseña: ")
        if contrasena == usuarios[usuario]['contrasena']:
            print(f"\n✅ Bienvenido {usuario}")
            if usuario == "propietario": # Asegúrate de que el nombre del propietario sea consistente
                menu_dueno()
            else:
                menu_empleados()
        else:
            print("🚫 Contraseña incorrecta.")
    else:
        print("🚫 Usuario no encontrado.")

# Menú empleados
def menu_empleados():
    while True:
        print("\n🔐 Menú de empleados 🔐")
        print("1. Ver productos")
        print("2. Agregar nuevo producto")
        print("3. Eliminar producto")
        print("4. Volver al menú principal")

        opcion = input("Seleccione una opción ➡ ")
        if opcion == "1":
            print("\n🛍 Productos disponibles:")
            for producto, detalle in productos.items():
                print(f"➡ {producto} - ${detalle['precio']:.2f}")
                print(f"    📄 Descripción: {detalle['descripcion']}")
        elif opcion == "2":
            nuevo = input("Ingrese el nombre del nuevo producto: ").capitalize()
            if nuevo in productos:
                print("🚫 El producto ya existe.")
            else:
                while True:
                    try:
                        precio = float(input("Ingrese el precio del producto: "))
                        if precio > 0:
                            descripcion = input("Ingrese la descripción del producto: ")
                            productos[nuevo] = {"precio": precio, "descripcion": descripcion}
                            print(f"\n✅ Producto {nuevo} agregado.")
                            break
                        else:
                            print("🚫 El precio debe ser mayor a cero.")
                    except ValueError:
                        print("🚫 Ingrese un precio válido.")
        elif opcion == "3":
            eliminar = input("Ingrese el nombre del producto a eliminar: ").capitalize()
            if eliminar in productos:
                del productos[eliminar]
                print(f"\n✅ Producto {eliminar} eliminado.")
            else:
                print("🚫 Producto no encontrado.")
        elif opcion == "4":
            break
        else:
            print("🚫 Opción inválida.")

# Menú dueño
def menu_dueno():
    while True:
        print("\n👑 Menú de propietario 👑")
        print("1. Ver empleados")
        print("2. Agregar nuevo empleado")
        print("3. Agregar nuevo gasto")
        print("4. Ver estado de cuentas y generar reporte (trabajando en ello)")
        print("5. Calcular nómina")
        print("6. Liquidar empleado")
        print("7. Ver clientes registrados")
        print("8. Estado de cuenta completo (con gráficos)(trabajando en ello)")
        print("9. Volver al menú principal")

        opcion = input("Seleccione una opción ➡ ")

        if opcion == "1":
            ver_empleados()
        elif opcion == "2":
            agregar_empleado()
        elif opcion == "3":
            agregar_gasto()
        elif opcion == "4":
            reporte_contable()
        elif opcion == "5":
            calcular_nomina()
        elif opcion == "6":
            liquidar_empleado()
        elif opcion == "7":
            mostrar_clientes()
        elif opcion == "8":
            estado_de_cuenta_completo()
        elif opcion == "9":
            break
        else:
            print("🚫 Opción inválida.")

# Menú principal
def menu_principal():
    while True:
        print("\n🌟 Bienvenido a PIGEEM 🌟")
        print("1. Ir a la tienda 🛒")
        print("2. Login 🔑")
        print("3. Salir ❌")

        opcion = input("Seleccione una opción ➡ ")
        if opcion == "1":
            menu_tienda()
        elif opcion == "2":
            login()
        elif opcion == "3":
            print("\n👋 Gracias por visitarnos. Hasta luego!")
            break
        else:
            print("🚫 Opción inválida.")

# Ejecutar el programa
if __name__ == "__main__":
    menu_principal()
