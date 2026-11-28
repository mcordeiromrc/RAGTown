# Importa a biblioteca nativa do Python para calcular hashes (criptografia)
import hashlib
# Importa a classe Path, que é a forma moderna e segura do Python lidar com caminhos de arquivos
from pathlib import Path
# Importa o nosso Contrato de Dados que criamos no passo anterior
from ragtown.schemas.document import DocumentMetadata
# Define a função que simula o que a tela de admin fará quando apontar para uma pasta local
def get_local_document(file_path: str, tenant_id: str = "default") -> DocumentMetadata:
        # Transforma a string do caminho em um objeto Path para facilitar manipulação
        path_obj = Path(file_path)
        # Verifica se o arquivo realmente existe. Se não existir, o sistema para aqui com um erro claro.
        if not path_obj.exists():
            raise FileNotFoundError(f"Arquivo não encontrado no caminho: {file_path}")

        # Cria um objeto de hash usando o algoritmo SHA-256 (padrão da indústria para integridade)
        sha256_hash = hashlib.sha256()

        # Abre o arquivo em modo de leitura binária ("rb"), pois o hash precisa ler os bytes brutos
        with open(path_obj, "rb") as f:
            # Lê o arquivo em blocos de 4096 bytes (4KB) por vez em vez de tudo de uma vez.
            # O "iter" com "lambda: f.read(4096)" cria um loop que para quando f.read retorna vazio (b"").
            # Isso evita estourar a memória RAM se o arquivo for um PDF gigante de 2GB.
            for chunk in iter(lambda: f.read(4096), b""):
                # Atualiza o hash com o bloco lido
                sha256_hash.update(chunk)

        # Pega o resultado final do hash em formato de texto hexadecimal (ex: "a3f5...")
        file_hash = sha256_hash.hexdigest()

        # Cria e retorna o nosso Contrato de Dados preenchido
        return DocumentMetadata(
            tenant_id=tenant_id,
            source_provider="LOCAL", # Define a origem como local
            source_path=str(path_obj.absolute()), # Pega o caminho absoluto completo
            file_name=path_obj.name, # Pega apenas o nome do arquivo (ex: "Python para Todos.pdf")
            # O hash é a chave para a arquitetura escalável. A fila usará isso para ignorar arquivos duplicados.
            # (Nota: O Pydantic não valida o hash por padrão, então precisamos adicionar esse campo no Schema)
            file_hash=file_hash,
        )
        