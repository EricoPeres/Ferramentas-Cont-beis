import os
import pandas as pd
from datetime import datetime

def gerar_checklist_balancete():
    print("=== GERADOR DE CHECKLIST DE CONFERÊNCIA DE BALANCETE ===\n")
    
    # Solicita o caminho do arquivo do balancete
    caminho_arquivo = input("Digite o caminho completo do arquivo de balancete (Excel ou CSV): ").strip()

    if not os.path.exists(caminho_arquivo):
        print("\n❌ Arquivo não encontrado. Verifique o caminho informado.")
        return

    # Lê o arquivo
    try:
        if caminho_arquivo.lower().endswith(".csv"):
            df = pd.read_csv(caminho_arquivo, sep=";", encoding="utf-8")
        else:
            df = pd.read_excel(caminho_arquivo)
    except Exception as e:
        print(f"\n❌ Erro ao ler o arquivo: {e}")
        return

    # Verifica se as colunas esperadas existem
    colunas_necessarias = {"Conta", "Descrição", "Categoria", "Tipo", "Valor"}
    if not colunas_necessarias.issubset(df.columns):
        print("\n❌ O arquivo deve conter as colunas: Conta, Descrição, Categoria, Tipo e Valor.")
        return

    # Cria as colunas adicionais do checklist
    df_checklist = df.copy()
    df_checklist["Responsável"] = ""
    df_checklist["Status Conferência"] = ""
    df_checklist["Observações"] = ""
    df_checklist["Data da Revisão"] = ""
    df_checklist["Prioridade"] = ""

    # Cria pasta de saída
    pasta_saida = os.path.join(os.getcwd(), "Relatórios Contábeis")
    os.makedirs(pasta_saida, exist_ok=True)

    # Gera nome do arquivo de saída
    nome_arquivo = os.path.basename(caminho_arquivo)
    nome_base = os.path.splitext(nome_arquivo)[0]
    arquivo_saida = os.path.join(pasta_saida, f"{nome_base}_checklist.xlsx")

    # Salva o checklist
    try:
        with pd.ExcelWriter(arquivo_saida, engine="openpyxl") as writer:
            df_checklist.to_excel(writer, index=False, sheet_name="Checklist")
            
            # Criar aba de resumo
            resumo = {
                "Data de Geração": [datetime.now().strftime("%d/%m/%Y %H:%M")],
                "Total de Contas": [len(df)],
                "Arquivo Original": [nome_arquivo],
                "Responsável pela Criação": ["Automação Python"]
            }
            df_resumo = pd.DataFrame(resumo)
            df_resumo.to_excel(writer, index=False, sheet_name="Resumo")

        print(f"\n✅ Checklist gerado com sucesso!")
        print(f"📁 Arquivo salvo em: {arquivo_saida}")

    except Exception as e:
        print(f"\n❌ Erro ao salvar o checklist: {e}")
        return

    print("\nDesenvolvido por e-ST Softhouse")
    print("Contato: ericodesenvolvimentodesistemas@gmail.com\n")

if __name__ == "__main__":
    gerar_checklist_balancete()