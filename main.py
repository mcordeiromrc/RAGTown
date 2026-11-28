"""
O objetivo deste código é provar que a fundação (a leitura do arquivo, 
o cálculo do hash e a criação do JSON) está funcionando perfeitamente.
"""

# Importação do Conector Local
from ragtown.connectors.local import get_local_document
# Importa o Parser do Docling
from ragtown.parsers.docling_parser import parse_document

if __name__ == "__main__":
    # Define o caminho para o arquivo PDF que está na nossa pasta data
    caminho_pdf = "data/Programming Python - Mark Lutz.pdf"

    print("--- INICIANDO CONECTOR LOCAL ---")

    # O bloco "try/except" é o tratamento de erros. 
    # Se algo der errado (como o arquivo não existir), ele captura o erro e avisa.
    try:
        # Chama a função do conector, passando o caminho do arquivo e o nome do projeto
        contrato = get_local_document(caminho_pdf, tenant_id="estudos_python")

        # Se deu tudo certo, imprime uma mensagem de sucesso
        print("✅ Contrato gerado com sucesso!")
        print("\n--- PARSER (EXTRAINDO TEXTO) ---")

        # O Parser consome o Congtrato e devolve o texto
        texto_extraido = parse_document(contrato)

        # Salva o texto em um arquivo Markdown para inspeção
        caminho_saida = "data/saida_docling.md"
        with open(caminho_saida, "w", encoding="utf-8") as f:
            f.write(texto_extraido)

        print(f"\n✅ Texto salvo para inspeção em: {caminho_saida}")

    except Exception as erro:
        print(f"❌ Erro no pipeline: {erro}")