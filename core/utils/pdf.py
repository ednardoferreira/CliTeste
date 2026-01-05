# core/utils/pdf.py
from weasyprint import HTML
import os
import base64  # <--- importa aqui

def gerar_pdf_html(html: str, output_path: str):
    """
    Gera PDF a partir de HTML usando WeasyPrint.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    HTML(string=html).write_pdf(output_path)


def carregar_imagem_base64(caminho):
    """
    Lê arquivo de imagem e retorna string base64 para usar no HTML.
    """
    if not os.path.exists(caminho):
        return None
    with open(caminho, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
