import os
import yaml
import psycopg2


def get_connection(municipio: str):
    """
    Retorna uma conexão psycopg2 baseada no município
    """

    config_path = os.path.join(
        "municipios",
        municipio,
        "config",
        "database.yaml"
    )

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config de banco não encontrada: {config_path}")

    with open(config_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["database"]

    conn = psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        dbname=cfg["name"],
        user=cfg["user"],
        password=cfg["password"]
    )

    return conn


