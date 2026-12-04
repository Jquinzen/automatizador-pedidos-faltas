
import os
from datetime import datetime

import gspread
from dotenv import load_dotenv
from google.auth.exceptions import GoogleAuthError
from requests.exceptions import RequestException

load_dotenv()


def enviar_para_planilha(resultado):
    """Envia os produtos agrupados para o Google Sheets."""

    try:
        # Valida os dados recebidos
        if not isinstance(resultado, dict):
            raise ValueError("Resultado do processamento inválido.")

        produtos = resultado.get("produtos_agrupados")

        if not isinstance(produtos, list) or not produtos:
            raise ValueError("Nenhum produto válido para enviar.")

        total_clientes = resultado.get("total_clientes")
        total_caixas = resultado.get("total_caixas")

        for campo, valor in [
            ("total_clientes", total_clientes),
            ("total_caixas", total_caixas)
        ]:
            if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
                raise ValueError(f"Valor inválido para {campo}.")

        for produto in produtos:
            if not isinstance(produto, dict):
                raise ValueError("Produto inválido na lista.")

            codigo = produto.get("codigo")
            descricao = produto.get("descricao")
            quantidade = produto.get("quantidade")

            if not codigo or not isinstance(descricao, str) or not descricao.strip():
                raise ValueError("Código ou descrição de produto inválidos.")

            if (
                isinstance(quantidade, bool)
                or not isinstance(quantidade, int)
                or quantidade <= 0
            ):
                raise ValueError(f"Quantidade inválida para o produto {codigo}.")

        id_planilha = os.getenv("ID_PLANILHA")
        arquivo_credenciais = os.getenv(
            "ARQUIVO_CREDENCIAIS",
            "credenciais.json"
        )

        if not id_planilha:
            raise ValueError("ID da planilha não configurado no .env.")

        if not os.path.isfile(arquivo_credenciais):
            raise FileNotFoundError(
                "Arquivo de credenciais do Google não encontrado."
            )

        # Autenticação e conexão
        cliente = gspread.service_account(
            filename=arquivo_credenciais
        )

        planilha = cliente.open_by_key(id_planilha)

        # Localiza ou cria a aba
        try:
            aba = planilha.worksheet("Pedidos")
        except gspread.WorksheetNotFound:
            aba = planilha.add_worksheet(
                title="Pedidos",
                rows=1000,
                cols=6
            )

        if not aba.get_all_values():
            aba.append_row([
                "Data",
                "Código",
                "Produto",
                "Quantidade",
                "Total de clientes",
                "Total de caixas"
            ])

        data_atual = datetime.now().strftime("%d/%m/%Y %H:%M")

        linhas = []

        for produto in produtos:
            linhas.append([
                data_atual,
                str(produto["codigo"]),
                produto["descricao"],
                produto["quantidade"],
                total_clientes,
                total_caixas
            ])

        aba.append_rows(
            linhas,
            value_input_option="USER_ENTERED"
        )

        return True, "Pedidos enviados para o Google Sheets!"

    except FileNotFoundError as erro:
        return False, str(erro)

    except ValueError as erro:
        return False, str(erro)

    except GoogleAuthError:
        return False, (
            "Falha na autenticação do Google. "
            "Confira o arquivo de credenciais."
        )

    except RequestException:
        return False, (
            "Falha de conexão com o Google Sheets. "
            "Verifique sua internet e tente novamente."
        )

    except gspread.exceptions.APIError as erro:
        return False, (
            f"O Google Sheets retornou um erro na API: {erro}"
        )

    except Exception as erro:
        return False, (
            f"Não foi possível enviar para a planilha: {erro}"
        )
