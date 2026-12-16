#- chat.py: processamento das perguntas e respostas.
#iniciar_chat(): inicia a conversa.
#input(): recebe a pergunta.
#responder():chama a função que criamos em ia.py.
#try/except:evita que o programa seja encerrado inesperadamente quando ocorre um erro.

from backend.ia import responder

def iniciar_chat():
    print("ARQ IA - Tutor de Arquitetura de Computadores")
    print("Digite 'sair' para encerrar.\n")

    while True:
        pergunta = input("Você: ").strip()

        if pergunta.lower() == "sair":
            print("ARQ IA encerrado.")
            break
        if not pergunta:
            print("Digite uma pergunta para continuar.\n")
            continue
        try:
            resposta = responder(pergunta)
            print("\nARQ IA:", resposta)
            print()
        except Exception as erro:
            print("\nErro ao consultar a inteligência artificial:", erro)
            print()