import pandas as pd
from ofxparse import OfxParser
import os
from datetime import datetime

def ler_ofx(caminho_ofx):
    with open(caminho_ofx, 'r', encoding='utf-8') as arquivo:
        ofx = OfxParser.parse(arquivo)
        transacoes = ofx.account.statement.transactions
        dados = [{
            'Data': t.date.date(),
            'Valor': round(t.amount, 2),
            'Descrição': t.memo.strip()
        } for t in transacoes]
        return pd.DataFrame(dados)

def ler_excel(caminho_excel):
    df = pd.read_excel(caminho_excel)
    if not {'Data', 'Valor'}.issubset(df.columns):
        print("⚠️ As colunas do Excel devem conter pelo menos: 'Data' e 'Valor'")
        print(f"Colunas encontradas: {list(df.columns)}")
        exit(1)
    df['Data'] = pd.to_datetime(df['Data']).dt.date
    df['Valor'] = df['Valor'].round(2)
    return df

def conciliar(ofx_df, excel_df):
    conciliados = pd.merge(ofx_df, excel_df, on=['Data', 'Valor'], how='inner', suffixes=('_ofx', '_excel'))

    # Marcar linhas conciliadas
    ofx_conciliados_idx = conciliados.index.tolist()
    excel_conciliados = excel_df.merge(conciliados[['Data', 'Valor']], on=['Data', 'Valor'], how='inner')

    nao_conciliados_ofx = pd.concat([ofx_df, conciliados[['Data', 'Valor']]]).drop_duplicates(keep=False)
    nao_conciliados_excel = pd.concat([excel_df, excel_conciliados]).drop_duplicates(keep=False)

    return conciliados, nao_conciliados_ofx, nao_conciliados_excel

def salvar_em_excel(conciliados, nao_conc_ofx, nao_conc_excel, nome_saida='conciliacao_bancaria.xlsx'):
    with pd.ExcelWriter(nome_saida, engine='openpyxl') as writer:
        conciliados.to_excel(writer, sheet_name='Conciliados', index=False)
        nao_conc_ofx.to_excel(writer, sheet_name='Nao_Conciliados_OFX', index=False)
        nao_conc_excel.to_excel(writer, sheet_name='Nao_Conciliados_Excel', index=False)
    print(f"✅ Arquivo gerado: {nome_saida}")

def main():
    caminho_ofx = input("Digite o caminho do arquivo OFX: ").strip()
    caminho_excel = input("Digite o caminho do arquivo Excel: ").strip()

    if not os.path.exists(caminho_ofx) or not caminho_ofx.lower().endswith('.ofx'):
        print("❌ Caminho do OFX inválido.")
        return
    if not os.path.exists(caminho_excel) or not caminho_excel.lower().endswith(('.xlsx', '.xls')):
        print("❌ Caminho do Excel inválido.")
        return

    print("🔄 Lendo arquivos...")
    ofx_df = ler_ofx(caminho_ofx)
    excel_df = ler_excel(caminho_excel)

    print("🔍 Conciliando...")
    conciliados, nao_conc_ofx, nao_conc_excel = conciliar(ofx_df, excel_df)

    salvar_em_excel(conciliados, nao_conc_ofx, nao_conc_excel)

if __name__ == "__main__":
    main()