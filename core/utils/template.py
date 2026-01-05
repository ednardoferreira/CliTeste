import os
from jinja2 import Environment, FileSystemLoader, select_autoescape

def renderizar_template(municipio: str, template_nome: str, dados: dict) -> str:
    """
    Renderiza um template Jinja2 de um município com os dados fornecidos.
    Retorna o HTML gerado como string.
    """
    template_path = os.path.join("municipios", municipio, "templates")
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Pasta de templates não encontrada: {template_path}")

    env = Environment(
        loader=FileSystemLoader(template_path),
        autoescape=select_autoescape(['html', 'xml'])
    )

    try:
        template = env.get_template(template_nome)
    except Exception:
        raise FileNotFoundError(f"Template não encontrado: {template_nome}")

    return template.render(dados)
