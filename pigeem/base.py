import os

from sqlalchemy import create_engine, text


database_url = os.environ.get("PIGEEM_DATABASE_URL", "sqlite:///pigeem.db")
engine = create_engine(database_url)


def initialize_sqlite():
    if engine.dialect.name != "sqlite":
        return
    statements = [
        "CREATE TABLE IF NOT EXISTS pedidos (id INTEGER PRIMARY KEY, cliente TEXT NOT NULL, fecha DATE NOT NULL, estado TEXT NOT NULL, total NUMERIC NOT NULL)",
        "CREATE TABLE IF NOT EXISTS detalle_pedidos (id INTEGER PRIMARY KEY, pedido_id INTEGER NOT NULL REFERENCES pedidos(id), producto TEXT NOT NULL, cantidad INTEGER NOT NULL, precio_unitario NUMERIC NOT NULL)",
        "CREATE TABLE IF NOT EXISTS cuentas (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL)",
        "CREATE TABLE IF NOT EXISTS transacciones (id INTEGER PRIMARY KEY, cuenta_id INTEGER NOT NULL REFERENCES cuentas(id), fecha DATE NOT NULL, debe NUMERIC NOT NULL, haber NUMERIC NOT NULL)",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
