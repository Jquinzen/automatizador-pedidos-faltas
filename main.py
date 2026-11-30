
from processador import processar_pedidos


print("=" * 45)
print(" AUTOMATIZADOR DE PEDIDOS E FALTAS")
print("=" * 45)

print("\nCole os pedidos abaixo.")
print("Quando terminar, digite FIM em uma linha separada.\n")

linhas = []

while True:

    linha = input()

    if linha.strip().upper() == "FIM":
        break

    linhas.append(linha)

texto = "\n".join(linhas)

try:

    resultado = processar_pedidos(texto)

    print("\n========== RESULTADO ==========")

    print("Clientes:", resultado["total_clientes"])
    print("Produtos:", resultado["total_produtos"])
    print("Total de caixas:", resultado["total_caixas"])

    print("\n========== PRODUTOS AGRUPADOS ==========")

    for produto in resultado["produtos_agrupados"]:

        print(
            f"Código: {produto['codigo']} | "
            f"Produto: {produto['descricao']} | "
            f"Caixas: {produto['quantidade']}"
        )

    print("\n========== CLIENTES ==========")

    for cliente in resultado["clientes"]:

        print(f"\n{cliente['codigo']} - {cliente['nome']}")

        for produto in cliente["produtos"]:

            print(
                f"{produto['codigo']} - "
                f"{produto['descricao']} - "
                f"{produto['quantidade']} CX"
            )

    if resultado["linhas_nao_identificadas"]:

        print("\nLinhas que precisam ser verificadas:")

        for linha in resultado["linhas_nao_identificadas"]:
            print("-", linha)

except ValueError as erro:

    print("Erro:", erro)
