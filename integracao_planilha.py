
import os
from datetime import datetime

import gspread
from dotenv import load_dotenv

load_dotenv()


def enviar_para_planilha(resultado):
    try:
        id_planilha = os.getenv("ID_PLANILHA")
        arquivo_credenciais = os.getenv(
            "ARQUIVO_CREDENCIAIS",
            "credenciais.json"
        )

        if not id_planilha:
            raise ValueError("ID da planilha não configurado no .env.")

        if not os.path.exists(arquivo_credenciais):
            raise FileNotFoundError(
                "Arquivo de credenciais do Google não encontrado."
            )

        # Conecta à conta de serviço do Google
        cliente = gspread.service_account(
            filename=arquivo_credenciais
        )

        planilha = cliente.open_by_key(id_planilha)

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

        for produto in resultado["produtos_agrupados"]:
            linhas.append([
                data_atual,
                produto["codigo"],
                produto["descricao"],
                produto["quantidade"],
                resultado["total_clientes"],
                resultado["total_caixas"]
            ])

        if linhas:
            aba.append_rows(linhas, value_input_option="USER_ENTERED")

        return True, "Pedidos enviados para o Google Sheets!"

    except Exception as erro:
        return False, f"Não foi possível enviar para a planilha: {erro}"
