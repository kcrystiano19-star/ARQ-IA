
# ia.py
# Conexão com o LM Studio e modelo Qwen.

from openai import OpenAI
from backend.documentos import buscar_nos_documentos

# Conexão com o LM Studio
client = OpenAI(
    base_url="http://127.0.0.1:1234/v1",
    api_key="lm-studio"
)

# Modelo utilizado pelo ARQ IA
MODELO = "qwen3.5-0.8b"


# Responde uma pergunta normalmente
def responder(pergunta):
    resposta = client.chat.completions.create(
        model=MODELO,
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é o ARQ IA, um tutor de Arquitetura "
                    "de Computadores. Explique os assuntos "
                    "de forma clara e didática, em português."
                )
            },
            {
                "role": "user",
                "content": pergunta
            }
        ],
        temperature=0.7
    )

    return resposta.choices[0].message.content


# Responde considerando o histórico da conversa
def responder_com_historico(historico):
    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o ARQ IA, um tutor de Arquitetura "
                "de Computadores. Explique os assuntos de "
                "forma clara, didática e em português. "
                "Considere as perguntas e respostas anteriores "
                "para manter o contexto da conversa."
            )
        }
    ]

    mensagens.extend(historico[-10:])

    resposta = client.chat.completions.create(
        model=MODELO,
        messages=mensagens,
        temperature=0.7
    )

    return resposta.choices[0].message.content





# Responde utilizando informações dos documentos
def responder_com_documentos(pergunta):

    # Busca os trechos mais relevantes
    resultados = buscar_nos_documentos(
        pergunta,
        quantidade=3
    )

    # Verifica se encontrou conteúdo
    if not resultados:
        return (
            "Não encontrei informações sobre esse assunto "
            "nos documentos disponíveis. "
            "Tente reformular sua pergunta."
        )

    # Organiza os trechos encontrados
    partes_contexto = []

    for numero, resultado in enumerate(resultados, start=1):
        partes_contexto.append(
            f"""
TRECHO {numero}
Documento: {resultado['arquivo']}
Relevância: {resultado['pontuacao']:.2f}

Conteúdo:
{resultado['trecho']}
"""
        )

    contexto = "\n".join(partes_contexto)

    # Instruções para o Qwen
    mensagens = [
        {
            "role": "system",
            "content": (
                "Voce e o ARQ IA, tutor de Arquitetura de Computadores.\n"
                "Responda sempre em portugues claro e simples.\n\n"

                "REGRAS:\n"
                "1. Responda diretamente a pergunta.\n"
                "2. Use os documentos como fonte principal.\n"
                "3. Nao invente citacoes ou frases da apostila.\n"
                "4. Nao atribua ao documento informacoes que "
                "nao aparecem nos trechos.\n"
                "5. Nao confunda conceitos diferentes.\n"
                "6. Se faltar informacao, diga isso claramente.\n"
                "7. Nao invente numeros, exemplos ou limites tecnicos.\n"
                "8. Explique primeiro o conceito e depois sua funcao.\n"
                "9. Seja objetivo, evitando repeticoes.\n\n"

                "FORMATO:\n"
                "Resposta direta.\n"
                "Explicacao didatica.\n"
                "Resumo final, quando necessario."
            )
        },
        {
            "role": "user",
            "content": (
                f"PERGUNTA DO ESTUDANTE:\n"
                f"{pergunta}\n\n"

                f"INFORMAÇÕES RECUPERADAS DAS APOSTILAS:\n"
                f"{contexto}\n\n"

                "Com base nessas informações, responda "
                "à pergunta do estudante."
            )
        }
    ]

    # Tenta gerar a resposta até duas vezes
    for tentativa in range(2):

        resposta = client.chat.completions.create(
            model=MODELO,
            messages=mensagens,
            temperature=0.3,
            max_tokens=1200
        )

        conteudo = resposta.choices[0].message.content

        print("STATUS:", resposta.choices[0].finish_reason)
        print("CONTEUDO:", repr(conteudo))
        print("TOKENS:", resposta.usage)

        if conteudo and conteudo.strip():
            return conteudo.strip()

        print(
            f"AVISO: O modelo retornou resposta vazia. "
            f"Tentativa {tentativa + 1} de 2."
        )

    return (
        "Não consegui gerar uma resposta com os documentos. "
        "Por favor, tente novamente."
    )

