import argparse
from datetime import date
import json
from pathlib import Path
import sys


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="PIGEEM · proyectos, tienda y pedidos")
    sub = parser.add_subparsers(dest="operation", required=True)
    sub.add_parser("tienda")
    sub.add_parser("horas")
    create = sub.add_parser("pedido")
    create.add_argument("archivo", type=Path)
    update = sub.add_parser("estado")
    update.add_argument("pedido", type=int)
    update.add_argument("estado", choices=["nuevo", "en_proceso", "entregado", "cancelado"])
    report = sub.add_parser("reporte")
    report.add_argument("inicio", type=date.fromisoformat)
    report.add_argument("fin", type=date.fromisoformat)
    args = parser.parse_args()
    if args.operation == "tienda":
        from .tienda import menu_principal
        menu_principal()
        return
    if args.operation == "horas":
        from .horas import menu
        menu()
        return
    from .base import initialize_sqlite
    initialize_sqlite()
    if args.operation == "pedido":
        from .pedidos import crear_pedido
        print(f"Pedido #{crear_pedido(json.loads(args.archivo.read_text(encoding='utf-8')))}")
    elif args.operation == "estado":
        from .pedidos import actualizar_estado
        actualizar_estado(args.pedido, args.estado)
        print(f"Pedido #{args.pedido}: {args.estado}")
    else:
        if args.inicio > args.fin:
            parser.error("La fecha inicial debe ser anterior o igual a la final.")
        from .reportes import grafico_ingresos_gastos, grafico_saldos, saldo_por_cuenta
        start, end = args.inicio.isoformat(), args.fin.isoformat()
        grafico_saldos(saldo_por_cuenta(start, end), start, end)
        grafico_ingresos_gastos(start, end)
        print("Gráficos guardados en output/.")


if __name__ == "__main__":
    main()
