import sqlite3
import pandas as pd
from datetime import datetime
import re
import os

EMPRESA_DB = "empresas.db"
HISTORICO_DB = "historico_presumido.db"


# ---------------------------------------------------------
#                 FUNÇÕES DE CONEXÃO
# ---------------------------------------------------------
def conectar_empresas():
    return sqlite3.connect(EMPRESA_DB)


def conectar_historico():
    conn = sqlite3.connect(HISTORICO_DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_mensal (
            cnpj TEXT,
            empresa TEXT,
            mes INTEGER,
            ano INTEGER,
            faturamento REAL,
            pis REAL,
            cofins REAL,
            total_impostos REAL,
            data_calculo TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_trimestral (
            cnpj TEXT,
            empresa TEXT,
            trimestre TEXT,
            ano INTEGER,
            faturamento REAL,
            base_irpj REAL,
            base_csll REAL,
            irpj REAL,
            csll REAL,
            total_impostos REAL,
            data_calculo TEXT
        )
    """)

    conn.commit()
    return conn


# ---------------------------------------------------------
#                 UTILITÁRIOS
# ---------------------------------------------------------
def sanitize_filename(s: str) -> str:
    if s is None: return ""
    s = s.replace(" ", "_")
    return re.sub(r"[^A-Za-z0-9\-_]", "", s)


# ---------------------------------------------------------
#       LISTAR EMPRESAS LUCRO PRESUMIDO
# ---------------------------------------------------------
def listar_empresas_lucro_presumido():
    conn = conectar_empresas()
    cur = conn.cursor()
    cur.execute("""
        SELECT cnpj, razao_social, atividade
        FROM empresas
        WHERE regime_tributario = 'Lucro Presumido'
    """)
    empresas = cur.fetchall()
    conn.close()
    return empresas


# ---------------------------------------------------------
#                CÁLCULOS MENSAL / TRIMESTRAL
# ---------------------------------------------------------
def calcular_mensal_lp(faturamento):
    pis = faturamento * 0.0065
    cofins = faturamento * 0.03
    total = pis + cofins
    return {"pis": pis, "cofins": cofins, "total": total}


def calcular_trimestral_lp(faturamento, atividade):
    presuncoes = {
        "Comércio": {"irpj": 0.08, "csll": 0.12},
        "Indústria": {"irpj": 0.08, "csll": 0.12},
        "Serviços": {"irpj": 0.32, "csll": 0.32}
    }

    base_irpj = faturamento * presuncoes[atividade]["irpj"]
    base_csll = faturamento * presuncoes[atividade]["csll"]

    irpj = base_irpj * 0.15
    csll = base_csll * 0.09

    total = irpj + csll

    return {
        "base_irpj": base_irpj,
        "base_csll": base_csll,
        "irpj": irpj,
        "csll": csll,
        "total": total
    }


# ---------------------------------------------------------
#              EXECUTAR CÁLCULO MENSAL
# ---------------------------------------------------------
def calculo_mensal():
    empresas = listar_empresas_lucro_presumido()
    if not empresas:
        print("Nenhuma empresa cadastrada no Lucro Presumido.")
        return

    print("\n=== EMPRESAS ===")
    for i, e in enumerate(empresas, 1):
        print(f"{i}. {e[1]} | CNPJ: {e[0]} | Atividade: {e[2]}")

    try:
        escolha = int(input("\nEscolha a empresa: ")) - 1
    except:
        print("Opção inválida.")
        return

    if escolha < 0 or escolha >= len(empresas):
        print("Empresa inválida.")
        return

    cnpj, nome, atividade = empresas[escolha]

    # Entrada de dados
    try:
        mes = int(input("Mês (1-12): "))
        ano = int(input("Ano: "))
        faturamento = float(input("Faturamento do mês: ").replace(",", "."))
    except:
        print("Entrada inválida!")
        return

    resultados = calcular_mensal_lp(faturamento)

    print("\n=== RESULTADO MENSAL ===")
    print(f"PIS: R$ {resultados['pis']:.2f}")
    print(f"COFINS: R$ {resultados['cofins']:.2f}")
    print(f"TOTAL: R$ {resultados['total']:.2f}")

    # Salvar no histórico
    conn = conectar_historico()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO historico_mensal VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        cnpj, nome, mes, ano, faturamento,
        resultados["pis"], resultados["cofins"],
        resultados["total"],
        datetime.now().strftime("%d/%m/%Y %H:%M")
    ))
    conn.commit()
    conn.close()

    print("\n💾 Cálculo salvo no histórico.")


# ---------------------------------------------------------
#           EXECUTAR CÁLCULO TRIMESTRAL
# ---------------------------------------------------------
def calculo_trimestral():
    empresas = listar_empresas_lucro_presumido()
    if not empresas:
        print("Nenhuma empresa cadastrada.")
        return

    print("\n=== EMPRESAS ===")
    for i, e in enumerate(empresas, 1):
        print(f"{i}. {e[1]} | CNPJ: {e[0]} | Atividade: {e[2]}")

    try:
        escolha = int(input("\nEscolha a empresa: ")) - 1
    except:
        print("Opção inválida.")
        return

    if escolha < 0 or escolha >= len(empresas):
        print("Empresa inválida.")
        return

    cnpj, nome, atividade = empresas[escolha]

    try:
        trimestre = int(input("Trimestre (1-4): "))
        ano = int(input("Ano: "))
        faturamento = float(input("Faturamento do trimestre: ").replace(",", "."))
    except:
        print("Entrada inválida.")
        return

    # Aviso de trimestre incompleto
    mes_atual = datetime.now().month
    ano_atual = datetime.now().year
    fim_t = {1: 3, 2: 6, 3: 9, 4: 12}[trimestre]

    if ano == ano_atual and mes_atual < fim_t:
        print("\n⚠ AVISO: O trimestre ainda não está completo.\n")

    resultados = calcular_trimestral_lp(faturamento, atividade)

    print("\n=== RESULTADO TRIMESTRAL ===")
    for k, v in resultados.items():
        print(f"{k}: R$ {v:.2f}")

    # Salvar no histórico
    conn = conectar_historico()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO historico_trimestral VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        cnpj, nome, f"T{trimestre}", ano, faturamento,
        resultados["base_irpj"], resultados["base_csll"],
        resultados["irpj"], resultados["csll"],
        resultados["total"],
        datetime.now().strftime("%d/%m/%Y %H:%M")
    ))
    conn.commit()
    conn.close()

    print("\n💾 Cálculo salvo no histórico.")


# ---------------------------------------------------------
#              IMPRESSÃO DO RELATÓRIO EXCEL
# ---------------------------------------------------------
def imprimir_relatorio():
    print("\n=== Tipo de Relatório ===")
    print("1 - Mensal (PIS/COFINS)")
    print("2 - Trimestral (IRPJ/CSLL)")
    tipo = input("Escolha: ")

    empresas = listar_empresas_lucro_presumido()

    if not empresas:
        print("Nenhuma empresa cadastrada.")
        return

    print("\n=== EMPRESAS ===")
    for i, e in enumerate(empresas, 1):
        print(f"{i}. {e[1]} | CNPJ: {e[0]}")

    try:
        escolha = int(input("\nEscolha a empresa: ")) - 1
    except:
        print("Entrada inválida.")
        return

    if escolha < 0 or escolha >= len(empresas):
        print("Empresa inválida.")
        return

    cnpj, nome, _ = empresas[escolha]
    safe_cnpj = sanitize_filename(cnpj)

    conn = conectar_historico()
    cur = conn.cursor()

    if tipo == "1":
        mes = int(input("Mês (1-12): "))
        ano = int(input("Ano: "))

        cur.execute("""
            SELECT * FROM historico_mensal
            WHERE cnpj = ? AND mes = ? AND ano = ?
        """, (cnpj, mes, ano))

        registros = cur.fetchall()

        if not registros:
            print("\nNenhum cálculo encontrado para este mês.")
            return

        df = pd.DataFrame(registros, columns=[
            "CNPJ", "Empresa", "Mês", "Ano", "Faturamento",
            "PIS", "COFINS", "Total", "Calculado em"
        ])

        filename = f"relatorio_mensal_{safe_cnpj}_{ano}_{mes}.xlsx"

    elif tipo == "2":
        trimestre = int(input("Trimestre (1-4): "))
        ano = int(input("Ano: "))

        cur.execute("""
            SELECT * FROM historico_trimestral
            WHERE cnpj = ? AND trimestre = ? AND ano = ?
        """, (cnpj, f"T{trimestre}", ano))

        registros = cur.fetchall()

        if not registros:
            print("\nNenhum cálculo encontrado para este trimestre.")
            return

        df = pd.DataFrame(registros, columns=[
            "CNPJ", "Empresa", "Trimestre", "Ano", "Faturamento",
            "Base IRPJ", "Base CSLL", "IRPJ", "CSLL",
            "Total", "Calculado em"
        ])

        filename = f"relatorio_trimestral_{safe_cnpj}_{ano}_T{trimestre}.xlsx"

    else:
        print("Opção inválida.")
        return

    conn.close()

    try:
        df.to_excel(filename, index=False)
        print(f"\n📄 Relatório gerado: {filename}")
    except Exception as e:
        print("Erro ao gerar arquivo:", e)


# ---------------------------------------------------------
#                     MENU PRINCIPAL
# ---------------------------------------------------------
def menu():
    while True:
        print("\n============ LUCRO PRESUMIDO ============")
        print("1 - Calcular Mensal (PIS/COFINS)")
        print("2 - Calcular Trimestral (IRPJ/CSLL)")
        print("3 - Imprimir Relatório em Excel")
        print("0 - Sair")

        opc = input("> ")

        if opc == "1":
            calculo_mensal()
        elif opc == "2":
            calculo_trimestral()
        elif opc == "3":
            imprimir_relatorio()
        elif opc == "0":
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()