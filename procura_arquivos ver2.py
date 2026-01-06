import os
import shutil

def buscar_arquivos(diretorio_base, termo_busca):
    arquivos_encontrados = []

    for raiz, dirs, arquivos in os.walk(diretorio_base):
        for nome_arquivo in arquivos:
            if termo_busca.lower() in nome_arquivo.lower():  # termo contido no nome
                caminho_completo = os.path.join(raiz, nome_arquivo)
                arquivos_encontrados.append(caminho_completo)

    return arquivos_encontrados

if __name__ == "__main__":
    diretorio = input("Informe o caminho do diretório: ").strip()
    termo = input("Informe o texto ou número a ser buscado no nome dos arquivos: ").strip()

    if not os.path.exists(diretorio):
        print("Diretório informado não existe.")
    else:
        encontrados = buscar_arquivos(diretorio, termo)
        if encontrados:
            print(f"\n{len(encontrados)} arquivo(s) encontrado(s):\n")
            for caminho in encontrados:
                print(caminho)

            salvar = input("\nDeseja salvar os resultados em um arquivo .txt? (s/n): ").strip().lower()
            if salvar == 's':
                with open("arquivos_encontrados.txt", "w", encoding="utf-8") as f:
                    for caminho in encontrados:
                        f.write(caminho + "\n")
                print("Resultados salvos em 'arquivos_encontrados.txt'.")

            baixar = input("\nDeseja copiar os arquivos encontrados para a pasta do script? (s/n): ").strip().lower()
            if baixar == 's':
                destino = os.path.join(os.getcwd(), "arquivos_copiados")
                os.makedirs(destino, exist_ok=True)

                for caminho in encontrados:
                    try:
                        shutil.copy2(caminho, destino)
                    except Exception as e:
                        print(f"Erro ao copiar {caminho}: {e}")

                print(f"\nArquivos copiados para: {destino}")

        else:
            print("Nenhum arquivo encontrado com o termo informado.")