import hashlib
import os
import json


def gerar_cache_key(municipio, relatorio, parametros):
    base = json.dumps(
        {"m": municipio, "r": relatorio, "p": parametros},
        sort_keys=True
    )
    return hashlib.md5(base.encode()).hexdigest()


def caminho_cache(key):
    return os.path.join("output", "_cache", f"{key}.pdf")
