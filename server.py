
from flask import Flask, request, jsonify, send_from_directory

from backend.ia import (
    responder_com_historico,
    responder_com_documentos
)

app = Flask(
    __name__,
    static_folder="frontend",
    static_url_path=""
)

# Histórico da conversa atual
historico = []


@app.route("/")
def inicio():
    return send_from_directory("frontend", "index.html")


@app.route("/perguntar", methods=["POST"])
def perguntar():
    dados = request.get_json(silent=True) or {}

    pergunta = dados.get("pergunta", "").strip()

    # Verifica se o estudante deseja consultar documentos
    usar_documentos = dados.get("usar_documentos", False)

    if not pergunta:
        return jsonify({"erro": "Digite uma pergunta."}), 400

    # Adiciona a pergunta ao histórico
    historico.append({
        "role": "user",
        "content": pergunta
    })

    try:
        if usar_documentos:
            resposta = responder_com_documentos(pergunta)
        else:
            resposta = responder_com_historico(historico)
        print("MODO DOCUMENTOS:", usar_documentos)
        print("RESPOSTA RECEBIDA:", repr(resposta))

        # Adiciona a resposta ao histórico
        historico.append({
            "role": "assistant",
            "content": resposta
        })
        print("RETORNO FINAL PARA O NAVEGADOR:", repr(resposta))

        return jsonify({
        "resposta": resposta
        })

    except Exception as erro:
        historico.pop()

        print("ERRO AO CONSULTAR A IA:", erro)

        return jsonify({
            "erro": "Não foi possível obter uma resposta. Verifique se o LM Studio está aberto e se o modelo está carregado."
        }), 500


@app.route("/nova-conversa", methods=["POST"])
def nova_conversa():
    historico.clear()

    return jsonify({
        "mensagem": "Nova conversa iniciada!"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
