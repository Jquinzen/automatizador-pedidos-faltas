
import time
from datetime import datetime

from processador import processar_pedidos
from integracao_planilha import enviar_para_planilha
from historico import salvar_historico

from fila import (
    buscar_pendentes,
    atualizar_status,
    recuperar_processando
)

INTERVALO_VERIFICACAO = 30


def processar_fila():

    pedidos = buscar_pendentes()

    if not pedidos:
        return

    for pedido in pedidos:
        identificador = pedido["id"]

        try:
            print(
                f"[{datetime.now():%d/%m/%Y %H:%M:%S}] "
                f"Processando pedido {identificador}"
            )

            atualizar_status(identificador, "processando")

            resultado = processar_pedidos(pedido["texto"])

            if resultado["total_clientes"] == 0:
                raise ValueError("Nenhum cliente foi identificado.")

            sucesso, mensagem = enviar_para_planilha(resultado)

            if not sucesso:
                raise RuntimeError(mensagem)

            # Marca como concluído após o envio à planilha
            atualizar_status(identificador, "concluido")

            try:
                salvar_historico(resultado)
            except Exception as erro_historico:
                print(
                    f"AVISO: pedido enviado, mas o histórico "
                    f"não foi salvo: {erro_historico}"
                )

            print(f"SUCESSO: {mensagem}")

        except Exception as erro:
            try:
                atualizar_status(
                    identificador,
                    "erro",
                    str(erro)
                )
            except Exception as erro_fila:
                print(
                    f"ERRO ao atualizar o status da fila: {erro_fila}"
                )

            print(
                f"ERRO ao processar o pedido {identificador}: {erro}"
            )


def iniciar_agendador():
    """Verifica a fila continuamente."""

    recuperados = recuperar_processando()

    print("Agendador iniciado.")

    if recuperados:
        print(
            f"{recuperados} pedido(s) recuperado(s) "
            "após interrupção."
        )

    print(
        f"Verificando pedidos pendentes a cada "
        f"{INTERVALO_VERIFICACAO} segundos."
    )

    while True:
        try:
            processar_fila()

        except Exception as erro:
            print(f"Erro na verificação da fila: {erro}")

        time.sleep(INTERVALO_VERIFICACAO)


if __name__ == "__main__":
    iniciar_agendador()
