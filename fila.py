
import json
import os
import uuid
from datetime import datetime

ARQUIVO_FILA = "fila_pedidos.json"

STATUS_VALIDOS = (
    "pendente",
    "processando",
    "erro",
    "concluido"
)


def carregar_fila():

    if not os.path.exists(ARQUIVO_FILA):
        return []

    try:
        with open(ARQUIVO_FILA, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        if not isinstance(dados, list):
            return []

        return [
            pedido
            for pedido in dados
            if isinstance(pedido, dict)
            and isinstance(pedido.get("id"), str)
            and isinstance(pedido.get("texto"), str)
            and pedido["texto"].strip()
            and pedido.get("status") in STATUS_VALIDOS
        ]

    except (json.JSONDecodeError, OSError):
        return []


def salvar_fila(fila):

    arquivo_temporario = ARQUIVO_FILA + ".tmp"

    try:
        with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
            json.dump(
                fila,
                arquivo,
                ensure_ascii=False,
                indent=4
            )

        os.replace(arquivo_temporario, ARQUIVO_FILA)

    except OSError as erro:
        if os.path.exists(arquivo_temporario):
            try:
                os.remove(arquivo_temporario)
            except OSError:
                pass

        raise OSError(
            f"Não foi possível salvar a fila: {erro}"
        ) from erro


def adicionar_pedido(texto):

    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("O texto do pedido não pode estar vazio.")

    fila = carregar_fila()

    identificador = str(uuid.uuid4())

    pedido = {
        "id": identificador,
        "texto": texto.strip(),
        "data_criacao": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "status": "pendente",
        "erro": None
    }

    fila.append(pedido)
    salvar_fila(fila)

    return identificador


def atualizar_status(identificador, status, erro=None):

    if status not in STATUS_VALIDOS:
        raise ValueError("Status inválido.")

    fila = carregar_fila()
    encontrado = False

    for pedido in fila:
        if pedido["id"] == identificador:
            pedido["status"] = status
            pedido["erro"] = erro
            encontrado = True
            break

    if encontrado:
        salvar_fila(fila)

    return encontrado


def buscar_pendentes():
    """Retorna somente os pedidos pendentes."""

    return [
        pedido
        for pedido in carregar_fila()
        if pedido["status"] == "pendente"
    ]


def recuperar_processando():
    """
    Recupera pedidos interrompidos enquanto estavam processando.

    Eles voltam para pendente e poderão ser tentados novamente.
    """

    fila = carregar_fila()
    recuperados = 0

    for pedido in fila:
        if pedido["status"] == "processando":
            pedido["status"] = "pendente"
            pedido["erro"] = None
            recuperados += 1

    if recuperados:
        salvar_fila(fila)

    return recuperados
