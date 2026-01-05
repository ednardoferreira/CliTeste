import os
import importlib
import yaml
import base64
from typing import Dict, Any
from core.utils.pdf import gerar_pdf_html

# -----------------------------
# Função utilitária para base64
# -----------------------------
def carregar_imagem_base64(caminho: str) -> str:
    if not os.path.exists(caminho):
        return None
    with open(caminho, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


class RelatorioService:
    """
    Serviço de geração de relatórios PDF.
    Injeta header/logo em base64 nos templates.
    """

    def __init__(self, municipio: str):
        self.municipio = municipio
        self.base_path = os.path.join("municipios", municipio)
        self.cfg = self._carregar_config()
        self.db = self._conectar_banco()

    # ---------------- CONFIG ----------------
    def _carregar_config(self) -> dict:
        caminho = os.path.join(self.base_path, "config", "relatorios.yaml")
        if not os.path.exists(caminho):
            raise FileNotFoundError(f"Configuração de relatórios não encontrada para '{self.municipio}'")
        with open(caminho, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _conectar_banco(self):
        from core.db.connection import get_connection
        return get_connection(self.municipio)

    # ---------------- API PÚBLICA ----------------
    def gerar(self, tipo_relatorio: str, parametros: Dict[str, Any]) -> str:
        rel_cfg = self._obter_definicao_relatorio(tipo_relatorio)
        parametros_validados = self._validar_parametros(rel_cfg, parametros)
        dados_brutos = self._carregar_dados(rel_cfg, parametros_validados)

        # -------------------------------
        # Prepara imagens base64 do YAML
        # -------------------------------
        imagens_cfg = rel_cfg.get("imagens", {})
        header_base64 = None
        logo_base64 = None
        if "header" in imagens_cfg:
            header_path = os.path.join(self.base_path, imagens_cfg["header"])
            header_base64 = carregar_imagem_base64(header_path)
        if "logo_prefeitura" in imagens_cfg:
            logo_path = os.path.join(self.base_path, imagens_cfg["logo_prefeitura"])
            logo_base64 = carregar_imagem_base64(logo_path)

        # -------------------------------
        # Gera mapa opcional
        # -------------------------------
        if rel_cfg.get("gera_mapa") and dados_brutos.get("geom") and dados_brutos.get("srid"):
            from core.utils.mapa import gerar_mapa_em_memoria
            mapa_base64 = gerar_mapa_em_memoria(
                geom_wkb=dados_brutos["geom"],
                srid_origem=dados_brutos["srid"],
                cfg_mapa=rel_cfg.get("mapa", {})
            )
        else:
            mapa_base64 = None

        # -------------------------------
        # Renderiza HTML
        # -------------------------------
        from jinja2 import Environment, FileSystemLoader
        templates_path = os.path.join(self.base_path, "templates")
        env = Environment(loader=FileSystemLoader(templates_path))
        template = env.get_template(rel_cfg["template"])
        html = template.render(
            municipio=self.municipio,
            tipo_relatorio=rel_cfg.get("descricao", ""),
            dados=dados_brutos,
            header_base64=header_base64,
            logo_base64=logo_base64,
            mapa_base64=mapa_base64
        )

        # -------------------------------
        # Gera PDF
        # -------------------------------
        caminho_pdf = os.path.join("output", self.municipio, f"{tipo_relatorio}.pdf")
        os.makedirs(os.path.dirname(caminho_pdf), exist_ok=True)
        gerar_pdf_html(html, caminho_pdf)
        return caminho_pdf

    # ---------------- AUXILIARES ----------------
    def _obter_definicao_relatorio(self, tipo_relatorio: str) -> Dict:
        try:
            return self.cfg["relatorios"][tipo_relatorio]
        except KeyError:
            raise FileNotFoundError(f"Relatório '{tipo_relatorio}' não definido para '{self.municipio}'")

    def _instanciar_repository(self, rel_cfg: Dict):
        module_path = f"municipios.{self.municipio}.repositories.{rel_cfg['repository']}"
        repo_module = importlib.import_module(module_path)
        repo_class = getattr(repo_module, rel_cfg["class"])
        return repo_class(self.db)

    def _carregar_dados(self, rel_cfg: Dict, parametros: Dict[str, Any]) -> Dict:
        repo = self._instanciar_repository(rel_cfg)
        metodo = getattr(repo, rel_cfg["method"])
        return metodo(**parametros) or {}

    def _validar_parametros(self, rel_cfg: Dict, parametros: Dict[str, Any]) -> Dict[str, Any]:
        parametros_cfg = rel_cfg.get("parametros", [])
        params_saida: Dict[str, Any] = {}
        for p in parametros_cfg:
            nome = p["nome"]
            obrigatorio = p.get("obrigatorio", False)
            tipo = p.get("tipo", "str")
            if obrigatorio and nome not in parametros:
                raise ValueError(f"Parâmetro obrigatório ausente: '{nome}'")
            if nome in parametros:
                valor = parametros[nome]
                if tipo == "int":
                    valor = int(valor)
                elif tipo == "float":
                    valor = float(valor)
                elif tipo == "str":
                    valor = str(valor)
                params_saida[nome] = valor
        return params_saida
