import os
import pandas as pd
from ofxparse import OfxParser

def converter_ofx_para_excel(caminho_arquivo_ofx):
    # Abre e analisa o arquivo OFX
    with open(caminho_arquivo_ofx, 'r', encoding='utf-8') as arquivo:
        ofx = OfxParser.parse(arquivo)

    # Extrai as transações
    transacoes = []
    for conta in ofx.accounts:
        for transacao in conta.statement.transactions:
            transacoes.append({
                'Data': transacao.date.strftime('%d/%m/%Y'),
                'Descrição': transacao.memo,
                'Tipo': transacao.type,
                'Valor': transacao.amount,
                'ID': transacao.id
            })

    # Cria o DataFrame
    df = pd.DataFrame(transacoes)

    # Formata a coluna "Valor" com vírgula no formato brasileiro
    df["Valor"] = df["Valor"].map(lambda x: f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    # Diretório onde o script está
    diretorio_script = os.path.dirname(os.path.abspath(__file__))
    pasta_saida = os.path.join(diretorio_script, "Arquivos Excel")

    # Cria a pasta "Arquivos Excel" se não existir
    os.makedirs(pasta_saida, exist_ok=True)

    # Define o caminho de saída
    nome_arquivo_excel = os.path.splitext(os.path.basename(caminho_arquivo_ofx))[0] + ".xlsx"
    caminho_saida = os.path.join(pasta_saida, nome_arquivo_excel)

    # Salva o Excel
    df.to_excel(caminho_saida, index=False)

    print(f"\n✅ Arquivo convertido com sucesso!")
    print(f"📁 Local: {caminho_saida}")
    print("\nDesenvolvido por e-ST Softhouse")
    print("Contato: ericodesenvolvimentodesistemas@gmail.com")

if __name__ == "__main__":
    caminho = input("Digite o caminho completo do arquivo .ofx: ").strip()

    if not os.path.isfile(caminho):
        print("❌ Arquivo não encontrado. Verifique o caminho e tente novamente.")
    else:
        converter_ofx_para_excel(caminho)