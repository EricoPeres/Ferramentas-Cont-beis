import pandas as pd
import os

# Solicita o caminho completo do arquivo Excel
caminho_arquivo = input("Digite o caminho completo do arquivo Excel: ").strip()

# Lê o arquivo Excel
df = pd.read_excel(caminho_arquivo)

# Garante que as colunas necessárias existem
colunas_necessarias = ["Data", "Histórico", "Valor"]
for col in colunas_necessarias:
    if col not in df.columns:
        raise ValueError(f"A coluna '{col}' não foi encontrada no arquivo.")

# Agrupa por Data e Histórico, somando os valores
df_somado = df.groupby(["Data", "Histórico"], as_index=False)["Valor"].sum()

# Cria a pasta "Arquivos Excel" no mesmo diretório do script, se não existir
pasta_saida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Arquivos Excel")
os.makedirs(pasta_saida, exist_ok=True)

# Monta o novo nome do arquivo com sufixo "_somado"
nome_arquivo = os.path.basename(caminho_arquivo)
nome_base, _ = os.path.splitext(nome_arquivo)
novo_nome = f"{nome_base}_somado.xlsx"
caminho_saida = os.path.join(pasta_saida, novo_nome)

# Salva o novo arquivo Excel
df_somado.to_excel(caminho_saida, index=False)

print(f"Arquivo criado com sucesso: {caminho_saida}")
print("Desenvolvido por e-ST Softhouse, contato: ericodesenvolvimentodesistemas@gmail.com")