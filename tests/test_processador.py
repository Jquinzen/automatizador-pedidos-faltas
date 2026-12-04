
from processador import processar_pedidos, identificar_preco


def test_identificar_preco():
    nome, preco = identificar_preco("costela suína 27,50")

    assert nome == "costela suína"
    assert preco == 27.50


def test_identificar_preco_sem_preco():
    nome, preco = identificar_preco("panceta temperada")

    assert nome == "panceta temperada"
    assert preco is None


def test_processar_pedidos():
    texto = """
    120096 ligiane
    2 cx 70137 panceta temp resf

    83350 econômico
    3 cx 126 banha
    5 cx 59 espinhaço 3,90
    """

    resultado = processar_pedidos(texto)

    assert resultado["total_clientes"] == 2
    assert resultado["total_produtos"] == 3
    assert resultado["total_caixas"] == 10


def test_agrupar_produtos():
    texto = """
    120096 ligiane
    2 cx 70137 panceta

    83350 econômico
    3 cx 70137 panceta
    """

    resultado = processar_pedidos(texto)

    produto = resultado["produtos_agrupados"][0]

    assert produto["codigo"] == "70137"
    assert produto["quantidade"] == 5


def test_linhas_nao_identificadas():
    texto = """
    linha inválida
    120096 ligiane
    2 cx 70137 panceta
    """

    resultado = processar_pedidos(texto)

    assert "linha inválida" in resultado["linhas_nao_identificadas"]


def test_texto_vazio():
    try:
        processar_pedidos("")
        assert False, "Deveria gerar ValueError."
    except ValueError:
        assert True


def test_entrada_invalida():
    try:
        processar_pedidos(None)
        assert False, "Deveria gerar TypeError."
    except TypeError:
        assert True
