from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from core.services.relatorio_service import RelatorioService

app = FastAPI(title="API de Relatórios PDF")

@app.get("/relatorios/{municipio}/{tipo_relatorio}")
async def gerar_relatorio(
    municipio: str,
    tipo_relatorio: str,
    request: Request
):
    # Captura todos os parâmetros de query
    parametros = dict(request.query_params)

    try:
        service = RelatorioService(municipio=municipio)
        caminho_pdf = service.gerar(tipo_relatorio=tipo_relatorio, parametros=parametros)

        return FileResponse(
            caminho_pdf,
            media_type="application/pdf",
            filename=f"{tipo_relatorio}.pdf"
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        # Para debug temporário, log no console
        print("ERRO DETALHADO:", e)
        raise HTTPException(status_code=500, detail="Erro interno ao gerar o relatório")
