# graficos.py
import argparse
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text
import os

OUTPUT_DIR = 'output'

from .base import engine

def saldo_por_cuenta(fecha_inicio: str, fecha_fin: str) -> pd.DataFrame:
    query = text(
        """
        SELECT c.nombre AS cuenta,
               SUM(t.debe) AS debe,
               SUM(t.haber) AS haber
        FROM transacciones t
        JOIN cuentas c ON t.cuenta_id = c.id
        WHERE t.fecha BETWEEN :fi AND :ff
        GROUP BY c.nombre;
        """
    )
    df = pd.read_sql(query, engine, params={"fi": fecha_inicio, "ff": fecha_fin})
    df['saldo'] = df['debe'] - df['haber']
    return df[['cuenta', 'saldo']]

def estado_resultados(fecha_inicio: str, fecha_fin: str) -> dict:
    df_saldos = saldo_por_cuenta(fecha_inicio, fecha_fin)
    ingresos = df_saldos[df_saldos['cuenta'].str.contains('ingreso', case=False)]['saldo'].sum()
    gastos = df_saldos[df_saldos['cuenta'].str.contains('gasto', case=False)]['saldo'].sum()
    utilidad = ingresos - gastos
    return {
        'total_ingresos': ingresos,
        'total_gastos': gastos,
        'utilidad': utilidad
    }

def grafico_saldos(df_saldos, fecha_inicio, fecha_fin):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    plt.figure()
    plt.bar(df_saldos['cuenta'], df_saldos['saldo'])
    plt.xlabel('Cuenta')
    plt.ylabel('Saldo')
    plt.title(f'Saldos {fecha_inicio} a {fecha_fin}')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/saldos_{fecha_inicio}_{fecha_fin}.png")
    plt.close()

def grafico_ingresos_gastos(fecha_inicio, fecha_fin):
    er = estado_resultados(fecha_inicio, fecha_fin)
    fechas = ['Resultados']
    ingresos = [er['total_ingresos']]
    gastos = [er['total_gastos']]

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    plt.figure()
    plt.plot(fechas, ingresos, marker='o', label='Ingresos')
    plt.plot(fechas, gastos, marker='o', label='Gastos')
    plt.xlabel('')
    plt.ylabel('Monto')
    plt.title(f'Ingresos vs Gastos {fecha_inicio} a {fecha_fin}')
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/ing_gas_{fecha_inicio}_{fecha_fin}.png")
    plt.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inicio', required=True)
    parser.add_argument('--fin', required=True)
    args = parser.parse_args()

    df = saldo_por_cuenta(args.inicio, args.fin)
    grafico_saldos(df, args.inicio, args.fin)
    grafico_ingresos_gastos(args.inicio, args.fin)

if __name__ == '__main__':
    main()
