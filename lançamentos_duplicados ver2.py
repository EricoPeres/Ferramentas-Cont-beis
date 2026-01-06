import pandas as pd
import os

# Solicita o caminho do arquivo de entrada
caminho_arquivo = input("Digite o caminho completo do arquivo (CSV ou Excel): ").strip()

# Detecta a extensão
extensao = os.path.splitext(caminho_arquivo)[1].lower()

# Lê o arquivo conforme o tipo
if extensao == ".csv":
    df = pd.read_csv(caminho_arquivo, sep=';', encoding='utf-8')
elif extensao in [".xlsx", ".xls"]:
    df = pd.read_excel(caminho_arquivo)
else:
    raise ValueError("Formato de arquivo não suportado. Use CSV, XLS ou XLSX.")

# Define as colunas que devem ser iguais para considerar duplicado
colunas_criterio = ['Data', 'Conta Débito', 'Conta Crédito', 'Valor']

# Verifica se todas as colunas existem no arquivo
for coluna in colunas_criterio:
    if coluna not in df.columns:
        raise ValueError(f"A coluna '{coluna}' não foi encontrada no arquivo.")

# Filtra os lançamentos duplicados
duplicados = df[df.duplicated(subset=colunas_criterio, keep=False)]

# Define a pasta de saída "Arquivos Excel" (na mesma pasta do script)
pasta_script = os.path.dirname(os.path.abspath(__file__))
pasta_saida = os.path.join(pasta_script, "Arquivos Excel")

# Cria a pasta se não existir
os.makedirs(pasta_saida, exist_ok=True)

# Gera o nome do arquivo de saída
nome_arquivo = os.path.basename(caminho_arquivo)
nome_base = os.path.splitext(nome_arquivo)[0]
novo_nome = nome_base + "_duplicados.csv"
caminho_saida = os.path.join(pasta_saida, novo_nome)

# Salva o arquivo de duplicados
duplicados.to_csv(caminho_saida, sep=';', index=False, encoding='utf-8-sig')

print(f"\nArquivo de duplicados gerado com sucesso em:\n{caminho_saida}")
print("Desenvolvido por e-ST Softhouse, contato: ericodesenvolvimentodesistemas@gmail.com")