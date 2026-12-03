
import re


def identificar_preco(descricao):
    """
    Verifica se existe um preço no final da descrição.
    Exemplo: 'costela suína 27,50'
    """

    resultado = re.search(r"(\d+,\d{2})$", descricao)

    if resultado:
        preco = float(resultado.group(1).replace(",", "."))
        nome_produto = descricao[:resultado.start()].strip()
        return nome_produto, preco

    return descricao.strip(), None


def processar_pedidos(texto):
    clientes = []
    cliente_atual = None
    linhas_nao_identificadas = []

    for numero, linha in enumerate(texto.splitlines(), start=1):

        linha = linha.strip()

        if not linha:
            continue
            
            # Ignora cabeçalhos das listas
        if linha.lower().startswith("faltas"):
            continue

        if re.match(r"^pedidos?\s+\d", linha, re.IGNORECASE):
            continue

            
        # Identifica uma linha de produto
        produto = re.match(
            r"^(\d+)\s*cx\s+(\d+)\s+(.+)$",
            linha,
            re.IGNORECASE
        )

        if produto:

            if cliente_atual is None:
                linhas_nao_identificadas.append(linha)
                continue

            quantidade = int(produto.group(1))
            codigo = produto.group(2)
            descricao = produto.group(3)

            nome_produto, preco = identificar_preco(descricao)

            if quantidade <= 0:
                linhas_nao_identificadas.append(linha)
                continue

            cliente_atual["produtos"].append({
                "codigo": codigo,
                "descricao": nome_produto,
                "quantidade": quantidade,
                "preco": preco
            })

            continue

        # Identifica um cliente
        cliente = re.match(r"^(\d{3,})\s+(.+)$", linha)

        if cliente:

            cliente_atual = {
                "codigo": cliente.group(1),
                "nome": cliente.group(2),
                "produtos": []
            }

            clientes.append(cliente_atual)

        else:
            linhas_nao_identificadas.append(linha)

    # Agrupa produtos que possuem o mesmo código
    produtos_agrupados = {}

    total_caixas = 0
    total_produtos = 0

    for cliente in clientes:

        for produto in cliente["produtos"]:

            codigo = produto["codigo"]
            quantidade = produto["quantidade"]

            total_caixas += quantidade
            total_produtos += 1

            if codigo not in produtos_agrupados:

                produtos_agrupados[codigo] = {
                    "codigo": codigo,
                    "descricao": produto["descricao"],
                    "quantidade": 0
                }

            produtos_agrupados[codigo]["quantidade"] += quantidade

    return {
        "clientes": clientes,
        "produtos_agrupados": list(produtos_agrupados.values()),
        "total_clientes": len(clientes),
        "total_produtos": total_produtos,
        "total_caixas": total_caixas,
        "linhas_nao_identificadas": linhas_nao_identificadas
    }
