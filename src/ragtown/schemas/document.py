# Importa o BaseModel (a classe "mãe" que cria contratos validáveis)
# e o Field (que permite definir regras e valores padrão para os campos)
from pydantic import BaseModel, Field
# Importa a biblioteca datetime para que o sistema saiba registrar datas e horas reais
from datetime import datetime, timezone
# Importa o Literal. Ele serve para criar uma "lista fechada" de opções permitidas
from typing import Literal
import uuid

class DocumentMetadata(BaseModel):

    # CAMPO 1: ID do documento.
    # O default_factory significa: "toda vez que um documento for criado, execute essa função".
    # A função gera um UUID único (ex: '123e4567-e89b-12d3-a456-426614174000').
    document_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    # CAMPO 2: Identificador do cliente ou projeto.
    # Como não tem um default, ele é um campo OBRIGATÓRIO. O sistema não aceita vazio.
    tenant_id: str

    # CAMPO 3: A origem do arquivo.
    # O Literal impede que alguém digite "PENDRIVE". Se tentar, o sistema dá erro.
    # O "= LOCAL" define que, se nada for informado, ele assume que veio do computador local.
    source_provider: Literal["LOCAL", "S3", "AZURE_BLOB", "ONE_DRIVE", "GOOGLE_DRIVE"] = "LOCAL"

    # CAMPO 4: O caminho físico ou a URL onde o arquivo está guardado.
    # O tipo "str" significa que ele espera um texto.
    source_path: str

    # CAMPO 5: O nome do arquivo original com a sua extensão.
    file_name: str

    # A "impressão digital" do arquivo para detectar se ele mudou ou é duplicado
    file_hash: str

    # CAMPO 6: O status do documento no pipeline.
    # Ele começa como "PENDING" (Pendente) e só pode mudar para os outros valores da lista.
    status: Literal["PENDING", "PROCESSING", "COMPLETED", "FAILED"] = "PENDING"

    # CAMPO 7: Data e hora de entrada.
    # O "datetime.now(timezone.utc)" pega o horário atual do sistema no fuso UTC (padrão global).
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))