import pandas as pd
import os
from datetime import datetime

def analisar_lancamentos(caminho_csv):
    if not os.path.isfile(caminho_csv):
        print("Arquivo não encontrado. Verifique o caminho informado.")
        return

    try:
        df = pd.read_csv(caminho_csv, encoding='latin1', sep=';')
    except Exception as e:
        print(f"Erro ao ler o arquivo CSV: {e}")
        return

    colunas_esperadas = {'Seqüência', 'Data', 'Valor R$', 'Histórico'}
    if not colunas_esperadas.issubset(df.columns):
        print("\n❌ ERRO: Algumas colunas obrigatórias não foram encontradas no arquivo.")
        print("✅ Nomes corretos esperados: 'Seqüência', 'Data', 'Valor R$', 'Histórico'")
        print(f"📄 Nomes de colunas encontrados no arquivo: {list(df.columns)}\n")
        return

    grupos_lancamentos = df.groupby('Seqüência')
    dados_lancamentos = []

    for seq, grupo in grupos_lancamentos:
        data = grupo['Data'].iloc[0]
        valor_total = grupo['Valor R$'].astype(str).str.replace(',', '.').astype(float).sum()
        historicos_unicos = grupo['Histórico'].unique()
        if len(historicos_unicos) == 1:
            historico = historicos_unicos[0]
            dados_lancamentos.append({
                'Seqüência': seq,
                'Data': data,
                'Valor Total': round(valor_total, 2),
                'Histórico': historico
            })

    df_lancamentos = pd.DataFrame(dados_lancamentos)
    resultado = []

    for _, grupo in df_lancamentos.groupby(['Data', 'Valor Total', 'Histórico']):
        if len(grupo) > 1:
            seqs_duplicadas = grupo['Seqüência'].tolist()
            resultado.append(df[df['Seqüência'].isin(seqs_duplicadas)])

    if resultado:
        df_resultado = pd.concat(resultado)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nome_arquivo = f'lancamentos_iguais_{timestamp}.xlsx'
        try:
            df_resultado.to_excel(nome_arquivo, index=False)
            print(f"✅ Arquivo '{nome_arquivo}' criado com lançamentos duplicados.")
        except PermissionError:
            print(f"\n❌ ERRO: Permissão negada ao tentar salvar '{nome_arquivo}'.")
            print("💡 Feche o arquivo no Excel se ele estiver aberto e tente novamente.")
    else:
        print("⚠️ Nenhum lançamento duplicado foi encontrado com mesma data, valor e histórico.")

# Execução principal
if __name__ == "__main__":
    caminho = input("Digite o caminho completo do arquivo CSV com os lançamentos contábeis: ").strip()
    analisar_lancamentos(caminho)