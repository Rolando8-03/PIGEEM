# Arquitectura del Sistema PIGEEM

## Estructura general

El sistema está dividido en dos plataformas web conectadas:

1. **Página pública para clientes**  
   URL: `/`  
   - Accesible sin registro.
   - Permite ver productos, comprar y recibir factura digital.

2. **Página privada para empleados y el dueño**  
   URL: `/admin`  
   - Solo accesible mediante login.
   - Muestra paneles específicos según el tipo de usuario.

---

## 👤 Roles y vistas

| Rol       | Acceso                             | Funcionalidades principales                                              |
|-----------|------------------------------------|-------------------------------------------------------------------------|
| Cliente   | Página pública                     | Ver catálogo, agregar al carrito, realizar compra, recibir factura PDF |
| Empleado  | Página privada con login           | Visualizar y gestionar compras realizadas por los clientes             |
| Dueño     | Página privada con login           | Ver todas las compras y resumen financiero (ingresos, métricas)        |

---

## Flujo de acceso

### 1. Cliente
- Accede libremente a la web pública (`/`)
- Agrega productos al carrito
- Al hacer clic en "Pagar", completa un formulario con sus datos:
  - Nombre, correo, dirección, etc.
- El sistema:
  - Registra la compra
  - Genera una **factura en PDF**
  - La muestra para descargar
  - La envía por correo electrónico al cliente

### 2. Empleado
- Inicia sesión en la web privada (`/admin`)
- Ve la lista de compras realizadas
- Gestiona el estado de los pedidos (por ejemplo, "entregado", "cancelado")

### 3. Dueño
- Inicia sesión en la web privada (`/admin`)
- Accede a un **panel financiero** donde puede ver:
  - Todas las compras realizadas
  - Total de ingresos
  - Reportes y métricas financieras

---

## Módulos del sistema

| Módulo               | Función principal                                                    | Usuarios que lo usan     |
|----------------------|----------------------------------------------------------------------|--------------------------|
| **Catálogo**              | Mostrar productos disponibles                                       | Cliente                  |
| **Carrito / Compras**     | Permitir agregar productos, finalizar compra y generar factura      | Cliente, Empleado        |
| **Facturación**           | Crear factura digital en PDF y enviarla por correo                  | Cliente                  |
| **Autenticación**         | Controlar acceso al sistema privado según rol (Empleado o Dueño)    | Empleado, Dueño          |
| **Gestión de Pedidos**    | Ver y gestionar compras realizadas                                  | Empleado                 |
| **Reportes / Finanzas**   | Ver datos económicos, ventas y métricas                             | Dueño                    |
| **Dashboard / Redirección** | Detectar tipo de usuario tras login y redirigirlo a su panel      | Empleado, Dueño          |


## Generación de factura digital

Una vez el cliente finaliza su compra:
1. El sistema renderiza una factura en HTML con los datos de la compra.
3. El PDF es:
   - Mostrado en pantalla (con botón "Descargar factura")
   - Enviado automáticamente por correo electrónico al cliente

### Datos que incluye la factura:
- Número de factura
- Fecha y hora
- Datos del cliente
- Lista de productos
- Total a pagar
- Logo de la empresa

## Diagrama lógico del sistema

         +----------------+
         |    Cliente     |
         +----------------+
                 |
                 v
    +-----------------------------+
    | Catálogo de productos (/)   |
    +-----------------------------+
                 |
                 v
    +-----------------------------+
    |     Carrito de compras      |
    +-----------------------------+
                 |
                 v
    +--------------------------------------+
    | Formulario con datos del cliente     |
    +--------------------------------------+
                 |
                 v
    +--------------------------------------+
    | Generación automática de factura PDF |
    +--------------------------------------+
            |                      |
            v                      v
+--------------------+    +-------------------------+
| Descarga directa   |    | Envío por correo        |
| de la factura      |    | al cliente              |
+--------------------+    +-------------------------+

────────────────────────────────────────────────────────────

         +----------------+        +----------------+
         |    Empleado    |        |   Propietario  |
         +----------------+        +----------------+
                 |                          |
                 +-----------+--------------+
                             |
                             v
                +---------------------------+
                | Inicio de sesión (/admin) |
                +---------------------------+
                             |
                  +----------+----------+
                  |                     |
                  v                     v
  +-----------------------------+   +------------------------------+
  | Gestión de compras          |   | Panel de reportes y finanzas |
  +-----------------------------+   +------------------------------+
