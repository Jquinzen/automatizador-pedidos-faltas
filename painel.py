
from flask import Flask, render_template, request
from processador import processar_pedidos
from integracao_planilha import enviar_para_planilha
from historico import salvar_historico, carregar_historico

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def inicio():

    resultado = None
    erro = None
    mensagem = None
    texto = ""

    historico = carregar_historico()

    if request.method == "POST":

        texto = request.form.get("pedidos", "")

        if not texto.strip():
            erro = "Digite ou cole os pedidos antes de processar."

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
                        salvar_historico(resultado)
                        historico = carregar_historico()
                    else:
                        erro = mensagem_planilha

            except Exception as erro_processamento:
                erro = f"Erro ao processar os pedidos: {erro_processamento}"

    return render_template(
        "index.html",
        resultado=resultado,
        erro=erro,
        mensagem=mensagem,
        texto=texto,
        historico=historico
    )


if __name__ == "__main__":
    app.run(debug=True)
