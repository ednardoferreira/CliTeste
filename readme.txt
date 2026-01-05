# Sistema de Geração de Relatórios em PDF

## Requisitos
- Python 3.11
- wkhtmltopdf instalado no sistema

## Instalação

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

#teste
1.	Executar python -m uvicorn main:app –reload
2.	http://127.0.0.1:8000/docs (vem descrição de apis)
3.	http://127.0.0.1:8000/relatorios/df/lote_simples?numero_lote=222
