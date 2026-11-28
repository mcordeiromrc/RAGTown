"""
Vamos aqui crirar nosso próprio "chunkenizador" no lugar de ficar dependente de um de uma framework qualquer.
A biblioteka tiktoken é uma biblioteca da OpenAI utilizada primordialmente projetada para converter textos em tokens 
(e vice-versa) de forma rápida e eficiente para seus modelos de linguagem.
Ela implementa o algoritmo Byte Pair Encoding (BPE) com um núcleo escrito em Rust e uma interface em Python, o que a 
torna de 3 a 6 vezes mais rápida do que outros tokenizadores equivalentes.

Na prática, desenvolvedores usam a biblioteca para:
• Calcular custos: Como as APIs da OpenAI cobram por token processado, você consegue saber exatamente quanto uma requisição
 vai custar antes mesmo de enviá-la.
• Controlar limites de contexto: Garante que o texto enviado não ultrapasse o limite máximo de tokens suportado pelo modelo
 escolhido.
• Fazer engenharia de prompts e chunking: Ajuda a fatiar documentos longos no tamanho ideal para sistemas de busca e RAG 
(Retrieval-Augmented Generation).
"""

import tiktoken
from typing import List

# Instancia o tokenizador. O "cl100k_base" é o padrão usado pelos modelos da OpenAI (como GPT-4).
# Ele transforma texto em pedaços (tokens) para sabermos o tamanho real do chunk.
_tokenizer = tiktoken.get_encoding("cl100k_base") # definindo tokenizer como uma variável privada do código com "_".

def count_tokens(text: str) -> int:
    """Conta quantos tokens o texto possui usando a biblioteca tiktoken."""
    return len(_tokenizer.encode(text))

def _hard_split(paragraph: str, max_tokens: int) -> List[str]:
    """
    Plano B: um único parágrafo maior que o limite inteiro.
    Corta o parágrafo em pedaços de no máximo `max_tokens`, sem overlap.
    """
    # Converte o parágrafo inteiro em uma lista de IDs de token.
    tokens = _tokenizer.encode(paragraph)
    # Fatiamento em janelas de tamanho `max_tokens` e decodifica cada janela de volta para texto.
    return [
        _tokenizer.decode(tokens[i:i + max_tokens])
        for i in range(0, len(tokens), max_tokens)
    ]

def split_into_chunks(text: str, max_tokens: int = 400, overlap_tokens: int = 50) -> List[str]:
    """
    Fatiador por parágrafos, com limite de tokens e sobreposição (overlap).

    Estratégia:
      1. Quebra o texto em parágrafos (linha em branco = separador no Markdown).
      2. Acumula parágrafos até chegar perto de `max_tokens`.
      3. Ao encher, emite o chunk e recomeça carregando o "rabo" do anterior (overlap).
      4. Parágrafo gigante sozinho -> corte duro por tokens (_hard_split).
    """
    # 1. Separa e limpa os parágrafos (descarta vazios com "if p.strip()").
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks: List[str] = []
    current: List[str] = []     # parágrafos do chunk em construção
    current_tokens = 0          # soma de tokens do chunk em construção

    for para in paragraphs:
        p_tokens = count_tokens(para)

        # Caso especial: um parágrafo sozinho já estoura o limite inteiro.
        if p_tokens > max_tokens:
            if current:         # fecha o que já estava aberto
                chunks.append("\n\n".join(current))
                current, current_tokens = [], 0
            chunks.extend(_hard_split(para, max_tokens))
            continue

        # Se adicionar este parágrafo estoura o limite, fecha o chunk atual...
        if current and current_tokens + p_tokens > max_tokens:
            chunks.append("\n\n".join(current))

            # ...e recomeça com overlap: pega os últimos parágrafos do chunk,
            # sem estourar o espaço que o novo parágrafo já vai ocupar.
            overlap_paras: List[str] = []
            acc = 0
            espaco = max_tokens - p_tokens
            for prev in reversed(current):
                t = count_tokens(prev)
                if acc + t > min(overlap_tokens, espaco):
                    break
                overlap_paras.insert(0, prev)
                acc += t
            current, current_tokens = overlap_paras, acc

        # Adiciona o parágrafo ao chunki em construção.
        current.append(para)
        current_tokens += p_tokens

    # Fechar o ultimo chunk
    if current:
        chunks.append("\n\n".join(current))

    return chunks