# Importação da classe Path do Python para manipular o caminho do arquivo
from pathlib import Path
import torch # A importação do PyTorch para verificar a placa de vídeo

# Importação das classes do Docling necessárias para configurar a conversão de PDF
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, AcceleratorOptions, AcceleratorDevice

# Efetuar a importação de nosso Contrato de Dados
from ragtown.schemas.document import DocumentMetadata

# Esta função irá receber o Contrato inteiro, e não apenas uma string com o caminho
def parse_document(doc_metadata: DocumentMetadata) -> str:
    """Recebe o contrato de um documento e extrai o texto usando Docling."""

    # Extrai o caminho do arquivo de dentro do contrato
    file_path = Path(doc_metadata.source_path)

    # Verifica se o arquivo existe no caminho especificado pelo contrato
    if not file_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado no caminho: {file_path}")

    # Imprime uma mensagem usando os primeiros 8 caracteres do ID para facilitar o rastreamento
    print(f"[{doc_metadata.document_id[:8]}] Iniciando parsing do arquivo: {doc_metadata.file_name}")

    # DETECÇÃO DE HARDWARE "Placa de Vídeo integrada"
    if torch.cuda.is_available():
        device = AcceleratorDevice.CUDA
        print("🚀 GPU NVIDIA detectada! Acelerando o processamento...")
    else:
        device = AcceleratorDevice.CPU
        print("🐢 Nenhuma GPU detectada. Usando CPU...")

    # Configura o pipeline do Docling
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_ocr = True                  # Ativa o OCR para páginas escaneadas
    pipeline_options.do_table_structure = True      # Força a extração da estrutura das tabelas

    # Aplica a configuração de hardware (GPU ou CPU)
    pipeline_options.accelerator_options = AcceleratorOptions(device=device)

    # Cria o conversor passando as opções configuradas
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
    )

    # Executa a conversão (aqui o Docling roda os modelos de IA dele)
    result = converter.convert(file_path)

    # Exporta o documento convertido para o formato Markdown
    markdown_text = result.document.export_to_markdown()

    # Mostra no console quantos caracteres foram extraídos
    print(f"[{doc_metadata.document_id[:8]}] Parsing concluído. {len(markdown_text)} caracteres extraídos.")

    return markdown_text