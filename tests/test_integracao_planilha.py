
import integracao_planilha


class PlanilhaFalsa:
    def __init__(self):
        self.linhas_enviadas = []

    def worksheet(self, nome):
        return AbaFalsa(self)

    def add_worksheet(self, title, rows, cols):
        return AbaFalsa(self)


class AbaFalsa:
    def __init__(self, planilha):
        self.planilha = planilha

    def get_all_values(self):
        return [["Data", "Código", "Produto"]]

    def append_row(self, linha):
        pass

    def append_rows(self, linhas, value_input_option):
        self.planilha.linhas_enviadas.extend(linhas)


def resultado_valido():
    return {
        "produtos_agrupados": [
            {
                "codigo": "70137",
                "descricao": "Panceta",
                "quantidade": 5
            }
        ],
        "total_clientes": 2,
        "total_caixas": 5
    }


def test_rejeitar_resultado_invalido():
    sucesso, mensagem = integracao_planilha.enviar_para_planilha(None)

    assert sucesso is False
    assert "inválido" in mensagem.lower()


def test_rejeitar_lista_de_produtos_vazia():
    resultado = resultado_valido()
    resultado["produtos_agrupados"] = []

    sucesso, mensagem = integracao_planilha.enviar_para_planilha(resultado)

    assert sucesso is False
    assert "produto" in mensagem.lower()


def test_rejeitar_id_da_planilha_ausente(monkeypatch):
    monkeypatch.delenv("ID_PLANILHA", raising=False)

    sucesso, mensagem = integracao_planilha.enviar_para_planilha(
        resultado_valido()
    )

    assert sucesso is False
    assert "ID da planilha" in mensagem


def test_rejeitar_arquivo_de_credenciais_inexistente(
    tmp_path,
    monkeypatch
):
    monkeypatch.setenv("ID_PLANILHA", "id-de-teste")
    monkeypatch.setenv(
        "ARQUIVO_CREDENCIAIS",
        str(tmp_path / "inexistente.json")
    )

    sucesso, mensagem = integracao_planilha.enviar_para_planilha(
        resultado_valido()
    )

    assert sucesso is False
    assert "credenciais" in mensagem.lower()


def test_enviar_dados_com_planilha_falsa(
    tmp_path,
    monkeypatch
):
    credenciais = tmp_path / "credenciais.json"
    credenciais.write_text("{}", encoding="utf-8")

    monkeypatch.setenv("ID_PLANILHA", "id-de-teste")
    monkeypatch.setenv(
        "ARQUIVO_CREDENCIAIS",
        str(credenciais)
    )

    planilha_falsa = PlanilhaFalsa()

    class ClienteFalso:
        def open_by_key(self, identificador):
            assert identificador == "id-de-teste"
            return planilha_falsa

    monkeypatch.setattr(
        integracao_planilha.gspread,
        "service_account",
        lambda filename: ClienteFalso()
    )

    sucesso, mensagem = integracao_planilha.enviar_para_planilha(
        resultado_valido()
    )

    assert sucesso is True
    assert "enviados" in mensagem.lower()
    assert len(planilha_falsa.linhas_enviadas) == 1
    assert planilha_falsa.linhas_enviadas[0][1] == "70137"
    assert planilha_falsa.linhas_enviadas[0][3] == 5
