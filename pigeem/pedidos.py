import os
import pandas as pd
import requests
from sqlalchemy import create_engine, text
from datetime import date

from .base import engine as DB_ENGINE

WA_TOKEN = os.getenv('WHATSAPP_TOKEN')
WA_NUMBER = os.getenv('WHATSAPP_NUMBER')



def enviar_whatsapp(numero: str, mensaje: str):
    if not WA_TOKEN or not WA_NUMBER:
        return
    url = f'https://graph.facebook.com/v18.0/{WA_NUMBER}/messages'
    headers = {
        'Authorization': f'Bearer {WA_TOKEN}',
        'Content-Type': 'application/json'
    }
    data = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": mensaje}
    }
    response = requests.post(url, headers=headers, json=data, timeout=15)
    if response.status_code != 200:
        response.raise_for_status()

def crear_pedido(datos: dict) -> int:
    with DB_ENGINE.begin() as conn:
        res = conn.execute(
            text("INSERT INTO pedidos (cliente, fecha, estado, total) VALUES (:c, :f, :e, :t) RETURNING id"),
            {"c": datos['cliente'], "f": datos['fecha'], "e": 'nuevo', "t": datos['total']}
        )
        pedido_id = res.scalar()
        for item in datos['detalle']:
            conn.execute(
                text("INSERT INTO detalle_pedidos (pedido_id, producto, cantidad, precio_unitario)"
                     " VALUES (:pid, :p, :q, :u)"),
                {"pid": pedido_id, "p": item['producto'], "q": item['cantidad'], "u": item['precio_unitario']}
            )
    return pedido_id

def actualizar_estado(pedido_id: int, nuevo_estado: str):
    if nuevo_estado not in {'nuevo', 'en_proceso', 'entregado', 'cancelado'}:
        raise ValueError('Estado de pedido inválido.')
    fecha = date.today()
    with DB_ENGINE.begin() as conn:
        result = conn.execute(
            text("UPDATE pedidos SET estado = :e WHERE id = :id"),
            {"e": nuevo_estado, "id": pedido_id}
        )
        if result.rowcount == 0:
            raise ValueError('El pedido no existe.')
    with DB_ENGINE.connect() as conn:
        cliente = conn.execute(
            text("SELECT cliente FROM pedidos WHERE id = :id"), {"id": pedido_id}
        ).scalar()
    mensaje = f"Pedido #{pedido_id}: estado cambiado a {nuevo_estado} el {fecha}"
    try:
        enviar_whatsapp(cliente, mensaje)
    except requests.RequestException as e:
        os.makedirs('logs', exist_ok=True)
        with open('logs/whatsapp_errors.log', 'a') as f:
            f.write(f"Error al enviar al pedido {pedido_id}: {str(e)}\n")
