import pandas as pd
import os

def processar_razao_caixa(input_path, output_path):
    # Carregar planilha
    df = pd.read_excel(input_path)

    # Renomear colunas para facilitar leitura
    df.columns = ["Data", "Histórico", "Contrapartida", "Descrição", "Valor", 
                  "Saldo", "Filial", "Usuário", "Origem"]

    # Ignorar cabeçalho (primeira linha)
    df = df.iloc[1:].reset_index(drop=True)

    # Função para separar Débito e Crédito
    def processar_valor(v):
        if isinstance(v, str):
            v = v.strip()
            if v.endswith("D"):
                return float(v.replace("D", "").replace(".", "").replace(",", ".")), None
            elif v.endswith("C"):
                return None, float(v.replace("C", "").replace(".", "").replace(",", "."))
        return None, None

    # Aplicar transformação
    df[["Débito", "Crédito"]] = df["Valor"].apply(lambda x: pd.Series(processar_valor(x)))

    # Salvar resultado
    df.to_excel(output_path, index=False)
    print(f"✅ Arquivo processado salvo em: {output_path}")


if __name__ == "__main__":
    # Pergunta o caminho do arquivo de entrada
    entrada = input("Digite o caminho completo do arquivo Excel a ser processado: ").strip()

    # Nome base do arquivo
    nome_arquivo = os.path.basename(entrada)
    nome, ext = os.path.splitext(nome_arquivo)

    # Diretório do script
    dir_script = os.path.dirname(os.path.abspath(__file__))

    # Pasta "Arquivos Excel"
    pasta_saida = os.path.join(dir_script, "Arquivos Excel")
    os.makedirs(pasta_saida, exist_ok=True)

    # Caminho de saída
    saida = os.path.join(pasta_saida, f"{nome}_processado.xlsx")

    # Processa
    processar_razao_caixa(entrada, saida)