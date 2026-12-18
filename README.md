# PIGEEM

**Asignatura:** CNU0125 · Introducción a la Programación.

Ejercicio de gestión para una tienda y un equipo de trabajo. Reúne el catálogo y el carrito, facturas en PDF, registro de horas por proyecto, pedidos, gastos, nómina de demostración y gráficos contables. La interfaz disponible es la consola. El [diseño web](docs/arquitectura_web.md) recoge la propuesta de la entrega.

## Ejecutar

Con Python 3.10 o posterior, abre una terminal en la raíz del repositorio:

```sh
python -m pip install -r requirements.txt
python -m pigeem tienda
python -m pigeem horas
```

Para probar el circuito de pedidos sin instalar PostgreSQL:

```sh
python -m pigeem pedido ejemplos/pedido.json
python -m pigeem estado 1 entregado
python -m pigeem reporte 2026-12-01 2026-12-31
```

En una base nueva, el primer comando devuelve `Pedido #1`. El segundo guarda el estado `entregado` y el tercero escribe dos gráficos en `output/`. La base `pigeem.db` se crea en la carpeta local. La tienda y el registro de horas usan los datos de demostración de sus módulos.

En el menú de horas, registrá una jornada y luego emití la factura del proyecto. Las jornadas facturadas se conservan en `pigeem_horas.json` y quedan fuera de la próxima liquidación. Podés usar `PIGEEM_HORAS_FILE` para elegir otra ruta.

El correo se activa con `PIGEEM_SMTP_USER` y `PIGEEM_SMTP_PASSWORD`. Para activar WhatsApp configura `WHATSAPP_TOKEN` y `WHATSAPP_NUMBER` en el entorno y usa un destinatario de prueba válido. La aplicación arranca con ambas integraciones desactivadas por defecto.
