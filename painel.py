
from flask import Flask, render_template, request
from processador import processar_pedidos
from integracao_planilha import enviar_para_planilha

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def inicio():

    resultado = None
    erro = None
    mensagem = None
    texto = ""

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
                    else:
                        erro = mensagem_planilha

            except Exception as erro_processamento:
                erro = f"Erro ao processar os pedidos: {erro_processamento}"

    return render_template(
        "index.html",
        resultado=resultado,
        erro=erro,
        mensagem=mensagem,
        texto=texto
    )


if __name__ == "__main__":
    app.run(debug=True)
