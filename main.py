# main.py
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from core.services.relatorio_service import RelatorioService
import traceback

app = FastAPI(title="API de Relatórios PDF")

@app.get("/relatorios/{municipio}/{tipo_relatorio}")
async def gerar_relatorio(
    municipio: str,
    tipo_relatorio: str,
    request: Request
):
    try:
        # 1️⃣ Captura todos os parâmetros de query
        parametros = dict(request.query_params)

        # 2️⃣ Instancia o serviço de relatórios
        service = RelatorioService(municipio=municipio)

        # 3️⃣ Gera o PDF
        caminho_pdf = service.gerar(tipo_relatorio=tipo_relatorio, parametros=parametros)

        # 4️⃣ Retorna o PDF como FileResponse
        return FileResponse(
            caminho_pdf,
            media_type="application/pdf",
            filename=f"{tipo_relatorio}.pdf"
        )

    # 5️⃣ Tratamento de erros específicos
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 6️⃣ Tratamento de erros gerais
    except Exception as e:
   
        tb = traceback.format_exc()
        print(tb)  # log completo no console
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}\n{tb}")
