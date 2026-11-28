# Importa o BaseModel (classe-mãe que cria contratos validáveis) e o Field
# (que permite definir regras, valores padrão e descrições para cada campo).
from pydantic import BaseModel, Field

# datetime: para registrar o momento de criação do chunk.
# timezone: para a data ser "consciente do fuso" (UTC), sem ambiguidade.
from datetime import datetime, timezone

# Optional: significa "este campo pode ser deste tipo OU None (vazio)".
# Usamos em page e heading_path, que nem sempre existem.
from typing import Optional

# uuid: gera um identificador único para cada chunk.
import uuid

class ChunkMetadata(BaseModel):
    """O 'crachá' que acompanha cada pedaço (chunk) de texto do documento."""

    # CAMPO 1: ID único do chunk.
    # default_factory=lambda: ... gera um UUID novo a cada chunk criado.
    chunk_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    # CAMPO 2: ID do documento de origem.
    # Obrigatório (sem default): todo chunk PRECISA saber de qual documento veio,
    # para que a resposta final possa citar a fonte correta.
    document_id: str

    # CAMPO 3: ID do cliente/projeto (tenant).
    # Copiamos (denormalizamos) o tenant aqui de propósito: na busca filtramos
    # chunks por tenant direto no banco vetorial, sem consultar o documento.
    # É o que garante o isolamento multi-tenant (cliente A nunca vê o B).
    tenant_id: str

    # CAMPO 4: Posição do chunk dentro do documento (0, 1, 2, ...).
    # Permite reconstruir a ordem e buscar chunks vizinhos (contexto adjacente).
    chunk_index: int

    # CAMPO 5: O texto do chunk propriamente dito
    content: str

    # CAMPO 6: Quantidade de tokens do content.
    # Serve para controlar o orçamento de contexto enviado ao LLM.
    token_count: int

    # CAMPO 7: Caminho de cabeçalhos da seção (ex.: "Cap 3 > 3.2 Métodos").
    # Opcional: nem todo trecho está sob um cabeçalho claro.
    # Ajuda o retrieval a entender o contexto e o LLM a situar a resposta.
    heading_path: Optional[str] = None

    # CAMPO 8: Número da página de origem (para citação "pág. 45").
    # Opcional: o parser atual (Docling -> markdown) ainda NÃO preserva páginas,
    # então por enquanto ficará None. Preenchemos numa etapa futura do parser.
    page: Optional[int] = None

    # CAMPO 9: Impressão digital (SHA-256) do content.
    # Preenchida pelo chunker (não aqui). Permite detectar chunks idênticos
    # (dedup) e reindexar só o que mudou (idempotência).
    content_hash: str

    # CAMPO 10: Data/hora de criação, em UTC e consciente do fuso.
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))