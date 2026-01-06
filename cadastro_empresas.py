import sqlite3
import os

DB_NAME = "empresas.db"

def criar_arquivo_db():
    """Cria o arquivo físico do banco se ainda não existir."""
    if not os.path.exists(DB_NAME):
        print("Arquivo empresas.db não encontrado. Criando novo banco de dados...")
        conn = sqlite3.connect(DB_NAME)
        conn.close()
    else:
        print("Banco de dados encontrado.")

def criar_tabela():
    """Cria as tabelas necessárias se ainda não existirem."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS empresas (
            cnpj TEXT PRIMARY KEY,
            razao_social TEXT NOT NULL,
            regime_tributario TEXT NOT NULL,
            atividade TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def escolher_regime():
    print("\nSelecione o regime tributário:")
    print("1 - Simples Nacional")
    print("2 - Lucro Presumido")
    print("3 - Lucro Real")

    while True:
        op = input("Opção: ").strip()
        
        if op == "1":
            return "Simples Nacional"
        elif op == "2":
            return "Lucro Presumido"
        elif op == "3":
            return "Lucro Real"
        else:
            print("Opção inválida, tente novamente.")

def escolher_atividade():
    print("\nSelecione a atividade principal:")
    print("1 - Comércio")
    print("2 - Indústria")
    print("3 - Serviços")

    while True:
        op = input("Opção: ").strip()
        
        if op == "1":
            return "Comércio"
        elif op == "2":
            return "Indústria"
        elif op == "3":
            return "Serviços"
        else:
            print("Opção inválida, tente novamente.")

def cadastrar_empresa():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    print("\n=== CADASTRAR EMPRESA ===")
    cnpj = input("CNPJ: ").strip()
    razao = input("Razão Social: ").strip()

    regime = escolher_regime()
    atividade = escolher_atividade()

    try:
        cursor.execute("""
            INSERT INTO empresas (cnpj, razao_social, regime_tributario, atividade)
            VALUES (?, ?, ?, ?)
        """, (cnpj, razao, regime, atividade))

        conn.commit()
        print("\nEmpresa cadastrada com sucesso!")

    except sqlite3.IntegrityError:
        print("\nERRO: Já existe uma empresa cadastrada com este CNPJ.")

    conn.close()

def listar_empresas():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT cnpj, razao_social, regime_tributario, atividade FROM empresas")
    empresas = cursor.fetchall()

    if not empresas:
        print("\nNenhuma empresa cadastrada.")
    else:
        print("\n=== EMPRESAS CADASTRADAS ===")
        for cnpj, razao, regime, atividade in empresas:
            print(f"CNPJ: {cnpj} | Razão Social: {razao} | Regime: {regime} | Atividade: {atividade}")

    conn.close()

def consultar_empresa():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cnpj = input("Informe o CNPJ: ").strip()
    cursor.execute("SELECT * FROM empresas WHERE cnpj = ?", (cnpj,))
    empresa = cursor.fetchone()

    if empresa:
        print("\n=== DADOS DA EMPRESA ===")
        print(f"CNPJ: {empresa[0]}")
        print(f"Razão Social: {empresa[1]}")
        print(f"Regime Tributário: {empresa[2]}")
        print(f"Atividade: {empresa[3]}")
    else:
        print("\nEmpresa não encontrada.")

    conn.close()

def menu():
    criar_arquivo_db()
    criar_tabela()

    while True:
        print("\n=== MENU EMPRESAS ===")
        print("1 - Cadastrar Empresa")
        print("2 - Listar Empresas")
        print("3 - Consultar Empresa por CNPJ")
        print("4 - Sair")

        op = input("Escolha a opção: ")

        if op == "1":
            cadastrar_empresa()
        elif op == "2":
            listar_empresas()
        elif op == "3":
            consultar_empresa()
        elif op == "4":
            print("\nEncerrando...")
            break
        else:
            print("Opção inválida!")

if __name__ == "__main__":
    menu()