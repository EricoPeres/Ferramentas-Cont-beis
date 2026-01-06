import pandas as pd

# Solicita o caminho do arquivo Excel
caminho_arquivo = input("Digite o caminho do arquivo Excel: ")

# Solicita a linha onde está o cabeçalho (índice das colunas)
linha_cabecalho = input("Digite o número da linha onde está o cabeçalho (ex: 3): ")

try:
    # Converte para inteiro e ajusta para zero-based index (linha 3 => header=2)
    header_index = int(linha_cabecalho) - 1

    # Lê o Excel com base na linha do cabeçalho informada
    df = pd.read_excel(caminho_arquivo, header=header_index)

    # Remove espaços em branco no nome das colunas (por segurança)
    df.columns = df.columns.str.strip().str.lower()  # Deixa tudo minúsculo para evitar erros

    # Verifica se a coluna 'emissão' existe
    if 'emissão' not in df.columns:
        print(f"Coluna 'emissão' não encontrada. Colunas disponíveis: {df.columns.tolist()}")
    else:
        # Remove linhas onde a coluna "emissão" está vazia ou em branco
        df_filtrado = df[df['emissão'].notna() & (df['emissão'].astype(str).str.strip() != '')]

        # Salva o resultado
        df_filtrado.to_excel("arquivo_sem_linhas_em_branco.xlsx", index=False)
        print("Linhas com 'emissão' em branco foram removidas com sucesso.")
        print("Arquivo salvo como: 'arquivo_sem_linhas_em_branco.xlsx'")

except ValueError:
    print("Você deve digitar um número válido para a linha do cabeçalho.")
except FileNotFoundError:
    print("Arquivo não encontrado. Verifique o caminho informado.")
except Exception as e:
    print(f"Ocorreu um erro: {e}")