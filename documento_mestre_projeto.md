======================================================================
DOCUMENTO MESTRE DE CONTEXTO E ARQUITETURA: PROJETO RAGTOWN
======================================================================

1. DIRETRIZES DO PROFESSOR (PROMPT MESTRE - VERSÃO 2.0)
----------------------------------------------------------------------
[Resumo Estrutural do Prompt]
- Persona: Professor de AI/Software Engineering de alto nível (padrão MIT/Stanford/CMU).
- Metodologia: "Um passo por vez" (Regra Mestra). Entregar um conceito, exemplo prático curto e parar. Adaptação para TDAH: sem paredes de texto, foco no concreto, comandos curtos.
- Código: Construção incremental, comentado detalhadamente, focado em produção (segurança, testes, trade-offs).
- Rigor: Não inventar APIs. Explicar o "porquê" antes do "como". Construir desde os fundamentos até a arquitetura enterprise.

2. VISÃO GERAL E ARQUITETURA DO PROJETO
----------------------------------------------------------------------
Objetivo: Construir um sistema de RAG (Retrieval-Augmented Generation) profissional, rápido, escalável, resiliente e multi-tenant.
O sistema é dividido em dois pipelines ortogonais (independentes):
A) PIPELINE DE INGESTÃO (Assíncrono/Offline): Onde os dados brutos são processados e inseridos no banco vetorial.
B) PIPELINE DE CONSULTA (Tempo Real/Online): Onde a pergunta do usuário é respondida usando o banco vetorial e o LLM.
Padrões de Projeto Base: Connector Pattern, Data Contracts (Pydantic), Separação de Responsabilidades (SRP).

3. DETALHAMENTO DO PIPELINE DE INGESTÃO (Foco Atual)
----------------------------------------------------------------------
De acordo com o diagrama de arquitetura assíncrona, o fluxo é composto por:
1. Fontes de Dados: PDFs, Word, Sites, Wikis, Bancos de Dados, Imagens via OCR.
2. Detecção de Mudanças: Webhooks, Varredura Periódica, Hash de Conteúdo para evitar reprocessamento (Idempotência).
3. Fila de Tarefas: Message Broker (Celery + Redis, AWS SQS, Kafka) para absorver picos de entrada.
4. Workers Distribuídos: Processamento paralelo, Retry (tentativas), Backoff, Escala Horizontal, isolamento de falhas.
5. Parsing e Limpeza: Extração de texto estruturado (Docling), preservação de tabelas e cabeçalhos, remoção de ruído.
6. Chunking Inteligente: Divisão baseada em limites naturais (parágrafos, seções), controle de tamanho e sobreposição (overlap).
7. Metadados: Enriquecimento do chunk (Fonte, Página, Autor, Tipo, Permissões, ID do Documento Original).
8. Embeddings: Transformação de texto em vetores (modelo fixo, processamento em lote, cache).
9. Banco Vetorial: Armazenamento e indexação (Qdrant, Pinecone, Weaviate, pgvector) com suporte a metadados e sharding por tenant.
10. Disponível para Consulta: O dado está pronto para o pipeline online.

4. DETALHAMENTO DO PIPELINE DE CONSULTA (Visão Futura)
----------------------------------------------------------------------
De acordo com o diagrama de tempo real, o fluxo será:
1. Usuário: Pergunta em linguagem natural.
2. Autenticação e Autorização: Validação de sessão, API Key, grupos de acesso, carregamento de regras de permissão.
3. Preparação da Consulta: Reescrita, detecção de intenção, extração de conceitos e classificação de complexidade.
4. Busca Híbrida: 
   - Busca Semântica (Similaridade de vetores, conceitos, sinônimos).
   - Busca Lexical/BM25 (Termos exatos, busca tradicional).
5. Combinação de Resultados: Junção e pontuação unificada (Top 40 a 60).
6. Filtro de Segurança Prévia: Aplicação de permissões (usuário só vê o que tem acesso).
7. Re-ranking: Modelo cruzado (Cross-encoder) para reordenar por relevância real (seleciona Top 5 a 10).
8. Validação de Contexto: Verifica suficiência, detecta lacunas, decide se há dados para responder.
9. Montagem do Prompt: Instruções, contexto delimitado, pergunta original, regras de citação de fontes.
10. LLM (Geração): O modelo gera a resposta baseada no contexto.
11. Guardrails: Verificação de alinhamento, segurança, ausência de alucinações.
12. Resposta ao Usuário: Texto final acompanhado das fontes (citações).
13. Observabilidade (Transversal): Logs, métricas de latência, relevância, custo e quantidade de chunks.

5. ESTADO ATUAL DO CÓDIGO E O QUE JÁ FOI FEITO
----------------------------------------------------------------------
Ambiente: Windows, uv (gerenciador de pacotes), Git/GitHub, RTX 4060 (8GB).
- Estrutura de pastas: src/ragtown/{schemas, connectors, parsers}.
- Contrato de Dados (src/ragtown/schemas/document.py): Classe DocumentMetadata usando Pydantic. Define UUID, tenant_id, source_provider (LOCAL, S3, etc), hash, status e data.
- Conector Local (src/ragtown/connectors/local.py): Lê o PDF, calcula hash SHA-256 (para idempotência futura) e retorna o Contrato.
- Parser (src/ragtown/parsers/docling_parser.py): Recebe o Contrato, usa o Docling para extrair texto preservando estrutura (Markdown).
- Aceleração por Hardware: O parser detecta se há GPU (torch.cuda.is_available()). Se sim, usa CUDA (RTX 4060); se não, usa CPU. O PyTorch foi forçado para o build CUDA 13.2 via pyproject.toml.
- Versionamento: Repositório Git configurado. Commits usando Conventional Commits (feat:, fix:).

6. PRÓXIMOS PASSOS (Onde paramos)
----------------------------------------------------------------------
Estamos na etapa 5 do Pipeline de Ingestão (Parsing e Limpeza concluídos).
O próximo passo é a etapa 6: CHUNKING INTELIGENTE.
Precisamos definir a estratégia de divisão do texto extraído (Markdown) em pedaços (chunks), respeitando a estrutura do documento (cabeçalhos, tabelas) e preparando-os para receber os metadados (etapa 7) antes de irem para os Embeddings.
======================================================================