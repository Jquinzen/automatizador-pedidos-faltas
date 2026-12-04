
from flask import Flask, render_template, request

from processador import processar_pedidos
from integracao_planilha import enviar_para_planilha
from historico import salvar_historico, carregar_historico
from fila import adicionar_pedido


app = Flask(__name__)

# Limita o tamanho do texto enviado pelo painel a 2 MB
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


@app.route("/", methods=["GET", "POST"])
def inicio():
    resultado = None
    erro = None
    mensagem = None
    texto = ""

    historico = carregar_historico()

    if request.method == "POST":
        texto = request.form.get("pedidos", "")
        acao = request.form.get("acao", "processar")

        if not texto.strip():
            erro = "Digite ou cole os pedidos antes de continuar."

        elif acao == "enfileirar":
            try:
                identificador = adicionar_pedido(texto)

                mensagem = (
                    f"Pedidos adicionados à fila automática! "
                    f"Identificador: {identificador}"
                )

            except Exception as erro_fila:
                erro = f"Não foi possível adicionar à fila: {erro_fila}"

        else:
            try:
                resultado = processar_pedidos(texto)

                if resultado["total_clientes"] == 0:
                    erro = "Nenhum cliente foi identificado."
                    resultado = None

                else:
                    sucesso, mensagem_planilha = enviar_para_planilha(
                        resultado
                    )

                    if sucesso:
                        mensagem = mensagem_planilha

                        try:
                            salvar_historico(resultado)
                            historico = carregar_historico()

                        except Exception as erro_historico:
                            mensagem += (
                                " Atenção: não foi possível salvar "
                                f"o histórico: {erro_historico}"
                            )

                    else:
                        erro = mensagem_planilha
                        resultado = None

            except (ValueError, TypeError) as erro_validacao:
                erro = str(erro_validacao)
                resultado = None

            except Exception as erro_processamento:
                erro = (
                    "Ocorreu um erro ao processar os pedidos: "
                    f"{erro_processamento}"
                )
                resultado = None

    return render_template(
        "index.html",
        resultado=resultado,
        erro=erro,
        mensagem=mensagem,
        texto=texto,
        historico=historico
    )


@app.errorhandler(413)
def arquivo_muito_grande(erro):
    return (
        "O texto enviado é muito grande. "
        "Reduza o tamanho dos pedidos e tente novamente.",
        413
    )


if __name__ == "__main__":
    app.run(debug=False)
