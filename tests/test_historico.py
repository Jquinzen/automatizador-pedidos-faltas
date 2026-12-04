
import json

import historico


def test_salvar_historico(tmp_path, monkeypatch):
    arquivo = tmp_path / "historico.json"
    monkeypatch.setattr(historico, "ARQUIVO_HISTORICO", str(arquivo))

    resultado = {
        "total_clientes": 2,
        "total_produtos": 3,
        "total_caixas": 10
    }

    historico.salvar_historico(resultado)

    registros = historico.carregar_historico()

    assert len(registros) == 1
    assert registros[0]["total_clientes"] == 2
    assert registros[0]["total_produtos"] == 3
    assert registros[0]["total_caixas"] == 10
    assert "data" in registros[0]


def test_carregar_historico_arquivo_inexistente(tmp_path, monkeypatch):
    arquivo = tmp_path / "historico.json"
    monkeypatch.setattr(historico, "ARQUIVO_HISTORICO", str(arquivo))

    assert historico.carregar_historico() == []


def test_carregar_historico_json_corrompido(tmp_path, monkeypatch):
    arquivo = tmp_path / "historico.json"
    arquivo.write_text("{json inválido", encoding="utf-8")

    monkeypatch.setattr(historico, "ARQUIVO_HISTORICO", str(arquivo))

    assert historico.carregar_historico() == []


def test_ignorar_registros_invalidos(tmp_path, monkeypatch):
    arquivo = tmp_path / "historico.json"

    dados = [
        {
            "data": "04/12/2026 10:00:00",
            "total_clientes": 2,
            "total_produtos": 3,
            "total_caixas": 10
        },
        {
            "data": "04/12/2026",
            "total_clientes": -1,
            "total_produtos": 3,
            "total_caixas": 10
        },
        "registro inválido"
    ]

    arquivo.write_text(
        json.dumps(dados, ensure_ascii=False),
        encoding="utf-8"
    )

    monkeypatch.setattr(historico, "ARQUIVO_HISTORICO", str(arquivo))

    registros = historico.carregar_historico()

    assert len(registros) == 1
    assert registros[0]["total_clientes"] == 2


def test_salvar_historico_dados_invalidos():
    try:
        historico.salvar_historico({"total_clientes": -1})
        assert False, "Deveria gerar ValueError."
    except ValueError:
        assert True


def test_manter_historico_anterior(tmp_path, monkeypatch):
    arquivo = tmp_path / "historico.json"
    monkeypatch.setattr(historico, "ARQUIVO_HISTORICO", str(arquivo))

    primeiro = {
        "total_clientes": 1,
        "total_produtos": 2,
        "total_caixas": 5
    }

    segundo = {
        "total_clientes": 3,
        "total_produtos": 4,
        "total_caixas": 12
    }

    historico.salvar_historico(primeiro)
    historico.salvar_historico(segundo)

    registros = historico.carregar_historico()

    assert len(registros) == 2
    assert registros[0]["total_clientes"] == 1
    assert registros[1]["total_clientes"] == 3
