
import json

import pytest

import fila


def test_adicionar_pedido(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"
    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    identificador = fila.adicionar_pedido("120096 Ligiane\n2 cx 70137 Panceta")

    pedidos = fila.carregar_fila()

    assert len(pedidos) == 1
    assert pedidos[0]["id"] == identificador
    assert pedidos[0]["texto"] == "120096 Ligiane\n2 cx 70137 Panceta"
    assert pedidos[0]["status"] == "pendente"
    assert pedidos[0]["erro"] is None


def test_nao_adicionar_pedido_vazio():
    with pytest.raises(ValueError):
        fila.adicionar_pedido("")


def test_buscar_pendentes(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"
    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    identificador = fila.adicionar_pedido("Pedido de teste")

    pendentes = fila.buscar_pendentes()

    assert len(pendentes) == 1
    assert pendentes[0]["id"] == identificador


def test_atualizar_status(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"
    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    identificador = fila.adicionar_pedido("Pedido de teste")

    atualizado = fila.atualizar_status(
        identificador,
        "erro",
        "Erro de conexão"
    )

    pedidos = fila.carregar_fila()

    assert atualizado is True
    assert pedidos[0]["status"] == "erro"
    assert pedidos[0]["erro"] == "Erro de conexão"
    assert fila.buscar_pendentes() == []


def test_atualizar_status_identificador_inexistente(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"
    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    atualizado = fila.atualizar_status("id-inexistente", "concluido")

    assert atualizado is False


def test_rejeitar_status_invalido():
    with pytest.raises(ValueError):
        fila.atualizar_status("123", "status-inexistente")


def test_carregar_fila_json_corrompido(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"
    arquivo.write_text("{json inválido", encoding="utf-8")

    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    assert fila.carregar_fila() == []


def test_ignorar_registros_invalidos(tmp_path, monkeypatch):
    arquivo = tmp_path / "fila_pedidos.json"

    dados = [
        {
            "id": "123",
            "texto": "Pedido válido",
            "status": "pendente"
        },
        {
            "id": "456",
            "texto": "",
            "status": "pendente"
        },
        "registro inválido"
    ]

    arquivo.write_text(
        json.dumps(dados, ensure_ascii=False),
        encoding="utf-8"
    )

    monkeypatch.setattr(fila, "ARQUIVO_FILA", str(arquivo))

    pedidos = fila.carregar_fila()

    assert len(pedidos) == 1
    assert pedidos[0]["id"] == "123"
