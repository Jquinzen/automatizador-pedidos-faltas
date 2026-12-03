import json
import os
from datetime import datetime

ARQUIVO_HISTORICO = "historico.json"


def salvar_historico(resultado):
    historico = []

    if os.path.exists(ARQUIVO_HISTORICO):
        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
                historico = json.load(arquivo)
        except (json.JSONDecodeError, OSError):
            historico = []

    registro = {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "total_clientes": resultado["total_clientes"],
        "total_produtos": resultado["total_produtos"],
        "total_caixas": resultado["total_caixas"]
    }

    historico.append(registro)

    with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as arquivo:
        json.dump(historico, arquivo, ensure_ascii=False, indent=4)


def carregar_historico():
    if not os.path.exists(ARQUIVO_HISTORICO):
        return []

    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (json.JSONDecodeError, OSError):
        return []