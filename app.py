from openai import OpenAI
from backend.chat import iniciar_chat

if __name__ == "__main__":
    iniciar_chat
    
#conexão com o servidor Local do LM STUDIO
client = OpenAI(
    base_url="http://127.0.0.1:1234/v1",
    api_key="lm-studio"
)

#identifica o modelo carregado
modelo = "qwen3.5-0.8b"

print("ARQ IA - Tutor de Arquitetura de Computadores")
print("Modelo conectado:", modelo)
print("Digite 'sair' para encerrar./n")

while True:
    pergunta = input("Você: ")

    if pergunta.lower() == "sair":
        print("ARQ IA encerrado.")
        break

    try: 

        resposta = client.chat.completions.create(
            model=modelo,
            messages=[
                {
                    "role": "system",
                    "content":(
                        "Você é o ARQ IA, um tutor de Arquitetura "
                        "de Computadores. Explique os assuntos "
                        "de forma clara e didática, em protuguês. "
                    )
                },
                {"role": "user", "content": pergunta}
            ],
            temperature=0.7
        )

        print("\nARQ IA:", resposta.choices[0].message.content)
        print()
    except Exception as erro:
        print("\nErro ao consultae o modelo:", erro)

# TESTE DE LEITURA DE DOCUMENTOS

from backend.documentos import ler_documento

print("\n--- TESTE DE LEITURA DE DOCUMENTOS ---")

try:
    conteudo = ler_documento("teste.txt")

    print("\nConteúdo encontrado:")
    print(conteudo)

except Exception as erro:
    print("\nErro ao ler documento:", erro)

# TESTE DE LEITURA DE PDF

print("\n--- TESTE DE LEITURA DE PDF ---")

try:
    conteudo_pdf = ler_documento("teste.pdf")

    print("\nConteúdo do PDF:")
    print(conteudo_pdf[:3000])

except Exception as erro:
    print("\nErro ao ler PDF:", erro)
