
import json
import os
from datetime import datetime

ARQUIVO_HISTORICO = "historico.json"


def validar_registro(registro):
    """Verifica se um registro do histórico possui os campos necessários."""

    if not isinstance(registro, dict):
        return False

    campos = [
        "data",
        "total_clientes",
        "total_produtos",
        "total_caixas"
    ]

    if not all(campo in registro for campo in campos):
        return False

    for campo in campos[1:]:
        valor = registro[campo]

        if isinstance(valor, bool) or not isinstance(valor, int):
            return False

        if valor < 0:
            return False

    return isinstance(registro["data"], str)


def carregar_historico():
    """Carrega o histórico e ignora registros inválidos."""

    if not os.path.exists(ARQUIVO_HISTORICO):
        return []

    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
            historico = json.load(arquivo)

        if not isinstance(historico, list):
            return []

        return [
            registro
            for registro in historico
            if validar_registro(registro)
        ]

    except (json.JSONDecodeError, OSError):
        return []


def salvar_historico(resultado):
    """Salva os totais de um processamento no arquivo JSON."""

    if not isinstance(resultado, dict):
        raise ValueError("Resultado do processamento inválido.")

    campos_obrigatorios = [
        "total_clientes",
        "total_produtos",
        "total_caixas"
    ]

    for campo in campos_obrigatorios:
        if campo not in resultado:
            raise ValueError(f"Campo obrigatório ausente: {campo}")

        valor = resultado[campo]

        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ValueError(f"Valor inválido para o campo: {campo}")

    historico = carregar_historico()

    registro = {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "total_clientes": resultado["total_clientes"],
        "total_produtos": resultado["total_produtos"],
        "total_caixas": resultado["total_caixas"]
    }

    historico.append(registro)

    arquivo_temporario = ARQUIVO_HISTORICO + ".tmp"

    try:
        with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
            json.dump(
                historico,
                arquivo,
                ensure_ascii=False,
                indent=4
            )

        os.replace(arquivo_temporario, ARQUIVO_HISTORICO)

    except OSError as erro:
        if os.path.exists(arquivo_temporario):
            try:
                os.remove(arquivo_temporario)
            except OSError:
                pass

        raise OSError(
            f"Não foi possível salvar o histórico: {erro}"
        ) from erro
