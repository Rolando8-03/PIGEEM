from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class FlujosPigeem(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.root = Path(__file__).resolve().parents[1]
        self.environment = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join(filter(None, [str(self.root), os.environ.get("PYTHONPATH")])),
            "PYTHONIOENCODING": "utf-8",
            "PIGEEM_HORAS_FILE": str(self.directory / "horas.json"),
            "PIGEEM_DATABASE_URL": "sqlite:///pedidos.db",
            "WHATSAPP_TOKEN": "",
            "WHATSAPP_NUMBER": "",
        }

    def run_pigeem(self, *args, inputs=None):
        result = subprocess.run([sys.executable, "-m", "pigeem", *args], input=inputs,
                                cwd=self.directory, env=self.environment, encoding="utf-8",
                                capture_output=True, timeout=25)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def test_crear_pedido_y_cambiar_estado(self):
        example = self.root / "ejemplos" / "pedido.json"
        self.assertIn("Pedido #1", self.run_pigeem("pedido", str(example)))
        self.assertIn("entregado", self.run_pigeem("estado", "1", "entregado"))
        with closing(sqlite3.connect(self.directory / "pedidos.db")) as connection:
            row = connection.execute("select estado, total from pedidos where id = 1").fetchone()
            details = connection.execute("select cantidad from detalle_pedidos where pedido_id = 1").fetchall()
        self.assertEqual(("entregado", 30), row)
        self.assertEqual([(2,)], details)

    def test_no_facturar_las_mismas_horas_dos_veces(self):
        self.assertIn("Horas registradas", self.run_pigeem("horas", inputs="1\n1\n1\n2\n4\n"))
        self.assertIn("Factura generada: $100.0", self.run_pigeem("horas", inputs="2\n1\n4\n"))
        self.assertIn("No hay horas pendientes", self.run_pigeem("horas", inputs="2\n1\n4\n"))
        data = json.loads((self.directory / "horas.json").read_text(encoding="utf-8"))
        self.assertTrue(data["horas"][0]["facturado"])
        self.assertEqual(1, len(data["facturas"]))
